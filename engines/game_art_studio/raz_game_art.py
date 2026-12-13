#!/usr/bin/env python3
"""RAZ Game Art Studio — Dedicated Game Production CLI.

Implements all 17 functional game production commands:
  doctor, capabilities, list-themes, list-generators,
  build-icon, build-icon-pack, build-item, build-shop-pack,
  build-bar, build-button, build-ui-kit, build-theme,
  build-atlas, export-unity, validate, preview, benchmark

No paid API or external inference dependency. Steam Deck CPU-friendly.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmark.dark_fantasy_64 import BENCHMARK_CATALOG, run_benchmark
from benchmark.upgrade_v1_1_benchmark import run_v1_1_benchmark
from engine.atlas import AtlasSpriteInput, pack_sprite_atlas
from engine.contact_sheet import generate_game_contact_sheet
from engine.renderer import RenderConfig, export_multi_resolution_sprite, render_scene_sprite
from engine.rendering_profiles import BUILTIN_PROFILES, PROFILE_IDS, get_profile, list_profiles
from engine.themes import BUILTIN_THEMES, get_theme, list_themes
from engine.unity_export import export_unity_game_package, generate_game_uss
from engine.v2_bridge import (
    GAME_ENGINE_VERSION,
    V1_CHECKPOINT_ROOT,
    V1_ROOT,
    V2_INTEGRATION_CONTRACT_VERSION,
    V2_ROOT,
    compute_v2_baseline,
    save_v2_baseline,
)
from engine.validator import validate_game_sprite
from generators.abilities import ABILITY_TYPES, build_ability_icon
from generators.bars import BAR_TYPES, build_modular_bar
from generators.items import ITEM_CATEGORIES, build_item_icon
from generators.shop import SHOP_TYPES, build_shop_icon
from generators.ui_components import INTERACTION_STATES, UI_COMPONENT_SPECS, build_ui_component


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2))


def cmd_doctor(args: argparse.Namespace) -> int:
    baseline = compute_v2_baseline()
    unity_editors = []
    hub = Path(os.environ.get("UNITY_HUB_DIR", str(Path.home() / "Unity" / "Hub" / "Editor")))
    if hub.is_dir():
        for d in sorted(hub.iterdir()):
            if (d / "Editor" / "Unity").is_file():
                unity_editors.append(str(d / "Editor" / "Unity"))
    report = {
        "status": "OK" if (baseline["status"] == "OK" and shutil.which("rsvg-convert")) else "ERROR",
        "game_engine_version": GAME_ENGINE_VERSION,
        "v2_contract_version": V2_INTEGRATION_CONTRACT_VERSION,
        "v2_integration": baseline,
        "stable_v1_present": V1_ROOT.is_dir(),
        "stable_v1_checkpoint_present": V1_CHECKPOINT_ROOT.is_dir(),
        "rsvg_convert": shutil.which("rsvg-convert"),
        "python": sys.version.split()[0],
        "unity_6_editors": unity_editors,
        "themes_count": len(BUILTIN_THEMES),
        "rendering_profiles_count": len(BUILTIN_PROFILES),
        "rendering_profiles": PROFILE_IDS,
        "item_categories": len(ITEM_CATEGORIES),
        "ability_types": len(ABILITY_TYPES),
        "shop_types": len(SHOP_TYPES),
        "bar_types": len(BAR_TYPES),
        "ui_components": len(UI_COMPONENT_SPECS),
    }
    if args.save_baseline:
        save_v2_baseline(ROOT / "docs" / "v2_integration_baseline.json")
        report["baseline_saved"] = str(ROOT / "docs" / "v2_integration_baseline.json")
    _print_json(report)
    return 0 if report["status"] == "OK" else 1


def cmd_capabilities(_args: argparse.Namespace) -> int:
    _print_json({
        "engine": "RAZ Game Art Studio",
        "version": GAME_ENGINE_VERSION,
        "v2_bridge_contract": V2_INTEGRATION_CONTRACT_VERSION,
        "rendering": ["supersampling_2x_4x", "controlled_downsampling", "alpha_safe_png", "edge_color_dilation", "multi_res_32_48_64_128_256", "variable_colored_outline_free", "multi_layer_material_shading", "painterly_micro_grain"],
        "rendering_profiles": PROFILE_IDS,
        "generators": {
            "items": ITEM_CATEGORIES,
            "abilities": ABILITY_TYPES,
            "shop": SHOP_TYPES,
            "bars": list(BAR_TYPES.keys()),
            "bar_orientations": ["horizontal", "vertical", "circular"],
            "ui_components": list(UI_COMPONENT_SPECS.keys()),
            "interaction_states": list(INTERACTION_STATES),
        },
        "themes": list(BUILTIN_THEMES.keys()),
        "unity_integration": ["uGUI", "UI_Toolkit_USS", "SpriteAtlas_metadata", "NineSlice", "Desktop_Mobile_Profiles", "ModularBarController"],
    })
    return 0


def cmd_list_themes(_args: argparse.Namespace) -> int:
    _print_json({"themes": list_themes()})
    return 0


def cmd_list_profiles(_args: argparse.Namespace) -> int:
    _print_json({"profiles": list_profiles()})
    return 0


def cmd_list_generators(_args: argparse.Namespace) -> int:
    _print_json({
        "items": ITEM_CATEGORIES,
        "abilities": ABILITY_TYPES,
        "shop": SHOP_TYPES,
        "bars": list(BAR_TYPES.keys()),
        "ui_components": list(UI_COMPONENT_SPECS.keys()),
    })
    return 0


def cmd_build_icon(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    sizes = [int(s) for s in args.sizes.split(",")]
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    if args.kind == "ability":
        sc = build_ability_icon(args.subject, args.theme, include_plate=args.plate, profile=prof)
    elif args.kind == "shop":
        sc = build_shop_icon(args.subject, args.theme, profile=prof)
    else:
        sc = build_item_icon(args.subject, args.theme, material=args.material, accent=args.accent, rarity=args.rarity, include_plate=args.plate, profile=prof)
    paths = export_multi_resolution_sprite(sc, out_dir, f"{args.kind}_{args.subject}", sizes=sizes, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain)
    _print_json({"status": "OK", "profile": prof.id, "outputs": {k: str(v) for k, v in paths.items()}})
    return 0


def cmd_build_item(args: argparse.Namespace) -> int:
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    sc = build_item_icon(args.item, args.theme, material=args.material, accent=args.accent, rarity=args.rarity, include_plate=args.plate, profile=prof)
    sizes = [int(s) for s in args.sizes.split(",")]
    paths = export_multi_resolution_sprite(sc, Path(args.out), f"item_{args.item}_{args.rarity}", sizes=sizes, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain)
    _print_json({"status": "OK", "item": args.item, "profile": prof.id, "outputs": {k: str(v) for k, v in paths.items()}})
    return 0


def cmd_build_icon_pack(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    subjects = [s.strip() for s in args.subjects.split(",")] if args.subjects else (ABILITY_TYPES[:6] if args.kind == "ability" else ITEM_CATEGORIES[:6])
    built = {}
    for subj in subjects:
        sc = build_ability_icon(subj, args.theme, profile=prof) if args.kind == "ability" else build_item_icon(subj, args.theme, rarity=args.rarity, profile=prof)
        paths = export_multi_resolution_sprite(sc, out_dir, f"{args.kind}_{subj}", sizes=(256, 128, 64, 32), edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain)
        built[subj] = {k: str(v) for k, v in paths.items()}
    _print_json({"status": "OK", "profile": prof.id, "count": len(built), "outputs": built})
    return 0


def cmd_build_shop_pack(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    subjects = [s.strip() for s in args.subjects.split(",")] if args.subjects else SHOP_TYPES[:8]
    built = {}
    for subj in subjects:
        sc = build_shop_icon(subj, args.theme, profile=prof)
        paths = export_multi_resolution_sprite(sc, out_dir, f"shop_{subj}", sizes=(256, 128, 64, 32), edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain)
        built[subj] = {k: str(v) for k, v in paths.items()}
    _print_json({"status": "OK", "profile": prof.id, "count": len(built), "outputs": built})
    return 0


def cmd_build_bar(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    bundle = build_modular_bar(args.bar_type, args.theme, orientation=args.orientation, profile=prof)
    out_files = {}
    for lname, lscene in bundle.layers.items():
        p = render_scene_sprite(lscene, out_dir / f"bar_{args.bar_type}_{args.orientation}_{lname}.png", RenderConfig(width=int(lscene.width), height=int(lscene.height), edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain if lname != "mask" else 0.0))
        out_files[lname] = str(p)
    _print_json({"status": "OK", "profile": prof.id, "bar_type": args.bar_type, "orientation": args.orientation, "nine_slice_border": list(bundle.nine_slice_border), "layers": out_files})
    return 0


def cmd_build_button(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    out_files = {}
    for st in INTERACTION_STATES:
        res = build_ui_component(args.component, args.theme, state=st, variant_accent=args.accent, profile=prof)
        p = render_scene_sprite(res.scene, out_dir / f"{args.component}_{st}.png", RenderConfig(width=res.width, height=res.height, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain))
        out_files[st] = str(p)
    _print_json({"status": "OK", "profile": prof.id, "component": args.component, "nine_slice_border": list(res.nine_slice_border), "states": out_files})
    return 0


def cmd_build_ui_kit(args: argparse.Namespace) -> int:
    out_dir = Path(args.out)
    prof = get_profile(args.profile, outline_mode=args.outline_mode, outline_scale=args.outline_scale)
    components = ["primary_button", "secondary_button", "dialog_panel", "tooltip", "inventory_slot", "ability_slot", "divider", "nav_arrow"]
    built = {}
    for comp in components:
        res = build_ui_component(comp, args.theme, state="normal", profile=prof)
        p = render_scene_sprite(res.scene, out_dir / f"{comp}.png", RenderConfig(width=res.width, height=res.height, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain))
        built[comp] = {"file": str(p), "nine_slice_border": list(res.nine_slice_border)}
    _print_json({"status": "OK", "profile": prof.id, "theme": args.theme, "components": built})
    return 0


def cmd_build_theme(args: argparse.Namespace) -> int:
    th = get_theme(args.theme)
    out_dir = Path(args.out)
    tok = th.save_json(out_dir / f"{th.id}_tokens.json")
    uss = generate_game_uss(th, out_dir / f"{th.id}.uss")
    _print_json({"status": "OK", "theme": th.id, "tokens_json": str(tok), "uss": str(uss), "accessibility": th.accessibility_report()})
    return 0


def cmd_build_atlas(args: argparse.Namespace) -> int:
    src_dir = Path(args.src)
    pngs = sorted(src_dir.rglob("*.png"))
    inputs = [AtlasSpriteInput(p.stem, p) for p in pngs]
    meta = pack_sprite_atlas(inputs, Path(args.out_png), Path(args.out_json), padding=args.padding, max_size=args.max_size)
    _print_json({"status": "OK", "atlas": meta})
    return 0


def cmd_export_unity(args: argparse.Namespace) -> int:
    th = get_theme(args.theme)
    src_dir = Path(args.src)
    entries = [{"id": p.stem, "source_png": str(p), "category": p.parent.name, "purpose": "sprite"} for p in sorted(src_dir.rglob("*.png"))]
    res = export_unity_game_package(Path(args.out), th, entries, engine_version=GAME_ENGINE_VERSION)
    _print_json({"status": "OK", "unity_export": res})
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    target = Path(args.target)
    files = [target] if target.is_file() else sorted(target.rglob("*.png"))
    results = [validate_game_sprite(f, expect_transparent=not args.opaque) for f in files]
    summary = {
        "total": len(results),
        "pass": sum(1 for r in results if r["status"] == "PASS"),
        "warn": sum(1 for r in results if r["status"] == "WARN"),
        "fail": sum(1 for r in results if r["status"] == "FAIL"),
        "results": results[:50],
    }
    _print_json(summary)
    return 0 if summary["fail"] == 0 else 1


def cmd_preview(args: argparse.Namespace) -> int:
    src_dir = Path(args.src)
    pngs = sorted(src_dir.rglob("*.png"))[: args.limit]
    items = [(p.stem, p.parent.name, p) for p in pngs]
    out = generate_game_contact_sheet(items, Path(args.out), title=args.title)
    _print_json({"status": "OK", "contact_sheet": str(out), "count": len(items)})
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    res = run_benchmark(Path(args.out), theme_id=args.theme, stage=args.stage, resume=not args.no_resume)
    # Keep stdout summary clean
    brief = {k: v for k, v in res.items() if k != "qa_results"}
    _print_json(brief)
    return 0 if res["qa_fail"] == 0 else 1


def cmd_benchmark_v1_1(args: argparse.Namespace) -> int:
    res = run_v1_1_benchmark(Path(args.out), Path(args.v1_baseline), theme_id=args.theme)
    brief = {k: v for k, v in res.items() if k != "qa_results"}
    _print_json(brief)
    return 0 if res["qa_fail"] == 0 else 1


def _add_profile_args(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--profile", choices=PROFILE_IDS, default="stylized_casual")
    sp.add_argument("--outline-mode", choices=["dark_ink", "tinted", "tinted_dark", "colored", "none"], default=None)
    sp.add_argument("--outline-scale", type=float, default=None)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="raz_game_art.py", description="RAZ Game Art Studio CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("doctor")
    s.add_argument("--save-baseline", action="store_true")
    s.set_defaults(func=cmd_doctor)

    sub.add_parser("capabilities").set_defaults(func=cmd_capabilities)
    sub.add_parser("list-themes").set_defaults(func=cmd_list_themes)
    sub.add_parser("list-profiles").set_defaults(func=cmd_list_profiles)
    sub.add_parser("list-generators").set_defaults(func=cmd_list_generators)

    s = sub.add_parser("build-icon")
    s.add_argument("--kind", choices=["item", "ability", "shop"], default="item")
    s.add_argument("--subject", required=True)
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--material", default=None)
    s.add_argument("--accent", default=None)
    s.add_argument("--rarity", default="common")
    s.add_argument("--plate", action="store_true")
    s.add_argument("--sizes", default="256,128,64,48,32")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_icon)

    s = sub.add_parser("build-item")
    s.add_argument("--item", required=True)
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--material", default=None)
    s.add_argument("--accent", default=None)
    s.add_argument("--rarity", default="rare")
    s.add_argument("--plate", action="store_true")
    s.add_argument("--sizes", default="256,128,64,48,32")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_item)

    s = sub.add_parser("build-icon-pack")
    s.add_argument("--kind", choices=["item", "ability"], default="item")
    s.add_argument("--subjects", default=None, help="Comma-separated subject names")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--rarity", default="rare")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_icon_pack)

    s = sub.add_parser("build-shop-pack")
    s.add_argument("--subjects", default=None)
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_shop_pack)

    s = sub.add_parser("build-bar")
    s.add_argument("--bar-type", default="health")
    s.add_argument("--orientation", choices=["horizontal", "vertical", "circular"], default="horizontal")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_bar)

    s = sub.add_parser("build-button")
    s.add_argument("--component", default="primary_button")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--accent", default=None)
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_button)

    s = sub.add_parser("build-ui-kit")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", required=True)
    _add_profile_args(s)
    s.set_defaults(func=cmd_build_ui_kit)

    s = sub.add_parser("build-theme")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_build_theme)

    s = sub.add_parser("build-atlas")
    s.add_argument("--src", required=True)
    s.add_argument("--out-png", required=True)
    s.add_argument("--out-json", required=True)
    s.add_argument("--padding", type=int, default=4)
    s.add_argument("--max-size", type=int, default=2048)
    s.set_defaults(func=cmd_build_atlas)

    s = sub.add_parser("export-unity")
    s.add_argument("--src", required=True)
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_export_unity)

    s = sub.add_parser("validate")
    s.add_argument("--target", required=True)
    s.add_argument("--opaque", action="store_true")
    s.set_defaults(func=cmd_validate)

    s = sub.add_parser("preview")
    s.add_argument("--src", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--title", default="RAZ GAME ART STUDIO — PREVIEW")
    s.add_argument("--limit", type=int, default=32)
    s.set_defaults(func=cmd_preview)

    s = sub.add_parser("benchmark")
    s.add_argument("--stage", choices=["samples", "full"], default="samples")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--out", default=str(ROOT / "output_benchmark_64"))
    s.add_argument("--no-resume", action="store_true")
    s.set_defaults(func=cmd_benchmark)

    s = sub.add_parser("benchmark-v1-1")
    s.add_argument("--theme", default="dark_fantasy_gothic")
    s.add_argument("--v1-baseline", default=str(ROOT / "output_benchmark_64"))
    s.add_argument("--out", default=str(ROOT / "output_benchmark_v1_1"))
    s.set_defaults(func=cmd_benchmark_v1_1)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
