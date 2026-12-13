"""Volume 04 Collection A — Luxury Packaging & Branding (15 complete designs)."""
from __future__ import annotations

import math
from core.composition import CompositionGrid
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, linear_from_angle
from core.lighting import LightingRig, add_bevel_and_rim, add_contact_shadow, add_drop_shadow, add_specular_glint
from core.materials import get_material
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.craft_motifs import (
    cusped_arch_commands,
    draw_botanical_sprig,
    draw_eucalyptus_sprig,
    draw_fern_frond,
    draw_lily,
    draw_lotus,
    draw_ornamental_scroll,
    draw_ornate_paisley,
    draw_peony,
    draw_rose,
    ogee_arch_commands,
)
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points, star_polygon_points
from geometry.vol4_art import draw_chrysanthemum, draw_faceted_gemstone, draw_seigaiha_fan


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_packaging_branding", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Luxury Packaging & Branding"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_packaging_branding", preset=preset, design_parameters=controls.to_dict()),
    )


def build_emerald_architectural_packaging(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "emerald_architectural_packaging", "VOL4-A-001", "Emerald Architectural Luxury Packaging", "#091B15")
    rig = LightingRig(direction_deg=315.0, intensity=0.85, shadow_offset=20.0, shadow_softness=3, rim_strength=0.6)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a01_bg", 0.5, 0.42, 0.72, stops=[GradientStop(0.0, "#1D5645"), GradientStop(0.6, "#0E2D23"), GradientStop(1.0, "#05120E")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a01_gold", 35.0))
    g_enamel = scene.add_gradient(get_material("enamel").make_gradient("a01_enamel", 135.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    for i in range(18):
        ang = math.radians(i * 20.0)
        layers["background"].add_line(w * 0.5, h * 0.45, w * 0.5 + 2400 * math.cos(ang), h * 0.45 + 2400 * math.sin(ang), Style(stroke="#256A56", stroke_width=4, stroke_opacity=0.22))
    layers["midground"].add_rect(140, 140, w - 280, h - 280, Style(stroke=g_gold, stroke_width=16), rx=18)
    layers["midground"].add_rect(210, 210, w - 420, h - 420, Style(stroke=g_gold, stroke_width=6), rx=10)
    for side in (-1, 1):
        cx = w * 0.5 + side * (w * 0.36)
        for dx in (-42, 0, 42):
            layers["midground"].add_line(cx + dx, 420, cx + dx, h - 420, Style(stroke=g_gold, stroke_width=6, stroke_opacity=0.65))
        layers["midground"].add_rect(cx - 72, 370, 144, 52, Style(fill=g_gold), rx=8)
        layers["midground"].add_rect(cx - 72, h - 422, 144, 52, Style(fill=g_gold), rx=8)
    arch = ogee_arch_commands(w * 0.5, h - 380, w * 0.56, h * 0.72)
    add_drop_shadow(layers["foreground"], arch, rig)
    layers["foreground"].add_path(arch, Style(fill=g_enamel, stroke=g_gold, stroke_width=18))
    add_bevel_and_rim(layers["foreground"], arch, "#D4AF5A", rig, stroke_width=9, bevel_shift=5.0)
    layers["foreground"].add_path(ogee_arch_commands(w * 0.5, h - 450, w * 0.49, h * 0.64), Style(stroke=g_gold, stroke_width=6))
    draw_lotus(layers["foreground"], w * 0.5, 920, 420, 320, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=5), Style(fill="#0D3328", stroke=g_gold, stroke_width=5), Style(fill=g_gold))
    for gx, gy in ((w * 0.5, 620), (w * 0.5 - 320, 1200), (w * 0.5 + 320, 1200)):
        add_specular_glint(layers["lighting"], gx, gy, 54, rig)
    return scene


def build_black_gold_perfume_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "black_gold_perfume_frame", "VOL4-A-002", "Black and Gold Perfume Presentation Frame", "#090A0E")
    rig = LightingRig(direction_deg=315.0, shadow_offset=22.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a02_bg", 0.5, 0.42, 0.72, stops=[GradientStop(0.0, "#1E2028"), GradientStop(1.0, "#050608")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a02_gold", 30.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    # Stepped couture octagonal perfume label plaque
    l, r, t, b, c = 420, w - 420, 420, h - 420, 260
    pts = [(l + c, t), (r - c, t), (r, t + c), (r, b - c), (r - c, b), (l + c, b), (l, b - c), (l, t + c)]
    cmds = [("M", *pts[0])] + [("L", *p) for p in pts[1:]] + [("Z",)]
    add_drop_shadow(layers["foreground"], cmds, rig)
    layers["foreground"].add_path(cmds, Style(fill="#101218", stroke=g_gold, stroke_width=22))
    add_bevel_and_rim(layers["foreground"], cmds, "#D4AF5A", rig, stroke_width=9, bevel_shift=5.0)
    # Stylized faceted perfume bottle crest at top
    cx = w * 0.5
    layers["foreground"].add_rect(cx - 120, 740, 240, 160, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6), rx=16)
    layers["foreground"].add_rect(cx - 56, 900, 112, 80, Style(fill="#2A2215", stroke=g_gold, stroke_width=6))
    layers["foreground"].add_polygon([(cx - 210, 980), (cx + 210, 980), (cx + 270, 1520), (cx - 270, 1520)], Style(fill="#181B24", stroke=g_gold, stroke_width=12))
    layers["foreground"].add_rect(cx - 165, 1120, 330, 260, Style(fill=g_gold, fill_opacity=0.22, stroke=g_gold, stroke_width=5), rx=8)
    for side in (-1, 1):
        draw_ornamental_scroll(layers["midground"], cx + side * 660, h - 980, 620, 280, Style(stroke=g_gold, stroke_width=10), flip_x=(side < 0))
    add_specular_glint(layers["lighting"], cx - 120, 760, 56, rig)
    return scene


def build_sapphire_silver_label(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "sapphire_silver_label", "VOL4-A-003", "Sapphire and Silver Premium Luxury Label", "#08142B")
    rig = LightingRig(direction_deg=315.0, rim_color="#E2EEFF")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a03_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, "#193A73"), GradientStop(0.6, "#0B1D40"), GradientStop(1.0, "#040A1A")]))
    g_sil = scene.add_gradient(get_material("silver").make_gradient("a03_sil", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    layers["midground"].add_rect(160, 160, w - 320, h - 320, Style(stroke=g_sil, stroke_width=14), rx=24)
    # Central silver diamond-shield cartouche
    cx, cy = w * 0.5, h * 0.5
    layers["foreground"].add_polygon(diamond_points(cx, cy, 1180, 1020), Style(fill="#0B1E42", stroke=g_sil, stroke_width=18))
    layers["foreground"].add_polygon(diamond_points(cx, cy, 1060, 900), Style(stroke=g_sil, stroke_width=6))
    draw_faceted_gemstone(layers["foreground"], cx, cy - 560, 180, ["#3B82F6", "#1D4ED8", "#60A5FA", "#1E40AF", "#93C5FD", "#1E3A8A"], "#E0F2FE")
    for sx in (-1, 1):
        for sy in (-1, 1):
            layers["midground"].add_polygon(star_polygon_points(cx + sx * 1240, cy + sy * 920, 130, 52, 8), Style(fill=g_sil))
    add_specular_glint(layers["lighting"], cx - 60, cy - 620, 56, rig)
    return scene


def build_copper_botanical_coffee_packaging(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "copper_botanical_coffee_packaging", "VOL4-A-004", "Copper Botanical Coffee Packaging Label", "#1E120D")
    rig = LightingRig(direction_deg=315.0, intensity=0.82, shadow_offset=18.0, rim_color="#FFD2B0")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a04_bg", 0.5, 0.46, 0.72, stops=[GradientStop(0.0, "#3D2418"), GradientStop(0.65, "#22130D"), GradientStop(1.0, "#120A07")]))
    g_cop = scene.add_gradient(get_material("copper").make_gradient("a04_copper", 35.0))
    g_cream = scene.add_gradient(get_material("paper").make_gradient("a04_cream", 135.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    layers["midground"].add_rect(150, 150, w - 300, h - 300, Style(stroke=g_cop, stroke_width=14), rx=28)
    for side in (-1.0, 1.0):
        draw_botanical_sprig(layers["midground"], w * 0.5 + side * 320, h * 0.52, w * 0.5 + side * 1160, h * 0.22, -side * 160, 6, 175, Style(stroke=g_cop, stroke_width=10), Style(fill="#3A5A46", stroke=g_cop, stroke_width=4))
        draw_botanical_sprig(layers["midground"], w * 0.5 + side * 320, h * 0.52, w * 0.5 + side * 1160, h * 0.80, side * 160, 6, 175, Style(stroke=g_cop, stroke_width=10), Style(fill="#2C4737", stroke=g_cop, stroke_width=4))
        for bx, by in ((w * 0.5 + side * 780, h * 0.34), (w * 0.5 + side * 860, h * 0.38), (w * 0.5 + side * 820, h * 0.66)):
            layers["midground"].add_circle(bx, by, 44, Style(fill="#A8322D", stroke=g_cop, stroke_width=5))
    cx, cy = w * 0.5, h * 0.5
    add_contact_shadow(layers["foreground"], cx, cy + 720, 620, 75, rig)
    layers["foreground"].add_ellipse(cx, cy, 740, 640, Style(fill=g_cream, stroke=g_cop, stroke_width=20))
    layers["foreground"].add_ellipse(cx, cy, 670, 570, Style(stroke="#5E2814", stroke_width=6))
    layers["foreground"].add_ellipse(cx, cy - 280, 120, 165, Style(fill="#4B2214", stroke=g_cop, stroke_width=10))
    layers["foreground"].add_path([("M", cx, cy - 420), ("Q", cx + 42, cy - 280, cx, cy - 140)], Style(stroke=g_cream, stroke_width=10))
    add_specular_glint(layers["lighting"], cx - 440, cy - 360, 56, rig)
    return scene


def build_embossed_chocolate_packaging(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "embossed_chocolate_packaging", "VOL4-A-005", "Embossed Ornamental Chocolate Packaging", "#24110B")
    rig = LightingRig(direction_deg=315.0, shadow_offset=20.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_choc = scene.add_gradient(get_material("leather").make_gradient("a05_choc", 135.0))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a05_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_choc))
    # Embossed diamond cocoa-bar grid pattern behind central plaque
    for r in range(4):
        for c in range(6):
            layers["midground"].add_polygon(diamond_points(340 + c * 660, 380 + r * 740, 290, 330), Style(stroke="#4E2A1A", stroke_width=8))
    cx, cy = w * 0.5, h * 0.5
    plaque = [("M", cx - 1080, cy - 620), ("L", cx + 1080, cy - 620), ("L", cx + 1220, cy), ("L", cx + 1080, cy + 620), ("L", cx - 1080, cy + 620), ("L", cx - 1220, cy), ("Z",)]
    add_drop_shadow(layers["foreground"], plaque, rig)
    layers["foreground"].add_path(plaque, Style(fill="#2E160E", stroke=g_gold, stroke_width=22))
    add_bevel_and_rim(layers["foreground"], plaque, "#D4AF5A", rig, stroke_width=10, bevel_shift=5.0)
    for side in (-1, 1):
        draw_ornamental_scroll(layers["foreground"], cx + side * 780, cy, 420, 540, Style(stroke=g_gold, stroke_width=11), flip_x=(side < 0))
    add_specular_glint(layers["lighting"], cx - 980, cy - 540, 58, rig)
    return scene


def build_art_nouveau_cosmetics_label(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "art_nouveau_cosmetics_label", "VOL4-A-006", "Art Nouveau Luxury Cosmetics Label", "#1B2E2B")
    rig = LightingRig(direction_deg=315.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(linear_from_angle("a06_bg", 135.0, [(0.0, "#24423E"), (0.5, "#152926"), (1.0, "#0C1816")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a06_gold", 45.0))
    g_cream = scene.add_gradient(get_material("paper").make_gradient("a06_cream", 90.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    cx = w * 0.5
    # Iconic Art Nouveau circular halo + sinuous whiplash arch
    layers["midground"].add_circle(cx, 1180, 820, Style(fill="#FAF2E1", fill_opacity=0.12, stroke=g_gold, stroke_width=10))
    layers["foreground"].add_path([("M", 460, h - 320), ("L", 460, 1280), ("C", 460, 440, w - 460, 440, w - 460, 1280), ("L", w - 460, h - 320), ("Z",)], Style(fill=g_cream, stroke=g_gold, stroke_width=18))
    for side in (-1.0, 1.0):
        draw_lily(layers["foreground"], cx + side * 660, 960, 260, Style(fill="#F3D5D8", stroke=g_gold, stroke_width=6), Style(fill="#FFFDF7", stroke=g_gold, stroke_width=5), Style(stroke=g_gold, stroke_width=5))
        draw_fern_frond(layers["foreground"], cx + side * 620, 1180, cx + side * 860, h - 480, side * 140, 7, 150, Style(stroke=g_gold, stroke_width=7), Style(fill="#3A6E62", stroke=g_gold, stroke_width=3))
    draw_peony(layers["foreground"], cx, 560, 220, Style(fill="#E8A5B0", stroke=g_gold, stroke_width=6), Style(fill="#C86D7E"), Style(fill=g_gold))
    add_specular_glint(layers["lighting"], cx, 420, 52, rig)
    return scene


def build_royal_purple_decorative_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "royal_purple_decorative_panel", "VOL4-A-007", "Luxury Royal Purple & Gold Decorative Panel", "#1A0D2B")
    rig = LightingRig(direction_deg=315.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a07_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, "#3D1F63"), GradientStop(0.6, "#210F38"), GradientStop(1.0, "#0F061A")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a07_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    arch = cusped_arch_commands(w * 0.5, h - 260, w - 580, h - 520, cusps=7)
    add_drop_shadow(layers["foreground"], arch, rig)
    layers["foreground"].add_path(arch, Style(fill="#25123D", stroke=g_gold, stroke_width=18))
    add_bevel_and_rim(layers["foreground"], arch, "#D4AF5A", rig, stroke_width=9, bevel_shift=5.0)
    for cx, cy in ((340, 340), (w - 340, 340), (340, h - 340), (w - 340, h - 340)):
        layers["midground"].add_polygon(star_polygon_points(cx, cy, 165, 68, 8), Style(fill=g_gold))
    draw_lotus(layers["foreground"], w * 0.5, 920, 440, 340, Style(fill=g_gold), Style(fill="#3D1F63", stroke=g_gold, stroke_width=5), Style(fill=g_gold))
    return scene


def build_vintage_apothecary_label(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "vintage_apothecary_label", "VOL4-A-008", "Vintage Apothecary Botanical Packaging Label", "#EFE6D2")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_paper = scene.add_gradient(get_material("paper").make_gradient("a08_paper", 135.0))
    ink, sage, gold = "#1E2622", "#3B624E", "#B88B38"
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_paper))
    layers["midground"].add_rect(140, 140, w - 280, h - 280, Style(stroke=ink, stroke_width=16), rx=12)
    layers["midground"].add_rect(190, 190, w - 380, h - 380, Style(stroke=gold, stroke_width=6), rx=8)
    for side in (-1.0, 1.0):
        draw_fern_frond(layers["foreground"], w * 0.5 + side * 780, h - 380, w * 0.5 + side * 1240, 480, side * 140, 8, 175, Style(stroke=ink, stroke_width=8), Style(fill=sage, stroke=ink, stroke_width=3))
        draw_rose(layers["foreground"], w * 0.5 + side * 980, h * 0.5, 190, Style(fill="#D68E84", stroke=ink, stroke_width=5), Style(fill="#EFE6D2"), Style(fill=gold))
    layers["foreground"].add_rect(w * 0.5 - 640, 480, 1280, h - 960, Style(fill="#FAF5E8", stroke=ink, stroke_width=10), rx=16)
    layers["foreground"].add_polygon(diamond_points(w * 0.5, 480, 72, 42), Style(fill=gold, stroke=ink, stroke_width=5))
    return scene


def build_premium_tea_packaging(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "premium_tea_packaging", "VOL4-A-009", "Premium Botanical Tea Packaging Ornament", "#132E24")
    rig = LightingRig(direction_deg=315.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a09_bg", 0.5, 0.5, 0.72, stops=[GradientStop(0.0, "#245443"), GradientStop(1.0, "#0A1B15")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a09_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = w * 0.5, h * 0.5
    layers["midground"].add_circle(cx, cy, 1080, Style(fill="#0E241C", stroke=g_gold, stroke_width=18))
    layers["midground"].add_circle(cx, cy, 980, Style(stroke=g_gold, stroke_width=6))
    for i in range(12):
        ang = i * 30.0
        rad = math.radians(ang)
        layers["foreground"].add_path(petal_commands(cx + 1030 * math.cos(rad), cy + 1030 * math.sin(rad), 210, 82, ang + 45), Style(fill="#2F7A5B", stroke=g_gold, stroke_width=5))
    draw_lotus(layers["foreground"], cx, cy - 360, 520, 380, Style(fill="#FAF3E2", stroke=g_gold, stroke_width=6), Style(fill=g_gold), Style(fill="#2F7A5B"))
    add_specular_glint(layers["lighting"], cx - 640, cy - 640, 56, rig)
    return scene


def build_japanese_luxury_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "japanese_luxury_panel", "VOL4-A-010", "Japanese-Inspired Crimson & Gold Luxury Panel", "#1A1216")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(linear_from_angle("a10_bg", 135.0, [(0.0, "#2B161E"), (1.0, "#10090C")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a10_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    # Lower Seigaiha wave band
    for c in range(7):
        draw_seigaiha_fan(layers["midground"], 360 + c * 540, h - 320, 340, ["#8E1B2A", "#68121E", "#420B13", "#E4BE62"], g_gold)
    # Golden sun disc + chrysanthemum blooms
    layers["foreground"].add_circle(w * 0.5, h * 0.38, 520, Style(fill="#B82334", stroke=g_gold, stroke_width=14))
    draw_chrysanthemum(layers["foreground"], w * 0.25, h * 0.42, 340, "#FAF2DF", "#E4BE62", "#B82334", "#5C111B")
    draw_chrysanthemum(layers["foreground"], w * 0.75, h * 0.42, 340, "#FAF2DF", "#E4BE62", "#B82334", "#5C111B")
    layers["lighting"].add_rect(120, 120, w - 240, h - 240, Style(stroke=g_gold, stroke_width=12), rx=16)
    return scene


def build_rose_gold_jewelry_bg(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "rose_gold_jewelry_bg", "VOL4-A-011", "Rose Gold Luxury Jewelry Presentation Backdrop", "#241418")
    rig = LightingRig(direction_deg=315.0, rim_color="#FFE2D8")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a11_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, "#4A2731"), GradientStop(0.6, "#28141A"), GradientStop(1.0, "#14090C")]))
    g_rg = scene.add_gradient(linear_from_angle("a11_rg", 35.0, [(0.0, "#8E4B45"), (0.3, "#E6A99E"), (0.5, "#FFF0EC"), (0.75, "#C97E73"), (1.0, "#6E3530")]))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = w * 0.5, h * 0.5
    layers["midground"].add_polygon(regular_polygon_points(cx, cy, 1140, 8, rotation_deg=22.5), Style(stroke=g_rg, stroke_width=16))
    layers["midground"].add_polygon(regular_polygon_points(cx, cy, 1020, 8, rotation_deg=22.5), Style(fill="#2C171D", stroke=g_rg, stroke_width=6))
    draw_faceted_gemstone(layers["foreground"], cx, cy - 680, 165, ["#FDE2E4", "#F4ACB7", "#FFFFFF", "#D87A8A", "#FFE5EC", "#B55D6D"], "#FFF0EC")
    add_specular_glint(layers["lighting"], cx - 50, cy - 730, 64, rig)
    return scene


def build_mediterranean_olive_oil_label(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mediterranean_olive_oil_label", "VOL4-A-012", "Mediterranean Premium Olive Oil Label", "#F7F1E1")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_paper = scene.add_gradient(get_material("paper").make_gradient("a12_paper", 135.0))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a12_gold", 35.0))
    olive, leaf, navy = "#5A6E34", "#7C934B", "#1A355E"
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_paper))
    layers["midground"].add_rect(150, 150, w - 300, h - 300, Style(stroke=navy, stroke_width=14), rx=20)
    layers["midground"].add_rect(200, 200, w - 400, h - 400, Style(stroke=g_gold, stroke_width=6), rx=14)
    for side in (-1.0, 1.0):
        draw_botanical_sprig(layers["foreground"], w * 0.5 + side * 120, h - 520, w * 0.5 + side * 1020, 560, -side * 220, 7, 195, Style(stroke="#4A3826", stroke_width=11), Style(fill=leaf, stroke=olive, stroke_width=4))
        for ox, oy in ((w * 0.5 + side * 520, 1460), (w * 0.5 + side * 660, 1120), (w * 0.5 + side * 420, 1860)):
            layers["foreground"].add_ellipse(ox, oy, 56, 78, Style(fill="#2C381B", stroke=g_gold, stroke_width=5))
    layers["foreground"].add_ellipse(w * 0.5, h * 0.48, 620, 780, Style(fill="#FCF9F0", stroke=g_gold, stroke_width=14))
    return scene


def build_heritage_perfume_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "heritage_perfume_frame", "VOL4-A-013", "Decorative Heritage Paisley Perfume Frame", "#1C0E18")
    rig = LightingRig(direction_deg=315.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a13_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, "#421B35"), GradientStop(1.0, "#12070E")]))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a13_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    arch = ogee_arch_commands(w * 0.5, h - 280, w - 1220, h - 560)
    add_drop_shadow(layers["foreground"], arch, rig)
    layers["foreground"].add_path(arch, Style(fill="#26101F", stroke=g_gold, stroke_width=18))
    for side in (-1, 1):
        draw_ornate_paisley(layers["foreground"], w * 0.5 + side * 1360, h * 0.56, 360, Style(fill="#8E2240", stroke=g_gold, stroke_width=9), Style(fill="#26101F", stroke=g_gold, stroke_width=5), Style(fill=g_gold), flip_x=(side < 0))
    return scene


def build_luxury_geometric_wedding_stationery(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "luxury_geometric_wedding_stationery", "VOL4-A-014", "Luxury Geometric Gold Wedding Stationery", "#FAF7F0")
    rig = LightingRig(direction_deg=315.0)
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_paper = scene.add_gradient(get_material("paper").make_gradient("a14_paper", 135.0))
    g_gold = scene.add_gradient(get_material("gold").make_gradient("a14_gold", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_paper))
    cx, cy = w * 0.5, h * 0.5
    layers["midground"].add_polygon(regular_polygon_points(cx, cy, 1280, 6, rotation_deg=-90), Style(stroke=g_gold, stroke_width=16))
    layers["midground"].add_rect(340, 340, w - 680, h - 680, Style(stroke=g_gold, stroke_width=8), rx=12)
    draw_eucalyptus_sprig(layers["foreground"], 360, 420, 1240, 260, -120, 6, 56, Style(stroke="#456352", stroke_width=8), Style(fill="#7EA18D", stroke="#456352", stroke_width=3))
    draw_eucalyptus_sprig(layers["foreground"], w - 360, h - 420, w - 1240, h - 260, 120, 6, 56, Style(stroke="#456352", stroke_width=8), Style(fill="#7EA18D", stroke="#456352", stroke_width=3))
    draw_rose(layers["foreground"], 460, 460, 220, Style(fill="#E8B2BC", stroke=g_gold, stroke_width=5), Style(fill="#C86D7E"), Style(fill=g_gold))
    draw_rose(layers["foreground"], w - 460, h - 460, 220, Style(fill="#E8B2BC", stroke=g_gold, stroke_width=5), Style(fill="#C86D7E"), Style(fill=g_gold))
    add_specular_glint(layers["lighting"], cx, 260, 48, rig)
    return scene


def build_gothic_ornamental_branding(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "gothic_ornamental_branding", "VOL4-A-015", "Gothic Ornamental Obsidian & Silver Branding Panel", "#0B0B0F")
    rig = LightingRig(direction_deg=315.0, rim_color="#E2E8F0")
    layers = CompositionGrid(w, h).setup_depth_layers(scene)
    g_bg = scene.add_gradient(RadialGradientDef("a15_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, "#222430"), GradientStop(1.0, "#060609")]))
    g_sil = scene.add_gradient(get_material("silver").make_gradient("a15_sil", 35.0))
    layers["background"].add_rect(0, 0, w, h, Style(fill=g_bg))
    arch = ogee_arch_commands(w * 0.5, h - 240, w - 620, h - 480)
    add_drop_shadow(layers["foreground"], arch, rig)
    layers["foreground"].add_path(arch, Style(fill="#12131B", stroke=g_sil, stroke_width=20))
    # Gothic rose window tracery in arch apex
    layers["foreground"].add_circle(w * 0.5, 980, 320, Style(fill="#0B0C12", stroke=g_sil, stroke_width=12))
    layers["foreground"].add_polygon(star_polygon_points(w * 0.5, 980, 280, 120, 8), Style(stroke=g_sil, stroke_width=8))
    for side in (-1, 1):
        draw_ornamental_scroll(layers["midground"], w * 0.5 + side * 880, h - 680, 560, 360, Style(stroke=g_sil, stroke_width=10), flip_x=(side < 0))
    return scene


PRESETS = {
    "emerald_architectural_packaging": {"builder": build_emerald_architectural_packaging, "title": "Emerald Architectural Luxury Packaging", "default_width": 3000, "default_height": 3800, "seamless": False, "sample": True, "description": "Architectural emerald and metallic gold luxury packaging frame with fluted columns and beveled ogee cartouche."},
    "black_gold_perfume_frame": {"builder": build_black_gold_perfume_frame, "title": "Black and Gold Perfume Presentation Frame", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Couture obsidian and metallic gold octagonal perfume label frame with faceted bottle crest."},
    "sapphire_silver_label": {"builder": build_sapphire_silver_label, "title": "Sapphire and Silver Premium Luxury Label", "default_width": 3600, "default_height": 3000, "seamless": False, "description": "Deep sapphire blue and metallic silver diamond cartouche crowned with a faceted gemstone."},
    "copper_botanical_coffee_packaging": {"builder": build_copper_botanical_coffee_packaging, "title": "Copper Botanical Coffee Packaging Label", "default_width": 3600, "default_height": 3000, "seamless": False, "sample": True, "description": "Warm espresso and metallic copper coffee packaging label framed by botanical branches and coffee cherries."},
    "embossed_chocolate_packaging": {"builder": build_embossed_chocolate_packaging, "title": "Embossed Ornamental Chocolate Packaging", "default_width": 4000, "default_height": 2800, "seamless": False, "description": "Rich cocoa and embossed metallic gold plaque over geometric diamond pattern for artisanal chocolate."},
    "art_nouveau_cosmetics_label": {"builder": build_art_nouveau_cosmetics_label, "title": "Art Nouveau Luxury Cosmetics Label", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Sinuous Art Nouveau botanical cosmetics label with lilies, peony crown, and gold halo arch."},
    "royal_purple_decorative_panel": {"builder": build_royal_purple_decorative_panel, "title": "Luxury Royal Purple and Gold Decorative Panel", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Regal royal purple cusped arch decorative panel with metallic gold bevels and lotus crest."},
    "vintage_apothecary_label": {"builder": build_vintage_apothecary_label, "title": "Vintage Apothecary Botanical Packaging Label", "default_width": 3800, "default_height": 2800, "seamless": False, "description": "Warm parchment vintage apothecary label flanked by ink-outlined ferns and botanical roses."},
    "premium_tea_packaging": {"builder": build_premium_tea_packaging, "title": "Premium Botanical Tea Packaging Ornament", "default_width": 3200, "default_height": 3200, "seamless": False, "description": "Forest-emerald and gold circular botanical tea medallion crowned with a layered lotus blossom."},
    "japanese_luxury_panel": {"builder": build_japanese_luxury_panel, "title": "Japanese-Inspired Crimson and Gold Luxury Panel", "default_width": 3800, "default_height": 3000, "seamless": False, "description": "Japanese-inspired luxury branding panel pairing Seigaiha waves, crimson sun, and twin chrysanthemums."},
    "rose_gold_jewelry_bg": {"builder": build_rose_gold_jewelry_bg, "title": "Rose Gold Luxury Jewelry Presentation Backdrop", "default_width": 3200, "default_height": 3200, "seamless": False, "description": "Velvet burgundy and rose-gold octagonal jewelry presentation frame with faceted diamond crest."},
    "mediterranean_olive_oil_label": {"builder": build_mediterranean_olive_oil_label, "title": "Mediterranean Premium Olive Oil Label", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Mediterranean gourmet olive oil label framed by olive branches, fruit, and cobalt-gold borders."},
    "heritage_perfume_frame": {"builder": build_heritage_perfume_frame, "title": "Decorative Heritage Paisley Perfume Frame", "default_width": 3600, "default_height": 3000, "seamless": False, "description": "Plum and gold ogee perfume arch flanked by richly ornamented heritage paisley motifs."},
    "luxury_geometric_wedding_stationery": {"builder": build_luxury_geometric_wedding_stationery, "title": "Luxury Geometric Gold Wedding Stationery", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Ivory paper wedding invitation with gold geometric hexagon frame, eucalyptus, and blush roses."},
    "gothic_ornamental_branding": {"builder": build_gothic_ornamental_branding, "title": "Gothic Ornamental Obsidian and Silver Branding Panel", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Dramatic Gothic pointed arch with silver rose-window tracery and classical scrollwork."},
}
