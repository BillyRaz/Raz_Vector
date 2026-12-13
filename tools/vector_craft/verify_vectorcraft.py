#!/usr/bin/env python3
"""Report whether Vector Craft / Effect Craft are discoverable and usable.

Read-only: locates the runtime, runs `--version`/`info`, and prints the result.
Never extracts, modifies or deletes anything.

Usage:
    python3 tools/vector_craft/verify_vectorcraft.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def find_appimage(pattern: str) -> Path | None:
    search = Path(os.environ.get("RAZ_ART_DOWNLOADS_DIR", str(Path.home() / "Downloads")))
    override = os.environ.get("VECTORCRAFT_APPIMAGE")
    if override and Path(override).is_file():
        return Path(override)
    if not search.is_dir():
        return None
    candidates = sorted(search.glob(pattern))
    return candidates[-1] if candidates else None


def probe(label: str, appimage: Path | None, cli_names: tuple[str, ...]) -> dict:
    info: dict = {"component": label, "appimage": str(appimage) if appimage else None,
                  "cli": None, "version": None, "usable": False}
    for name in cli_names:
        cli = Path(os.environ.get("RAZ_VECTOR_RUNTIME_BIN", "")) / name if os.environ.get(
            "RAZ_VECTOR_RUNTIME_BIN") else None
        if cli and cli.is_file():
            info["cli"] = str(cli)
            break
    if info["cli"] is None:
        for engine in ("vector_studio_v1", "vector_studio_v2"):
            candidate = ROOT / "engines" / engine / "runtime" / "bin" / cli_names[0]
            if candidate.is_file():
                info["cli"] = str(candidate)
                break
    target = info["cli"] or info["appimage"]
    if not target:
        return info
    try:
        proc = subprocess.run([target, "--version"], capture_output=True, text=True, timeout=20)
        out = (proc.stdout or proc.stderr).strip().splitlines()
        info["version"] = out[0] if out else None
        info["usable"] = proc.returncode == 0
    except Exception as exc:  # pragma: no cover
        info["version"] = f"probe failed: {exc}"
    return info


def main() -> int:
    results = [
        probe("Vector Craft", find_appimage("vectorcraft-*.appimage"), ("vectorcraft-cli",)),
        probe("Effect Craft", find_appimage("effectcraft-*.appimage"), ("effectcraft-cli",)),
    ]
    print(json.dumps({"components": results,
                      "note": "Optional. SVG/EPS/PNG production does not require either runtime."},
                     indent=2))
    return 0 if any(r["usable"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
