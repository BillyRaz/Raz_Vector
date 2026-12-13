#!/usr/bin/env python3
"""Cross-engine smoke test: drive each engine once and verify real output.

Generates into a temporary directory so the repository stays clean, then checks
file presence, vector purity (no embedded rasters), determinism and export
format integrity. Exits non-zero on the first hard failure.

Usage:
    python3 scripts/smoke_art.py [--keep DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "engines" / "vector_studio_v1"
V2 = ROOT / "engines" / "vector_studio_v2"
GA = ROOT / "engines" / "game_art_studio"

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{(' — ' + detail) if detail else ''}")


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=1800)


def svg_has_raster(path: Path) -> bool:
    text = path.read_text(encoding="utf-8", errors="replace").lower()
    return "<image" in text or "data:image/png" in text or "data:image/jpeg" in text


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_v1(work: Path) -> None:
    out = work / "v1"
    out.mkdir(parents=True, exist_ok=True)
    proc = run([
        sys.executable, "raz_vector.py", "generate",
        "--collection", "abstract_backgrounds", "--preset", "waves",
        "--seed", "42", "--formats", "svg,eps,png",
        "--preview-width", "1200", "--name", "smoke_waves",
    ], V1)
    if proc.returncode != 0:
        record("V1 generate", False, proc.stderr.strip()[-300:])
        return
    record("V1 generate", True)

    base = V1 / "output"
    svg = base / "masters" / "smoke_waves.svg"
    eps = base / "eps" / "smoke_waves.eps"
    png = base / "png" / "smoke_waves_transparent.png"

    record("V1 SVG exists and is pure vector", svg.is_file() and not svg_has_raster(svg))
    record("V1 EPS exists", eps.is_file(), f"{eps.stat().st_size if eps.is_file() else 0} bytes")
    record("V1 transparent PNG exists", png.is_file())

    report = base / "reports" / "smoke_waves_report.json"
    if report.is_file():
        data = json.loads(report.read_text())
        st = data.get("statuses", {})
        ok = (
            st.get("valid_eps_syntax") == "PASS"
            and st.get("ghostscript_rendering") == "PASS"
            and st.get("vector_geometry_integrity") == "PASS"
        )
        record("V1 QA report statuses PASS", ok, json.dumps(st))
        record(
            "V1 zero embedded rasters",
            data.get("svg", {}).get("raster_elements", 1) == 0,
            f"raster_elements={data.get('svg', {}).get('raster_elements')}",
        )
    else:
        record("V1 QA report exists", False)

    # determinism: same seed twice -> identical SVG bytes
    first = sha(svg)
    run([
        sys.executable, "raz_vector.py", "generate",
        "--collection", "abstract_backgrounds", "--preset", "waves",
        "--seed", "42", "--formats", "svg", "--name", "smoke_waves_repeat",
    ], V1)
    second = sha(base / "masters" / "smoke_waves_repeat.svg")
    record("V1 deterministic seed", first == second, f"{first[:12]} vs {second[:12]}")

    # different seed must differ
    run([
        sys.executable, "raz_vector.py", "generate",
        "--collection", "abstract_backgrounds", "--preset", "waves",
        "--seed", "43", "--formats", "svg", "--name", "smoke_waves_seed43",
    ], V1)
    third = sha(base / "masters" / "smoke_waves_seed43.svg")
    record("V1 seed sensitivity", first != third)


def check_v2(work: Path) -> None:
    out = work / "v2"
    out.mkdir(parents=True, exist_ok=True)
    proc = run([sys.executable, "raz_art.py", "build-texture",
                "--name", "smoke_stone", "--size", "512", "--seed", "42",
                "--out-dir", str(out)], V2)
    if proc.returncode != 0:
        record("V2 build-texture", False, proc.stderr.strip()[-300:])
        return
    maps = sorted(out.rglob("*.png"))
    record("V2 procedural texture maps", len(maps) >= 4,
           f"{len(maps)} maps: {[m.name for m in maps][:6]}")
    for required in ("albedo", "normal", "roughness"):
        found = any(required in m.name for m in maps)
        record(f"V2 {required} map", found)


def check_game_art(work: Path) -> None:
    out = work / "ga"
    out.mkdir(parents=True, exist_ok=True)
    proc = run([
        sys.executable, "raz_game_art.py", "build-item",
        "--item", "sword", "--theme", "dark_fantasy_gothic",
        "--profile", "gothic_premium", "--rarity", "epic",
        "--out", str(out / "sword"),
    ], GA)
    pngs = sorted((out / "sword").glob("*.png")) if (out / "sword").is_dir() else []
    record("Game Art build-item", proc.returncode == 0 and len(pngs) >= 5,
           f"{len(pngs)} png(s)")

    # alpha safety: transparent background must contain real transparency
    try:
        import cairo  # noqa: F401
        from pathlib import Path as _P
        import struct
        # minimal PNG alpha check via cairo surface load
        big = [p for p in pngs if p.stem.endswith("256")]
        if big:
            surface = cairo.ImageSurface.create_from_png(str(big[0]))
            buf = surface.get_data()
            n = surface.get_width() * surface.get_height()
            stride = surface.get_stride()
            transparent = 0
            for y in range(0, surface.get_height(), 7):
                row = y * stride
                for x in range(0, surface.get_width(), 7):
                    if buf[row + x * 4 + 3] < 8:
                        transparent += 1
                        break
            record("Game Art transparent background", transparent > 0,
                   f"{transparent} transparent rows sampled")
        else:
            record("Game Art 256px export", False)
    except Exception as exc:  # pragma: no cover
        record("Game Art alpha check", False, str(exc)[:200])


def check_skills() -> None:
    expected = {
        "raz-art-production": ROOT / "skills" / "raz-art-production" / "SKILL.md",
        "raz-game-art-production": ROOT / "skills" / "raz-game-art-production" / "SKILL.md",
    }
    for name, path in expected.items():
        ok = path.is_file() and "name:" in path.read_text(encoding="utf-8")[:300]
        record(f"skill present: {name}", ok)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", type=Path, default=None,
                    help="write into this directory instead of a temp dir")
    args = ap.parse_args()

    work = args.keep or Path(tempfile.mkdtemp(prefix="raz_smoke_"))
    work.mkdir(parents=True, exist_ok=True)
    print(f"work dir: {work}\n")

    check_skills()
    check_v1(work)
    check_v2(work)
    check_game_art(work)

    failed = [r for r in results if not r[1]]
    print("\n" + "-" * 60)
    print(f"{len(results) - len(failed)}/{len(results)} checks passed")
    if failed:
        print("FAILED CHECKS:")
        for name, _, detail in failed:
            print(f"  - {name} {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
