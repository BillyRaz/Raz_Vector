"""RAZ Vector Studio V2 — 12-Asset Artistic Benchmark Suite (Section 9).

Demonstrates all 6 production profiles (A-F), advanced color/contrast, native
multi-stop gradients, 2D artistic lighting/bevels/shadows, 15 material presets,
Unity UI/Texture/VFX exports, and 16-frame flipbook + MP4 motion graphics.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from core.color_system import BUILTIN_STYLE_PALETTES, validate_ui_contrast
from core.composition import CompositionGrid
from core.contact_sheet import generate_3x3_tiled_preview, generate_contact_sheet
from core.gradients import (
    GradientStop,
    LinearGradientDef,
    RadialGradientDef,
    linear_from_angle,
    metallic_gold_gradient,
    metallic_silver_gradient,
    soft_radial_glow,
)
from core.lighting import (
    LightingRig,
    add_bevel_and_rim,
    add_contact_shadow,
    add_drop_shadow,
    add_inner_edge_shading,
    add_specular_glint,
)
from core.materials import get_material
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from core.textures_vfx import build_flipbook_sheet, ease_sine_loop, generate_seamless_stone_texture_set
from core.validator import save_validation_report, validate_design_bundle
from core.visual_qa import evaluate_visual_quality
from exporters.eps import export_eps
from exporters.raster import png_to_jpeg, render_svg_to_png
from exporters.svg import export_svg
from exporters.unity import export_unity_package_folder
from geometry.craft_motifs import (
    draw_eucalyptus_sprig,
    draw_lotus,
    draw_peony,
    draw_rose,
    draw_snowflake,
    heart_commands,
)
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points, star_polygon_points

V2_ROOT = Path(__file__).resolve().parent.parent


def _base_scene(bid: str, title: str, w: int, h: int, bg: str | None, profile: str) -> Scene:
    return Scene(
        width=w, height=h, background=bg, title=title,
        collection="v2_benchmark_suite", preset=bid, seamless=False,
        metadata={"engine": "RAZ Vector Studio V2 (Experimental)", "profile": profile},
        provenance=ProvenanceRecord(
            design_id=bid.upper(), title=title,
            collection="v2_benchmark_suite", preset=bid,
            design_parameters={"width": w, "height": h, "profile": profile},
        ),
    )


# 1. Luxury Emerald & Gold Art Deco Frame (V2 upgrade preserving V1 geometry from collections_vol3/art_deco.py!)
def build_bm01_art_deco() -> Scene:
    w, h = 4000, 3000
    scene = _base_scene("bm01_emerald_gold_art_deco", "Luxury Emerald & Gold Art Deco Frame (V2)", w, h, "#0A1D17", "stock_pure_vector")
    rig = LightingRig(direction_deg=315.0, intensity=0.82, shadow_offset=22.0, shadow_softness=3, rim_strength=0.55)
    grid = CompositionGrid(w, h)
    layers = grid.setup_depth_layers(scene)

    g_bg = scene.add_gradient(RadialGradientDef("bg_emerald", 0.5, 0.45, 0.72, stops=[
        GradientStop(0.0, "#1C4D3E"), GradientStop(0.55, "#102820"), GradientStop(1.0, "#071410")
    ]))
    g_gold = scene.add_gradient(metallic_gold_gradient("gold_deco", 35.0))
    g_gold_v = scene.add_gradient(metallic_gold_gradient("gold_deco_v", 90.0))

    # Background radial atmosphere + subtle sunburst rays
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    for i in range(24):
        ang = math.radians(i * 15.0)
        layers["background"].add_line(2000, 1500, 2000 + 2200 * math.cos(ang), 1500 + 2200 * math.sin(ang), Style(stroke="#245C4A", stroke_width=5, stroke_opacity=0.22))

    # Preserved V1 stepped outer borders & stepped corner ornaments — upgraded with metallic gradient & drop shadow
    for margin, sw in [(160, 18), (220, 8), (280, 14)]:
        layers["midground"].add_rect(margin + 12, margin + 12, w - 2 * margin, h - 2 * margin, Style(stroke="#040D0A", stroke_width=sw + 4, stroke_opacity=0.55))
        layers["midground"].add_rect(margin, margin, w - 2 * margin, h - 2 * margin, Style(stroke=g_gold, stroke_width=sw, stroke_linejoin="miter"))

    for sx in (1, -1):
        for sy in (1, -1):
            x = 300 if sx == 1 else w - 300
            y = 300 if sy == 1 else h - 300
            for i in range(7):
                a = i * 70
                b = 490 - i * 70
                pts = [(x + sx * a, y), (x + sx * a, y + sy * b), (x, y + sy * b)]
                layers["midground"].add_polyline([(px + 10, py + 10) for px, py in pts], Style(stroke="#040D0A", stroke_width=12, stroke_opacity=0.45))
                layers["midground"].add_polyline(pts, Style(stroke=g_gold, stroke_width=10, stroke_linejoin="miter"))

    # Preserved V1 double octagonal central frame — upgraded with deep shaded interior, bevel & rim!
    l0, r0, t0, b0, c = 900, 3100, 650, 2350, 350
    oct_pts = [(l0 + c, t0), (r0 - c, t0), (r0, t0 + c), (r0, b0 - c), (r0 - c, b0), (l0 + c, b0), (l0, b0 - c), (l0, t0 + c)]
    oct_cmds = [("M", *oct_pts[0])] + [("L", *p) for p in oct_pts[1:]] + [("Z",)]
    add_drop_shadow(layers["foreground"], oct_cmds, rig)
    layers["foreground"].add_path(oct_cmds, Style(fill="#0B2019", stroke=g_gold, stroke_width=22, stroke_linejoin="miter"))
    add_bevel_and_rim(layers["foreground"], oct_cmds, "#D4AF5A", rig, stroke_width=10, bevel_shift=5.0)

    l1, r1, t1, b1 = 1000, 3000, 750, 2250
    oct_in = [(l1 + c, t1), (r1 - c, t1), (r1, t1 + c), (r1, b1 - c), (r1 - c, b1), (l1 + c, b1), (l1, b1 - c), (l1, t1 + c)]
    layers["foreground"].add_polygon(oct_in, Style(stroke=g_gold_v, stroke_width=9, stroke_linejoin="miter"))

    # Preserved V1 symmetrical top & bottom Deco fans
    for sy in (1, -1):
        y = 650 if sy == 1 else 2350
        for i in range(9):
            dx = (i - 4) * 105
            layers["foreground"].add_line(2000, y, 2000 + dx, y - sy * (320 - abs(i - 4) * 42), Style(stroke=g_gold, stroke_width=10))
        layers["foreground"].add_polygon(diamond_points(2000, y, 52, 52), Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6))

    # Crisp specular glints on gold corners
    for gx, gy in ((900 + c, 650), (3100 - c, 650), (2000, 650), (2000, 2350)):
        add_specular_glint(layers["lighting"], gx, gy, 58, rig)
    return scene


# 2. Detailed Botanical Packaging Illustration
def build_bm02_botanical_packaging() -> Scene:
    w, h = 3000, 4000
    scene = _base_scene("bm02_botanical_packaging", "Luxury Botanical Packaging Illustration", w, h, "#FAF4E8", "premium_vector")
    rig = LightingRig(direction_deg=315.0, shadow_offset=16.0, shadow_softness=3, shadow_color="#3E3224", shadow_strength=0.32)
    g_paper = scene.add_gradient(get_material("paper").make_gradient("paper_bg", 135.0))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("gold_foil", 30.0))
    g_enamel = scene.add_gradient(get_material("enamel").make_gradient("enamel_crest", 120.0))

    bg = scene.add_layer("Background")
    bg.add_rect(0, 0, w, h, Style(fill=g_paper))
    bg.add_rect(180, 180, w - 360, h - 360, Style(stroke=g_gold, stroke_width=14), rx=36)
    bg.add_rect(230, 230, w - 460, h - 460, Style(stroke="#2A5440", stroke_width=5), rx=24)

    bot = scene.add_layer("Botanicals")
    for side in (-1.0, 1.0):
        draw_eucalyptus_sprig(bot, 1500 + side * 260, 1420, 1500 + side * 1080, 720, -side * 160, 7, 56, Style(stroke="#244B38", stroke_width=9), Style(fill="#52806A", stroke="#244B38", stroke_width=3))
        draw_eucalyptus_sprig(bot, 1500 + side * 260, 2580, 1500 + side * 1080, 3280, side * 160, 7, 56, Style(stroke="#244B38", stroke_width=9), Style(fill="#52806A", stroke="#244B38", stroke_width=3))
        draw_peony(bot, 1500 + side * 660, 1080, 260, Style(fill="#E8A9B4", stroke="#B65A6C", stroke_width=5), Style(fill="#D17888"), Style(fill=g_gold))
        draw_rose(bot, 1500 + side * 680, 2940, 230, Style(fill="#C85266", stroke=g_gold, stroke_width=5), Style(fill="#EBAEB9"), Style(fill="#8D2B3D"))

    crest = scene.add_layer("Central Label Medallion")
    cx, cy = 1500, 2000
    add_contact_shadow(crest, cx, cy + 560, 680, 75, rig)
    crest.add_ellipse(cx, cy, 860, 640, Style(fill=g_enamel, stroke=g_gold, stroke_width=18))
    crest.add_ellipse(cx, cy, 780, 560, Style(stroke=g_gold, stroke_width=6))
    draw_lotus(crest, cx, cy - 360, 420, 320, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=5), Style(fill="#FAF4E8", stroke=g_gold, stroke_width=4), Style(fill="#2A5440"))
    add_specular_glint(crest, cx - 560, cy - 360, 65, rig)
    return scene


# 3. Metallic Embossed Decorative Emblem
def build_bm03_metallic_emblem() -> Scene:
    w, h = 3000, 3000
    scene = _base_scene("bm03_metallic_embossed_emblem", "Metallic Embossed Gold & Silver Emblem", w, h, "#10131A", "stock_pure_vector")
    rig = LightingRig(direction_deg=315.0, intensity=0.90, shadow_offset=28.0, shadow_softness=4, rim_strength=0.65)
    g_bg = scene.add_gradient(RadialGradientDef("bg_slate", 0.5, 0.45, 0.65, stops=[GradientStop(0.0, "#232938"), GradientStop(1.0, "#0A0C12")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("emblem_gold", 35.0))
    g_silver = scene.add_gradient(metallic_silver_gradient("emblem_silver", 135.0))

    bg = scene.add_layer("Backdrop")
    bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = 1500, 1500
    add_contact_shadow(bg, cx, cy + 1060, 820, 95, rig)

    fg = scene.add_layer("Embossed Emblem")
    outer_pts = star_polygon_points(cx, cy, 1080, 880, 12)
    outer_cmds = [("M", *outer_pts[0])] + [("L", *p) for p in outer_pts[1:]] + [("Z",)]
    add_drop_shadow(fg, outer_cmds, rig)
    fg.add_path(outer_cmds, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=10))
    add_bevel_and_rim(fg, outer_cmds, "#D4AF5A", rig, stroke_width=14, bevel_shift=7.0)

    fg.add_circle(cx, cy, 760, Style(fill=g_silver, stroke="#3D4652", stroke_width=14))
    fg.add_circle(cx, cy, 650, Style(fill="#141924", stroke=g_gold, stroke_width=16))
    inner_pts = star_polygon_points(cx, cy, 520, 220, 8)
    inner_cmds = [("M", *inner_pts[0])] + [("L", *p) for p in inner_pts[1:]] + [("Z",)]
    add_drop_shadow(fg, inner_cmds, rig)
    fg.add_path(inner_cmds, Style(fill=g_gold, stroke="#FFF5CC", stroke_width=8))
    fg.add_circle(cx, cy, 140, Style(fill=g_silver, stroke=g_gold, stroke_width=10))

    for gx, gy in ((cx - 460, cy - 480), (cx + 320, cy - 620), (cx, cy)):
        add_specular_glint(fg, gx, gy, 72, rig)
    return scene


# 4. Premium Corporate Abstract Background
def build_bm04_corporate_abstract() -> Scene:
    w, h = 4000, 3000
    scene = _base_scene("bm04_corporate_abstract_bg", "Premium Corporate Cobalt & Cyan Abstract", w, h, "#091428", "premium_vector")
    g_bg = scene.add_gradient(linear_from_angle("corp_bg", 135.0, [(0.0, "#071020"), (0.5, "#0F2447"), (1.0, "#09152B")]))
    g_rib1 = scene.add_gradient(linear_from_angle("rib1", 25.0, [(0.0, "#1D4ED8"), (0.5, "#06B6D4"), (1.0, "#38BDF8")]))
    g_rib2 = scene.add_gradient(linear_from_angle("rib2", 155.0, [(0.0, "#0EA5E9"), (0.55, "#2563EB"), (1.0, "#1E3A8A")]))
    g_glow = scene.add_gradient(soft_radial_glow("corp_glow", "#38BDF8", "#091428", cx=0.72, cy=0.32, r=0.55))

    bg = scene.add_layer("Atmosphere")
    bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    bg.add_rect(0, 0, w, h, Style(fill=g_glow, fill_opacity=0.65))

    ribbons = scene.add_layer("Flow Ribbons")
    for idx in range(5):
        dy = idx * 145
        ribbons.add_path([
            ("M", -100, 2200 + dy),
            ("C", 900, 1450 + dy, 1950, 2550 - dy * 0.4, 4100, 950 + dy * 0.6),
            ("L", 4100, 1180 + dy * 0.6),
            ("C", 1950, 2780 - dy * 0.4, 900, 1680 + dy, -100, 2420 + dy),
            ("Z",),
        ], Style(fill=g_rib1 if idx % 2 == 0 else g_rib2, fill_opacity=round(0.32 + idx * 0.11, 2)))

    acc = scene.add_layer("Geometric Accents")
    for r in (420, 620, 820):
        acc.add_circle(3150, 950, r, Style(stroke="#7DD3FC", stroke_width=4, stroke_opacity=0.30))
    return scene


# 5. Sci-Fi Game HUD (Profile C + Unity)
def build_bm05_scifi_hud() -> Scene:
    w, h = 1920, 1080
    scene = _base_scene("bm05_scifi_game_hud", "Sci-Fi Tactical Game HUD Overlay", w, h, "#060E18", "game_ui")
    rig = LightingRig(direction_deg=270.0, rim_color="#33E1FF", shadow_color="#02060B")
    g_glass = scene.add_gradient(linear_from_angle("hud_glass", 90.0, [(0.0, "#143454"), (1.0, "#081829")]))
    g_neon = scene.add_gradient(get_material("neon").make_gradient("hud_neon", 0.0))

    hud = scene.add_layer("HUD Panels")
    # Top telemetry bar
    hud.add_rect(360, 36, 1200, 74, Style(fill=g_glass, fill_opacity=0.88, stroke=g_neon, stroke_width=4), rx=12)
    add_inner_edge_shading(hud, 360, 36, 1200, 74, 12, rig, depth_px=8)
    for x in range(440, 1500, 110):
        hud.add_line(x, 54, x, 92, Style(stroke="#33E1FF", stroke_width=3, stroke_opacity=0.55))

    # Left & Right curved tactical wing brackets
    for side in (-1, 1):
        cx = 960 + side * 660
        hud.add_rect(cx - 190, 210, 380, 620, Style(fill=g_glass, fill_opacity=0.82, stroke="#1F9BC9", stroke_width=4), rx=16)
        add_inner_edge_shading(hud, cx - 190, 210, 380, 620, 16, rig, depth_px=10)
        for row in range(5):
            y = 260 + row * 105
            bw = 260 - row * 26
            hud.add_rect(cx - 150, y, 300, 34, Style(fill="#091624", stroke="#1B5D80", stroke_width=2), rx=6)
            hud.add_rect(cx - 146, y + 4, bw, 26, Style(fill=g_neon if row < 3 else "#FF9E3D"), rx=4)

    # Central targeting reticle
    ret = scene.add_layer("Central Reticle")
    ret.add_circle(960, 540, 210, Style(stroke="#33E1FF", stroke_width=5, stroke_dasharray=[28, 16]))
    ret.add_circle(960, 540, 130, Style(stroke="#FF9E3D", stroke_width=4))
    ret.add_circle(960, 540, 18, Style(fill="#33E1FF"))
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        ret.add_line(960 + 150 * math.cos(rad), 540 + 150 * math.sin(rad), 960 + 255 * math.cos(rad), 540 + 255 * math.sin(rad), Style(stroke="#33E1FF", stroke_width=5))
    return scene


# 6. Dark Fantasy RPG Inventory Interface (Profile C + Unity 9-slice)
def build_bm06_rpg_inventory() -> Scene:
    w, h = 1600, 1200
    scene = _base_scene("bm06_dark_fantasy_rpg_inventory", "Dark Fantasy RPG Inventory Panel", w, h, "#0F0C14", "game_ui")
    rig = LightingRig(direction_deg=315.0, shadow_offset=14.0, shadow_softness=3, rim_color="#F2D27C")
    g_panel = scene.add_gradient(linear_from_angle("rpg_panel", 135.0, [(0.0, "#251E32"), (1.0, "#120E1A")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("rpg_gold", 35.0))
    g_slot = scene.add_gradient(linear_from_angle("rpg_slot", 135.0, [(0.0, "#0D0A12"), (1.0, "#1B1526")]))

    pnl = scene.add_layer("Inventory Frame")
    pnl.add_rect(120, 90, 1360, 1020, Style(fill=g_panel, stroke=g_gold, stroke_width=14), rx=26)
    add_inner_edge_shading(pnl, 120, 90, 1360, 1020, 26, rig, depth_px=14)
    # Header bar
    pnl.add_rect(190, 145, 1220, 92, Style(fill="#1A1424", stroke=g_gold, stroke_width=5), rx=12)
    pnl.add_polygon(diamond_points(800, 145, 36, 22), Style(fill=g_gold, stroke="#FFF0B8", stroke_width=3))

    # 4x3 recessed inventory slots
    slots = scene.add_layer("Inventory Slots")
    sw, sh, gap = 250, 220, 42
    sx0, sy0 = 232, 290
    rarity_cols = ["#6E7A8A", "#38BDF8", "#A855F7", "#F59E0B"]
    for r in range(3):
        for c in range(4):
            x, y = sx0 + c * (sw + gap), sy0 + r * (sh + gap)
            bcol = rarity_cols[(r + c) % len(rarity_cols)]
            slots.add_rect(x, y, sw, sh, Style(fill=g_slot, stroke=bcol, stroke_width=6), rx=14)
            add_inner_edge_shading(slots, x, y, sw, sh, 14, rig, depth_px=8)
            if (r + c) % 2 == 0:
                slots.add_polygon(diamond_points(x + sw * 0.5, y + sh * 0.5, 52, 68), Style(fill=bcol, stroke="#FFF5D6", stroke_width=4))
    return scene


# 7. Fantasy Health & Mana Bar Collection (Profile C + Unity)
def build_bm07_health_mana_bars() -> Scene:
    w, h = 1600, 1000
    scene = _base_scene("bm07_fantasy_health_mana_bars", "Fantasy Health, Mana & Stamina Bar Kit", w, h, "#110E17", "game_ui")
    rig = LightingRig(direction_deg=315.0, rim_color="#FFE8A3")
    g_gold = scene.add_gradient(get_material("gold").make_gradient("bar_gold", 25.0))
    bars = [
        ("hp", 200, "#E11D48", "#881337", "#FDA4AF", 0.84),
        ("mana", 460, "#2563EB", "#1E3A8A", "#93C5FD", 0.68),
        ("stamina", 720, "#10B981", "#065F46", "#A7F3D0", 0.92),
    ]
    layer = scene.add_layer("Resource Bars")
    for bid, y, c_hi, c_lo, c_glint, pct in bars:
        g_fill = scene.add_gradient(linear_from_angle(f"fill_{bid}", 90.0, [(0.0, c_glint), (0.35, c_hi), (1.0, c_lo)]))
        # Recessed bar track
        layer.add_rect(250, y, 1140, 118, Style(fill="#14101C", stroke=g_gold, stroke_width=10), rx=26)
        add_inner_edge_shading(layer, 250, y, 1140, 118, 26, rig, depth_px=10)
        # Filled liquid bar
        fw = max(60.0, 1100 * pct)
        layer.add_rect(270, y + 20, fw, 78, Style(fill=g_fill), rx=18)
        layer.add_rect(288, y + 28, fw - 36, 18, Style(fill="#FFFFFF", fill_opacity=0.35), rx=9)
        # Left crest orb
        layer.add_circle(240, y + 59, 74, Style(fill=g_fill, stroke=g_gold, stroke_width=10))
        add_specular_glint(layer, 218, y + 36, 26, rig)
    return scene


# 8. Mobile Game Ability Icon Collection (6-Piece, Profile C + Unity)
def build_bm08_ability_icons() -> Scene:
    w, h = 1800, 1200
    scene = _base_scene("bm08_mobile_ability_icons", "Mobile Game Ability Icon Collection (6-Piece)", w, h, "#0D111A", "game_ui")
    rig = LightingRig(direction_deg=315.0)
    g_gold = scene.add_gradient(get_material("gold").make_gradient("icon_gold", 35.0))
    specs = [
        ("fire", 360, 340, "#F97316", "#7C2D12", "#FEF08A"),
        ("ice", 900, 340, "#38BDF8", "#0C4A6E", "#E0F2FE"),
        ("shield", 1440, 340, "#A855F7", "#4C1D95", "#F3E8FF"),
        ("bolt", 360, 860, "#FACC15", "#713F12", "#FEF9C3"),
        ("heal", 900, 860, "#22C55E", "#14532D", "#DCFCE7"),
        ("heart", 1440, 860, "#EC4899", "#831843", "#FCE7F3"),
    ]
    g = scene.add_layer("Ability Icons")
    for kind, cx, cy, c1, c2, hi in specs:
        gb = scene.add_gradient(RadialGradientDef(f"ic_{kind}", 0.5, 0.4, 0.65, stops=[GradientStop(0.0, c1), GradientStop(1.0, c2)]))
        g.add_rect(cx - 210, cy - 210, 420, 420, Style(fill=gb, stroke=g_gold, stroke_width=14), rx=56)
        add_inner_edge_shading(g, cx - 210, cy - 210, 420, 420, 56, rig, depth_px=12)
        if kind == "fire":
            g.add_polygon(star_polygon_points(cx, cy, 130, 58, 8), Style(fill=hi, stroke=c1, stroke_width=8))
        elif kind == "ice":
            draw_snowflake(g, cx, cy, 135, Style(stroke=hi, stroke_width=12), Style(fill="#FFFFFF"), detail=2)
        elif kind == "shield":
            g.add_polygon(regular_polygon_points(cx, cy, 135, 6, rotation_deg=-90), Style(fill=hi, fill_opacity=0.25, stroke=hi, stroke_width=12))
            g.add_circle(cx, cy, 48, Style(fill="#FFFFFF"))
        elif kind == "bolt":
            g.add_polygon([(cx + 25, cy - 140), (cx - 85, cy + 12), (cx - 10, cy + 12), (cx - 35, cy + 145), (cx + 90, cy - 18), (cx + 12, cy - 18)], Style(fill=hi, stroke="#FFFFFF", stroke_width=6))
        elif kind == "heal":
            draw_lotus(g, cx, cy + 20, 220, 200, Style(fill=hi, stroke="#FFFFFF", stroke_width=6), Style(fill=c1))
        else:
            g.add_path(heart_commands(cx, cy + 10, 230, 215), Style(fill=hi, stroke="#FFFFFF", stroke_width=8))
        add_specular_glint(g, cx - 125, cy - 125, 32, rig)
    return scene


# 10. Magical Rune Emission Texture (Profile E + Unity URP)
def build_bm10_rune_emission() -> Scene:
    s = 1024
    scene = _base_scene("bm10_magical_rune_emission", "Arcane Magical Rune Emission Texture", s, s, "#000000", "game_vfx")
    g_glow = scene.add_gradient(soft_radial_glow("rune_glow", "#38F2FF", "#000000", r=0.52))
    g_core = scene.add_gradient(soft_radial_glow("rune_core", "#FFFFFF", "#38F2FF", r=0.45))

    layer = scene.add_layer("Emission")
    layer.add_circle(512, 512, 460, Style(fill=g_glow, fill_opacity=0.85))
    layer.add_circle(512, 512, 410, Style(stroke="#38F2FF", stroke_width=14))
    layer.add_circle(512, 512, 345, Style(stroke="#A5F3FC", stroke_width=6, stroke_dasharray=[24, 14]))
    layer.add_polygon(star_polygon_points(512, 512, 330, 145, 8), Style(stroke="#7DD3FC", stroke_width=10))
    layer.add_polygon(regular_polygon_points(512, 512, 235, 6), Style(stroke="#FFFFFF", stroke_width=8))
    layer.add_circle(512, 512, 95, Style(fill=g_core, stroke="#FFFFFF", stroke_width=8))
    return scene


# 11. Energy Shield VFX Sprite (Profile E + Unity)
def build_bm11_energy_shield() -> Scene:
    s = 1024
    scene = _base_scene("bm11_energy_shield_vfx", "Plasma Energy Shield VFX Sprite", s, s, None, "game_vfx")
    g_rim = scene.add_gradient(RadialGradientDef("shield_fresnel", 0.5, 0.5, 0.5, stops=[
        GradientStop(0.0, "#0EA5E9", 0.08),
        GradientStop(0.65, "#38BDF8", 0.28),
        GradientStop(0.88, "#7DD3FC", 0.78),
        GradientStop(1.0, "#FFFFFF", 0.98),
    ]))
    layer = scene.add_layer("Energy Shield")
    layer.add_circle(512, 512, 420, Style(fill=g_rim, stroke="#E0F2FE", stroke_width=10))
    # Hexagonal force-field grid inside shield
    for row in range(-2, 3):
        for col in range(-2, 3):
            hx = 512 + col * 125 + (62 if row % 2 else 0)
            hy = 512 + row * 108
            if math.hypot(hx - 512, hy - 512) < 330:
                layer.add_polygon(regular_polygon_points(hx, hy, 58, 6, rotation_deg=30), Style(stroke="#BAE6FD", stroke_width=4, stroke_opacity=0.55))
    return scene


# 12. Animated Magic Circle Flipbook Frame Builder (16 seamless frames -> 4x4 sheet + MP4!)
def build_bm12_magic_circle_frame(frame_idx: int, total_frames: int = 16) -> Scene:
    s = 512
    t = frame_idx / total_frames
    ang1 = t * 360.0
    ang2 = -t * 360.0
    pulse = 1.0 + 0.08 * ease_sine_loop(t)
    scene = _base_scene(f"bm12_frame_{frame_idx:02d}", "Animated Magic Circle Frame", s, s, None, "game_vfx")
    g_glow = scene.add_gradient(soft_radial_glow("mc_glow", "#FDE047", "#7C3AED", r=0.5))
    layer = scene.add_layer("Arcane Circle")
    layer.add_circle(256, 256, 215 * pulse, Style(fill=g_glow, fill_opacity=0.32))
    layer.add_circle(256, 256, 205, Style(stroke="#FDE047", stroke_width=6))
    layer.add_polygon(star_polygon_points(256, 256, 190 * pulse, 82, 8, rotation_deg=ang1), Style(stroke="#C084FC", stroke_width=5))
    layer.add_polygon(regular_polygon_points(256, 256, 145, 6, rotation_deg=ang2), Style(stroke="#38BDF8", stroke_width=5))
    layer.add_circle(256, 256, 46 * pulse, Style(fill="#FEF08A", fill_opacity=0.85, stroke="#FFFFFF", stroke_width=4))
    return scene


def run_benchmark_suite(out_root: Path | None = None) -> dict[str, Any]:
    """Generate all 12 benchmarks, technical/visual QA reports, Unity export, and contact sheet."""
    root = out_root or (V2_ROOT / "output_benchmarks")
    for sub in ("svg", "eps", "png", "jpg", "textures", "flipbook_frames", "reports", "unity_export"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    vector_specs = [
        ("01_emerald_gold_art_deco", build_bm01_art_deco, "stock_pure_vector", True, False, None),
        ("02_botanical_packaging", build_bm02_botanical_packaging, "premium_vector", False, False, None),
        ("03_metallic_embossed_emblem", build_bm03_metallic_emblem, "stock_pure_vector", True, False, None),
        ("04_corporate_abstract_bg", build_bm04_corporate_abstract, "premium_vector", False, False, None),
        ("05_scifi_game_hud", build_bm05_scifi_hud, "game_ui", False, True, "sprite"),
        ("06_dark_fantasy_rpg_inventory", build_bm06_rpg_inventory, "game_ui", False, True, "ui_9slice"),
        ("07_fantasy_health_mana_bars", build_bm07_health_mana_bars, "game_ui", False, True, "ui_9slice"),
        ("08_mobile_ability_icons", build_bm08_ability_icons, "game_ui", False, True, "sprite"),
        ("10_magical_rune_emission", build_bm10_rune_emission, "game_vfx", False, False, "emission"),
        ("11_energy_shield_vfx", build_bm11_energy_shield, "game_vfx", False, True, "sprite"),
    ]

    records: list[dict[str, Any]] = []
    sheet_items: list[tuple[str, str, Path]] = []
    unity_entries: list[dict[str, Any]] = []

    for stem, builder, profile, do_eps, expect_pad, unity_purpose in vector_specs:
        t0 = time.perf_counter()
        sc = builder()
        sc.save_json(root / "svg" / f"{stem}.json")
        svg_p = export_svg(sc, root / "svg" / f"{stem}.svg", include_background=(sc.background is not None))
        pw = min(1200, sc.width)
        ph = max(1, round(pw * sc.height / max(1, sc.width)))
        png_p = render_svg_to_png(svg_p, root / "png" / f"{stem}.png", width=pw, height=ph)
        jpg_p = png_to_jpeg(png_p, root / "jpg" / f"{stem}.jpg", quality=92)

        eps_info = None
        if do_eps:
            eps_res = export_eps(sc, root / "eps" / f"{stem}.eps")
            tsvg = export_svg(sc, root / "svg" / f"{stem}_transparent.svg", include_background=False)
            tpng = render_svg_to_png(tsvg, root / "png" / f"{stem}_transparent.png", width=pw, height=ph)
            vrep = validate_design_bundle(svg_p, eps_res.path, png_p, tpng, sc, eps_res.unsupported_effects)
            save_validation_report(vrep, root / "reports" / f"{stem}_tech_report.json")
            eps_info = {
                "eps_path": str(eps_res.path),
                "eps_syntax": vrep["statuses"]["valid_eps_syntax"],
                "ghostscript": vrep["statuses"]["ghostscript_rendering"],
                "unsupported_effects": eps_res.unsupported_effects,
            }

        vqa = evaluate_visual_quality(png_p, expect_transparent_padding=expect_pad)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        if unity_purpose:
            unity_entries.append({
                "source_path": str(png_p),
                "purpose": unity_purpose,
                "nine_slice_border": [48, 48, 48, 48] if unity_purpose == "ui_9slice" else [0, 0, 0, 0],
            })

        records.append({
            "id": stem, "title": sc.title, "profile": profile, "elapsed_ms": elapsed_ms,
            "svg": str(svg_p), "png": str(png_p), "jpg": str(jpg_p),
            "eps": eps_info, "visual_qa": vqa,
        })
        sheet_items.append((sc.title[:32], f"{profile} • {elapsed_ms} ms", png_p))

    # Benchmark 09: Seamless Stylized Stone Texture Set (Profile D + Unity)
    t0 = time.perf_counter()
    stone = generate_seamless_stone_texture_set(root / "textures", "09_stylized_stone", size=512, cells=6, seed=42)
    stone_tiled = generate_3x3_tiled_preview(stone["files"]["albedo"], root / "png" / "09_stylized_stone_3x3.png", tile_display_size=340)
    stone_vqa = evaluate_visual_quality(stone["files"]["albedo"], expect_seamless=True)
    stone_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    for key, purp in (("albedo", "albedo"), ("normal", "normal"), ("roughness", "roughness"), ("mask_packed", "mask")):
        unity_entries.append({"source_path": stone["files"][key], "purpose": purp, "wrap_mode": "Repeat", "mipmaps": True})
    records.append({
        "id": "09_seamless_stylized_stone", "title": "Seamless Stylized Stone Texture Set",
        "profile": "game_textures", "elapsed_ms": stone_ms,
        "textures": stone, "tiled_3x3": str(stone_tiled), "visual_qa": stone_vqa,
    })
    sheet_items.insert(8, ("Seamless Stylized Stone (3x3)", f"game_textures • {stone_ms} ms", stone_tiled))

    # Benchmark 12: Animated Magic Circle 16-Frame Flipbook + MP4 (Profile E + F + Unity)
    t0 = time.perf_counter()
    frame_paths: list[Path] = []
    for fidx in range(16):
        fsc = build_bm12_magic_circle_frame(fidx, 16)
        fsvg = export_svg(fsc, root / "flipbook_frames" / f"frame_{fidx:02d}.svg", include_background=False)
        fpng = render_svg_to_png(fsvg, root / "flipbook_frames" / f"frame_{fidx:02d}.png", width=256, height=256)
        frame_paths.append(fpng)
    fb = build_flipbook_sheet(frame_paths, root / "png" / "12_magic_circle_flipbook_4x4.png", cols=4, rows=4, cell_size=256)
    mp4_path = root / "12_magic_circle_loop.mp4"
    if shutil.which("ffmpeg"):
        subprocess.run([
            "ffmpeg", "-y", "-framerate", "16", "-i", str(root / "flipbook_frames" / "frame_%02d.png"),
            "-vf", "scale=512:512:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "18", str(mp4_path),
        ], capture_output=True, check=False)
    fb_vqa = evaluate_visual_quality(fb["flipbook_path"])
    fb_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    unity_entries.append({"source_path": fb["flipbook_path"], "purpose": "flipbook", "max_size": 1024})
    records.append({
        "id": "12_animated_magic_circle_flipbook", "title": "Animated Magic Circle 4x4 Flipbook",
        "profile": "game_vfx + motion_graphics", "elapsed_ms": fb_ms,
        "flipbook": fb, "mp4": str(mp4_path) if mp4_path.is_file() else None, "visual_qa": fb_vqa,
    })
    sheet_items.append(("Animated Magic Circle (4x4)", f"vfx+motion • {fb_ms} ms", Path(fb["flipbook_path"])))

    # Master 12-Benchmark Contact Sheet
    cs_path = root / "benchmark_suite_12_contact_sheet.png"
    generate_contact_sheet(
        sheet_items, cs_path,
        sheet_title="RAZ VECTOR STUDIO V2 — 12-ASSET ARTISTIC BENCHMARK SUITE",
        sheet_subtitle="Profiles A–F: Stock Vector, Premium Vector, Game UI, Procedural Textures, VFX Sprites & Motion Flipbook",
        cols=4, thumb_w=420, thumb_h=340,
    )

    # Export complete Unity-ready package folder with C# importer & USS theme
    unity_res = export_unity_package_folder(
        root / "unity_export" / "RAZ_Art_Export",
        unity_entries,
        palette=BUILTIN_STYLE_PALETTES["dark_fantasy_rpg"],
        flipbooks=[fb],
    )

    summary = {
        "engine": "RAZ Vector Studio V2 (Experimental)",
        "benchmark_count": len(records),
        "contact_sheet": str(cs_path),
        "unity_export": unity_res,
        "benchmarks": records,
    }
    (root / "reports" / "benchmark_suite_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
