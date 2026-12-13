"""Volume 04 Collection F — Metallic Emblems & Decorative Symbols (10 complete designs).

Original decorative emblems only — zero trademarks, official seals, military insignia, or logos.
"""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, metallic_copper_gradient, metallic_gold_gradient, metallic_silver_gradient
from core.lighting import LightingRig, add_bevel_and_rim, add_contact_shadow, add_drop_shadow, add_specular_glint
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.craft_motifs import draw_lotus, draw_ornamental_scroll, draw_rose
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points, star_polygon_points
from geometry.vol4_art import draw_faceted_gemstone, draw_winged_feather


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_metallic_emblems", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Metallic Emblems & Decorative Symbols"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_metallic_emblems", preset=preset, design_parameters=controls.to_dict()),
    )


def build_golden_royal_crest(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "golden_royal_crest", "VOL4-F-001", "Ornamental Golden Royal Decorative Crest", "#0D0B12")
    rig = LightingRig(direction_deg=315.0, shadow_offset=24.0)
    g_bg = scene.add_gradient(RadialGradientDef("f01_bg", 0.5, 0.45, 0.68, stops=[GradientStop(0.0, "#241E30"), GradientStop(1.0, "#08060B")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("f01_gold", 35.0))
    bg = scene.add_layer("Backdrop"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = w * 0.5, h * 0.52
    em = scene.add_layer("Crest")
    for side in (-1, 1):
        for i in range(11):
            ang = 85 - i * 15
            rad = math.radians(ang if side > 0 else 180 - ang)
            em.add_path(petal_commands(cx + 920 * math.cos(rad), cy + 920 * math.sin(rad), 240, 88, math.degrees(rad) + (-55 if side > 0 else 55)), Style(fill=g_gold, stroke="#FFF2BE", stroke_width=5))
    sh = [("M", cx - 480, cy - 520), ("L", cx + 480, cy - 520), ("L", cx + 440, cy + 160), ("Q", cx, cy + 720, cx, cy + 720), ("Q", cx, cy + 720, cx - 440, cy + 160), ("Z",)]
    add_drop_shadow(em, sh, rig)
    em.add_path(sh, Style(fill="#181224", stroke=g_gold, stroke_width=22))
    draw_lotus(em, cx, cy + 60, 560, 480, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6), Style(fill="#2B1E3D", stroke=g_gold, stroke_width=5), Style(fill=g_gold))
    add_specular_glint(em, cx - 320, cy - 420, 62, rig)
    return scene


def build_silver_architectural_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "silver_architectural_medallion", "VOL4-F-002", "Silver Architectural Geometric Medallion", "#0C1118")
    rig = LightingRig(direction_deg=315.0, rim_color="#F8FAFC")
    g_sil = scene.add_gradient(metallic_silver_gradient("f02_sil", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#0C1118"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Medallion")
    em.add_polygon(regular_polygon_points(cx, cy, 1080, 12), Style(fill=g_sil, stroke="#FFFFFF", stroke_width=10))
    em.add_circle(cx, cy, 860, Style(fill="#131B26", stroke=g_sil, stroke_width=16))
    em.add_polygon(regular_polygon_points(cx, cy, 720, 6, rotation_deg=0), Style(stroke=g_sil, stroke_width=14))
    em.add_polygon(regular_polygon_points(cx, cy, 720, 6, rotation_deg=30), Style(stroke=g_sil, stroke_width=10))
    em.add_polygon(diamond_points(cx, cy, 320, 320), Style(fill=g_sil, stroke="#FFFFFF", stroke_width=6))
    add_specular_glint(em, cx - 320, cy - 520, 62, rig)
    return scene


def build_bronze_achievement_emblem(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bronze_achievement_emblem", "VOL4-F-003", "Bronze Laurel Achievement Medallion Emblem", "#140E0B")
    rig = LightingRig(direction_deg=315.0, rim_color="#FFD2B0")
    g_br = scene.add_gradient(metallic_copper_gradient("f03_br", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#140E0B"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Emblem")
    em.add_polygon(star_polygon_points(cx, cy, 1080, 920, 16), Style(fill=g_br, stroke="#FFD2B0", stroke_width=8))
    em.add_circle(cx, cy, 780, Style(fill="#22140E", stroke=g_br, stroke_width=18))
    em.add_polygon(star_polygon_points(cx, cy, 520, 220, 5), Style(fill=g_br, stroke="#FFE4CC", stroke_width=8))
    add_specular_glint(em, cx - 220, cy - 340, 58, rig)
    return scene


def build_decorative_winged_shield(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "decorative_winged_shield", "VOL4-F-004", "Metallic Gold and Silver Winged Heraldic Shield", "#0C1018")
    rig = LightingRig(direction_deg=315.0, intensity=0.90, shadow_offset=24.0, shadow_softness=4, rim_strength=0.65)
    g_bg = scene.add_gradient(RadialGradientDef("f04_bg", 0.5, 0.45, 0.68, stops=[GradientStop(0.0, "#21293B"), GradientStop(1.0, "#080A10")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("f04_gold", 35.0))
    g_silver = scene.add_gradient(metallic_silver_gradient("f04_silver", 135.0))
    bg = scene.add_layer("Backdrop"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = w * 0.5, h * 0.50
    add_contact_shadow(bg, cx, cy + 920, 740, 80, rig)
    wings = scene.add_layer("Metallic Wings")
    draw_winged_feather(wings, cx - 220, cy - 160, 1080, -1.0, g_silver, "#E2E8F0")
    draw_winged_feather(wings, cx + 220, cy - 160, 1080, 1.0, g_silver, "#E2E8F0")
    shield = scene.add_layer("Central Shield")
    sh_cmds = [("M", cx - 440, cy - 520), ("Q", cx, cy - 600, cx + 440, cy - 520), ("L", cx + 400, cy + 80), ("C", cx + 360, cy + 440, cx + 120, cy + 640, cx, cy + 740), ("C", cx - 120, cy + 640, cx - 360, cy + 440, cx - 400, cy + 80), ("Z",)]
    add_drop_shadow(shield, sh_cmds, rig)
    shield.add_path(sh_cmds, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=14))
    add_bevel_and_rim(shield, sh_cmds, "#D4AF5A", rig, stroke_width=12, bevel_shift=6.0)
    shield.add_polygon(star_polygon_points(cx, cy + 20, 260, 110, 8), Style(fill="#141C2B", stroke=g_gold, stroke_width=10))
    add_specular_glint(shield, cx - 260, cy - 420, 68, rig)
    return scene


def build_premium_botanical_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "premium_botanical_medallion", "VOL4-F-005", "Premium Botanical Gold Medallion Symbol", "#0C1E18")
    rig = LightingRig(direction_deg=315.0)
    g_gold = scene.add_gradient(metallic_gold_gradient("f05_gold", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#0C1E18"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Botanical")
    em.add_circle(cx, cy, 1060, Style(fill="#133328", stroke=g_gold, stroke_width=20))
    em.add_circle(cx, cy, 940, Style(stroke=g_gold, stroke_width=6))
    draw_rose(em, cx, cy, 620, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6), Style(fill="#1B4D3C", stroke=g_gold, stroke_width=5), Style(fill=g_gold))
    add_specular_glint(em, cx - 360, cy - 420, 56, rig)
    return scene


def build_gothic_heraldic_ornament(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "gothic_heraldic_ornament", "VOL4-F-006", "Gothic Heraldic Silver and Obsidian Ornament", "#0A0A0E")
    rig = LightingRig(direction_deg=315.0, rim_color="#E2E8F0")
    g_sil = scene.add_gradient(metallic_silver_gradient("f06_sil", 45.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#0A0A0E"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Gothic")
    for ang in (0, 90, 180, 270):
        em.add_path(petal_commands(cx, cy, 1040, 320, ang), Style(fill=g_sil, stroke="#FFFFFF", stroke_width=8))
    for ang in (45, 135, 225, 315):
        em.add_path(petal_commands(cx, cy, 740, 180, ang), Style(fill="#2D3542", stroke=g_sil, stroke_width=8))
    em.add_polygon(diamond_points(cx, cy, 280, 280), Style(fill="#0A0A0E", stroke=g_sil, stroke_width=14))
    add_specular_glint(em, cx, cy - 520, 58, rig)
    return scene


def build_emerald_gemstone_emblem(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "emerald_gemstone_emblem", "VOL4-F-007", "Faceted Emerald and Gold Filigree Emblem", "#071512")
    rig = LightingRig(direction_deg=315.0, intensity=0.92, shadow_offset=24.0, shadow_softness=4)
    g_bg = scene.add_gradient(RadialGradientDef("f07_bg", 0.5, 0.5, 0.68, stops=[GradientStop(0.0, "#143D32"), GradientStop(1.0, "#040D0B")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("f07_gold", 35.0))
    bg = scene.add_layer("Backdrop"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Gemstone Emblem")
    outer = star_polygon_points(cx, cy, 1020, 760, 8)
    cmds = [("M", *outer[0])] + [("L", *p) for p in outer[1:]] + [("Z",)]
    add_drop_shadow(em, cmds, rig)
    em.add_path(cmds, Style(fill=g_gold, stroke="#FFF5CC", stroke_width=12))
    em.add_circle(cx, cy, 640, Style(fill="#0A221B", stroke=g_gold, stroke_width=16))
    draw_faceted_gemstone(em, cx, cy, 520, ["#10B981", "#059669", "#34D399", "#047857", "#6EE7B7", "#065F46", "#10B981", "#047857"], "#D1FAE5")
    for gx, gy in ((cx - 180, cy - 220), (cx + 260, cy - 460)):
        add_specular_glint(em, gx, gy, 74, rig)
    return scene


def build_metallic_celestial_compass(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "metallic_celestial_compass", "VOL4-F-008", "Metallic Gold Celestial Compass Rose", "#081224")
    rig = LightingRig(direction_deg=315.0)
    g_gold = scene.add_gradient(metallic_gold_gradient("f08_gold", 35.0))
    g_sil = scene.add_gradient(metallic_silver_gradient("f08_sil", 135.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#081224"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Compass")
    em.add_circle(cx, cy, 980, Style(stroke=g_gold, stroke_width=16))
    em.add_circle(cx, cy, 860, Style(stroke=g_sil, stroke_width=6, stroke_dasharray=[24, 18]))
    em.add_polygon(star_polygon_points(cx, cy, 780, 220, 4, rotation_deg=45), Style(fill=g_sil, stroke="#FFFFFF", stroke_width=6))
    em.add_polygon(star_polygon_points(cx, cy, 1140, 260, 4, rotation_deg=0), Style(fill=g_gold, stroke="#FFF2BE", stroke_width=8))
    em.add_circle(cx, cy, 150, Style(fill="#081224", stroke=g_gold, stroke_width=14))
    add_specular_glint(em, cx, cy, 62, rig)
    return scene


def build_luxury_abstract_crown(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "luxury_abstract_crown", "VOL4-F-009", "Luxury Abstract Metallic Gold Crown Ornament", "#140D1A")
    rig = LightingRig(direction_deg=315.0)
    g_gold = scene.add_gradient(metallic_gold_gradient("f09_gold", 25.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#140D1A"))
    cx, cy = w * 0.5, h * 0.54
    em = scene.add_layer("Crown")
    crown = [
        ("M", cx - 880, cy + 420), ("L", cx - 1020, cy - 360), ("L", cx - 440, cy + 20),
        ("L", cx, cy - 580), ("L", cx + 440, cy + 20), ("L", cx + 1020, cy - 360),
        ("L", cx + 880, cy + 420), ("Z",),
    ]
    add_drop_shadow(em, crown, rig)
    em.add_path(crown, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=12))
    em.add_rect(cx - 880, cy + 440, 1760, 140, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=10), rx=24)
    for px, py in ((cx - 1020, cy - 410), (cx, cy - 640), (cx + 1020, cy - 410)):
        em.add_circle(px, py, 64, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=8))
    add_specular_glint(em, cx, cy - 640, 68, rig)
    return scene


def build_platinum_geometric_insignia(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "platinum_geometric_insignia", "VOL4-F-010", "Platinum Geometric Decorative Insignia", "#0E121A")
    rig = LightingRig(direction_deg=315.0, rim_color="#FFFFFF")
    g_pl = scene.add_gradient(metallic_silver_gradient("f10_pl", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#0E121A"))
    cx, cy = w * 0.5, h * 0.5
    em = scene.add_layer("Insignia")
    for r, rot in ((1060, 0), (880, 45), (680, 0), (460, 45)):
        em.add_polygon(regular_polygon_points(cx, cy, r, 4, rotation_deg=rot), Style(fill="#161D29" if rot == 0 else g_pl, stroke=g_pl, stroke_width=14))
    em.add_polygon(diamond_points(cx, cy, 220, 220), Style(fill="#FFFFFF", stroke=g_pl, stroke_width=8))
    add_specular_glint(em, cx, cy - 460, 62, rig)
    return scene


PRESETS = {
    "golden_royal_crest": {"builder": build_golden_royal_crest, "title": "Ornamental Golden Royal Decorative Crest", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Original golden laurel wreath and shield decorative crest with lotus centerpiece."},
    "silver_architectural_medallion": {"builder": build_silver_architectural_medallion, "title": "Silver Architectural Geometric Medallion", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Multi-layered polished silver architectural dodecagon and star medallion."},
    "bronze_achievement_emblem": {"builder": build_bronze_achievement_emblem, "title": "Bronze Laurel Achievement Medallion Emblem", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Warm brushed bronze 16-point star achievement medallion with central emblem."},
    "decorative_winged_shield": {"builder": build_decorative_winged_shield, "title": "Metallic Gold and Silver Winged Heraldic Shield", "default_width": 3600, "default_height": 3000, "seamless": False, "sample": True, "description": "Original metallic gold shield flanked by layered silver feathered wings with beveled highlights."},
    "premium_botanical_medallion": {"builder": build_premium_botanical_medallion, "title": "Premium Botanical Gold Medallion Symbol", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Deep emerald and sculpted metallic gold botanical rose medallion."},
    "gothic_heraldic_ornament": {"builder": build_gothic_heraldic_ornament, "title": "Gothic Heraldic Silver and Obsidian Ornament", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Symmetrical Gothic metallic silver quatrefoil ornament on obsidian."},
    "emerald_gemstone_emblem": {"builder": build_emerald_gemstone_emblem, "title": "Faceted Emerald and Gold Filigree Emblem", "default_width": 3000, "default_height": 3000, "seamless": False, "sample": True, "description": "Octagonal faceted emerald gemstone set in an 8-point metallic gold filigree star emblem."},
    "metallic_celestial_compass": {"builder": build_metallic_celestial_compass, "title": "Metallic Gold Celestial Compass Rose", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Interlocking gold and silver 8-point nautical celestial compass rose on navy."},
    "luxury_abstract_crown": {"builder": build_luxury_abstract_crown, "title": "Luxury Abstract Metallic Gold Crown Ornament", "default_width": 3400, "default_height": 3000, "seamless": False, "description": "Sculpted geometric gold crown ornament with bevel highlights and finial orbs."},
    "platinum_geometric_insignia": {"builder": build_platinum_geometric_insignia, "title": "Platinum Geometric Decorative Insignia", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Nested platinum and dark slate rotated square decorative insignia."},
}
