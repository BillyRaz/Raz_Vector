"""Vector Craft AppImage & vectorcraft-cli integration bridge.

Never modifies the Vector Craft AppImage. Supports:
- Auto-discovering the latest vectorcraft-*.appimage in the user Downloads folder
  (override with VECTORCRAFT_APPIMAGE or RAZ_ART_DOWNLOADS_DIR)
- Inspecting version and capabilities
- Extracting vectorcraft-cli read-only into /tmp/raz_vectorcraft_cli/ on demand
- Running `vectorcraft-cli info` and `vectorcraft-cli convert` for SVG round-trip verification
- Launching editable SVG masters in Vector Craft desktop GUI (`open-in-vectorcraft`)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

ROOT_DIR = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = Path(os.environ.get("RAZ_ART_DOWNLOADS_DIR", str(Path.home() / "Downloads")))
PERSISTENT_BIN_DIR = ROOT_DIR / "runtime" / "bin"


@dataclass
class VectorCraftInfo:
    appimage_path: Path | None
    version: str | None
    cli_path: Path | None
    available: bool


def _version_key(path: Path) -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", path.name)
    if not m:
        return (0, 0, 0)
    return tuple(int(g) for g in m.groups())


def find_vectorcraft_appimage(search_dirs: Sequence[Path] | None = None) -> Path | None:
    env_override = os.environ.get("VECTORCRAFT_APPIMAGE")
    if env_override:
        p = Path(env_override)
        if p.is_file():
            return p

    dirs = list(search_dirs) if search_dirs else [DOWNLOADS_DIR]
    candidates: list[Path] = []
    for d in dirs:
        if d.is_dir():
            for p in d.glob("vectorcraft*.appimage"):
                if p.is_file():
                    candidates.append(p)
            for p in d.glob("vectorcraft*.AppImage"):
                if p.is_file():
                    candidates.append(p)
    if not candidates:
        return None
    candidates.sort(key=_version_key, reverse=True)
    return candidates[0]


def ensure_vectorcraft_cli(appimage: Path | None = None) -> Path | None:
    """Return path to persistent runtime/bin/vectorcraft-cli, auto-extracting from AppImage if missing."""
    persistent = PERSISTENT_BIN_DIR / "vectorcraft-cli"
    if persistent.is_file() and os.access(persistent, os.X_OK):
        return persistent

    app = appimage or find_vectorcraft_appimage()
    if app is None or not os.access(app, os.X_OK):
        return None

    import shutil
    import tempfile

    PERSISTENT_BIN_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="raz_vc_extract_") as tmp:
        proc = subprocess.run(
            [str(app), "--appimage-extract", "usr/bin/vectorcraft-cli"],
            cwd=tmp,
            capture_output=True,
            text=True,
        )
        extracted = Path(tmp) / "squashfs-root" / "usr" / "bin" / "vectorcraft-cli"
        if proc.returncode == 0 and extracted.is_file():
            shutil.copy2(extracted, persistent)
            persistent.chmod(0o755)
            return persistent
    return None


def detect_vectorcraft() -> VectorCraftInfo:
    app = find_vectorcraft_appimage()
    version: str | None = None
    if app is not None:
        m = re.search(r"(\d+\.\d+\.\d+)", app.name)
        if m:
            version = m.group(1)
    cli = ensure_vectorcraft_cli(app)
    return VectorCraftInfo(
        appimage_path=app,
        version=version,
        cli_path=cli,
        available=bool(app or cli),
    )


def vectorcraft_info(file_path: str | Path) -> dict[str, Any]:
    """Run `vectorcraft-cli info FILE` and return parsed JSON."""
    cli = ensure_vectorcraft_cli()
    if cli is None:
        raise RuntimeError("vectorcraft-cli is not available")
    proc = subprocess.run(
        [str(cli), "info", str(file_path)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"vectorcraft-cli info failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return json.loads(proc.stdout)


def vectorcraft_convert(
    input_path: str | Path,
    output_path: str | Path,
    extra_args: Sequence[str] = (),
) -> dict[str, Any]:
    """Run `vectorcraft-cli convert IN OUT` and return JSON/text result."""
    cli = ensure_vectorcraft_cli()
    if cli is None:
        raise RuntimeError("vectorcraft-cli is not available")
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(cli), "convert", str(input_path), str(out), *extra_args]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"vectorcraft-cli convert failed: {proc.stderr.strip() or proc.stdout.strip()}")
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"ok": True, "stdout": proc.stdout.strip()}


def verify_svg_roundtrip(svg_path: str | Path, work_dir: str | Path) -> dict[str, Any]:
    """Test Python SVG -> VectorCraft -> SVG & EPS round-trip without modifying original SVG."""
    src = Path(svg_path)
    wd = Path(work_dir)
    wd.mkdir(parents=True, exist_ok=True)

    rt_svg = wd / f"{src.stem}_vc_roundtrip.svg"
    rt_eps = wd / f"{src.stem}_vc_roundtrip.eps"

    info_in = vectorcraft_info(src)
    conv_svg = vectorcraft_convert(src, rt_svg)
    info_rt = vectorcraft_info(rt_svg)
    conv_eps = vectorcraft_convert(rt_svg, rt_eps)
    info_eps = vectorcraft_info(rt_eps)

    in_paths = info_in.get("kinds", {}).get("Path", 0)
    rt_paths = info_rt.get("kinds", {}).get("Path", 0)
    eps_paths = info_eps.get("kinds", {}).get("Path", 0)

    return {
        "source_svg": str(src),
        "roundtrip_svg": str(rt_svg),
        "roundtrip_eps": str(rt_eps),
        "import_warnings": info_in.get("warnings", []),
        "roundtrip_svg_warnings": info_rt.get("warnings", []),
        "roundtrip_eps_warnings": info_eps.get("warnings", []),
        "convert_svg_result": conv_svg,
        "convert_eps_result": conv_eps,
        "input_kinds": info_in.get("kinds", {}),
        "roundtrip_svg_kinds": info_rt.get("kinds", {}),
        "roundtrip_eps_kinds": info_eps.get("kinds", {}),
        "artboard_preserved": info_in.get("artboards") == info_rt.get("artboards"),
        "paths_preserved_svg": in_paths == rt_paths and in_paths > 0,
        "eps_exported_nonzero": rt_eps.exists() and rt_eps.stat().st_size > 0 and eps_paths > 0,
        "status": "PASS" if (in_paths == rt_paths and in_paths > 0 and not info_in.get("warnings")) else "WARN",
    }


def open_in_vectorcraft(files: Sequence[str | Path], new_instance: bool = False) -> subprocess.Popen:
    """Launch the Vector Craft desktop GUI with the provided files."""
    app = find_vectorcraft_appimage()
    if app is None:
        raise RuntimeError(
            f"Vector Craft AppImage not found in {DOWNLOADS_DIR}. "
            "Set VECTORCRAFT_APPIMAGE to specify its path."
        )
    cmd = [str(app)]
    if new_instance:
        cmd.append("--new-instance")
    cmd.append("--")
    cmd.extend(str(Path(f).resolve()) for f in files)
    return subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
