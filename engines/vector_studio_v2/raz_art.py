#!/usr/bin/env python3
"""RAZ Art Production Engine V2 — Discoverable Unified CLI (`raz_art.py`).

Supports explicit V1/V2 selection, machine-readable JSON output, all 6 production
profiles (A-F), material/palette inspection, Unity export, visual QA, and the
12-asset artistic benchmark suite.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parent
V1_ROOT = Path(os.environ.get("RAZ_VECTOR_V1_ROOT", V2_ROOT.parent / "vector_studio_v1")).resolve()
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

from benchmarks.suite import run_benchmark_suite
from core.color_system import BUILTIN_STYLE_PALETTES, validate_ui_contrast
from core.effectcraft_bridge import detect_effectcraft
from core.materials import list_materials
from core.profiles import list_profiles
from core.textures_vfx import generate_seamless_stone_texture_set
from core.vectorcraft import detect_vectorcraft
from core.visual_qa import evaluate_visual_quality


def cmd_doctor(_args: argparse.Namespace) -> int:
    vc = detect_vectorcraft()
    ec = detect_effectcraft()
    print(json.dumps({
        "engine": "RAZ Vector Studio V2 (Experimental)",
        "v2_root": str(V2_ROOT),
        "v1_stable_root": str(V1_ROOT),
        "v1_stable_present": V1_ROOT.is_dir(),
        "python": sys.version.split()[0],
        "tools": {
            "gs": shutil.which("gs"),
            "rsvg_convert": shutil.which("rsvg-convert"),
            "ffmpeg": shutil.which("ffmpeg"),
            "vectorcraft_cli": str(vc.cli_path) if vc.cli_path else None,
            "vectorcraft_version": vc.version,
            "vectorcraft_source": vc.source,
            "effectcraft_cli": str(ec.cli_path) if ec.cli_path else None,
            "effectcraft_version": ec.version,
            "effectcraft_source": ec.source,
        },
        "profiles_count": len(list_profiles()),
        "materials_count": len(list_materials()),
        "palettes_count": len(BUILTIN_STYLE_PALETTES),
    }, indent=2))
    return 0


def cmd_capabilities(_args: argparse.Namespace) -> int:
    print(json.dumps({
        "engine_version": "2.0.0-experimental",
        "profiles": [p["id"] for p in list_profiles()],
        "materials": list_materials(),
        "palettes": sorted(BUILTIN_STYLE_PALETTES.keys()),
        "features": {
            "native_svg_gradients": True,
            "eps_vector_band_gradient_approximation": True,
            "2d_artistic_lighting_and_bevels": True,
            "wcag_ui_contrast_validation": True,
            "procedural_seamless_textures_and_sobel_normals": True,
            "vfx_flipbook_sheet_and_ffmpeg_mp4": True,
            "unity_headless_export_and_csharp_importer": True,
            "automated_visual_qa_gates": True,
            "external_ai_api_required": False,
        },
    }, indent=2))
    return 0


def cmd_list_profiles(_args: argparse.Namespace) -> int:
    print(json.dumps(list_profiles(), indent=2))
    return 0


def cmd_list_presets(_args: argparse.Namespace) -> int:
    print(json.dumps({
        "materials": list_materials(),
        "palettes": {k: v.contrast_report() for k, v in BUILTIN_STYLE_PALETTES.items()},
    }, indent=2))
    return 0


def cmd_build_texture(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir) if args.out_dir else (V2_ROOT / "output_textures")
    res = generate_seamless_stone_texture_set(out_dir, stem=args.name, size=args.size, cells=args.cells, seed=args.seed)
    vqa = evaluate_visual_quality(res["files"]["albedo"], expect_seamless=True)
    print(json.dumps({"texture_set": res, "visual_qa": vqa}, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    vqa = evaluate_visual_quality(
        args.preview,
        expect_transparent_padding=args.expect_padding,
        expect_seamless=args.expect_seamless,
    )
    print(json.dumps(vqa, indent=2))
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    out_root = Path(args.out_dir) if args.out_dir else (V2_ROOT / "output_benchmarks")
    summary = run_benchmark_suite(out_root)
    print(json.dumps({
        "benchmark_count": summary["benchmark_count"],
        "contact_sheet": summary["contact_sheet"],
        "unity_export": summary["unity_export"],
        "timings_ms": {b["id"]: b["elapsed_ms"] for b in summary["benchmarks"]},
        "visual_qa_statuses": {b["id"]: b["visual_qa"]["status"] for b in summary["benchmarks"]},
    }, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="raz_art.py", description="RAZ Art Production Engine V2 (Experimental)")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Inspect V2 environment, V1 stable presence, and toolchains").set_defaults(func=cmd_doctor)
    sub.add_parser("capabilities", help="Machine-readable engine capability manifest").set_defaults(func=cmd_capabilities)
    sub.add_parser("list-profiles", help="List all 6 production output profiles (A-F)").set_defaults(func=cmd_list_profiles)
    sub.add_parser("list-presets", help="List material appearance presets and locked style palettes").set_defaults(func=cmd_list_presets)

    bt = sub.add_parser("build-texture", help="Generate seamless procedural stone albedo/height/normal/roughness/mask set")
    bt.add_argument("--name", default="stylized_stone")
    bt.add_argument("--size", type=int, default=512)
    bt.add_argument("--cells", type=int, default=6)
    bt.add_argument("--seed", type=int, default=42)
    bt.add_argument("--out-dir", default=None)
    bt.set_defaults(func=cmd_build_texture)

    val = sub.add_parser("validate", help="Run automated visual quality gates on a rendered PNG preview")
    val.add_argument("--preview", required=True)
    val.add_argument("--expect-padding", action="store_true")
    val.add_argument("--expect-seamless", action="store_true")
    val.set_defaults(func=cmd_validate)

    bm = sub.add_parser("benchmark", help="Run the complete 12-asset V2 artistic benchmark suite + Unity export")
    bm.add_argument("--out-dir", default=None)
    bm.set_defaults(func=cmd_benchmark)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
