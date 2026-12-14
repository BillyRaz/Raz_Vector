"""Reusable Python EffectCraft Motion Graphics Backend & VectorCraft-to-EffectCraft Bridge.

Features:
- Cross-platform CLI discovery (explicit `EFFECTCRAFT_CLI`, persistent
  `runtime/bin/effectcraft-cli`, system `PATH`, common install prefixes) with
  automatic read-only AppImage extraction from the user Downloads folder (or
  `RAZ_ART_DOWNLOADS_DIR`) when an effectcraft-*.appimage is available. This is an
  optional interoperability backend; the native V1/V2 Scene+Cairo animator remains
  the primary animation architecture.
- VectorCraft-to-EffectCraft bridge: exports every semantic layer of a canonical `Scene`
  into isolated transparent pure-vector SVGs (same viewBox for exact alignment) and
  imports each layer independently into EffectCraft so components animate individually.
- Full composition automation: `comp.new`, `file.import`, `layer.newShape`,
  `transform/position`, `transform/scale`, `transform/rotation`, `transform/opacity`,
  keyframes (`--time`), Easy Ease (`keys.easyEase`), expressions (`--expression`),
  VFX effects (`effect.apply`), native `.ecproj` saving, and multi-format batch rendering
  (H.264 MP4, transparent WebM, ProRes 4444 MOV with alpha, PNG sequence, GIF, Lottie).
- Built-in performance telemetry (wall-clock time and peak RSS MB).
"""

from __future__ import annotations

import json
import os
import re
import resource
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from core.scene import Scene
from exporters.svg import export_svg

ROOT_DIR = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = Path(os.environ.get("RAZ_ART_DOWNLOADS_DIR", str(Path.home() / "Downloads")))
PERSISTENT_BIN_DIR = ROOT_DIR / "runtime" / "bin"
CLI_ENV = "EFFECTCRAFT_CLI"
APPIMAGE_ENV = "EFFECTCRAFT_APPIMAGE"
_SYSTEM_PREFIXES = ("/usr/local/bin", "/usr/bin", "/opt/homebrew/bin", "/opt/local/bin")


@dataclass
class EffectCraftInfo:
    appimage_path: Path | None
    version: str | None
    cli_path: Path | None
    available: bool
    source: str | None = None


@dataclass
class LayerMotionSpec:
    """Declarative motion choreography for a single imported vector layer."""

    layer_name: str
    scale_pct: float | None = None
    rotation_expr: str | None = None
    scale_expr: str | None = None
    position_expr: str | None = None
    opacity_expr: str | None = None
    keyframes: list[tuple[str, float, str]] = field(default_factory=list)  # (prop_path, time_s, json_val)
    effects: list[str] = field(default_factory=list)  # e.g. ["Glow", "Drop Shadow"]


def _version_key(path: Path) -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", path.name)
    return tuple(int(g) for g in m.groups()) if m else (0, 0, 0)


def _cli_names() -> list[str]:
    if os.name == "nt":
        return ["effectcraft-cli.exe", "effectcraft-cli"]
    return ["effectcraft-cli"]


def _as_executable(path: Path | None) -> Path | None:
    if path is None:
        return None
    try:
        if path.is_file() and (os.name == "nt" or os.access(path, os.X_OK)):
            return path
    except OSError:
        return None
    return None


def _persistent_cli() -> Path | None:
    for name in _cli_names():
        candidate = _as_executable(PERSISTENT_BIN_DIR / name)
        if candidate is not None:
            return candidate
    return None


def _path_cli() -> Path | None:
    found = shutil.which("effectcraft-cli")
    return _as_executable(Path(found)) if found else None


def _system_cli() -> Path | None:
    for prefix in _SYSTEM_PREFIXES:
        for name in _cli_names():
            candidate = _as_executable(Path(prefix) / name)
            if candidate is not None:
                return candidate
    return None


def find_effectcraft_cli() -> tuple[Path | None, str]:
    """Locate effectcraft-cli, returning (path, discovery_source)."""
    if os.name != "nt":
        env_cli = os.environ.get(CLI_ENV)
        if env_cli:
            candidate = _as_executable(Path(env_cli))
            if candidate is not None:
                return candidate, f"env:{CLI_ENV}"

    persistent = _persistent_cli()
    if persistent is not None:
        return persistent, "persistent-runtime"

    on_path = _path_cli()
    if on_path is not None:
        return on_path, "system-path"

    system = _system_cli()
    if system is not None:
        return system, "system-install"

    return None, "unavailable"


def _cli_version(cli: Path | None) -> str | None:
    if cli is None:
        return None
    try:
        proc = subprocess.run(
            [str(cli), "--version"], capture_output=True, text=True, timeout=15
        )
    except Exception:
        return None
    m = re.search(r"(\d+\.\d+\.\d+)", (proc.stdout or "") + (proc.stderr or ""))
    return m.group(1) if m else None


def find_effectcraft_appimage(executable_only: bool = False) -> Path | None:
    if os.name == "nt":
        return None  # AppImage is a Linux format; Windows uses the CLI/exe path.

    env_override = os.environ.get(APPIMAGE_ENV)
    if env_override:
        p = Path(env_override)
        if p.is_file():
            return p

    search_dirs = [DOWNLOADS_DIR, Path.home() / "Applications", Path("/opt")]
    cands: list[Path] = []
    for d in search_dirs:
        if d.is_dir():
            for pattern in ("effectcraft*.appimage", "effectcraft*.AppImage"):
                cands.extend(p for p in d.glob(pattern) if p.is_file())
    if executable_only:
        cands = [p for p in cands if os.access(p, os.X_OK)]
    if not cands:
        return None
    cands.sort(key=_version_key, reverse=True)
    return cands[0]


def _extract_cli_from_appimage(app: Path) -> Path | None:
    if not os.access(app, os.X_OK):
        return None
    PERSISTENT_BIN_DIR.mkdir(parents=True, exist_ok=True)
    target = PERSISTENT_BIN_DIR / "effectcraft-cli"
    with tempfile.TemporaryDirectory(prefix="raz_ec_extract_") as tmp:
        proc = subprocess.run(
            [str(app), "--appimage-extract", "usr/bin/effectcraft-cli"],
            cwd=tmp,
            capture_output=True,
            text=True,
        )
        extracted = Path(tmp) / "squashfs-root" / "usr" / "bin" / "effectcraft-cli"
        if proc.returncode == 0 and extracted.is_file():
            shutil.copy2(extracted, target)
            target.chmod(0o755)
            return target
    return None


def ensure_effectcraft_cli() -> Path | None:
    """Return a usable effectcraft-cli from PATH, persistent runtime, or AppImage."""
    cli, _source = find_effectcraft_cli()
    if cli is not None:
        return cli
    app = find_effectcraft_appimage(executable_only=True)
    if app is not None:
        return _extract_cli_from_appimage(app)
    return None


def detect_effectcraft() -> EffectCraftInfo:
    app = find_effectcraft_appimage()
    cli, source = find_effectcraft_cli()
    if cli is None and app is not None:
        cli = _extract_cli_from_appimage(app)
        if cli is not None:
            source = "appimage-extracted"

    ver = _cli_version(cli)
    if ver is None and app:
        m = re.search(r"(\d+\.\d+\.\d+)", app.name)
        ver = m.group(1) if m else None

    return EffectCraftInfo(
        appimage_path=app, version=ver, cli_path=cli, available=bool(app or cli), source=source
    )


def export_scene_layers_to_svgs(scene: Scene, out_dir: str | Path) -> list[tuple[str, Path]]:
    """VectorCraft/Scene-to-EffectCraft Bridge: export each semantic Scene layer as an isolated pure-vector SVG."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    exported: list[tuple[str, Path]] = []

    for idx, layer in enumerate(scene.layers):
        safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", layer.name or f"layer_{idx+1}").strip("_").lower()
        sub_scene = Scene(
            width=scene.width,
            height=scene.height,
            background=None,  # transparent isolated vector layer
            title=f"{scene.title} — {layer.name or safe}",
            collection=scene.collection,
            preset=scene.preset,
            clips=dict(scene.clips),
            layers=[layer],
        )
        svg_path = out / f"{idx+1:02d}_{safe}.svg"
        export_svg(sub_scene, svg_path, include_background=False)
        exported.append((layer.name or safe, svg_path))
    return exported


class EffectCraftProjectBuilder:
    """High-level Python controller for building, animating, and rendering EffectCraft `.ecproj` comps."""

    def __init__(self, cli_path: Path | None = None) -> None:
        self.cli = cli_path or ensure_effectcraft_cli()
        if self.cli is None:
            raise RuntimeError("Persistent runtime/bin/effectcraft-cli not available")

    def _run_cli(self, args: Sequence[str], check: bool = True) -> subprocess.CompletedProcess:
        proc = subprocess.run([str(self.cli), *args], capture_output=True, text=True)
        if check and proc.returncode != 0:
            raise RuntimeError(f"effectcraft-cli failed ({proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")
        return proc

    def build_layered_motion_project(
        self,
        scene: Scene,
        project_dir: str | Path,
        comp_name: str,
        layer_specs: dict[str, LayerMotionSpec],
        width: int = 1280,
        height: int = 720,
        fps: int = 30,
        duration: float = 5.0,
        background: str | None = None,
        extra_svg_layers: Sequence[tuple[str, Path]] = (),
    ) -> dict[str, Any]:
        """Export separated vector layers from Scene, import into EffectCraft, animate each layer, and save .ecproj."""
        t0 = time.perf_counter()
        pdir = Path(project_dir).resolve()
        layers_dir = pdir / "vector_layers"
        pdir.mkdir(parents=True, exist_ok=True)
        proj_path = pdir / f"{comp_name}.ecproj"

        # Export every semantic layer of the canonical Scene as an isolated pure-vector SVG
        layer_files = export_scene_layers_to_svgs(scene, layers_dir)
        layer_files.extend(extra_svg_layers)

        bg_hex = background or scene.background or "#0A0914"
        base_scale = min(width / scene.width, height / scene.height) * 100.0

        # 1. Create composition + import all layers in bottom-to-top stacking order
        run_args = [
            "--empty",
            "--save-as", str(proj_path),
            "--json",
            "run",
            "comp.new", json.dumps({
                "name": comp_name,
                "width": width,
                "height": height,
                "frameRate": fps,
                "duration": duration,
                "background": bg_hex,
            }),
        ]
        # EffectCraft adds each imported layer to the top (#1), so importing in bottom-to-top
        # order preserves exact bottom-to-top visual stacking!
        for _lname, svg_p in layer_files:
            run_args.extend(["file.import", json.dumps({"paths": [str(svg_p.resolve())], "addToComp": True})])

        self._run_cli(run_args, check=True)

        # 2. Configure scale, keyframes, Easy Ease, expressions, and VFX effects per layer
        # Layer indices in EffectCraft are 1-based from top: last imported = #1, first imported = #N
        total_layers = len(layer_files)
        applied_effects: list[str] = []
        applied_expressions: int = 0
        applied_keyframes: int = 0

        for idx, (lname, _svg_p) in enumerate(layer_files):
            ec_layer_ref = f"#{total_layers - idx}"
            spec = layer_specs.get(lname)
            sc = spec.scale_pct if (spec and spec.scale_pct is not None) else base_scale

            # Fit scale to composition
            self._run_cli([
                "--project", str(proj_path), "--save",
                "set", comp_name, ec_layer_ref, "transform/scale",
                json.dumps([round(sc, 3), round(sc, 3), 100.0]),
            ], check=False)

            if spec is None:
                continue

            # Keyframes
            for prop_path, t_sec, val_json in spec.keyframes:
                r = self._run_cli([
                    "--project", str(proj_path), "--save",
                    "set", comp_name, ec_layer_ref, prop_path, val_json,
                    "--time", str(t_sec),
                ], check=False)
                if r.returncode == 0:
                    applied_keyframes += 1

            # Expressions (dynamic seamless motion)
            for prop_path, expr in (
                ("transform/rotation", spec.rotation_expr),
                ("transform/scale", spec.scale_expr),
                ("transform/position", spec.position_expr),
                ("transform/opacity", spec.opacity_expr),
            ):
                if not expr:
                    continue
                default_val = "0" if prop_path == "transform/rotation" else (
                    "100" if prop_path == "transform/opacity" else (
                        json.dumps([round(sc, 3), round(sc, 3), 100.0]) if prop_path == "transform/scale"
                        else json.dumps([width / 2.0, height / 2.0, 0.0])
                    )
                )
                r = self._run_cli([
                    "--project", str(proj_path), "--save",
                    "set", comp_name, ec_layer_ref, prop_path, default_val,
                    "--expression", expr,
                ], check=False)
                if r.returncode == 0:
                    applied_expressions += 1

            # Apply native EffectCraft VFX effects
            for fx_name in spec.effects:
                r = self._run_cli([
                    "--project", str(proj_path), "--save", "--json",
                    "exec", "effect.apply",
                    "--params", json.dumps({"effect": fx_name, "layers": [total_layers - idx]}),
                ], check=False)
                if r.returncode == 0:
                    applied_effects.append(f"{lname}:{fx_name}")

        elapsed = round(time.perf_counter() - t0, 2)
        return {
            "comp_name": comp_name,
            "project_ecproj": str(proj_path),
            "layer_count": total_layers,
            "vector_layers_dir": str(layers_dir),
            "applied_keyframes": applied_keyframes,
            "applied_expressions": applied_expressions,
            "applied_effects": applied_effects,
            "build_seconds": elapsed,
        }

    def render_outputs(
        self,
        proj_path: str | Path,
        comp_name: str,
        out_dir: str | Path,
        formats: Sequence[str] = ("h264", "gif"),
        fps: int = 30,
        preview_times: Sequence[float] = (0.0, 1.5, 3.0),
        transparent: bool = False,
    ) -> dict[str, Any]:
        """Render still frames, H.264 MP4, transparent WebM, ProRes 4444 MOV, PNG seq, GIF, and Lottie."""
        t0 = time.perf_counter()
        proj = Path(proj_path).resolve()
        out = Path(out_dir).resolve()
        out.mkdir(parents=True, exist_ok=True)
        rendered: dict[str, Any] = {"frames": [], "exports": {}, "errors": {}}

        # Preview stills
        for i, ts in enumerate(preview_times):
            fp = out / f"{comp_name}_preview_{i+1:02d}.png"
            cmd = ["--project", str(proj), "render-frame", "--comp", comp_name, "--time", str(ts), "--out", str(fp)]
            if transparent:
                cmd.append("--transparent")
            p = self._run_cli(cmd, check=False)
            if p.returncode == 0 and fp.is_file():
                rendered["frames"].append(str(fp))

        # Video / sequence / Lottie exports
        for fmt in formats:
            f_low = fmt.lower()
            if f_low == "h264":
                target = out / f"{comp_name}.mp4"
                p = self._run_cli(["--project", str(proj), "render", "--comp", comp_name, "--out", str(target), "--format", "h264", "--fps", str(fps)], check=False)
            elif f_low == "webm":
                target = out / f"{comp_name}_alpha.webm"
                p = self._run_cli(["--project", str(proj), "render", "--comp", comp_name, "--out", str(target), "--format", "webm", "--channels", "rgba", "--fps", "24", "--start", "0", "--end", "2.0", "--resolution", "half"], check=False)
            elif f_low == "prores":
                target = out / f"{comp_name}_prores4444.mov"
                p = self._run_cli(["--project", str(proj), "render", "--comp", comp_name, "--out", str(target), "--format", "prores", "--prores", "4444", "--channels", "rgba", "--fps", "24", "--start", "0", "--end", "1.0", "--resolution", "half"], check=False)
            elif f_low == "gif":
                target = out / f"{comp_name}_preview.gif"
                p = self._run_cli(["--project", str(proj), "render", "--comp", comp_name, "--out", str(target), "--format", "gif", "--fps", "15", "--resolution", "half"], check=False)
            elif f_low == "png_seq":
                seq_dir = out / "png_sequence"
                seq_dir.mkdir(exist_ok=True)
                target = seq_dir / f"{comp_name}_####.png"
                p = self._run_cli(["--project", str(proj), "render", "--comp", comp_name, "--out", str(target), "--format", "png", "--channels", "rgba" if transparent else "rgb", "--fps", "15", "--start", "0", "--end", "1.0"], check=False)
                if p.returncode == 0:
                    rendered["exports"]["png_seq"] = str(seq_dir)
                else:
                    rendered["errors"]["png_seq"] = p.stderr.strip() or p.stdout.strip()
                continue
            elif f_low == "lottie":
                target = out / f"{comp_name}.lottie.json"
                p = self._run_cli(["--project", str(proj), "--json", "exec", "file.exportLottie", "--params", json.dumps({"comp": comp_name, "path": str(target), "includeExpressions": True})], check=False)
            else:
                continue

            if p.returncode == 0 and target.is_file():
                rendered["exports"][f_low] = {
                    "path": str(target),
                    "size_mb": round(target.stat().st_size / (1024 * 1024), 2),
                }
            else:
                rendered["errors"][f_low] = (p.stderr.strip() or p.stdout.strip())[:300]

        ru = resource.getrusage(resource.RUSAGE_CHILDREN)
        rendered["perf"] = {
            "render_seconds": round(time.perf_counter() - t0, 2),
            "peak_child_rss_mb": round(ru.ru_maxrss / 1024.0, 1),
        }
        return rendered
