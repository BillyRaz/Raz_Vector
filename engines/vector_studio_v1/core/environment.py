"""Environment audit (`doctor`) for RAZ Vector Studio."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from core.effectcraft_bridge import detect_effectcraft
from core.vectorcraft import detect_vectorcraft


def _tool_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        out = (proc.stdout or proc.stderr).strip().splitlines()
        return out[0] if out else "available"
    except Exception:
        return "available"


def run_doctor() -> dict[str, Any]:
    tools = {
        "ghostscript": {
            "path": shutil.which("gs"),
            "version": _tool_version(["gs", "--version"]),
        },
        "rsvg_convert": {
            "path": shutil.which("rsvg-convert"),
            "version": _tool_version(["rsvg-convert", "--version"]),
        },
        "inkscape": {
            "path": shutil.which("inkscape"),
            "version": _tool_version(["inkscape", "--version"]),
        },
        "ffmpeg": {
            "path": shutil.which("ffmpeg"),
            "version": _tool_version(["ffmpeg", "-version"]),
        },
        "cjpeg": {
            "path": shutil.which("cjpeg"),
            "version": "available" if shutil.which("cjpeg") else None,
        },
        "pdftoppm": {
            "path": shutil.which("pdftoppm"),
            "version": _tool_version(["pdftoppm", "-v"]),
        },
        "dolphin": {
            "path": shutil.which("dolphin"),
            "version": "available" if shutil.which("dolphin") else None,
        },
    }

    python_modules: dict[str, str | None] = {}
    for mod in ("cairo", "PIL", "numpy", "svgwrite", "lxml"):
        try:
            m = __import__(mod)
            python_modules[mod] = str(getattr(m, "version", getattr(m, "__version__", "installed")))
        except ImportError:
            python_modules[mod] = None

    vc = detect_vectorcraft()
    ec = detect_effectcraft()
    raz_da_001 = Path(os.environ.get("RAZ_DA_001_ENGINE", "")) if os.environ.get("RAZ_DA_001_ENGINE") else None
    legacy_proto = Path(__file__).resolve().parent.parent / "generate.py"
    legacy_eps = Path(__file__).resolve().parent.parent / "output" / "Ocean_Waves_001.eps"

    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "tools": tools,
        "python_modules": python_modules,
        "vectorcraft": {
            "available": vc.available,
            "version": vc.version,
            "appimage": str(vc.appimage_path) if vc.appimage_path else None,
            "cli": str(vc.cli_path) if vc.cli_path else None,
            "source": vc.source,
            "persistent_runtime": bool(vc.cli_path and "runtime/bin" in str(vc.cli_path)),
        },
        "effectcraft": {
            "available": ec.available,
            "version": ec.version,
            "appimage": str(ec.appimage_path) if ec.appimage_path else None,
            "cli": str(ec.cli_path) if ec.cli_path else None,
            "source": ec.source,
            "persistent_runtime": bool(ec.cli_path and "runtime/bin" in str(ec.cli_path)),
        },
        "existing_raz_assets": {
            "prototype_script_preserved": legacy_proto.is_file(),
            "prototype_eps_preserved": legacy_eps.is_file(),
            "raz_da_001_vector_engine_detected": bool(raz_da_001 and raz_da_001.is_file()),
        },
    }
