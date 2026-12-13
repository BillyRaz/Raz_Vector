"""Volume 02 Collection G — Traditional Textile Motifs (10 complete designs)."""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    draw_ajrak_star,
    draw_floral_rosette,
    draw_lotus,
    draw_ornamental_scroll,
    draw_ornate_paisley,
    draw_phulkari_diamond,
    ogee_arch_commands,
    paisley_commands,
)
from geometry.primitives import diamond_points, petal_commands, star_polygon_points
from geometry.symmetry import place_seamless_motif


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str, seamless: bool = False) -> Scene:
    controls.seamless = seamless
    return Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="vol2_traditional_textiles",
        preset=preset,
        seamless=seamless,
        metadata={"volume": "Vol. 02", "category": "Traditional Textile Motifs"},
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_traditional_textiles",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )


def build_heritage_paisley_seamless(controls: DesignControls) -> Scene:
    """Sample G01: Heritage South Asian / Persian Inspired Jewel-Tone Paisley Seamless Fabric (3000x3000)."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    bg = "#1A1228"  # deep royal indigo
    crimson = "#B8293D"
    terracotta = "#D96B38"
    gold = "#E3B857"
    teal = "#1F7A7A"
    cream = "#F7EBD2"

    scene = _scene(controls, "heritage_paisley_seamless", "v2_tt_01_heritage_paisley_seamless", "Heritage Jewel-Tone Paisley — Seamless Textile", bg, seamless=True)
    clip_id = scene.add_clip_rect("clip_tile_bounds", 0, 0, size, size)
    cells = 2
    cw = size / cells

    layer = scene.add_layer("Paisley Fabric Repeat", clip_id=clip_id)

    def _draw_paisley(g: Group, px: float, py: float, flip: bool) -> None:
        g.add_path(paisley_commands(px, py, cw * 0.34, flip_x=flip), Style(fill=crimson, stroke=gold, stroke_width=10.0))
        g.add_path(paisley_commands(px, py + 24, cw * 0.24, flip_x=flip), Style(fill=teal, stroke=cream, stroke_width=6.0))
        g.add_path(paisley_commands(px, py + 42, cw * 0.14, flip_x=flip), Style(fill=terracotta, stroke=gold, stroke_width=5.0))
        draw_floral_rosette(g, px + (-16 if flip else 16), py + 90, cw * 0.09, 6, Style(fill=gold), Style(fill=cream), Style(fill=bg))

    def _draw_blossom(g: Group, px: float, py: float) -> None:
        draw_floral_rosette(g, px, py, cw * 0.14, 8, Style(fill=gold, stroke=bg, stroke_width=4.0), Style(fill=crimson), Style(fill=cream))

    for r in range(cells):
        for c in range(cells):
            flip = ((r + c) % 2 == 1)
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.42, lambda g, x, y, fl=flip: _draw_paisley(g, x, y, fl))
            place_seamless_motif(layer, c * cw, r * cw, size, size, cw * 0.22, _draw_blossom)
            place_seamless_motif(layer, (c + 0.5) * cw, r * cw, size, size, 65, lambda g, x, y: g.add_polygon(diamond_points(x, y, 48, 48), Style(fill=teal, stroke=gold, stroke_width=6.0)))
            place_seamless_motif(layer, c * cw, (r + 0.5) * cw, size, size, 65, lambda g, x, y: g.add_polygon(diamond_points(x, y, 48, 48), Style(fill=terracotta, stroke=gold, stroke_width=6.0)))
    return scene


def build_ornamental_medallion_border(controls: DesignControls) -> Scene:
    """Sample G02: Traditional Woven Carpet Inspired Geometric & Floral Medallion Textile Border."""
    w, h = controls.width, controls.height
    cy = h / 2.0
    bg = "#F5EDE0"  # woven linen cream
    indigo = "#1B2A4A"
    madder = "#A82834"
    ochre = "#D49B38"
    forest = "#2B5948"

    scene = _scene(controls, "ornamental_medallion_border", "v2_tt_02_ornamental_medallion_border", "Traditional Woven Medallion Textile Border", bg)
    layer = scene.add_layer("Woven Textile Band")

    # Outer woven guard stripes
    layer.add_rect(120, cy - 680, w - 240, 1360, Style(fill=indigo, stroke=ochre, stroke_width=12.0), rx=18)
    layer.add_rect(160, cy - 580, w - 320, 1160, Style(fill=bg, stroke=madder, stroke_width=10.0), rx=12)
    layer.add_rect(190, cy - 460, w - 380, 920, Style(fill=madder, stroke=ochre, stroke_width=8.0))

    # Top & bottom geometric sawtooth/diamond trim strips
    for tx in range(240, w - 200, 140):
        layer.add_polygon(diamond_points(tx, cy - 520, 44, 44), Style(fill=forest, stroke=ochre, stroke_width=5.0))
        layer.add_polygon(diamond_points(tx, cy + 520, 44, 44), Style(fill=forest, stroke=ochre, stroke_width=5.0))

    # 3 Grand Symmetric Woven Medallions along the center band
    for mx in (960, 2000, 3040):
        layer.add_polygon(diamond_points(mx, cy, 420, 380), Style(fill=indigo, stroke=ochre, stroke_width=10.0))
        layer.add_polygon(diamond_points(mx, cy, 330, 295), Style(fill=bg, stroke=forest, stroke_width=8.0))
        draw_floral_rosette(layer, mx, cy, 220, 8, Style(fill=forest, stroke=ochre, stroke_width=5.0), Style(fill=ochre), Style(fill=madder))
        layer.add_polygon(star_polygon_points(mx, cy, 96, 40, 8), Style(fill=bg, stroke=indigo, stroke_width=4.0))

    # Interstitial diamond connectors
    for ix in (1480, 2520):
        layer.add_polygon(diamond_points(ix, cy, 130, 210), Style(fill=ochre, stroke=bg, stroke_width=6.0))
        layer.add_polygon(diamond_points(ix, cy, 62, 105), Style(fill=indigo))
    return scene


# --- 8 Additional Traditional Textile Production Designs (Total: 10) ---

def build_ajrak_star_tile_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "ajrak_star_tile_seamless", "VOL2-TT-003", "Sindhi Ajrak-Inspired Indigo Star — Seamless Textile", "#14213D", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("ajrak", clip_id=clip_id)
    madder, cream, ochre, deep = "#9E1F2A", "#F6EFE2", "#D9A441", "#0D1528"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(g, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 420, lambda grp, x, y: draw_ajrak_star(grp, x, y, 360, Style(fill=madder, stroke=cream, stroke_width=10), Style(fill=cream), Style(fill=deep)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 220, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 160, 160), Style(fill=ochre, stroke=cream, stroke_width=8)))
    return scene


def build_phulkari_diamond_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "phulkari_diamond_seamless", "VOL2-TT-004", "Phulkari-Inspired Stepped Diamond — Seamless Textile", "#6E1426", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("phulkari", clip_id=clip_id)
    saffron, emerald, magenta, cream = "#F2A922", "#1B6B52", "#C9245B", "#FAF1DC"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(g, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 420, lambda grp, x, y: draw_phulkari_diamond(grp, x, y, 390, 390, Style(fill=saffron, stroke=cream, stroke_width=8), Style(fill=emerald), Style(fill=magenta)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 240, lambda grp, x, y: draw_phulkari_diamond(grp, x, y, 220, 220, Style(fill=cream), Style(fill=magenta), Style(fill=saffron)))
    return scene


def build_ikat_flame_diamond_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "ikat_flame_diamond_seamless", "VOL2-TT-005", "Ikat-Inspired Stepped Flame Lozenge — Seamless Textile", "#F6EFE2", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("ikat", clip_id=clip_id)
    indigo, teal, rust, ochre = "#1A3358", "#1E7878", "#B83B2E", "#DDA13A"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(g, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 450, lambda grp, x, y: draw_phulkari_diamond(grp, x, y, 320, 440, Style(fill=indigo), Style(fill=teal), Style(fill=ochre)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 320, lambda grp, x, y: draw_phulkari_diamond(grp, x, y, 220, 300, Style(fill=rust), Style(fill=ochre), Style(fill=indigo)))
    return scene


def build_mughal_lotus_trellis_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "mughal_lotus_trellis_seamless", "VOL2-TT-006", "Mughal Floral Lotus Trellis — Seamless Textile", "#0F342C", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("trellis", clip_id=clip_id)
    gold, cream, rose, teal = "#E3BC60", "#FAF3E2", "#C9485B", "#1F6E66"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            def _unit(grp: Group, x: float, y: float) -> None:
                grp.add_polygon(diamond_points(x, y, 480, 480), Style(stroke=gold, stroke_width=10))
                draw_lotus(grp, x, y + 30, 420, 380, Style(fill=rose, stroke=gold, stroke_width=6), Style(fill=cream, stroke=gold, stroke_width=5), Style(fill=teal))
            place_seamless_motif(g, cx, cy, size, size, 490, _unit)
            place_seamless_motif(g, c * cw, r * cw, size, size, 180, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 120, 48, 8), Style(fill=gold)))
    return scene


def build_block_print_vine_border(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "block_print_vine_border", "VOL2-TT-007", "Jaipur Block-Print Inspired Lotus & Paisley Border", "#F9F2E4")
    g = scene.add_layer("border")
    indigo, rust, sage, ochre = "#1E3A5F", "#B53B2E", "#3B6B56", "#D69E3B"
    cy = h * 0.5
    for dy in (-620, -540, 540, 620):
        g.add_line(140, cy + dy, w - 140, cy + dy, Style(stroke=indigo, stroke_width=14))
    for i in range(6):
        ux = 480 + i * 610
        if i % 2 == 0:
            draw_ornate_paisley(g, ux, cy, 310, Style(fill=rust, stroke=indigo, stroke_width=10), Style(fill=ochre, stroke=indigo, stroke_width=6), Style(fill="#F9F2E4"))
        else:
            draw_lotus(g, ux, cy + 40, 460, 420, Style(fill=indigo, stroke=ochre, stroke_width=8), Style(fill=sage, stroke="#F9F2E4", stroke_width=6), Style(fill=rust))
    return scene


def build_suzani_sun_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "suzani_sun_medallion", "VOL2-TT-008", "Suzani-Inspired Embroidered Sunburst Medallion", "#F6EFE0")
    g = scene.add_layer("suzani")
    crim, indigo, ochre, teal = "#B82638", "#1A2E52", "#DF9D32", "#1D6B68"
    cx, cy = w * 0.5, h * 0.5
    for i in range(16):
        ang = i * 22.5
        st = Style(fill=crim if i % 2 == 0 else teal, stroke=indigo, stroke_width=6)
        g.add_path(petal_commands(cx, cy, 1120, 210, ang), st)
    g.add_circle(cx, cy, 720, Style(fill=indigo, stroke=ochre, stroke_width=14))
    for i in range(12):
        g.add_path(petal_commands(cx, cy, 620, 150, i * 30.0), Style(fill=ochre, stroke=indigo, stroke_width=5))
    g.add_circle(cx, cy, 320, Style(fill=crim, stroke="#F6EFE0", stroke_width=10))
    draw_floral_rosette(g, cx, cy, 240, 8, Style(fill="#F6EFE0"), Style(fill=ochre), Style(fill=indigo))
    return scene


def build_kashmiri_shawl_paisley_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "kashmiri_shawl_paisley_panel", "VOL2-TT-009", "Heritage Shawl Corner Ornate Paisley Panel", "#24131E")
    g = scene.add_layer("shawl")
    gold, crim, teal, cream = "#E4BC60", "#B5253B", "#1F7470", "#FAF1DC"
    g.add_rect(140, 140, w - 280, h - 280, Style(stroke=gold, stroke_width=12), rx=20)
    g.add_rect(190, 190, w - 380, h - 380, Style(stroke=cream, stroke_width=5), rx=14)
    draw_ornate_paisley(g, w * 0.50, h * 0.52, 740, Style(fill=crim, stroke=gold, stroke_width=12), Style(fill=teal, stroke=cream, stroke_width=7), Style(fill=gold))
    for side in (-1.0, 1.0):
        draw_ornate_paisley(g, w * 0.5 + side * 1080, h * 0.56, 440, Style(fill=teal, stroke=gold, stroke_width=10), Style(fill=crim, stroke=cream, stroke_width=6), Style(fill=gold), flip_x=(side < 0))
        draw_ornamental_scroll(g, w * 0.5 + side * 980, h * 0.24, 720, 260, Style(stroke=gold, stroke_width=11), flip_x=(side < 0))
    return scene


def build_geometric_kilim_stripe_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "geometric_kilim_stripe_seamless", "VOL2-TT-010", "Traditional Kilim Geometric Weave — Seamless Textile", "#F5ECE0", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("kilim", clip_id=clip_id)
    terracotta, navy, ochre, sage = "#B53E2A", "#1C2E4A", "#D99B36", "#2E6050"
    band_h = size / 4.0
    pad_y = band_h * 0.07
    for b in range(4):
        y0 = b * band_h + pad_y
        bgc = navy if b % 2 == 0 else terracotta
        g.add_rect(0, y0, size, band_h - 2 * pad_y, Style(fill=bgc))
        for c in range(4):
            cx = (c + 0.5) * (size / 4.0)
            cy = b * band_h + band_h * 0.50
            place_seamless_motif(g, cx, cy, size, size, 320, lambda grp, x, y, bb=b: draw_phulkari_diamond(grp, x, y, 260, 240, Style(fill=ochre if bb % 2 == 0 else "#F5ECE0"), Style(fill=sage), Style(fill=terracotta if bb % 2 == 0 else navy)))
    return scene


PRESETS = {
    "heritage_paisley_seamless": {"builder": build_heritage_paisley_seamless, "title": "Heritage Jewel-Tone Paisley — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless jewel-tone South Asian / Persian inspired paisley textile repeat."},
    "ornamental_medallion_border": {"builder": build_ornamental_medallion_border, "title": "Traditional Woven Medallion Textile Border", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Traditional woven-carpet inspired floral medallion and sawtooth border."},
    "ajrak_star_tile_seamless": {"builder": build_ajrak_star_tile_seamless, "title": "Sindhi Ajrak-Inspired Indigo Star — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless indigo, madder, and ivory 8-fold geometric star textile repeat."},
    "phulkari_diamond_seamless": {"builder": build_phulkari_diamond_seamless, "title": "Phulkari-Inspired Stepped Diamond — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless stepped geometric diamond textile inspired by Punjabi Phulkari."},
    "ikat_flame_diamond_seamless": {"builder": build_ikat_flame_diamond_seamless, "title": "Ikat-Inspired Stepped Flame Lozenge — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless stepped flame lozenge textile in indigo, teal, rust, and ochre."},
    "mughal_lotus_trellis_seamless": {"builder": build_mughal_lotus_trellis_seamless, "title": "Mughal Floral Lotus Trellis — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless royal emerald and gold lattice framing layered lotus blossoms."},
    "block_print_vine_border": {"builder": build_block_print_vine_border, "title": "Jaipur Block-Print Inspired Lotus & Paisley Border", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Horizontal block-print inspired border alternating ornate paisleys and lotus."},
    "suzani_sun_medallion": {"builder": build_suzani_sun_medallion, "title": "Suzani-Inspired Embroidered Sunburst Medallion", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Radiating circular sunburst floral medallion inspired by Central Asian Suzani."},
    "kashmiri_shawl_paisley_panel": {"builder": build_kashmiri_shawl_paisley_panel, "title": "Heritage Shawl Corner Ornate Paisley Panel", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Rich jewel-tone paisley and gold scrollwork ornamental shawl panel."},
    "geometric_kilim_stripe_seamless": {"builder": build_geometric_kilim_stripe_seamless, "title": "Traditional Kilim Geometric Weave — Seamless Textile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless banded flat-weave geometric diamond textile repeat."},
}
