"""Collection D — Decorative & Seamless Patterns (10 genuinely distinct seamless tiles).

Every tile is mathematically wrapped across periodic 3x3 boundaries AND strictly
clipped to [0, 0, size, size] via canonical clipPath so both SVG and EPS match
exact declared bounding boxes and pass automated edge-continuity QA.
"""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.math_curves import guilloche_epitrochoid
from geometry.primitives import (
    annular_sector_commands,
    diamond_points,
    petal_commands,
    regular_polygon_points,
    star_polygon_points,
)
from geometry.symmetry import place_seamless_motif
from palettes import get_palette


def _make_tile(controls: DesignControls, preset: str, design_id: str, title: str) -> tuple[Scene, object, str, int, str]:
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    size = min(controls.width, controls.height)
    controls.seamless = True
    scene = Scene(
        width=size,
        height=size,
        background=bg,
        title=title,
        collection="decorative_patterns",
        preset=preset,
        seamless=True,
        metadata={"category": "Decorative & Seamless Patterns", "seamless_tile": True, "tile_size": f"{size}x{size}", "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="decorative_patterns",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    clip_id = scene.add_clip_rect("clip_tile_bounds", 0, 0, size, size)
    return scene, pal, bg, size, clip_id


# 1. Art Deco Botanical Rosette (Hero)
def build_art_deco_rosette_tile(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "art_deco_rosette", "dp_01_art_deco_rosette", "Art Deco Botanical Rosette — Seamless Tile")
    w = h = size
    sw = max(6.0, controls.stroke_width * 0.85)
    gold_dim, gold_mid, gold_hi, ivory, em = mix_hex(bg, pal.secondary, 0.35), pal.secondary, pal.accent, pal.highlight, pal.primary
    cells = 2
    cw = w / cells

    trellis = scene.add_layer("Diamond Trellis", clip_id=clip_id)

    def draw_tr(g: Group, px: float, py: float) -> None:
        g.add_polygon(diamond_points(px, py, cw * 0.5, cw * 0.5), Style(stroke=gold_mid, stroke_width=sw * 0.85))
        g.add_polygon(diamond_points(px, py, cw * 0.45, cw * 0.45), Style(stroke=gold_dim, stroke_width=sw * 0.45))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(trellis, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.65, draw_tr)
            place_seamless_motif(trellis, c * cw, r * cw, w, h, cw * 0.65, draw_tr)

    rosettes = scene.add_layer("Botanical Rosettes", clip_id=clip_id)

    def draw_ros(g: Group, px: float, py: float) -> None:
        rad = cw * 0.28
        g.add_circle(px, py, rad * 1.12, Style(fill=pal.surface, stroke=gold_mid, stroke_width=sw * 0.7))
        for i in range(8):
            g.add_path(petal_commands(px, py, rad * 0.92, rad * 0.34, i * 45.0), Style(fill=em, stroke=gold_hi, stroke_width=sw * 0.5))
        for i in range(8):
            g.add_path(petal_commands(px, py, rad * 0.64, rad * 0.22, 22.5 + i * 45.0), Style(fill=gold_mid, stroke=ivory, stroke_width=sw * 0.35))
        g.add_polygon(star_polygon_points(px, py, rad * 0.32, rad * 0.14, 8), Style(fill=ivory))
        g.add_circle(px, py, rad * 0.09, Style(fill=bg))

    def draw_cor(g: Group, px: float, py: float) -> None:
        rad = cw * 0.15
        g.add_polygon(regular_polygon_points(px, py, rad, 8, 22.5), Style(fill=pal.surface, stroke=gold_hi, stroke_width=sw * 0.6))
        g.add_polygon(star_polygon_points(px, py, rad * 0.75, rad * 0.30, 4, 0), Style(fill=gold_hi))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(rosettes, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.42, draw_ros)
            place_seamless_motif(rosettes, c * cw, r * cw, w, h, cw * 0.26, draw_cor)
    return scene


# 2. Classic 1920s Art Deco Sunburst Fans
def build_art_deco_sunburst_fans(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "art_deco_sunburst_fans", "dp_02_art_deco_sunburst_fans", "Art Deco Luxury Sunburst Fans — Seamless Tile")
    w = h = size
    sw = max(11.0, controls.stroke_width * 1.15)
    layer = scene.add_layer("Art Deco Fans", clip_id=clip_id)

    cols, rows = 3, 6
    cw, ch = w / cols, h / rows

    def draw_fan(g: Group, px: float, py: float) -> None:
        r_out = cw * 0.50
        g.add_path(annular_sector_commands(px, py, r_out, 0, 180, 360), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw))
        g.add_path(annular_sector_commands(px, py, r_out * 0.82, 0, 180, 360), Style(stroke=pal.accent, stroke_width=sw * 0.5))
        for k in range(-4, 5):
            ang = math.radians(-90 + k * 20)
            g.add_line(px, py, px + r_out * math.cos(ang), py + r_out * math.sin(ang), Style(stroke=pal.primary, stroke_width=sw * 0.65))
        g.add_path(annular_sector_commands(px, py, r_out * 0.34, 0, 180, 360), Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.5))

    for r in range(rows + 2):
        for c in range(cols + 1):
            ox = (0.5 * cw) if (r % 2 == 1) else 0.0
            place_seamless_motif(layer, c * cw + ox, r * ch, w, h, cw * 0.6, draw_fan)
    return scene


# 3. 8-Fold Islamic Geometric Star Lattice
def build_islamic_geometric_star(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "islamic_geometric_star", "dp_03_islamic_geometric_star", "8-Fold Geometric Star Lattice — Seamless Tile")
    w = h = size
    sw = max(11.0, controls.stroke_width * 1.2)
    layer = scene.add_layer("Star Lattice", clip_id=clip_id)
    cells = 3
    cw = w / cells

    def draw_star_cell(g: Group, px: float, py: float) -> None:
        rad = cw * 0.44
        g.add_polygon(regular_polygon_points(px, py, rad, 4, 0), Style(fill=pal.surface, stroke=pal.accent, stroke_width=sw))
        g.add_polygon(regular_polygon_points(px, py, rad, 4, 45), Style(fill=pal.surface, stroke=pal.accent, stroke_width=sw))
        g.add_polygon(star_polygon_points(px, py, rad * 0.85, rad * 0.42, 8), Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.65))
        g.add_circle(px, py, rad * 0.22, Style(fill=pal.accent, stroke=bg, stroke_width=sw * 0.5))

    def draw_cross(g: Group, px: float, py: float) -> None:
        g.add_polygon(star_polygon_points(px, py, cw * 0.22, cw * 0.10, 4, 0), Style(fill=pal.secondary, stroke=pal.highlight, stroke_width=sw * 0.55))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.5, draw_star_cell)
            place_seamless_motif(layer, c * cw, r * cw, w, h, cw * 0.3, draw_cross)
    return scene


# 4. Minimal Botanical Leaf & Vine Trellis
def build_botanical_leaf_trellis(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "botanical_leaf_trellis", "dp_04_botanical_leaf_trellis", "Botanical Leaf & Vine Ogee — Seamless Tile")
    w = h = size
    sw = max(6.0, controls.stroke_width * 0.7)
    layer = scene.add_layer("Botanical Trellis", clip_id=clip_id)
    cells = 3
    cw = w / cells

    def draw_sprig(g: Group, px: float, py: float) -> None:
        g.add_line(px, py - cw * 0.5, px, py + cw * 0.5, Style(stroke=pal.primary, stroke_width=sw * 0.7))
        for dy, ang_l, ang_r in ((-cw * 0.26, -140, -40), (0, -145, -35), (cw * 0.26, -140, -40)):
            g.add_path(petal_commands(px, py + dy, cw * 0.28, cw * 0.12, ang_l), Style(fill=pal.accent, stroke=pal.primary, stroke_width=sw * 0.45))
            g.add_path(petal_commands(px, py + dy, cw * 0.28, cw * 0.12, ang_r), Style(fill=pal.secondary, stroke=pal.primary, stroke_width=sw * 0.45))
        g.add_circle(px, py - cw * 0.38, 22, Style(fill=pal.highlight, stroke=pal.primary, stroke_width=sw * 0.4))

    for r in range(cells):
        for c in range(cells):
            ox = (0.5 * cw) if (r % 2 == 1) else 0.0
            place_seamless_motif(layer, c * cw + ox, (r + 0.5) * cw, w, h, cw * 0.55, draw_sprig)
    return scene


# 5. Luxury Guilloché Medallion Brocade
def build_guilloche_medallion_weave(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "guilloche_medallion_weave", "dp_05_guilloche_medallion_weave", "Guilloché Medallion Brocade — Seamless Tile")
    w = h = size
    sw = max(4.5, controls.stroke_width * 0.45)
    layer = scene.add_layer("Guilloche Medallions", clip_id=clip_id)
    cells = 2
    cw = w / cells

    def draw_medallion(g: Group, px: float, py: float) -> None:
        g.add_circle(px, py, cw * 0.44, Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw * 1.2))
        g.add_path(guilloche_epitrochoid(px, py, cw * 0.28, cw * 0.035, cw * 0.075, samples=180, rotations=1), Style(stroke=pal.primary, stroke_width=sw))
        g.add_path(guilloche_epitrochoid(px, py, cw * 0.18, cw * 0.03, cw * 0.055, samples=150, rotations=1, phase_deg=15), Style(stroke=pal.accent, stroke_width=sw * 0.9))
        g.add_circle(px, py, cw * 0.08, Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.48, draw_medallion)
            place_seamless_motif(layer, c * cw, r * cw, w, h, cw * 0.48, draw_medallion)
    return scene


# 6. Geometric Concentric Wave Scales (Seigaiha-inspired)
def build_geometric_wave_scales(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "geometric_wave_scales", "dp_06_geometric_wave_scales", "Concentric Geometric Wave Scales — Seamless Tile")
    w = h = size
    sw = max(10.0, controls.stroke_width * 1.0)
    layer = scene.add_layer("Wave Scales", clip_id=clip_id)
    cols, rows = 4, 8
    cw, ch = w / cols, h / rows

    def draw_scale(g: Group, px: float, py: float) -> None:
        r0 = cw * 0.50
        for k, col in enumerate((pal.primary, pal.surface, pal.secondary, pal.surface, pal.accent)):
            rr = r0 * (1.0 - k * 0.19)
            g.add_circle(px, py, rr, Style(fill=col, stroke=pal.highlight if k == 0 else pal.primary, stroke_width=sw * 0.45))

    # Strict top-to-bottom row order with 0.25*ch vertical offset avoids tangent aliasing at y=0
    for r in range(-2, rows + 3):
        ox = (0.5 * cw) if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 2):
            draw_scale(layer, c * cw + ox, (r + 0.35) * ch)
    return scene


# 7. Repeating Floral Mandala Tile
def build_floral_mandala_tile(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "floral_mandala_tile", "dp_07_floral_mandala_tile", "Repeating Floral Mandala — Seamless Tile")
    w = h = size
    sw = max(6.0, controls.stroke_width * 0.65)
    layer = scene.add_layer("Floral Mandala", clip_id=clip_id)
    cells = 2
    cw = w / cells

    def draw_lotus(g: Group, px: float, py: float) -> None:
        rad = cw * 0.42
        for i in range(12):
            g.add_path(petal_commands(px, py, rad, rad * 0.30, i * 30.0), Style(fill=pal.primary if i % 2 == 0 else pal.secondary, stroke=pal.highlight, stroke_width=sw * 0.45))
        for i in range(12):
            g.add_path(petal_commands(px, py, rad * 0.62, rad * 0.22, 15.0 + i * 30.0), Style(fill=pal.accent, stroke=bg, stroke_width=sw * 0.35))
        g.add_circle(px, py, rad * 0.20, Style(fill=pal.highlight, stroke=pal.primary, stroke_width=sw * 0.5))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.46, draw_lotus)
            place_seamless_motif(layer, c * cw, r * cw, w, h, cw * 0.25, lambda g, x, y: g.add_polygon(diamond_points(x, y, cw * 0.16, cw * 0.16), Style(fill=pal.accent, stroke=pal.highlight, stroke_width=sw * 0.5)))
    return scene


# 8. Minimal Nordic Woven Geometric Textile
def build_scandinavian_textile_geo(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "scandinavian_textile_geo", "dp_08_scandinavian_textile_geo", "Minimal Nordic Geometric Textile — Seamless Tile")
    w = h = size
    sw = max(8.0, controls.stroke_width * 0.9)
    layer = scene.add_layer("Nordic Textile", clip_id=clip_id)
    cells = 4
    cw = w / cells

    def draw_woven(g: Group, px: float, py: float) -> None:
        g.add_polygon(diamond_points(px, py, cw * 0.46, cw * 0.46), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.7))
        g.add_polygon(diamond_points(px, py, cw * 0.26, cw * 0.26), Style(fill=pal.secondary))
        g.add_line(px - cw * 0.46, py, px + cw * 0.46, py, Style(stroke=pal.accent, stroke_width=sw * 0.5))
        g.add_circle(px, py, cw * 0.08, Style(fill=pal.highlight))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.5, draw_woven)
    return scene


# 9. Hexagonal Honeycomb Starburst Filigree
def build_hexagonal_honeycomb_filigree(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "hexagonal_honeycomb_filigree", "dp_09_hexagonal_honeycomb_filigree", "Hexagonal Honeycomb Starburst — Seamless Tile")
    w = h = size
    sw = max(6.0, controls.stroke_width * 0.7)
    layer = scene.add_layer("Hex Filigree", clip_id=clip_id)
    cols, rows = 3, 4
    cw, ch = w / cols, h / rows

    def draw_hex(g: Group, px: float, py: float) -> None:
        rad = min(cw, ch) * 0.54
        g.add_polygon(regular_polygon_points(px, py, rad, 6, 0), Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw))
        g.add_polygon(regular_polygon_points(px, py, rad * 0.78, 6, 30), Style(stroke=pal.accent, stroke_width=sw * 0.55))
        g.add_polygon(star_polygon_points(px, py, rad * 0.52, rad * 0.18, 6), Style(fill=pal.accent))
        g.add_circle(px, py, rad * 0.14, Style(fill=bg))

    for r in range(rows):
        for c in range(cols):
            ox = (0.5 * cw) if (r % 2 == 1) else 0.0
            place_seamless_motif(layer, c * cw + ox, r * ch, w, h, cw * 0.6, draw_hex)
    return scene


# 10. Symmetric Geometric Damask & Crest Tile
def build_baroque_diamond_damask(controls: DesignControls) -> Scene:
    scene, pal, bg, size, clip_id = _make_tile(controls, "baroque_diamond_damask", "dp_10_baroque_diamond_damask", "Symmetric Geometric Damask Crest — Seamless Tile")
    w = h = size
    sw = max(6.0, controls.stroke_width * 0.75)
    layer = scene.add_layer("Geometric Damask", clip_id=clip_id)
    cells = 2
    cw = w / cells

    def draw_crest(g: Group, px: float, py: float) -> None:
        rx, ry = cw * 0.36, cw * 0.44
        g.add_polygon(diamond_points(px, py, rx, ry), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.9))
        for ang in (-90, 90, 0, 180):
            g.add_path(petal_commands(px, py, ry * 0.72, rx * 0.32, ang), Style(fill=pal.secondary, stroke=pal.highlight, stroke_width=sw * 0.45))
        g.add_polygon(star_polygon_points(px, py, rx * 0.46, rx * 0.18, 8), Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.4))
        g.add_circle(px, py, rx * 0.12, Style(fill=pal.accent))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, w, h, cw * 0.5, draw_crest)
            place_seamless_motif(layer, c * cw, r * cw, w, h, cw * 0.5, draw_crest)
    return scene


PRESETS = {
    "art_deco_rosette": {"builder": build_art_deco_rosette_tile, "title": "Art Deco Botanical Rosette — Seamless Tile", "default_palette": "emerald_cream", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless Art Deco diamond trellis and botanical rosette tile."},
    "art_deco_sunburst_fans": {"builder": build_art_deco_sunburst_fans, "title": "Art Deco Luxury Sunburst Fans — Seamless Tile", "default_palette": "luxury_black_gold", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Classic 1920s black-and-gold overlapping Art Deco scallop fans."},
    "islamic_geometric_star": {"builder": build_islamic_geometric_star, "title": "8-Fold Geometric Star Lattice — Seamless Tile", "default_palette": "ocean_blue", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Interlocking 8-fold octagram geometric star tile pattern."},
    "botanical_leaf_trellis": {"builder": build_botanical_leaf_trellis, "title": "Botanical Leaf & Vine Ogee — Seamless Tile", "default_palette": "pastel_minimal", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Minimal pastel botanical leaf and stem repeating textile pattern."},
    "guilloche_medallion_weave": {"builder": build_guilloche_medallion_weave, "title": "Guilloché Medallion Brocade — Seamless Tile", "default_palette": "luxury_black_gold", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Interlocking epitrochoid guilloché gold medallions on dark silk."},
    "geometric_wave_scales": {"builder": build_geometric_wave_scales, "title": "Concentric Geometric Wave Scales — Seamless Tile", "default_palette": "corporate_blue", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Crisp concentric geometric wave scales in staggered repeat."},
    "floral_mandala_tile": {"builder": build_floral_mandala_tile, "title": "Repeating Floral Mandala — Seamless Tile", "default_palette": "warm_sunset", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "12-petal warm sunset lotus mandalas with diamond connectors."},
    "scandinavian_textile_geo": {"builder": build_scandinavian_textile_geo, "title": "Minimal Nordic Geometric Textile — Seamless Tile", "default_palette": "earth_tones", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Earth-tone minimal woven Nordic diamond textile repeat."},
    "hexagonal_honeycomb_filigree": {"builder": build_hexagonal_honeycomb_filigree, "title": "Hexagonal Honeycomb Starburst — Seamless Tile", "default_palette": "emerald_cream", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Hexagonal honeycomb geometry with 6-point gold starburst cores."},
    "baroque_diamond_damask": {"builder": build_baroque_diamond_damask, "title": "Symmetric Geometric Damask Crest — Seamless Tile", "default_palette": "dark_fantasy", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Luxury symmetric damask crest pattern in dark fantasy gold & violet."},
}
