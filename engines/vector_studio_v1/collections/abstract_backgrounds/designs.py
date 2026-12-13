"""Collection C — Abstract Backgrounds (10 substantially different premium compositions).

All layers are strictly artboard-clipped to [0, 0, W, H] so EPS painted bounds
match declared %%BoundingBox identically.
"""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.curves import catmull_rom_to_cubic, closed_wave_band, quadratic_wave_ribbon
from geometry.math_curves import guilloche_epitrochoid, iso_project
from geometry.primitives import annular_sector_commands, regular_polygon_points
from palettes import get_palette


def _make_scene(controls: DesignControls, preset: str, design_id: str, title: str) -> tuple[Scene, object, str, str]:
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    scene = Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="abstract_backgrounds",
        preset=preset,
        seamless=False,
        metadata={"category": "Abstract Backgrounds", "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="abstract_backgrounds",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    clip_id = scene.add_clip_rect("clip_artboard", 0, 0, scene.width, scene.height)
    return scene, pal, bg, clip_id


# 1. Layered Bézier Ocean Waves (Hero)
def build_layered_bezier_waves(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "waves", "ab_01_layered_bezier_waves", "Layered Bézier Ocean Waves — Atmospheric Horizon")
    w, h = scene.width, scene.height
    sw = max(4.0, controls.stroke_width * 0.45)

    sky = scene.add_layer("Atmospheric Sky", clip_id=clip_id)
    for y0_r, y1_r, col in ((0.0, 0.42, mix_hex(bg, pal.surface, 0.35)), (0.16, 0.56, mix_hex(bg, pal.primary, 0.25)), (0.32, 0.72, mix_hex(bg, pal.primary, 0.45))):
        pts = [(w * i / 8.0, h * y0_r + 70 * math.sin(i * 0.75 + y0_r * 4.0)) for i in range(9)]
        sky.add_path(closed_wave_band(pts, h * y1_r, tension=0.6), Style(fill=col))

    sun_cx, sun_cy = w * 0.72, h * 0.27
    for r, mix_t in ((520, 0.14), (390, 0.24), (285, 0.42), (205, 0.78)):
        sky.add_circle(sun_cx, sun_cy, r, Style(fill=mix_hex(pal.surface, pal.highlight, mix_t)))
    sky.add_circle(sun_cx, sun_cy, 152, Style(fill=pal.highlight))
    for r in (660, 840, 1040):
        sky.add_circle(sun_cx, sun_cy, r, Style(stroke=mix_hex(bg, pal.accent, 0.22), stroke_width=3.5, stroke_dasharray=[22, 18]))

    waves = scene.add_layer("Layered Bézier Waves", clip_id=clip_id)
    ramp = pal.ramp
    layer_count = 7
    for li in range(layer_count):
        t = li / (layer_count - 1)
        base_y = h * (0.37 + t * 0.50)
        amp1, amp2 = 185.0 - li * 12.0, 82.0 - li * 4.0
        p1, p2 = controls.seed * 0.13 + li * 0.85, controls.seed * 0.07 + li * 1.35
        pts_top, pts_bot, pts_echo = [], [], []
        for s in range(15):
            u = s / 14.0
            x = -80.0 + (w + 160.0) * u
            sweep = -140.0 * math.sin(u * math.pi) + (u - 0.5) * (160.0 if li % 2 == 0 else -120.0)
            y = base_y + sweep + amp1 * math.sin(u * math.pi * (2.1 + li * 0.15) + p1) + amp2 * math.cos(u * math.pi * 4.2 + p2)
            pts_top.append((x, y))
            pts_bot.append((x, y + 18.0 + 16.0 * (0.5 + 0.5 * math.sin(u * math.pi * 2.0 + li))))
            pts_echo.append((x, y + 68.0 + 12.0 * math.cos(u * math.pi * 3.0)))
        wcol = ramp[min(len(ramp) - 1, int(round(t * (len(ramp) - 2))) + 1)]
        lg = waves.add_group(name=f"wave_{li+1}")
        lg.add_path(closed_wave_band(pts_top, h + 120.0, tension=0.62), Style(fill=wcol))
        lg.add_path(quadratic_wave_ribbon(pts_top, pts_bot, tension=0.62), Style(fill=mix_hex(wcol, pal.highlight, 0.45)))
        lg.add_path(catmull_rom_to_cubic(pts_echo, False, 0.62), Style(stroke=mix_hex(wcol, pal.highlight, 0.25), stroke_width=sw * 0.85, stroke_linecap="round"))
    return scene


# 2. Topographic Elevation Contour Map
def build_topographic_contours(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "topographic_contours", "ab_02_topographic_contours", "Topographic Elevation Contour Field")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Topographic Contours", clip_id=clip_id)

    # 3 organic elevation peaks generating smooth nested closed contour loops
    peaks = [(w * 0.28, h * 0.38, 1.0, 0.4), (w * 0.74, h * 0.62, 0.92, 1.7), (w * 0.62, h * 0.22, 0.62, 2.8)]
    for pi, (px, py, scale, phase) in enumerate(peaks):
        for ring in range(18, 0, -1):
            r_base = ring * 78.0 * scale
            pts = []
            for k in range(28):
                ang = 2.0 * math.pi * k / 28.0
                mod = (
                    1.0
                    + 0.16 * math.sin(2.0 * ang + phase)
                    + 0.11 * math.cos(3.0 * ang - phase * 0.7)
                    + 0.06 * math.sin(5.0 * ang + ring * 0.15)
                )
                rx = px + r_base * mod * 1.18 * math.cos(ang)
                ry = py + r_base * mod * 0.86 * math.sin(ang)
                pts.append((rx, ry))
            major = (ring % 4 == 0)
            col = pal.accent if major else mix_hex(bg, pal.secondary, 0.45 + 0.02 * (18 - ring))
            fill_c = mix_hex(bg, pal.primary, 0.12 + 0.025 * (18 - ring)) if ring % 3 == 0 else None
            layer.add_path(
                catmull_rom_to_cubic(pts, closed=True, tension=0.55),
                Style(fill=fill_c, stroke=col, stroke_width=8.5 if major else 4.0),
            )
    return scene


# 3. Luxury Banknote Guilloché Wave Mesh
def build_guilloche_ribbon_field(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "guilloche_ribbon_field", "ab_03_guilloche_ribbon_field", "Luxury Banknote Guilloché Wave Mesh")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Guilloche Mesh", clip_id=clip_id)

    # Flowing interwoven harmonic ribbon curves across the full canvas
    for i in range(28):
        t = i / 27.0
        pts = []
        for s in range(32):
            u = s / 31.0
            x = -40.0 + (w + 80.0) * u
            env = math.sin(u * math.pi)
            y = (
                h * 0.5
                + (t - 0.5) * 1400.0 * (0.35 + 0.65 * math.cos(u * math.pi * 1.5))
                + 380.0 * math.sin(u * math.pi * 3.0 + t * 2.8) * (0.4 + 0.6 * env)
                + 160.0 * math.cos(u * math.pi * 5.0 - t * 3.4)
            )
            pts.append((x, y))
        col = mix_hex(pal.secondary, pal.highlight, 0.5 + 0.5 * math.sin(t * math.pi))
        layer.add_path(catmull_rom_to_cubic(pts, False, 0.55), Style(stroke=col, stroke_width=8.5 if i % 4 != 0 else 13.0))

    # Central guilloché rosette focal watermark
    for k, (br, sr, pd, col) in enumerate(((520, 65, 110, pal.primary), (440, 55, 95, pal.accent), (360, 45, 78, pal.highlight))):
        layer.add_path(guilloche_epitrochoid(w * 0.5, h * 0.5, br, sr, pd, samples=260, rotations=1, phase_deg=k * 12), Style(stroke=col, stroke_width=8.5))
    return scene


# 4. Isometric 3D Faceted Prism Cascade
def build_isometric_prism_cascade(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "isometric_prism_cascade", "ab_04_isometric_prism_cascade", "Isometric 3D Faceted Prism Landscape")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Isometric Prisms", clip_id=clip_id)

    scale = 190.0
    ox, oy = w * 0.5, h * 0.44
    top_col = pal.highlight
    left_col = pal.secondary
    right_col = pal.primary
    edge_col = mix_hex(pal.primary, pal.highlight, 0.35)

    for u in range(-10, 11):
        for v in range(-10, 11):
            dist = math.hypot(u - 0.5, v - 0.5)
            z = 1.6 + 2.2 * math.cos(dist * 0.65) + 0.9 * math.sin(u * 0.7 - v * 0.5)
            z = max(0.3, z)
            # Top face
            p0 = iso_project(u, v, z, ox, oy, scale)
            p1 = iso_project(u + 1, v, z, ox, oy, scale)
            p2 = iso_project(u + 1, v + 1, z, ox, oy, scale)
            p3 = iso_project(u, v + 1, z, ox, oy, scale)
            # Bottom corners
            b1 = iso_project(u + 1, v, 0, ox, oy, scale)
            b2 = iso_project(u + 1, v + 1, 0, ox, oy, scale)
            b3 = iso_project(u, v + 1, 0, ox, oy, scale)

            t_shade = min(1.0, z / 4.2)
            c_top = mix_hex(pal.accent, top_col, t_shade)
            c_left = mix_hex(pal.primary, left_col, t_shade)
            c_right = mix_hex(bg, right_col, 0.4 + 0.5 * t_shade)

            layer.add_polygon([p0, p1, p2, p3], Style(fill=c_top, stroke=edge_col, stroke_width=2.5, stroke_linejoin="round"))
            layer.add_polygon([p3, p2, b2, b3], Style(fill=c_left, stroke=edge_col, stroke_width=2.5, stroke_linejoin="round"))
            layer.add_polygon([p1, p2, b2, b1], Style(fill=c_right, stroke=edge_col, stroke_width=2.5, stroke_linejoin="round"))
    return scene


# 5. Op-Art Logarithmic Radial Vortex
def build_optical_vortex_spiral(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "optical_vortex_spiral", "ab_05_optical_vortex_spiral", "Optical Art Logarithmic Geometric Vortex")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    layer = scene.add_layer("Optical Vortex", clip_id=clip_id)

    r = 2500.0
    angle = 0.0
    for i in range(44):
        pts = regular_polygon_points(cx, cy, r, 6, rotation_deg=angle)
        fill_c = pal.surface if i % 2 == 0 else pal.primary
        if i > 32:
            fill_c = pal.accent if i % 2 == 0 else bg
        layer.add_polygon(pts, Style(fill=fill_c, stroke=pal.highlight if i % 4 == 0 else bg, stroke_width=5.0))
        r *= 0.915
        angle += 6.5
    return scene


# 6. Organic Mid-Century Abstract Composition
def build_organic_botanical_flow(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "organic_botanical_flow", "ab_06_organic_botanical_flow", "Organic Mid-Century Abstract Composition")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Organic Shapes", clip_id=clip_id)

    # Large sweeping organic blobs + architectural linework
    blobs = [
        (w * 0.22, h * 0.78, 980, 720, pal.secondary, 0.2),
        (w * 0.78, h * 0.26, 920, 680, pal.accent, 1.4),
        (w * 0.56, h * 0.64, 780, 620, pal.highlight, 2.3),
        (w * 0.30, h * 0.32, 620, 520, pal.primary, 0.9),
    ]
    for bx, by, rx, ry, col, ph in blobs:
        pts = []
        for k in range(14):
            a = 2.0 * math.pi * k / 14.0
            m = 1.0 + 0.18 * math.sin(2 * a + ph) + 0.10 * math.cos(3 * a - ph)
            pts.append((bx + rx * m * math.cos(a), by + ry * m * math.sin(a)))
        layer.add_path(catmull_rom_to_cubic(pts, closed=True, tension=0.6), Style(fill=col))

    # Crisp editorial minimalist arches & botanical stems
    for dx in (-260, 0, 260):
        layer.add_path(annular_sector_commands(w * 0.5 + dx, h * 0.52, 540, 526, 180, 360), Style(fill=pal.ink))
    layer.add_circle(w * 0.5, h * 0.52, 165, Style(fill=pal.surface, stroke=pal.ink, stroke_width=10.0))
    layer.add_line(w * 0.12, h * 0.52, w * 0.88, h * 0.52, Style(stroke=pal.ink, stroke_width=6.0))
    return scene


# 7. Warm Sunset Radial Sunburst & Canyon Terraces
def build_radial_sunburst_horizon(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "radial_sunburst_horizon", "ab_07_radial_sunburst_horizon", "Radial Sunburst & Stepped Horizon Terraces")
    w, h = scene.width, scene.height
    cx, cy = w * 0.5, h * 0.44
    layer = scene.add_layer("Sunburst Horizon", clip_id=clip_id)

    # 24 Alternating radial sunburst rays
    for i in range(24):
        a0 = i * 15.0
        a1 = a0 + 7.5
        col = mix_hex(bg, pal.primary, 0.35 if i % 2 == 0 else 0.15)
        layer.add_path(annular_sector_commands(cx, cy, 2600, 0, a0, a1), Style(fill=col))

    # Radiant multi-ring solar disc
    for r, col in ((680, pal.primary), (530, pal.secondary), (390, pal.accent), (260, pal.highlight)):
        layer.add_circle(cx, cy, r, Style(fill=col))

    # 5 Stepped desert/canyon silhouette terraces across lower half
    ramp = pal.ramp
    for li in range(5):
        base_y = h * (0.54 + li * 0.095)
        pts = [(w * i / 12.0, base_y + (130 - li * 16) * math.sin(i * 0.85 + li * 1.4) + 55 * math.cos(i * 1.7)) for i in range(13)]
        layer.add_path(closed_wave_band(pts, h + 40, tension=0.52), Style(fill=ramp[max(0, 4 - li)]))
    return scene


# 8. Mathematical Lissajous & Parametric Line Art
def build_harmonic_lissajous_weave(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "harmonic_lissajous_weave", "ab_08_harmonic_lissajous_weave", "Harmonic Lissajous Parametric Line Art")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    layer = scene.add_layer("Parametric Curves", clip_id=clip_id)

    # 18 phase-shifted 3:2 & 4:3 Lissajous ribbon families
    for k in range(18):
        t = k / 17.0
        delta = t * math.pi * 0.65
        pts = []
        for i in range(160):
            ang = 2.0 * math.pi * i / 160.0
            x = cx + (1520 - k * 28) * math.sin(3.0 * ang + delta)
            y = cy + (1120 - k * 18) * math.sin(2.0 * ang)
            pts.append((x, y))
        col = mix_hex(pal.secondary, pal.primary, t) if k < 12 else mix_hex(pal.primary, pal.accent, (k - 12) / 5.0)
        layer.add_path(catmull_rom_to_cubic(pts, closed=True, tension=0.5), Style(stroke=col, stroke_width=10.5 if k % 3 == 0 else 8.0))
    return scene


# 9. Premium Minimalist Architectural Arches
def build_minimal_architectural_arches(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "minimal_architectural_arches", "ab_09_minimal_architectural_arches", "Minimalist Architectural Vaults & Arches")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Architectural Vaults", clip_id=clip_id)

    # Recessed colonnade of 5 layered monumental arches with directional shadow planes
    arch_specs = [
        (w * 0.16, 1180, pal.muted),
        (w * 0.84, 1180, pal.muted),
        (w * 0.32, 1340, pal.secondary),
        (w * 0.68, 1340, pal.secondary),
        (w * 0.50, 1520, pal.primary),
    ]
    for ax, arch_h, col in arch_specs:
        aw = arch_h * 0.68
        r = aw / 2.0
        top_y = h - arch_h
        # Shadow offset arch
        layer.add_rect(ax - r + 48, top_y + r, aw, arch_h - r + 40, Style(fill=mix_hex(bg, pal.ink, 0.16)))
        layer.add_circle(ax + 48, top_y + r, r, Style(fill=mix_hex(bg, pal.ink, 0.16)))
        # Main solid arch
        layer.add_rect(ax - r, top_y + r, aw, arch_h - r + 40, Style(fill=col))
        layer.add_circle(ax, top_y + r, r, Style(fill=col))
        # Inner recessed doorway
        ir = r * 0.62
        layer.add_rect(ax - ir, top_y + r + 80, ir * 2, arch_h - r, Style(fill=bg))
        layer.add_circle(ax, top_y + r + 80, ir, Style(fill=bg))

    # Floating minimalist solar sphere in central vault
    layer.add_circle(w * 0.5, h * 0.42, 190, Style(fill=pal.highlight))
    return scene


# 10. Modern Corporate Diagonal Flow Ribbons
def build_corporate_mesh_ribbons(controls: DesignControls) -> Scene:
    scene, pal, bg, clip_id = _make_scene(controls, "corporate_mesh_ribbons", "ab_10_corporate_mesh_ribbons", "Modern Corporate Diagonal Flow Ribbons")
    w, h = scene.width, scene.height
    layer = scene.add_layer("Corporate Ribbons", clip_id=clip_id)

    # Sweeping diagonal overlapping Bézier ribbons from bottom-left to top-right
    cols = [pal.primary, pal.secondary, pal.accent, pal.highlight, mix_hex(pal.secondary, pal.accent, 0.5)]
    for i in range(6):
        offset = (i - 2.5) * 260.0
        pts_top, pts_bot = [], []
        for s in range(12):
            u = s / 11.0
            x = -120.0 + (w + 240.0) * u
            diag = h * (0.95 - 0.85 * u) + offset
            wave = 140.0 * math.sin(u * math.pi * 2.2 + i * 0.7)
            pts_top.append((x, diag + wave))
            pts_bot.append((x, diag + wave + 150.0 + 40.0 * math.cos(u * math.pi * 2.0)))
        col = cols[i % len(cols)]
        layer.add_path(quadratic_wave_ribbon(pts_top, pts_bot, tension=0.6), Style(fill=col))
        layer.add_path(catmull_rom_to_cubic(pts_top, False, 0.6), Style(stroke=pal.surface, stroke_width=6.0))

    # Subtle geometric accent nodes along upper negative space
    for nx, ny, r in ((620, 460, 88), (820, 320, 44), (3360, 2440, 110), (3140, 2600, 52)):
        layer.add_circle(nx, ny, r, Style(stroke=pal.secondary, stroke_width=6.0))
        layer.add_circle(nx, ny, r * 0.35, Style(fill=pal.accent))
    return scene


PRESETS = {
    "waves": {"builder": build_layered_bezier_waves, "title": "Layered Bézier Ocean Waves — Atmospheric Horizon", "default_palette": "ocean_blue", "default_width": 4000, "default_height": 3000, "description": "7-layer C1 cubic Bézier atmospheric ocean waves with solar focal disc."},
    "topographic_contours": {"builder": build_topographic_contours, "title": "Topographic Elevation Contour Field", "default_palette": "emerald_cream", "default_width": 4000, "default_height": 3000, "description": "Organic multi-peak closed elevation contour lines and shaded strata."},
    "guilloche_ribbon_field": {"builder": build_guilloche_ribbon_field, "title": "Luxury Banknote Guilloché Wave Mesh", "default_palette": "luxury_black_gold", "default_width": 4000, "default_height": 3000, "description": "Interwoven harmonic guilloché ribbons and central epitrochoid rosette."},
    "isometric_prism_cascade": {"builder": build_isometric_prism_cascade, "title": "Isometric 3D Faceted Prism Landscape", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "True 30-degree isometric 3D stepped prism field with directional shading."},
    "optical_vortex_spiral": {"builder": build_optical_vortex_spiral, "title": "Optical Art Logarithmic Geometric Vortex", "default_palette": "monochrome", "default_width": 4000, "default_height": 3000, "description": "High-contrast Op-Art rotating logarithmic hexagonal spiral tunnel."},
    "organic_botanical_flow": {"builder": build_organic_botanical_flow, "title": "Organic Mid-Century Abstract Composition", "default_palette": "pastel_minimal", "default_width": 4000, "default_height": 3000, "description": "Asymmetric mid-century organic Bézier forms with minimalist linework."},
    "radial_sunburst_horizon": {"builder": build_radial_sunburst_horizon, "title": "Radial Sunburst & Stepped Horizon Terraces", "default_palette": "warm_sunset", "default_width": 4000, "default_height": 3000, "description": "24-ray geometric sunburst over layered canyon horizon terraces."},
    "harmonic_lissajous_weave": {"builder": build_harmonic_lissajous_weave, "title": "Harmonic Lissajous Parametric Line Art", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Phase-shifted 3:2 parametric Lissajous curve ribbon sculptures."},
    "minimal_architectural_arches": {"builder": build_minimal_architectural_arches, "title": "Minimalist Architectural Vaults & Arches", "default_palette": "earth_tones", "default_width": 4000, "default_height": 3000, "description": "Editorial minimalist colonnade of layered arches and warm solar sphere."},
    "corporate_mesh_ribbons": {"builder": build_corporate_mesh_ribbons, "title": "Modern Corporate Diagonal Flow Ribbons", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "Crisp diagonal overlapping Bézier corporate presentation background."},
}
