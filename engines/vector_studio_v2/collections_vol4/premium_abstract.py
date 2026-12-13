"""Volume 04 Collection B — Premium Abstract Backgrounds (20 complete designs)."""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, linear_from_angle, metallic_copper_gradient, metallic_gold_gradient, metallic_silver_gradient, soft_radial_glow
from core.lighting import LightingRig, add_drop_shadow, add_specular_glint
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.primitives import diamond_points, regular_polygon_points


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_premium_abstract", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Premium Abstract Backgrounds"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_premium_abstract", preset=preset, design_parameters=controls.to_dict()),
    )


def _ribbon_scene(controls: DesignControls, preset: str, did: str, title: str, bg_c0: str, bg_c1: str, rib_stops1: list, rib_stops2: list, stroke_c: str, glow_c: str, wave_mode: int = 0) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, preset, did, title, bg_c1)
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    rig = LightingRig(direction_deg=315.0, shadow_offset=22.0, shadow_softness=3)
    g_bg = scene.add_gradient(RadialGradientDef(f"{did}_bg", 0.35, 0.35, 0.85, stops=[GradientStop(0.0, bg_c0), GradientStop(1.0, bg_c1)]))
    g1 = scene.add_gradient(linear_from_angle(f"{did}_r1", 28.0, rib_stops1))
    g2 = scene.add_gradient(linear_from_angle(f"{did}_r2", 152.0, rib_stops2))
    g_glow = scene.add_gradient(soft_radial_glow(f"{did}_gl", glow_c, bg_c1, cx=0.62, cy=0.42, r=0.55))

    bg = scene.add_layer("Backdrop", clip_id=clip_id)
    bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    bg.add_rect(0, 0, w, h, Style(fill=g_glow, fill_opacity=0.35))

    rib = scene.add_layer("Flowing Ribbons", clip_id=clip_id)
    for i in range(6):
        dy = i * 175 - 240
        th = 185 - i * 14
        if wave_mode == 0:
            cmds = [("M", -120, 2100 + dy), ("C", 980, 1100 + dy, 2050, 2680 - dy * 0.45, w + 120, 720 + dy * 0.55), ("L", w + 120, 720 + dy * 0.55 + th), ("C", 2050, 2680 - dy * 0.45 + th, 980, 1100 + dy + th, -120, 2100 + dy + th), ("Z",)]
        elif wave_mode == 1:
            cmds = [("M", -120, 880 + dy), ("C", 1100, 1850 + dy * 0.4, 2400, 520 + dy, w + 120, 1980 + dy * 0.5), ("L", w + 120, 1980 + dy * 0.5 + th), ("C", 2400, 520 + dy + th, 1100, 1850 + dy * 0.4 + th, -120, 880 + dy + th), ("Z",)]
        else:
            cmds = [("M", -120, 1500 + dy * 0.7), ("C", 1250, 620 + dy, 2650, 2420 - dy * 0.6, w + 120, 1320 + dy * 0.4), ("L", w + 120, 1320 + dy * 0.4 + th), ("C", 2650, 2420 - dy * 0.6 + th, 1250, 620 + dy + th, -120, 1500 + dy * 0.7 + th), ("Z",)]
        add_drop_shadow(rib, cmds, rig)
        rib.add_path(cmds, Style(fill=g1 if i % 2 == 0 else g2, stroke=stroke_c, stroke_width=4, stroke_opacity=0.65))
    add_specular_glint(rib, w * 0.30, h * 0.46, 62, rig)
    add_specular_glint(rib, w * 0.72, h * 0.38, 52, rig)
    return scene


def build_flowing_metallic_gold_ribbons(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "flowing_metallic_gold_ribbons", "VOL4-B-001", "Flowing Metallic Gold Ribbons on Obsidian", "#1D212B", "#05060A", [(0.0, "#755217"), (0.4, "#FFF0B8"), (0.75, "#C99A3B"), (1.0, "#6E4A14")], [(0.0, "#6E4A14"), (0.45, "#F2D27C"), (1.0, "#8C621B")], "#FFF2BE", "#F2D27C", 0)

def build_deep_cobalt_layered_waves(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "deep_cobalt_layered_waves", "VOL4-B-002", "Deep Cobalt & Sapphire Layered Waves", "#16356B", "#050D1E", [(0.0, "#1D4ED8"), (0.5, "#38BDF8"), (1.0, "#1E3A8A")], [(0.0, "#0284C7"), (0.5, "#60A5FA"), (1.0, "#172554")], "#BAE6FD", "#38BDF8", 1)

def build_emerald_architectural_geometry(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "emerald_architectural_geometry", "VOL4-B-003", "Emerald Architectural Stepped Geometry", "#071712")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    rig = LightingRig(direction_deg=315.0, shadow_offset=24.0)
    g_bg = scene.add_gradient(linear_from_angle("b03_bg", 135.0, [(0.0, "#154234"), (1.0, "#05120E")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("b03_g", 35.0))
    layer = scene.add_layer("Architecture", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill=g_bg))
    for i in range(7):
        x, y = 260 + i * 240, 220 + i * 165
        bw, bh = w - 520 - i * 480, h - 440 - i * 330
        if bw > 200 and bh > 200:
            col = "#123C2F" if i % 2 == 0 else "#0A241C"
            layer.add_rect(x + 18, y + 18, bw, bh, Style(fill="#030A08", fill_opacity=0.45))
            layer.add_rect(x, y, bw, bh, Style(fill=col, stroke=g_gold, stroke_width=8))
    add_specular_glint(layer, 1460, 1045, 58, rig)
    return scene

def build_iridescent_abstract_ribbons(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "iridescent_abstract_ribbons", "VOL4-B-004", "Iridescent Holographic Abstract Ribbons", "#1B1536", "#090714", [(0.0, "#5DF2FF"), (0.35, "#A78BFA"), (0.7, "#F472B6"), (1.0, "#FCD34D")], [(0.0, "#38BDF8"), (0.5, "#E879F9"), (1.0, "#FBBF24")], "#FFF0FC", "#C084FC", 2)

def build_sculptural_white_gold_forms(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "sculptural_white_gold_forms", "VOL4-B-005", "Sculptural White & Gold Dimensional Forms", "#ECEAE4")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    rig = LightingRig(direction_deg=315.0, shadow_offset=32.0, shadow_softness=4, shadow_color="#787268", shadow_strength=0.35)
    g_w = scene.add_gradient(linear_from_angle("b05_w", 135.0, [(0.0, "#FFFFFF"), (0.6, "#EFECE6"), (1.0, "#D4CEC4")]))
    g_g = scene.add_gradient(metallic_gold_gradient("b05_g", 35.0))
    layer = scene.add_layer("Sculptural", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill=g_w))
    for cx, cy, r in ((1120, 1480, 960), (2720, 1180, 820), (2220, 2320, 740)):
        layer.add_circle(cx + 28, cy + 28, r, Style(fill="#9E978B", fill_opacity=0.28))
        layer.add_circle(cx, cy, r, Style(fill=g_w, stroke=g_g, stroke_width=14))
    add_specular_glint(layer, 1650, 980, 62, rig)
    return scene

def build_dark_metallic_geometric(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "dark_metallic_geometric", "VOL4-B-006", "Dark Brushed Metallic Geometric Composition", "#0E1117")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    g_m1 = scene.add_gradient(linear_from_angle("b06_m1", 35.0, [(0.0, "#1E2430"), (0.5, "#3E4859"), (1.0, "#12161E")]))
    g_m2 = scene.add_gradient(linear_from_angle("b06_m2", 145.0, [(0.0, "#2B3342"), (0.5, "#566378"), (1.0, "#161B24")]))
    g_sil = scene.add_gradient(metallic_silver_gradient("b06_sil", 45.0))
    layer = scene.add_layer("Facets", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill="#0E1117"))
    polys = [
        [(0, 0), (1900, 0), (1200, 1600), (0, 1200)],
        [(1900, 0), (w, 0), (w, 1500), (1200, 1600)],
        [(0, 1200), (1200, 1600), (2100, h), (0, h)],
        [(1200, 1600), (w, 1500), (w, h), (2100, h)],
    ]
    for idx, pts in enumerate(polys):
        layer.add_polygon(pts, Style(fill=g_m1 if idx % 2 == 0 else g_m2, stroke=g_sil, stroke_width=6))
    return scene

def build_ruby_red_satin_curves(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "ruby_red_satin_curves", "VOL4-B-007", "Ruby Red Flowing Satin Abstract Curves", "#540B1A", "#1C0308", [(0.0, "#7F1D1D"), (0.45, "#EF4444"), (0.8, "#991B1B"), (1.0, "#450A0A")], [(0.0, "#9F1239"), (0.5, "#FB7185"), (1.0, "#4C0519")], "#FECDD3", "#F43F5E", 2)

def build_copper_charcoal_geometry(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "copper_charcoal_geometry", "VOL4-B-008", "Copper and Charcoal Layered Geometry", "#141417")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    g_cop = scene.add_gradient(metallic_copper_gradient("b08_cop", 35.0))
    layer = scene.add_layer("Layers", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill="#141417"))
    for i in range(6):
        pts = [(i * 580 - 200, h), (i * 580 + 950, 0), (i * 580 + 1320, 0), (i * 580 + 170, h)]
        layer.add_polygon(pts, Style(fill=g_cop if i % 2 == 0 else "#222328", stroke="#FFD2B0" if i % 2 == 0 else "#3A3C44", stroke_width=5))
    return scene

def build_turquoise_ocean_waves(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "turquoise_ocean_waves", "VOL4-B-009", "Turquoise Ocean-Inspired Abstract Waves", "#0C4A5E", "#041C24", [(0.0, "#0D9488"), (0.5, "#5EEAD4"), (1.0, "#115E59")], [(0.0, "#0284C7"), (0.5, "#2DD4BF"), (1.0, "#134E4A")], "#CCFBF1", "#2DD4BF", 1)

def build_purple_luminous_ribbons(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "purple_luminous_ribbons", "VOL4-B-010", "Purple Luminous Energy Ribbons", "#2E1065", "#0B041A", [(0.0, "#6D28D9"), (0.5, "#E879F9"), (1.0, "#4C1D95")], [(0.0, "#7C3AED"), (0.5, "#C084FC"), (1.0, "#3B0764")], "#F5D0FE", "#D946EF", 0)

def build_champagne_gold_curves(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "champagne_gold_curves", "VOL4-B-011", "Champagne Gold Elegant Satin Curves", "#F7EFE0", "#DFCFAF", [(0.0, "#C9A154"), (0.45, "#FFF7DE"), (1.0, "#9E752E")], [(0.0, "#E5C67E"), (0.5, "#FAF0D4"), (1.0, "#B88E42")], "#FFFDF5", "#FDE68A", 2)

def build_faceted_crystalline_composition(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "faceted_crystalline_composition", "VOL4-B-012", "Faceted Sapphire & Ice Crystalline Abstract", "#081426")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    layer = scene.add_layer("Crystals", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill="#081426"))
    cols = ["#0F2D54", "#17467E", "#1E60A8", "#38BDF8", "#0C2342", "#0284C7", "#7DD3FC"]
    gx, gy = 5, 4
    cw, ch = w / gx, h / gy
    for r in range(gy):
        for c in range(gx):
            x0, y0 = c * cw, r * ch
            mx, my = x0 + cw * (0.45 + 0.1 * ((r + c) % 2)), y0 + ch * 0.5
            layer.add_polygon([(x0, y0), (x0 + cw, y0), (mx, my)], Style(fill=cols[(r * 3 + c) % len(cols)], stroke="#BAE6FD", stroke_width=3))
            layer.add_polygon([(x0 + cw, y0), (x0 + cw, y0 + ch), (mx, my)], Style(fill=cols[(r * 3 + c + 2) % len(cols)], stroke="#BAE6FD", stroke_width=3))
            layer.add_polygon([(x0 + cw, y0 + ch), (x0, y0 + ch), (mx, my)], Style(fill=cols[(r * 3 + c + 4) % len(cols)], stroke="#BAE6FD", stroke_width=3))
            layer.add_polygon([(x0, y0 + ch), (x0, y0), (mx, my)], Style(fill=cols[(r * 3 + c + 5) % len(cols)], stroke="#BAE6FD", stroke_width=3))
    return scene

def build_architectural_geometric_tunnel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "architectural_geometric_tunnel", "VOL4-B-013", "Architectural Perspective Geometric Tunnel", "#0A0E17")
    g_gold = scene.add_gradient(metallic_gold_gradient("b13_g", 35.0))
    layer = scene.add_layer("Tunnel")
    layer.add_rect(0, 0, w, h, Style(fill="#0A0E17"))
    cx, cy = w * 0.5, h * 0.5
    for i in range(12):
        frac = 1.0 - i * 0.075
        rw, rh = w * frac, h * frac
        col = "#131C2E" if i % 2 == 0 else "#1B2840"
        layer.add_rect(cx - rw * 0.5, cy - rh * 0.5, rw, rh, Style(fill=col, stroke=g_gold, stroke_width=max(4.0, 12 * frac)))
    layer.add_circle(cx, cy, 180, Style(fill="#FFF3C4", stroke=g_gold, stroke_width=10))
    return scene

def build_layered_papercut_landscape(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "layered_papercut_landscape", "VOL4-B-014", "Layered Paper-Cut Mountain Horizon Landscape", "#F4E5D3")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    rig = LightingRig(direction_deg=290.0, shadow_offset=28.0, shadow_softness=4, shadow_color="#1A1026", shadow_strength=0.45)
    g_sky = scene.add_gradient(linear_from_angle("b14_sky", 90.0, [(0.0, "#FBE6C9"), (0.45, "#F2B68D"), (1.0, "#C96A6E")]))
    g_sun = scene.add_gradient(RadialGradientDef("b14_sun", 0.5, 0.5, 0.5, stops=[GradientStop(0.0, "#FFFBEB"), GradientStop(0.7, "#FDE08D"), GradientStop(1.0, "#F59E56")]))
    sky = scene.add_layer("Sky", clip_id=clip_id)
    sky.add_rect(0, 0, w, h, Style(fill=g_sky))
    sky.add_circle(w * 0.68, h * 0.30, 340, Style(fill=g_sun))
    ridges = [(0.46, "#A65369", "#7E3A54", 180), (0.56, "#6E3A5C", "#4F2645", 220), (0.67, "#3E2A52", "#2B1B3B", 200), (0.77, "#212042", "#14142E", 160), (0.87, "#11162B", "#0A0D1C", 120)]
    mtn = scene.add_layer("Paper-Cut Ridges", clip_id=clip_id)
    for idx, (y_frac, c_top, c_bot, amp) in enumerate(ridges):
        g_r = scene.add_gradient(linear_from_angle(f"b14_r{idx}", 90.0, [(0.0, c_top), (1.0, c_bot)]))
        y0 = h * y_frac
        cmds = [("M", -60, y0), ("C", w * 0.22, y0 - amp * (1 if idx % 2 == 0 else -0.6), w * 0.44, y0 + amp * 0.8, w * 0.62, y0 - amp * 0.9), ("C", w * 0.78, y0 - amp * 1.1, w * 0.90, y0 + amp * 0.5, w + 60, y0 - amp * 0.2), ("L", w + 60, h + 60), ("L", -60, h + 60), ("Z",)]
        add_drop_shadow(mtn, cmds, rig)
        mtn.add_path(cmds, Style(fill=g_r, stroke="#FFE6C4", stroke_width=4, stroke_opacity=0.25))
    return scene

def build_futuristic_glass_panels(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "futuristic_glass_panels", "VOL4-B-015", "Premium Futuristic Translucent Glass Panels", "#081426")
    g_bg = scene.add_gradient(linear_from_angle("b15_bg", 135.0, [(0.0, "#0F294A"), (0.5, "#0A1B33"), (1.0, "#1E1438")]))
    g_gl = scene.add_gradient(linear_from_angle("b15_gl", 45.0, [(0.0, "#38BDF8"), (0.5, "#A78BFA"), (1.0, "#F472B6")]))
    layer = scene.add_layer("Glass")
    layer.add_rect(0, 0, w, h, Style(fill=g_bg))
    layer.add_circle(1100, 1200, 680, Style(fill=g_gl, fill_opacity=0.45))
    layer.add_circle(2850, 1850, 740, Style(fill=g_gl, fill_opacity=0.35))
    for x, y, pw, ph in ((420, 420, 1480, 1020), (1460, 860, 1820, 1280), (960, 1520, 1640, 1020)):
        layer.add_rect(x, y, pw, ph, Style(fill="#E0F2FE", fill_opacity=0.14, stroke="#BAE6FD", stroke_width=6), rx=44)
    return scene

def build_rose_gold_circular_composition(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "rose_gold_circular_composition", "VOL4-B-016", "Rose Gold Layered Circular Composition", "#26141A")
    g_rg = scene.add_gradient(linear_from_angle("b16_rg", 35.0, [(0.0, "#914E48"), (0.4, "#F7C4BA"), (0.7, "#FFF0EC"), (1.0, "#753934")]))
    layer = scene.add_layer("Circles")
    layer.add_rect(0, 0, w, h, Style(fill="#26141A"))
    for cx, cy, r, fill_c in ((1350, 1480, 960, "#3B1F28"), (2480, 1480, 880, "#4F2935"), (1950, 1480, 620, g_rg)):
        layer.add_circle(cx, cy, r, Style(fill=fill_c, stroke=g_rg, stroke_width=14))
    return scene

def build_orange_blue_diagonal_forms(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "orange_blue_diagonal_forms", "VOL4-B-017", "Dynamic Orange and Cobalt Diagonal Forms", "#0A1A36")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    g_or = scene.add_gradient(linear_from_angle("b17_or", 35.0, [(0.0, "#EA580C"), (0.5, "#FB923C"), (1.0, "#FACC15")]))
    g_bl = scene.add_gradient(linear_from_angle("b17_bl", 135.0, [(0.0, "#1D4ED8"), (0.5, "#0284C7"), (1.0, "#38BDF8")]))
    layer = scene.add_layer("Diagonals", clip_id=clip_id)
    layer.add_rect(0, 0, w, h, Style(fill="#0A1A36"))
    for i in range(6):
        pts = [(i * 640 - 300, h), (i * 640 + 1150, 0), (i * 640 + 1520, 0), (i * 640 + 70, h)]
        layer.add_polygon(pts, Style(fill=g_or if i % 2 == 0 else g_bl, stroke="#FFFFFF", stroke_width=4, stroke_opacity=0.35))
    return scene

def build_sculptural_monochromatic_geometry(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "sculptural_monochromatic_geometry", "VOL4-B-018", "Sculptural Monochromatic Architectural Geometry", "#181A1F")
    g_m1 = scene.add_gradient(linear_from_angle("b18_1", 135.0, [(0.0, "#4B525E"), (1.0, "#1B1E24")]))
    g_m2 = scene.add_gradient(linear_from_angle("b18_2", 45.0, [(0.0, "#8E96A4"), (1.0, "#2A2F38")]))
    layer = scene.add_layer("Monochrome")
    layer.add_rect(0, 0, w, h, Style(fill="#181A1F"))
    for i in range(5):
        layer.add_polygon(regular_polygon_points(1100 + i * 440, 1500 + (i % 2) * 180 - 90, 740 - i * 40, 6, rotation_deg=30), Style(fill=g_m1 if i % 2 == 0 else g_m2, stroke="#D1D5DB", stroke_width=6))
    return scene

def build_navy_bronze_abstract_arches(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "navy_bronze_abstract_arches", "VOL4-B-019", "Luxury Navy and Bronze Abstract Arches", "#0B162C")
    g_br = scene.add_gradient(metallic_copper_gradient("b19_br", 35.0))
    layer = scene.add_layer("Arches")
    layer.add_rect(0, 0, w, h, Style(fill="#0B162C"))
    for i in range(5):
        ax = 420 + i * 760
        layer.add_path([("M", ax - 320, h), ("L", ax - 320, 1180), ("C", ax - 320, 420, ax + 320, 420, ax + 320, 1180), ("L", ax + 320, h), ("Z",)], Style(fill="#132547" if i % 2 == 0 else "#1B3461", stroke=g_br, stroke_width=14))
    return scene

def build_multilayered_aurora_composition(c: DesignControls) -> Scene:
    return _ribbon_scene(c, "multilayered_aurora_composition", "VOL4-B-020", "Multilayered Northern Aurora Abstract", "#0A2B36", "#040A14", [(0.0, "#10B981"), (0.45, "#34D399"), (0.8, "#38BDF8"), (1.0, "#6366F1")], [(0.0, "#06B6D4"), (0.5, "#A855F7"), (1.0, "#10B981")], "#A7F3D0", "#34D399", 1)


PRESETS = {
    "flowing_metallic_gold_ribbons": {"builder": build_flowing_metallic_gold_ribbons, "title": "Flowing Metallic Gold Ribbons on Obsidian", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Sculptural multi-stop metallic gold ribbons sweeping across a deep obsidian atmosphere with specular highlights."},
    "deep_cobalt_layered_waves": {"builder": build_deep_cobalt_layered_waves, "title": "Deep Cobalt and Sapphire Layered Waves", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Layered deep cobalt and cyan luminous abstract wave ribbons with atmospheric glow."},
    "emerald_architectural_geometry": {"builder": build_emerald_architectural_geometry, "title": "Emerald Architectural Stepped Geometry", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Stepped architectural emerald planes framed in metallic gold with cast shadows."},
    "iridescent_abstract_ribbons": {"builder": build_iridescent_abstract_ribbons, "title": "Iridescent Holographic Abstract Ribbons", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Vibrant holographic cyan, violet, magenta, and gold flowing ribbons on dark indigo."},
    "sculptural_white_gold_forms": {"builder": build_sculptural_white_gold_forms, "title": "Sculptural White and Gold Dimensional Forms", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Minimalist sculptural matte white discs with soft shadows and metallic gold rims."},
    "dark_metallic_geometric": {"builder": build_dark_metallic_geometric, "title": "Dark Brushed Metallic Geometric Composition", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Angular brushed dark steel planes accented with silver metallic seams."},
    "ruby_red_satin_curves": {"builder": build_ruby_red_satin_curves, "title": "Ruby Red Flowing Satin Abstract Curves", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Rich crimson and rose-ruby flowing satin ribbons on deep burgundy."},
    "copper_charcoal_geometry": {"builder": build_copper_charcoal_geometry, "title": "Copper and Charcoal Layered Geometry", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Architectural diagonal bands alternating brushed metallic copper and matte charcoal."},
    "turquoise_ocean_waves": {"builder": build_turquoise_ocean_waves, "title": "Turquoise Ocean-Inspired Abstract Waves", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Fluid turquoise and teal layered waves inspired by sunlit ocean currents."},
    "purple_luminous_ribbons": {"builder": build_purple_luminous_ribbons, "title": "Purple Luminous Energy Ribbons", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Glowing royal violet and magenta energy ribbons sweeping over deep ultraviolet."},
    "champagne_gold_curves": {"builder": build_champagne_gold_curves, "title": "Champagne Gold Elegant Satin Curves", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Warm champagne cream and gold flowing curves for luxury editorial backdrops."},
    "faceted_crystalline_composition": {"builder": build_faceted_crystalline_composition, "title": "Faceted Sapphire and Ice Crystalline Abstract", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Geometric faceted crystal mosaic in sapphire, sky blue, and ice tones."},
    "architectural_geometric_tunnel": {"builder": build_architectural_geometric_tunnel, "title": "Architectural Perspective Geometric Tunnel", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Receding architectural rectangular perspective tunnel trimmed in metallic gold."},
    "layered_papercut_landscape": {"builder": build_layered_papercut_landscape, "title": "Layered Paper-Cut Mountain Horizon Landscape", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Dimensional warm sunset paper-cut mountain landscape with cast shadows and atmospheric color depth."},
    "futuristic_glass_panels": {"builder": build_futuristic_glass_panels, "title": "Premium Futuristic Translucent Glass Panels", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Layered frosted glassmorphism panels floating over luminous cyan-violet orbs."},
    "rose_gold_circular_composition": {"builder": build_rose_gold_circular_composition, "title": "Rose Gold Layered Circular Composition", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Overlapping velvet burgundy and metallic rose-gold architectural circles."},
    "orange_blue_diagonal_forms": {"builder": build_orange_blue_diagonal_forms, "title": "Dynamic Orange and Cobalt Diagonal Forms", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "High-contrast energetic diagonal bands in warm amber-orange and cobalt blue."},
    "sculptural_monochromatic_geometry": {"builder": build_sculptural_monochromatic_geometry, "title": "Sculptural Monochromatic Architectural Geometry", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Interlocking shaded charcoal and slate hexagonal sculptural forms."},
    "navy_bronze_abstract_arches": {"builder": build_navy_bronze_abstract_arches, "title": "Luxury Navy and Bronze Abstract Arches", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Rhythmic architectural colonnade of deep navy arches outlined in brushed bronze."},
    "multilayered_aurora_composition": {"builder": build_multilayered_aurora_composition, "title": "Multilayered Northern Aurora Abstract", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Ethereal emerald, cyan, and violet aurora light ribbons across a midnight sky."},
}
