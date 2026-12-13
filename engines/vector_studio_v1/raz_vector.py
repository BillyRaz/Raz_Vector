#!/usr/bin/env python3
"""RAZ Vector Studio V1 — Local-First Procedural Vector Design & Production CLI."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import __version__
from core.animator import ANIMATION_RECIPES, render_animation
from core.contact_sheet import generate_3x3_tiled_preview, generate_contact_sheet
from core.controls import DesignControls
from core.environment import run_doctor
from core.gallery import build_offline_gallery
from core.marketing import generate_marketing_kit
from core.packager import package_collection
from core.registry import COLLECTION_META, get_all_presets, get_preset, resolve_collection_name
from core.scene import Scene
from core.validator import (
    save_validation_report,
    validate_design_bundle,
    validate_eps_file,
    validate_svg_file,
)
from core.vectorcraft import open_in_vectorcraft, verify_svg_roundtrip
from core.vectorcraft_backend import batch_export_via_vectorcraft
from exporters.eps import export_eps
from exporters.raster import png_to_jpeg, render_eps_to_png, render_svg_to_png
from exporters.svg import export_svg
from palettes import list_palettes


def _export_scene_bundle(
    scene: Scene,
    stem: str,
    formats: set[str],
    preview_width: int = 1600,
    run_vc_roundtrip: bool = False,
    backend: str = "python",
) -> dict[str, str]:
    """Export canonical Scene to SVG, EPS, PNG (full + transparent), JPG, JSON, and QA report."""
    masters_dir = ROOT / "output" / "masters"
    eps_dir = ROOT / "output" / "eps"
    png_dir = ROOT / "output" / "png"
    prev_dir = ROOT / "output" / "previews"
    reports_dir = ROOT / "output" / "reports"

    outputs: dict[str, str] = {}
    json_path = scene.save_json(masters_dir / f"{stem}.json")
    outputs["json"] = str(json_path)

    svg_path = masters_dir / f"{stem}.svg"
    if "svg" in formats or "png" in formats or "jpg" in formats or backend == "vectorcraft":
        export_svg(scene, svg_path, include_background=True)
        outputs["svg"] = str(svg_path)

    eps_path = eps_dir / f"{stem}.eps"
    eps_res = None
    vc_batch_result = None
    png_full = png_dir / f"{stem}_full.png"
    png_trans = png_dir / f"{stem}_transparent.png"
    jpg_path = prev_dir / f"{stem}.jpg"
    prev_h = max(1, round(preview_width * scene.height / max(1, scene.width)))

    if backend == "vectorcraft":
        vc_doc = masters_dir / f"{stem}.vectorcraft"
        vc_batch_result = batch_export_via_vectorcraft(
            svg_master=svg_path,
            out_vc=vc_doc,
            out_eps=eps_path if "eps" in formats else None,
            out_png=png_full if ("png" in formats or "jpg" in formats) else None,
            out_jpg=jpg_path if "jpg" in formats else None,
            preview_width=preview_width,
            eps_level=2,
        )
        outputs["vectorcraft"] = str(vc_doc)
        if "eps" in formats:
            outputs["eps"] = str(eps_path)
        if "png" in formats or "jpg" in formats:
            outputs["png_full"] = str(png_full)
            trans_svg = masters_dir / f"{stem}_transparent.svg"
            export_svg(scene, trans_svg, include_background=False)
            batch_export_via_vectorcraft(
                svg_master=trans_svg,
                out_png=png_trans,
                preview_width=preview_width,
            )
            outputs["png_transparent"] = str(png_trans)
            if scene.seamless:
                tiled_path = png_dir / f"{stem}_3x3_tile.png"
                generate_3x3_tiled_preview(png_full, tiled_path, tile_display_size=420)
                outputs["png_3x3_tile"] = str(tiled_path)
        if "jpg" in formats:
            outputs["jpg"] = str(jpg_path)
    else:
        if "eps" in formats:
            eps_res = export_eps(scene, eps_path)
            outputs["eps"] = str(eps_path)

        if "png" in formats or "jpg" in formats:
            render_svg_to_png(svg_path, png_full, width=preview_width, height=prev_h)
            outputs["png_full"] = str(png_full)

            # Transparent PNG variant (renders scene without background rect)
            trans_svg = masters_dir / f"{stem}_transparent.svg"
            export_svg(scene, trans_svg, include_background=False)
            render_svg_to_png(trans_svg, png_trans, width=preview_width, height=prev_h)
            outputs["png_transparent"] = str(png_trans)

            if scene.seamless:
                tiled_path = png_dir / f"{stem}_3x3_tile.png"
                generate_3x3_tiled_preview(png_full, tiled_path, tile_display_size=420)
                outputs["png_3x3_tile"] = str(tiled_path)

        if "jpg" in formats:
            png_to_jpeg(png_full, jpg_path, quality=94)
            outputs["jpg"] = str(jpg_path)

    # Run automated QA validation
    if svg_path.is_file() and eps_path.is_file():
        report = validate_design_bundle(
            svg_path=svg_path,
            eps_path=eps_path,
            png_full_path=png_full if png_full.is_file() else None,
            png_transparent_path=png_trans if png_trans.is_file() else None,
            scene=scene,
            eps_unsupported_effects=eps_res.unsupported_effects if eps_res else [],
        )
        report["export_backend"] = backend
        if vc_batch_result is not None:
            report["vectorcraft_backend_steps"] = vc_batch_result["steps"]
        if run_vc_roundtrip:
            try:
                rt_dir = ROOT / "output" / "reports" / "vectorcraft_roundtrip"
                report["vectorcraft_roundtrip"] = verify_svg_roundtrip(svg_path, rt_dir)
            except Exception as exc:
                report["vectorcraft_roundtrip"] = {"status": "SKIPPED", "error": str(exc)}

        rpt_path = save_validation_report(report, reports_dir / f"{stem}_report.json")
        outputs["report"] = str(rpt_path)

    return outputs


def cmd_doctor(_args: argparse.Namespace) -> int:
    info = run_doctor()
    print(json.dumps(info, indent=2))
    return 0


def cmd_collections(_args: argparse.Namespace) -> int:
    all_presets = get_all_presets()
    print(f"RAZ Vector Studio {__version__} — Collections:\n")
    for canonical, meta in COLLECTION_META.items():
        presets = list(all_presets[canonical].keys())
        print(f"  {canonical:26s} | {meta['display_name']} (target: {meta['target_designs']})")
        print(f"    Aliases: {', '.join(meta['aliases'])}")
        print(f"    Presets: {', '.join(presets)}")
    return 0


def cmd_presets(_args: argparse.Namespace) -> int:
    all_presets = get_all_presets()
    print("Available Presets:\n")
    for canonical, presets in all_presets.items():
        for pname, spec in presets.items():
            print(
                f"  {canonical} :: {pname:26s} | palette={spec['default_palette']} "
                f"| {spec['default_width']}x{spec['default_height']} | {spec['description']}"
            )
    print("\nAvailable Palettes:")
    for pal in list_palettes():
        print(f"  {pal.name:20s} | {pal.display_name} (bg={pal.background}, primary={pal.primary}, accent={pal.accent})")
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    canonical, spec = get_preset(args.collection, args.preset)
    controls = DesignControls(
        width=args.width or spec["default_width"],
        height=args.height or spec["default_height"],
        palette=args.palette or spec["default_palette"],
        seed=args.seed,
        density=args.density,
        stroke_width=args.stroke_width,
        shape_scale=args.shape_scale,
        background_color=args.background,
        seamless=bool(spec.get("seamless", False)),
    )
    scene: Scene = spec["builder"](controls)
    if scene.provenance is not None:
        scene.provenance.design_parameters["seamless"] = bool(scene.seamless)
    stem = args.name or f"{canonical}__{args.preset}"
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}
    outputs = _export_scene_bundle(
        scene,
        stem=stem,
        formats=formats,
        preview_width=args.preview_width,
        run_vc_roundtrip=args.verify_vectorcraft,
        backend=args.backend,
    )
    print(json.dumps({"design": stem, "title": scene.title, "outputs": outputs}, indent=2))
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    inp = Path(args.input)
    if not inp.is_file():
        print(f"Error: file not found: {inp}", file=sys.stderr)
        return 1
    out = Path(args.output) if args.output else ROOT / "output" / "previews" / f"{inp.stem}_preview.png"
    if inp.suffix.lower() == ".svg":
        render_svg_to_png(inp, out, width=args.width)
    elif inp.suffix.lower() in (".eps", ".ps"):
        render_eps_to_png(inp, out, width=args.width, height=round(args.width * 0.75))
    else:
        print(f"Unsupported preview input format: {inp.suffix}", file=sys.stderr)
        return 1
    print(f"Rendered preview: {out}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    inp = Path(args.input)
    if not inp.is_file():
        print(f"Error: file not found: {inp}", file=sys.stderr)
        return 1
    if inp.suffix.lower() == ".svg":
        res = validate_svg_file(inp)
    elif inp.suffix.lower() in (".eps", ".ps"):
        res = validate_eps_file(inp)
    else:
        print(f"Unsupported validation input format: {inp.suffix}", file=sys.stderr)
        return 1
    print(json.dumps(res, indent=2))
    return 0 if not res.get("issues") else 1


def cmd_export(args: argparse.Namespace) -> int:
    inp = Path(args.input)
    if not inp.is_file():
        print(f"Error: scene JSON not found: {inp}", file=sys.stderr)
        return 1
    scene = Scene.load_json(inp)
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}
    outputs = _export_scene_bundle(scene, stem=inp.stem, formats=formats, preview_width=args.preview_width)
    print(json.dumps(outputs, indent=2))
    return 0


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    reports_dir = ROOT / "output" / "reports"
    target_col = resolve_collection_name(args.collection) if args.collection and args.collection != "all" else None
    items: list[tuple[str, str, Path]] = []
    for rpt_file in sorted(reports_dir.glob("*_report.json")):
        rpt = json.loads(rpt_file.read_text(encoding="utf-8"))
        if target_col and rpt.get("collection") != target_col:
            continue
        stem = rpt_file.stem.replace("_report", "")
        png_full = ROOT / "output" / "png" / f"{stem}_full.png"
        if png_full.is_file():
            items.append((rpt.get("design_title", stem), f"{rpt.get('collection')} / {rpt.get('preset')}", png_full))
    if not items:
        print("No rendered designs found for contact sheet.", file=sys.stderr)
        return 1
    sheet_name = f"contact_sheet_{target_col or 'all'}.png"
    out_png = ROOT / "output" / "previews" / sheet_name
    generate_contact_sheet(
        items,
        out_png,
        sheet_title=f"RAZ VECTOR STUDIO — {(target_col or 'ALL COLLECTIONS').upper().replace('_', ' ')}",
        sheet_subtitle=f"{len(items)} Development Samples | Pure-Vector Pipeline",
    )
    print(f"Created contact sheet: {out_png}")
    return 0


def cmd_package(args: argparse.Namespace) -> int:
    canonical = resolve_collection_name(args.collection)
    rel_dir = package_collection(ROOT, canonical, include_game_hud_sprites=args.game_sprites)
    if args.marketing:
        pngs = sorted((rel_dir / "png_full").glob("*.png"))
        art_items = [(p.stem.replace("_full", ""), p) for p in pngs]
        if art_items:
            generate_marketing_kit(
                COLLECTION_META[canonical]["pack_name"],
                art_items,
                rel_dir / "marketing",
            )
    print(f"Packaged release candidate: {rel_dir}")
    return 0


def cmd_gallery(_args: argparse.Namespace) -> int:
    index_path = build_offline_gallery(ROOT)
    print(f"Built offline gallery: {index_path}")
    return 0


def cmd_open_in_vectorcraft(args: argparse.Namespace) -> int:
    files: list[Path] = []
    if args.files:
        files = [Path(f) for f in args.files]
    else:
        # Open all editable SVG masters (excluding *_transparent.svg)
        masters_dir = ROOT / "output" / "masters"
        files = sorted(
            p for p in masters_dir.glob("*.svg") if not p.stem.endswith("_transparent")
        )
    if not files:
        print("No SVG files found to open in Vector Craft.", file=sys.stderr)
        return 1
    proc = open_in_vectorcraft(files, new_instance=args.new_instance)
    print(f"Launched Vector Craft (PID {proc.pid}) with {len(files)} file(s):")
    for f in files:
        print(f"  - {f.resolve()}")
    return 0


def cmd_generate_all(args: argparse.Namespace) -> int:
    all_presets = get_all_presets()
    target_col = resolve_collection_name(args.collection) if args.collection and args.collection != "all" else None
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}
    total = 0
    failed = 0
    for canonical, presets in all_presets.items():
        if target_col and canonical != target_col:
            continue
        for preset_name, spec in presets.items():
            controls = DesignControls(
                width=spec["default_width"],
                height=spec["default_height"],
                palette=spec["default_palette"],
                seed=args.seed + total,
                seamless=bool(spec.get("seamless", False)),
            )
            scene: Scene = spec["builder"](controls)
            if scene.provenance is not None:
                scene.provenance.design_parameters["seamless"] = bool(scene.seamless)
            stem = f"{canonical}__{preset_name}"
            try:
                _export_scene_bundle(
                    scene,
                    stem=stem,
                    formats=formats,
                    preview_width=args.preview_width,
                    run_vc_roundtrip=False,
                    backend=args.backend,
                )
                total += 1
            except Exception as exc:
                failed += 1
                print(f"ERROR generating {stem}: {exc}", file=sys.stderr)
        print(f"Completed collection: {canonical} ({len(presets)} designs)")
    print(f"Batch complete: {total} succeeded, {failed} failed.")
    return 0 if failed == 0 else 1


def cmd_animate(args: argparse.Namespace) -> int:
    recipe = ANIMATION_RECIPES.get(args.recipe)
    if recipe is None:
        print(f"Unknown animation recipe {args.recipe!r}. Available: {', '.join(ANIMATION_RECIPES.keys())}", file=sys.stderr)
        return 1
    canonical, spec = get_preset(recipe["collection"], recipe["preset"])
    controls = DesignControls(
        width=spec["default_width"],
        height=spec["default_height"],
        palette=args.palette or spec["default_palette"],
        seed=101,
    )
    scene = spec["builder"](controls)
    res_map = {"1080p": (1920, 1080), "4k": (3840, 2160), "720p": (1280, 720)}
    w, h = res_map[args.resolution]
    out = render_animation(
        scene=scene,
        out_dir=ROOT / "output" / "animations",
        name=f"{args.recipe}_{'alpha' if args.transparent else 'opaque'}",
        layer_specs=recipe["layer_specs"],
        width=w,
        height=h,
        fps=args.fps,
        duration_sec=args.duration,
        transparent=args.transparent,
        radial_progress_color=recipe.get("radial_progress_color"),
    )
    print(json.dumps(out, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="raz_vector.py",
        description="RAZ Vector Studio V1 — Local-First Procedural Vector Design & Production Toolkit",
    )
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Audit installed vector tools, Python modules, and Vector Craft").set_defaults(func=cmd_doctor)
    sub.add_parser("collections", help="List available commercial vector collections").set_defaults(func=cmd_collections)
    sub.add_parser("presets", help="List available design presets and palettes").set_defaults(func=cmd_presets)

    g = sub.add_parser("generate", help="Generate a vector design and export SVG, EPS, PNG, JPG, and QA report")
    g.add_argument("--collection", required=True, help="Collection name or alias (e.g., abstract, fantasy, business)")
    g.add_argument("--preset", required=True, help="Preset name inside the collection")
    g.add_argument("--palette", default=None, help="Palette override")
    g.add_argument("--width", type=int, default=None, help="Canvas width in artwork units")
    g.add_argument("--height", type=int, default=None, help="Canvas height in artwork units")
    g.add_argument("--seed", type=int, default=101, help="Deterministic random seed")
    g.add_argument("--density", type=float, default=0.65, help="Visual density (0.1..1.0)")
    g.add_argument("--stroke-width", type=float, default=12.0, help="Base stroke width")
    g.add_argument("--shape-scale", type=float, default=1.0, help="Primary motif scale multiplier")
    g.add_argument("--background", default=None, help="Optional hex background override")
    g.add_argument("--name", default=None, help="Custom output file stem")
    g.add_argument("--formats", default="svg,eps,png,jpg", help="Comma-separated formats")
    g.add_argument("--preview-width", type=int, default=1600, help="Preview PNG/JPG width in pixels")
    g.add_argument("--verify-vectorcraft", action="store_true", help="Run Vector Craft CLI round-trip verification")
    g.add_argument("--backend", choices=["python", "vectorcraft"], default="python", help="Export/render backend (python or vectorcraft Rust engine)")
    g.set_defaults(func=cmd_generate)

    pr = sub.add_parser("preview", help="Render an SVG or EPS file to PNG preview")
    pr.add_argument("--input", required=True, help="Input SVG or EPS file")
    pr.add_argument("--output", default=None, help="Output PNG path")
    pr.add_argument("--width", type=int, default=1600, help="Output width in pixels")
    pr.set_defaults(func=cmd_preview)

    va = sub.add_parser("validate", help="Run technical validation on an SVG or EPS file")
    va.add_argument("--input", required=True, help="Input SVG or EPS file")
    va.set_defaults(func=cmd_validate)

    ex = sub.add_parser("export", help="Re-export a saved JSON scene config to SVG/EPS/PNG/JPG")
    ex.add_argument("--input", required=True, help="Input scene .json file")
    ex.add_argument("--formats", default="svg,eps,png,jpg", help="Comma-separated formats")
    ex.add_argument("--preview-width", type=int, default=1600, help="Preview PNG/JPG width")
    ex.set_defaults(func=cmd_export)

    cs = sub.add_parser("contact-sheet", help="Generate a visual contact sheet PNG")
    cs.add_argument("--collection", default="all", help="Collection name/alias or 'all'")
    cs.set_defaults(func=cmd_contact_sheet)

    pk = sub.add_parser("package", help="Assemble a commercial release candidate package")
    pk.add_argument("--collection", required=True, help="Collection name or alias")
    pk.add_argument("--game-sprites", action="store_true", help="Include 256/512/1024 transparent HUD sprites")
    pk.add_argument("--marketing", action="store_true", help="Also generate authentic marketing banners")
    pk.set_defaults(func=cmd_package)

    sub.add_parser("gallery", help="Generate the offline local HTML gallery").set_defaults(func=cmd_gallery)

    vc = sub.add_parser("open-in-vectorcraft", help="Open editable SVG master file(s) in Vector Craft desktop app")
    vc.add_argument("files", nargs="*", help="SVG file(s) to open (default: all editable masters in output/masters/)")
    vc.add_argument("--new-instance", action="store_true", help="Force a new Vector Craft window")
    vc.set_defaults(func=cmd_open_in_vectorcraft)

    ga = sub.add_parser("generate-all", help="Batch-generate all presets across one or all collections")
    ga.add_argument("--collection", default="all", help="Collection name/alias or 'all'")
    ga.add_argument("--backend", choices=["python", "vectorcraft"], default="python", help="Export backend")
    ga.add_argument("--formats", default="svg,eps,png,jpg", help="Comma-separated formats")
    ga.add_argument("--preview-width", type=int, default=1200, help="Preview PNG/JPG width")
    ga.add_argument("--seed", type=int, default=101, help="Base deterministic seed")
    ga.set_defaults(func=cmd_generate_all)

    an = sub.add_parser("animate", help="Render seamless looping procedural vector animation (PNG frames + MP4/WebM)")
    an.add_argument("--recipe", required=True, choices=sorted(ANIMATION_RECIPES.keys()), help="Animation choreography recipe")
    an.add_argument("--resolution", choices=["720p", "1080p", "4k"], default="1080p", help="Output video resolution")
    an.add_argument("--fps", type=int, default=30, help="Frames per second")
    an.add_argument("--duration", type=float, default=3.0, help="Loop duration in seconds")
    an.add_argument("--palette", default=None, help="Optional palette override")
    an.add_argument("--transparent", action="store_true", help="Export transparent PNG frames and VP9 WebM with alpha")
    an.set_defaults(func=cmd_animate)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
