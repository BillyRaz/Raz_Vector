"""RAZ Game Art Studio — V1.1 Artistic Quality Upgrade 12-Asset Benchmark.

Preserves the accepted 64-asset V1.0 baseline in `output_benchmark_64/` untouched.
Produces upgraded V1.1 versions of the 12 selected benchmark designs in
`output_benchmark_v1_1/` along with side-by-side comparisons against V1.0 at
native resolution and gameplay sizes (64px and 32px), plus a 5-profile
independence matrix.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

import cairo

from engine.contact_sheet import _draw_checker, _draw_text
from engine.renderer import RenderConfig, export_multi_resolution_sprite, render_scene_sprite
from engine.rendering_profiles import PROFILE_IDS, get_profile
from engine.themes import get_theme
from engine.v2_bridge import GAME_ENGINE_VERSION
from engine.validator import validate_game_sprite, validate_multi_res_bundle
from generators.abilities import build_ability_icon
from generators.bars import build_modular_bar
from generators.items import build_item_icon
from generators.shop import build_shop_icon
from generators.ui_components import INTERACTION_STATES, build_ui_component


V1_1_BENCHMARK_12: list[dict[str, Any]] = [
    {"id": "item_01_obsidian_greatsword", "label": "1. Greatsword", "cat": "items", "kind": "sword", "material": "steel", "accent": "crimson", "rarity": "epic", "profile": "gothic_premium", "v1_rel": "sprites/items/item_01_obsidian_greatsword_256.png"},
    {"id": "item_04_kite_shield", "label": "2. Shield", "cat": "items", "kind": "shield", "material": "iron", "accent": "crimson", "rarity": "rare", "profile": "gothic_premium", "v1_rel": "sprites/items/item_04_kite_shield_256.png"},
    {"id": "item_07_knight_greathelm", "label": "3. Helmet", "cat": "items", "kind": "helmet", "material": "steel", "accent": "crimson", "rarity": "rare", "profile": "gothic_premium", "v1_rel": "sprites/items/item_07_knight_greathelm_256.png"},
    {"id": "item_10_crimson_potion", "label": "4. Potion", "cat": "items", "kind": "potion", "material": None, "accent": "crimson", "rarity": "common", "variant": 0, "profile": "premium_painted", "v1_rel": "sprites/items/item_10_crimson_potion_256.png"},
    {"id": "item_11_grimoire_spellbook", "label": "5. Spellbook", "cat": "items", "kind": "spellbook", "material": "#4E1B2B", "accent": "amethyst", "rarity": "epic", "profile": "gothic_premium", "v1_rel": "sprites/items/item_11_grimoire_spellbook_256.png"},
    {"id": "ability_01_inferno_fire", "label": "6. Fire Ability", "cat": "abilities", "kind": "fire", "profile": "premium_painted", "v1_rel": "sprites/abilities/ability_01_inferno_fire_256.png"},
    {"id": "ability_02_glacial_lance", "label": "7. Ice Ability", "cat": "abilities", "kind": "ice", "profile": "anime_fantasy", "v1_rel": "sprites/abilities/ability_02_glacial_lance_256.png"},
    {"id": "shop_03_currency_pile", "label": "8. Gold Currency Pile", "cat": "shop", "kind": "currency_pile", "profile": "premium_painted", "v1_rel": "sprites/shop/shop_03_currency_pile_256.png"},
    {"id": "shop_07_chest_ornate", "label": "9. Treasure Chest", "cat": "shop", "kind": "treasure_chest_ornate", "profile": "premium_painted", "v1_rel": "sprites/shop/shop_07_chest_ornate_256.png"},
    {"id": "bar_01_health_horiz", "label": "10. Health Bar", "cat": "bars", "kind": "health", "orientation": "horizontal", "profile": "gothic_premium", "v1_rel": "sprites/bars/bar_01_health_horiz/bar_01_health_horiz_composite_preview.png"},
    {"id": "btn_03_main_menu_cta", "label": "11. Main Menu Button", "cat": "buttons", "kind": "menu_button", "accent": "#9A2230", "profile": "gothic_premium", "v1_rel": "sprites/buttons/btn_03_main_menu_cta/btn_03_main_menu_cta_normal.png"},
    {"id": "panel_01_dialog_main", "label": "12. Inventory Panel", "cat": "panels", "kind": "dialog_panel", "profile": "gothic_premium", "v1_rel": "sprites/panels/panel_01_dialog_main.png"},
]


def _paint_fit(ctx: cairo.Context, src: cairo.ImageSurface, x: float, y: float, w: float, h: float, max_dim: float | None = None) -> None:
    sw, sh = src.get_width(), src.get_height()
    sc = min(w / max(1, sw), h / max(1, sh))
    if max_dim is not None:
        sc = min(sc, max_dim / max(1, max(sw, sh)))
    dw, dh = sw * sc, sh * sc
    ctx.save()
    ctx.translate(x + (w - dw) * 0.5, y + (h - dh) * 0.5)
    ctx.scale(sc, sc)
    ctx.set_source_surface(src, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST)
    ctx.paint()
    ctx.restore()


def _render_side_by_side_icons(
    pairs: list[dict[str, Any]],
    out_png: Path,
    title: str,
    subtitle: str,
) -> Path:
    """Create a crisp V1.0 vs V1.1 side-by-side comparison sheet (Native 256 + 64px Light/Dark + 32px)."""
    cols = 3
    rows = math.ceil(len(pairs) / cols)
    card_w, card_h = 620, 340
    pad, gap = 28, 22
    header_h, footer_h = 92, 42
    W = pad * 2 + cols * card_w + (cols - 1) * gap
    H = header_h + rows * card_h + (rows - 1) * gap + pad + footer_h

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.058, 0.075)
    ctx.paint()

    _draw_text(ctx, title, pad, 40, 22, (0.96, 0.92, 0.82), bold=True)
    _draw_text(ctx, subtitle, pad, 66, 13, (0.66, 0.70, 0.78))

    for idx, item in enumerate(pairs):
        r, c = idx // cols, idx % cols
        cx = pad + c * (card_w + gap)
        cy = header_h + r * (card_h + gap)

        # Card bg
        ctx.set_source_rgb(0.10, 0.105, 0.135)
        ctx.rectangle(cx, cy, card_w, card_h)
        ctx.fill()
        ctx.set_source_rgb(0.24, 0.25, 0.32)
        ctx.set_line_width(1.2)
        ctx.rectangle(cx + 0.5, cy + 0.5, card_w - 1, card_h - 1)
        ctx.stroke()

        # Header strip
        _draw_text(ctx, item["label"], cx + 14, cy + 24, 14, (0.96, 0.92, 0.82), bold=True)
        _draw_text(ctx, f"V1.0 stylized_casual  vs  V1.1 {item['profile']}", cx + 210, cy + 24, 11.5, (0.76, 0.68, 0.48))

        # Two halves: Left = V1.0, Right = V1.1
        for side_idx, (tag, png_p) in enumerate([("V1.0 BASELINE", item["v1_png"]), ("V1.1 UPGRADED", item["v1_1_png"])]):
            sx = cx + 12 + side_idx * 302
            sy = cy + 36
            _draw_text(ctx, tag, sx, sy + 11, 10.5, (0.62, 0.66, 0.74) if side_idx == 0 else (0.92, 0.78, 0.42), bold=True)
            src = cairo.ImageSurface.create_from_png(str(png_p))

            # Native 256px preview box (208x208)
            _draw_checker(ctx, sx, sy + 18, 212, 212, cell=11)
            _paint_fit(ctx, src, sx + 4, sy + 22, 204, 204)

            # Right mini strip: 64px dark, 64px light, 32px dark
            mx = sx + 218
            for by_off, bh, bg_rgb, target_sz in [
                (18, 72, (0.09, 0.10, 0.13), 64),
                (94, 72, (0.88, 0.89, 0.91), 64),
                (170, 60, (0.08, 0.08, 0.11), 32),
            ]:
                ctx.set_source_rgb(*bg_rgb)
                ctx.rectangle(mx, sy + by_off, 76, bh)
                ctx.fill()
                _paint_fit(ctx, src, mx + 4, sy + by_off + 4, 68, bh - 8, max_dim=target_sz)

            # Bottom mini label
            _draw_text(ctx, "256px | 64px D/L | 32px", sx, cy + card_h - 14, 10, (0.55, 0.59, 0.67))

    _draw_text(ctx, "RAZ Game Art Studio V1.1 — Side-by-Side Artistic Quality Comparison (Manual Artistic Acceptance Required)", pad, H - 14, 11, (0.58, 0.62, 0.70))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_png))
    return out_png


def _render_ui_and_bars_comparison(
    bar_v1: Path,
    bar_v1_1: Path,
    bar_layers: dict[str, Path],
    btn_v1: Path,
    btn_v1_1_states: dict[str, Path],
    pnl_v1: Path,
    pnl_v1_1: Path,
    out_png: Path,
) -> Path:
    """Render dedicated side-by-side comparison for Health Bar, Main Menu Button (6 states), and Inventory Panel."""
    W, H = 1660, 1260
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.058, 0.075)
    ctx.paint()

    pad = 28
    _draw_text(ctx, "RAZ GAME ART STUDIO V1.1 — PREMIUM UI & MODULAR HUD BAR COMPARISON", pad, 42, 22, (0.96, 0.92, 0.82), bold=True)
    _draw_text(ctx, "10. Health Bar (Modular Layers)  |  11. Main Menu Button (6 Interaction States)  |  12. Inventory Panel (9-Slice Safe)", pad, 68, 13, (0.66, 0.70, 0.78))

    # Row 1: Health Bar V1.0 vs V1.1 + Separated Cap/Ornament Layers
    ry = 94
    ctx.set_source_rgb(0.10, 0.105, 0.135)
    ctx.rectangle(pad, ry, W - pad * 2, 270)
    ctx.fill()
    _draw_text(ctx, "10. HEALTH BAR — V1.0 stylized_casual vs V1.1 gothic_premium (Modular Layers Preserved)", pad + 16, ry + 28, 14, (0.96, 0.92, 0.82), bold=True)

    _draw_text(ctx, "V1.0 BASELINE", pad + 16, ry + 54, 11, (0.65, 0.69, 0.76), bold=True)
    _draw_checker(ctx, pad + 16, ry + 62, 740, 130, cell=12)
    _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(bar_v1)), pad + 24, ry + 66, 724, 122)

    _draw_text(ctx, "V1.1 GOTHIC PREMIUM (COMPOSITE)", pad + 784, ry + 54, 11, (0.92, 0.78, 0.42), bold=True)
    _draw_checker(ctx, pad + 784, ry + 62, 796, 130, cell=12)
    _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(bar_v1_1)), pad + 792, ry + 66, 780, 122)

    # Separated modular parts strip
    lx = pad + 16
    for lname in ("left_cap", "right_cap", "ornament", "track", "fill", "frame"):
        if lname in bar_layers:
            _draw_checker(ctx, lx, ry + 204, 248 if lname in ("track", "fill", "frame") else 78, 52, cell=8)
            w_box = 248 if lname in ("track", "fill", "frame") else 78
            _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(bar_layers[lname])), lx + 4, ry + 208, w_box - 8, 44)
            _draw_text(ctx, lname, lx + 4, ry + 201, 9.5, (0.65, 0.70, 0.78))
            lx += w_box + 14

    # Row 2: Main Menu Button V1.0 vs V1.1 + All 6 Interaction States
    ry = 386
    ctx.set_source_rgb(0.10, 0.105, 0.135)
    ctx.rectangle(pad, ry, W - pad * 2, 310)
    ctx.fill()
    _draw_text(ctx, "11. MAIN MENU BUTTON — V1.0 Baseline vs V1.1 Gothic Premium + 6 Interaction States (Zero Baked Text)", pad + 16, ry + 28, 14, (0.96, 0.92, 0.82), bold=True)

    _draw_text(ctx, "V1.0 BASELINE (normal)", pad + 16, ry + 54, 11, (0.65, 0.69, 0.76), bold=True)
    _draw_checker(ctx, pad + 16, ry + 62, 460, 116, cell=12)
    _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(btn_v1)), pad + 24, ry + 68, 444, 104)

    _draw_text(ctx, "V1.1 GOTHIC PREMIUM (normal)", pad + 500, ry + 54, 11, (0.92, 0.78, 0.42), bold=True)
    _draw_checker(ctx, pad + 500, ry + 62, 460, 116, cell=12)
    _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(btn_v1_1_states["normal"])), pad + 508, ry + 68, 444, 104)

    # All 6 states strip below
    bx = pad + 16
    for st in INTERACTION_STATES:
        _draw_text(ctx, st.upper(), bx, ry + 202, 10, (0.80, 0.82, 0.88), bold=True)
        _draw_checker(ctx, bx, ry + 208, 250, 84, cell=10)
        _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(btn_v1_1_states[st])), bx + 6, ry + 214, 238, 72)
        bx += 262

    # Row 3: Inventory Panel V1.0 vs V1.1
    ry = 718
    ctx.set_source_rgb(0.10, 0.105, 0.135)
    ctx.rectangle(pad, ry, W - pad * 2, 500)
    ctx.fill()
    _draw_text(ctx, "12. INVENTORY PANEL — V1.0 stylized_casual vs V1.1 gothic_premium (9-Slice Border [72, 72, 72, 72] Preserved)", pad + 16, ry + 28, 14, (0.96, 0.92, 0.82), bold=True)

    for s_idx, (label, p_path, sx) in enumerate([
        ("V1.0 BASELINE (512x512)", pnl_v1, pad + 16),
        ("V1.1 GOTHIC PREMIUM (512x512)", pnl_v1_1, pad + 810),
    ]):
        _draw_text(ctx, label, sx, ry + 54, 11, (0.65, 0.69, 0.76) if s_idx == 0 else (0.92, 0.78, 0.42), bold=True)
        _draw_checker(ctx, sx, ry + 62, 760, 420, cell=14)
        _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(p_path)), sx + 10, ry + 70, 740, 404)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_png))
    return out_png


def _render_profile_matrix(out_dir: Path, out_png: Path) -> Path:
    """Prove rendering profile independence from theme palettes across all 5 profiles + outline-free mode."""
    th = get_theme("dark_fantasy_gothic")
    cols_spec = [
        ("stylized_casual", "stylized_casual", None),
        ("premium_painted", "premium_painted", None),
        ("gothic_premium", "gothic_premium", None),
        ("tactical_precision", "tactical_precision", None),
        ("anime_fantasy", "anime_fantasy", None),
        ("premium_painted (no outline)", "premium_painted", "none"),
    ]
    mat_dir = out_dir / "profile_matrix_sprites"
    mat_dir.mkdir(parents=True, exist_ok=True)

    sw_imgs: list[tuple[str, Path]] = []
    btn_imgs: list[tuple[str, Path]] = []
    for label, pid, omode in cols_spec:
        prof = get_profile(pid, outline_mode=omode)
        sc_sw = build_item_icon("sword", th, material="steel", accent="crimson", rarity="epic", profile=prof)
        p_sw = render_scene_sprite(sc_sw, mat_dir / f"sword_{pid}_{omode or 'def'}.png", RenderConfig(width=256, height=256, supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain))
        sw_imgs.append((label, p_sw))

        res_btn = build_ui_component("menu_button", th, state="normal", variant_accent="#9A2230", profile=prof)
        p_btn = render_scene_sprite(res_btn.scene, mat_dir / f"btn_{pid}_{omode or 'def'}.png", RenderConfig(width=res_btn.width, height=res_btn.height, supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain))
        btn_imgs.append((label, p_btn))

    col_w = 264
    gap = 16
    pad = 24
    W = pad * 2 + len(cols_spec) * col_w + (len(cols_spec) - 1) * gap
    H = 540
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.058, 0.075)
    ctx.paint()

    _draw_text(ctx, "RAZ GAME ART STUDIO V1.1 — RENDERING PROFILE INDEPENDENCE MATRIX", pad, 38, 20, (0.96, 0.92, 0.82), bold=True)
    _draw_text(ctx, "Same Theme Palette (dark_fantasy_gothic) rendered across all 5 Artistic Profiles + Outline-Free Mode", pad, 62, 12.5, (0.66, 0.70, 0.78))

    for i, ((lbl, sw_p), (_, btn_p)) in enumerate(zip(sw_imgs, btn_imgs)):
        cx = pad + i * (col_w + gap)
        ctx.set_source_rgb(0.10, 0.105, 0.135)
        ctx.rectangle(cx, 84, col_w, H - 108)
        ctx.fill()
        _draw_text(ctx, lbl, cx + 10, 108, 12, (0.94, 0.84, 0.56), bold=True)

        _draw_checker(ctx, cx + 10, 120, col_w - 20, 240, cell=12)
        _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(sw_p)), cx + 14, 124, col_w - 28, 232)

        _draw_checker(ctx, cx + 10, 374, col_w - 20, 118, cell=10)
        _paint_fit(ctx, cairo.ImageSurface.create_from_png(str(btn_p)), cx + 14, 380, col_w - 28, 106)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_png))
    return out_png


def run_v1_1_benchmark(
    out_root: str | Path,
    v1_baseline_root: str | Path,
    *,
    theme_id: str = "dark_fantasy_gothic",
) -> dict[str, Any]:
    """Generate the 12 upgraded V1.1 benchmark assets + side-by-side comparisons against V1.0."""
    t0 = time.perf_counter()
    th = get_theme(theme_id)
    out = Path(out_root)
    v1_root = Path(v1_baseline_root)
    sprites_dir = out / "sprites"
    previews_dir = out / "previews"
    reports_dir = out / "reports"
    for d in (sprites_dir, previews_dir, reports_dir):
        d.mkdir(parents=True, exist_ok=True)

    qa_results: list[dict[str, Any]] = []
    icon_pairs: list[dict[str, Any]] = []
    bar_v1_p = bar_v1_1_p = None
    bar_layers_out: dict[str, Path] = {}
    btn_v1_p = None
    btn_v1_1_states: dict[str, Path] = {}
    pnl_v1_p = pnl_v1_1_p = None

    for entry in V1_1_BENCHMARK_12:
        aid = entry["id"]
        cat = entry["cat"]
        prof = get_profile(entry["profile"])
        cat_dir = sprites_dir / cat
        cat_dir.mkdir(parents=True, exist_ok=True)
        v1_src = v1_root / entry["v1_rel"]

        if cat == "items":
            sc = build_item_icon(
                entry["kind"], th,
                material=entry.get("material"),
                accent=entry.get("accent"),
                rarity=entry.get("rarity", "common"),
                variant=entry.get("variant", 0),
                title=f"{aid}_v1_1",
                profile=prof,
            )
            paths = export_multi_resolution_sprite(
                sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32),
                supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain,
            )
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "details": qa})
            icon_pairs.append({"label": entry["label"], "profile": prof.id, "v1_png": v1_src, "v1_1_png": paths["256"]})

        elif cat == "abilities":
            sc = build_ability_icon(entry["kind"], th, title=f"{aid}_v1_1", profile=prof)
            paths = export_multi_resolution_sprite(
                sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32),
                supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain,
            )
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "details": qa})
            icon_pairs.append({"label": entry["label"], "profile": prof.id, "v1_png": v1_src, "v1_1_png": paths["256"]})

        elif cat == "shop":
            sc = build_shop_icon(entry["kind"], th, title=f"{aid}_v1_1", profile=prof)
            paths = export_multi_resolution_sprite(
                sc, cat_dir, aid, sizes=(256, 128, 64, 48, 32),
                supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain,
            )
            qa = validate_multi_res_bundle(paths)
            qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "details": qa})
            icon_pairs.append({"label": entry["label"], "profile": prof.id, "v1_png": v1_src, "v1_1_png": paths["256"]})

        elif cat == "bars":
            bundle = build_modular_bar(entry["kind"], th, orientation=entry.get("orientation", "horizontal"), profile=prof)
            bar_dir = cat_dir / aid
            bar_dir.mkdir(parents=True, exist_ok=True)
            for lname, lscene in bundle.layers.items():
                p = render_scene_sprite(
                    lscene, bar_dir / f"{aid}_{lname}.png",
                    RenderConfig(width=int(lscene.width), height=int(lscene.height), supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain if lname != "mask" else 0.0),
                )
                bar_layers_out[lname] = p
            bar_v1_p = v1_src
            bar_v1_1_p = bar_layers_out["composite_preview"]
            qa = validate_game_sprite(bar_v1_1_p, expect_transparent=True)
            qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "layer_count": len(bundle.layers), "details": qa})

        elif cat == "buttons":
            btn_dir = cat_dir / aid
            btn_dir.mkdir(parents=True, exist_ok=True)
            btn_v1_p = v1_src
            for st in INTERACTION_STATES:
                res = build_ui_component(entry["kind"], th, state=st, variant_accent=entry.get("accent"), profile=prof)
                p = render_scene_sprite(
                    res.scene, btn_dir / f"{aid}_{st}.png",
                    RenderConfig(width=res.width, height=res.height, supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain),
                )
                btn_v1_1_states[st] = p
                if st == "normal":
                    qa = validate_game_sprite(p, expect_transparent=True, nine_slice_border=res.nine_slice_border)
                    qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "states": len(INTERACTION_STATES), "nine_slice": list(res.nine_slice_border), "details": qa})

        elif cat == "panels":
            res = build_ui_component(entry["kind"], th, state="normal", profile=prof)
            p = render_scene_sprite(
                res.scene, cat_dir / f"{aid}.png",
                RenderConfig(width=res.width, height=res.height, supersample=2, edge_sharpness=prof.edge_sharpness, raster_grain=prof.raster_grain),
            )
            pnl_v1_p = v1_src
            pnl_v1_1_p = p
            qa = validate_game_sprite(p, expect_transparent=True, nine_slice_border=res.nine_slice_border)
            qa_results.append({"id": aid, "profile": prof.id, "status": qa["status"], "nine_slice": list(res.nine_slice_border), "details": qa})

    # Generate the 3 comparison sheets
    comp_icons = _render_side_by_side_icons(
        icon_pairs,
        previews_dir / "comparison_01_items_abilities_shop.png",
        title="RAZ GAME ART STUDIO V1.1 — 12-ASSET ARTISTIC UPGRADE BENCHMARK (PART 1: ITEMS, ABILITIES & SHOP)",
        subtitle="Side-by-Side V1.0 stylized_casual vs V1.1 Premium Profiles at 256px Native, 64px (Dark/Light), and 32px Gameplay Sizes",
    )
    comp_ui = _render_ui_and_bars_comparison(
        bar_v1_p, bar_v1_1_p, bar_layers_out,
        btn_v1_p, btn_v1_1_states,
        pnl_v1_p, pnl_v1_1_p,
        previews_dir / "comparison_02_ui_and_bars.png",
    )
    comp_profiles = _render_profile_matrix(out, previews_dir / "comparison_03_profile_matrix.png")

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "engine_version": GAME_ENGINE_VERSION,
        "benchmark": "v1_1_artistic_upgrade_12",
        "theme_id": th.id,
        "upgraded_assets_count": len(V1_1_BENCHMARK_12),
        "v1_baseline_preserved": str(v1_root),
        "manual_artistic_acceptance": "PENDING_REVIEW",
        "qa_pass": sum(1 for q in qa_results if q["status"] == "PASS"),
        "qa_warn": sum(1 for q in qa_results if q["status"] == "WARN"),
        "qa_fail": sum(1 for q in qa_results if q["status"] == "FAIL"),
        "elapsed_seconds": elapsed,
        "comparison_sheets": [str(comp_icons), str(comp_ui), str(comp_profiles)],
        "qa_results": qa_results,
    }
    report_path = reports_dir / "benchmark_v1_1_report.json"
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    summary["report_path"] = str(report_path)
    return summary
