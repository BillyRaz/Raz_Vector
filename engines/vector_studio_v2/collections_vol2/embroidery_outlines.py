"""Volume 02 Collection B — Embroidery Outline Designs (20 complete designs).

Clean pure black-and-white vector outlines suitable as hand-embroidery tracing and
design references (printable A4 & US Letter PDFs included; NOT machine-ready stitch files).
"""

from __future__ import annotations

import math

from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    cusped_arch_commands,
    draw_ajrak_star,
    draw_botanical_sprig,
    draw_butterfly,
    draw_eucalyptus_sprig,
    draw_fern_frond,
    draw_floral_rosette,
    draw_lily,
    draw_lotus,
    draw_ornamental_scroll,
    draw_ornate_paisley,
    draw_peony,
    draw_phulkari_diamond,
    draw_rose,
    paisley_commands,
)
from geometry.curves import arc_to_cubic
from geometry.primitives import diamond_points, petal_commands


def _scene(controls: DesignControls, preset: str, did: str, title: str) -> Scene:
    return Scene(
        width=controls.width,
        height=controls.height,
        background="#FFFFFF",
        title=title,
        collection="vol2_embroidery_outlines",
        preset=preset,
        seamless=False,
        metadata={
            "volume": "Vol. 02",
            "category": "Embroidery Outline Designs",
            "usage_note": "Clean B&W vector tracing reference (not a machine-digitized DST/PES stitch file).",
        },
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_embroidery_outlines",
            preset=preset,
            design_parameters=controls.to_dict(),
            eligibility_notes="Original B&W vector embroidery design reference (not a machine stitch file).",
        ),
    )


def build_floral_neckline_gala(controls: DesignControls) -> Scene:
    """Sample B01: Symmetrical South Asian / Pakistani Inspired Floral & Paisley Neckline (Gala) Outline."""
    w, h = controls.width, controls.height
    cx = w / 2.0
    ink = "#111111"
    st_main = Style(stroke=ink, stroke_width=10.0, stroke_linecap="round", stroke_linejoin="round")
    st_fine = Style(stroke=ink, stroke_width=6.0, stroke_linecap="round", stroke_linejoin="round")
    st_fill_w = Style(fill="#FFFFFF", stroke=ink, stroke_width=9.0, stroke_linejoin="round")
    st_dot = Style(fill=ink)

    scene = _scene(controls, "floral_neckline_gala", "v2_em_01_floral_neckline_gala", "Traditional Floral & Paisley Neckline (Gala) Embroidery Outline")

    # Layer 1: U-Neck Collar Opening & Scalloped Trim
    neck = scene.add_layer("Neckline Collar Frame")
    top_y = 260.0
    neck_rx, neck_ry = 520.0, 760.0
    # Inner & outer U-neck curves
    for rx, ry, st in ((neck_rx, neck_ry, st_main), (neck_rx + 78, neck_ry + 78, st_main), (neck_rx + 150, neck_ry + 150, st_fine)):
        neck.add_path(arc_to_cubic(cx, top_y, rx, ry, 0.0, 180.0, move_to=True), st)
    # Scalloped bead dots along outer collar curve
    for i in range(1, 24):
        ang = math.radians(180.0 * i / 24.0)
        bx = cx + (neck_rx + 114) * math.cos(ang)
        by = top_y + (neck_ry + 114) * math.sin(ang)
        neck.add_circle(bx, by, 14.0, st_fine)
        neck.add_circle(bx, by, 5.0, st_dot)

    # Layer 2: Central Vertical Placket & Pendant Medallion
    placket = scene.add_layer("Central Placket & Pendant")
    py0 = top_y + neck_ry + 150
    placket.add_rect(cx - 110, py0, 220, 1180, st_fill_w, rx=32)
    placket.add_rect(cx - 76, py0 + 36, 152, 1108, st_fine, rx=20)
    # 4 vertical floral rosettes down the placket
    for k in range(4):
        ry = py0 + 165 + k * 275
        draw_floral_rosette(placket, cx, ry, 62, 8, st_fill_w, st_fine, st_fill_w)
        if k < 3:
            placket.add_polygon(diamond_points(cx, ry + 138, 30, 42), st_fine)
            placket.add_circle(cx, ry + 138, 8, st_dot)

    # Ornate bottom pendant finial
    pend_y = py0 + 1310
    draw_floral_rosette(placket, cx, pend_y, 130, 10, st_fill_w, st_fine, st_fill_w)
    placket.add_path(petal_commands(cx, pend_y + 110, 160, 74, 90.0), st_fill_w)
    placket.add_path(petal_commands(cx, pend_y + 125, 105, 42, 90.0), st_fine)

    # Layer 3: Symmetrical Paired Paisley (Kairi) & Vine Flourishes (Left & Right)
    motifs = scene.add_layer("Symmetrical Paisley & Floral Flourishes")
    for side in (-1, 1):
        flip = side < 0
        # Upper shoulder paisley pair
        px1, py1 = cx + side * 860, 620.0
        motifs.add_path(paisley_commands(px1, py1, 210, flip_x=flip), st_fill_w)
        motifs.add_path(paisley_commands(px1, py1 + 15, 130, flip_x=flip), st_fine)
        draw_floral_rosette(motifs, px1 + side * 12, py1 + 48, 52, 6, st_fill_w, st_fine, st_dot)

        # Mid-chest sweeping botanical vine & paisley
        px2, py2 = cx + side * 590, 1380.0
        motifs.add_path(paisley_commands(px2, py2, 240, flip_x=not flip), st_fill_w)
        motifs.add_path(paisley_commands(px2, py2 + 16, 150, flip_x=not flip), st_fine)
        draw_floral_rosette(motifs, px2 - side * 10, py2 + 54, 62, 8, st_fill_w, st_fine, st_dot)

        # Graceful curved leaf sprigs framing neckline & placket
        draw_botanical_sprig(motifs, cx + side * 660, 320, cx + side * 1040, 1060, side * 140, 5, 95, st_main, st_fill_w)
        draw_botanical_sprig(motifs, cx + side * 125, 1980, cx + side * 580, 2460, side * 110, 4, 88, st_main, st_fill_w)
        draw_floral_rosette(motifs, cx + side * 340, 2140, 92, 8, st_fill_w, st_fine, st_fill_w)

    return scene


def build_bridal_paisley_border(controls: DesignControls) -> Scene:
    """Sample B02: Ornate Bridal Paisley & Botanical Cuff / Dupatta Border Outline."""
    w, h = controls.width, controls.height
    cy = h / 2.0
    ink = "#111111"
    st_main = Style(stroke=ink, stroke_width=10.0, stroke_linecap="round", stroke_linejoin="round")
    st_fine = Style(stroke=ink, stroke_width=6.0, stroke_linecap="round", stroke_linejoin="round")
    st_fill_w = Style(fill="#FFFFFF", stroke=ink, stroke_width=9.0, stroke_linejoin="round")
    st_dot = Style(fill=ink)

    scene = _scene(controls, "bridal_paisley_border", "v2_em_02_bridal_paisley_border", "Bridal Paisley & Botanical Lace Border Outline")
    layer = scene.add_layer("Embroidery Border Band")

    # Horizontal parallel border rails
    for dy, st in ((-560, st_main), (-490, st_fine), (490, st_fine), (560, st_main)):
        layer.add_line(160, cy + dy, w - 160, cy + dy, st)

    # Scalloped lace arches along top and bottom edges
    scallops = 18
    sw_step = (w - 320.0) / scallops
    for i in range(scallops):
        sx = 160.0 + (i + 0.5) * sw_step
        layer.add_path(arc_to_cubic(sx, cy - 560, sw_step * 0.5, 92, 180, 360, move_to=True), st_main)
        layer.add_circle(sx, cy - 595, 14, st_fine)
        layer.add_path(arc_to_cubic(sx, cy + 560, sw_step * 0.5, 92, 0, 180, move_to=True), st_main)
        layer.add_circle(sx, cy + 595, 14, st_fine)

    # Repeating central paisley + floral medallion rhythm (5 units across)
    units = 5
    u_step = (w - 440.0) / units
    for i in range(units):
        ux = 220.0 + (i + 0.5) * u_step
        flip = (i % 2 == 1)
        layer.add_path(paisley_commands(ux, cy, 290, flip_x=flip), st_fill_w)
        layer.add_path(paisley_commands(ux, cy + 16, 185, flip_x=flip), st_fine)
        draw_floral_rosette(layer, ux + (-14 if flip else 14), cy + 68, 78, 8, st_fill_w, st_fine, st_dot)
        # Interstitial lotus & leaf diamonds between paisleys
        if i < units - 1:
            mx = ux + u_step * 0.5
            draw_floral_rosette(layer, mx, cy - 240, 82, 8, st_fill_w, st_fine, st_dot)
            draw_floral_rosette(layer, mx, cy + 240, 82, 8, st_fill_w, st_fine, st_dot)
            layer.add_polygon(diamond_points(mx, cy, 64, 96), st_fill_w)
            layer.add_polygon(diamond_points(mx, cy, 30, 48), st_fine)
            layer.add_circle(mx, cy, 10, st_dot)

    # Bead dots inside narrow border channels
    for x in range(210, w - 190, 75):
        layer.add_circle(x, cy - 525, 11, st_fine)
        layer.add_circle(x, cy + 525, 11, st_fine)
    return scene


# --- 18 Additional Embroidery Outline Designs (Total: 20) ---

def _emb_styles() -> tuple[Style, Style, Style, Style]:
    """Return (main_occlude, fine_occlude, line_only, dot_fill) clean B&W tracing styles."""
    return (
        Style(fill="#FFFFFF", stroke="#111111", stroke_width=12),
        Style(fill="#FFFFFF", stroke="#111111", stroke_width=8),
        Style(stroke="#111111", stroke_width=11),
        Style(fill="#111111"),
    )


def build_beginner_daisy_sprig(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "beginner_daisy_sprig", "VOL2-EM-003", "Beginner Botanical Daisy & Leaf Tracing Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    g.add_path([("M", w * 0.42, h * 0.84), ("Q", w * 0.56, h * 0.52, w * 0.48, h * 0.22)], st_l)
    g.add_path([("M", w * 0.49, h * 0.58), ("Q", w * 0.64, h * 0.50, w * 0.68, h * 0.36)], st_l)
    g.add_path([("M", w * 0.48, h * 0.46), ("Q", w * 0.32, h * 0.40, w * 0.28, h * 0.28)], st_l)
    for lx, ly, ang in ((w * 0.46, h * 0.72, -35), (w * 0.49, h * 0.66, 145), (w * 0.50, h * 0.42, 30), (w * 0.48, h * 0.34, -145)):
        g.add_path(petal_commands(lx, ly, 260, 110, ang), st_m)
    for bx, by, r in ((w * 0.48, h * 0.22, 230), (w * 0.68, h * 0.36, 175), (w * 0.28, h * 0.28, 165)):
        for i in range(8):
            g.add_path(petal_commands(bx, by, r, r * 0.38, i * 45.0), st_m)
        g.add_circle(bx, by, r * 0.26, st_m)
        g.add_circle(bx, by, r * 0.08, st_d)
    return scene


def build_beginner_rose_bud_motif(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "beginner_rose_bud_motif", "VOL2-EM-004", "Minimal Single Rose & Curved Stem Tracing Pattern")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx = w * 0.5
    g.add_path([("M", cx - 40, h * 0.84), ("Q", cx + 70, h * 0.60, cx, h * 0.36)], st_l)
    for lx, ly, ang in ((cx + 26, h * 0.64, -32), (cx + 12, h * 0.58, 212), (cx + 20, h * 0.48, -42)):
        g.add_path(petal_commands(lx, ly, 280, 120, ang), st_m)
    draw_rose(g, cx, h * 0.32, 340, st_m, st_f, st_m, outline_only=True)
    return scene


def build_bridal_rose_neckline(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridal_rose_neckline", "VOL2-EM-005", "Bridal Rose & Scalloped Vine Neckline (Gala) Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx = w * 0.5
    g.add_path([("M", cx - 520, 260), ("C", cx - 500, 1080, cx - 220, 1340, cx, 1340), ("C", cx + 220, 1340, cx + 500, 1080, cx + 520, 260)], st_l)
    g.add_path([("M", cx - 610, 260), ("C", cx - 590, 1170, cx - 260, 1440, cx, 1440), ("C", cx + 260, 1440, cx + 590, 1170, cx + 610, 260)], st_f)
    draw_rose(g, cx, 1660, 210, st_m, st_f, st_m, outline_only=True)
    draw_lotus(g, cx, 2120, 340, 320, st_m, st_f, st_f)
    g.add_circle(cx, 2380, 36, st_m)
    g.add_circle(cx, 2460, 22, st_d)
    for side in (-1.0, 1.0):
        draw_eucalyptus_sprig(g, cx + side * 660, 360, cx + side * 520, 1360, side * 140, 5, 58, st_l, st_m)
        draw_rose(g, cx + side * 720, 740, 165, st_m, st_f, st_m, outline_only=True)
        draw_rose(g, cx + side * 520, 1460, 140, st_m, st_f, st_m, outline_only=True)
        draw_ornate_paisley(g, cx + side * 340, 1920, 210, st_m, st_f, st_f, flip_x=(side < 0))
    return scene


def build_mughal_arch_neckline(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mughal_arch_neckline", "VOL2-EM-006", "South Asian Mughal Arch & Lotus Neckline Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx = w * 0.5
    g.add_path([("M", cx - 440, 280), ("L", cx - 440, 1020), ("Q", cx - 440, 1280, cx, 1380), ("Q", cx + 440, 1280, cx + 440, 1020), ("L", cx + 440, 280)], st_l)
    g.add_rect(cx - 120, 1380, 240, 1240, st_m, rx=40)
    for y in (1600, 1960, 2320):
        draw_lotus(g, cx, y, 210, 190, st_m, st_f, st_f)
    for side in (-1.0, 1.0):
        for y in (520, 880, 1240):
            draw_ornate_paisley(g, cx + side * 640, y, 165, st_m, st_f, st_f, flip_x=(side < 0))
        draw_botanical_sprig(g, cx + side * 180, 1520, cx + side * 520, 2440, side * 120, 6, 130, st_l, st_m)
    return scene


def build_sleeve_cuff_scallop_border(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "sleeve_cuff_scallop_border", "VOL2-EM-007", "Decorative Sleeve & Cuff Scalloped Floral Border")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cy = h * 0.5
    for dy in (-440, -370, 370, 440):
        g.add_line(200, cy + dy, w - 200, cy + dy, st_l)
    count = 14
    step = (w - 400) / count
    for i in range(count):
        x0 = 200 + i * step
        g.add_path([("M", x0, cy + 440), ("Q", x0 + step * 0.5, cy + 620, x0 + step, cy + 440)], st_l)
        g.add_circle(x0 + step * 0.5, cy + 500, 16, st_d)
        g.add_path([("M", x0, cy - 440), ("Q", x0 + step * 0.5, cy - 560, x0 + step, cy - 440)], st_f)
    for i in range(5):
        ux = 560 + i * 720
        if i % 2 == 0:
            draw_rose(g, ux, cy, 230, st_m, st_f, st_m, outline_only=True)
        else:
            draw_lotus(g, ux, cy + 20, 340, 300, st_m, st_f, st_f)
        if i < 4:
            mx = ux + 360
            g.add_path(petal_commands(mx, cy - 120, 140, 56, -90), st_m)
            g.add_path(petal_commands(mx, cy + 120, 140, 56, 90), st_m)
            g.add_circle(mx, cy, 26, st_m)
    return scene


def build_bridal_cuff_paisley_lace(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridal_cuff_paisley_lace", "VOL2-EM-008", "Bridal Sleeve Cuff with Ornate Paisley & Lotus Lace")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cy = h * 0.5
    g.add_rect(180, cy - 520, w - 360, 1040, st_m, rx=20)
    g.add_rect(220, cy - 460, w - 440, 920, st_f, rx=14)
    for i in range(6):
        ux = 520 + i * 590
        draw_ornate_paisley(g, ux, cy, 280, st_m, st_f, st_f, flip_x=(i % 2 == 1))
        if i < 5:
            mx = ux + 295
            g.add_polygon(diamond_points(mx, cy, 72, 110), st_m)
            g.add_circle(mx, cy, 18, st_d)
            g.add_circle(mx, cy - 320, 26, st_m)
            g.add_circle(mx, cy + 320, 26, st_m)
    return scene


def build_mehndi_hand_mandala(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mehndi_hand_mandala", "VOL2-EM-009", "South Asian Mehndi Palm Mandala & Lotus Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.52
    for i in range(16):
        ang = i * 22.5
        g.add_path(petal_commands(cx, cy, 980, 220, ang), st_m)
        rad = math.radians(ang)
        g.add_circle(cx + 1050 * math.cos(rad), cy + 1050 * math.sin(rad), 24, st_d)
    g.add_circle(cx, cy, 660, st_m)
    g.add_circle(cx, cy, 580, st_f)
    for i in range(12):
        g.add_path(petal_commands(cx, cy, 520, 150, i * 30.0), st_m)
    g.add_circle(cx, cy, 280, st_m)
    draw_lotus(g, cx, cy + 20, 320, 280, st_m, st_f, st_f)
    return scene


def build_mehndi_wrist_vine_cuff(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mehndi_wrist_vine_cuff", "VOL2-EM-010", "Mehndi Wrist Cuff & Trailing Vine Tracing Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx = w * 0.5
    by = h * 0.78
    g.add_rect(cx - 880, by - 140, 1760, 280, st_m, rx=28)
    for i in range(7):
        px = cx - 720 + i * 240
        g.add_polygon(diamond_points(px, by, 76, 94), st_m)
        g.add_circle(px, by, 18, st_d)
    g.add_path(cusped_arch_commands(cx, by - 140, 1120, 680, cusps=5), st_m)
    draw_ornate_paisley(g, cx, by - 460, 240, st_m, st_f, st_f)
    g.add_path([("M", cx, by - 820), ("Q", cx - 120, by - 1240, cx, 360)], st_l)
    for y_pos, side in ((by - 1020, 1), (by - 1260, -1), (by - 1500, 1), (by - 1740, -1)):
        g.add_path(petal_commands(cx, y_pos, 220, 88, -35 if side > 0 else -145), st_m)
    draw_lotus(g, cx, 420, 260, 240, st_m, st_f, st_f)
    return scene


def build_lotus_botanical_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "lotus_botanical_medallion", "VOL2-EM-011", "Traditional Lotus & Scrollwork Botanical Medallion")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 1080, st_m)
    g.add_circle(cx, cy, 980, st_f)
    for side in (-1.0, 1.0):
        draw_ornamental_scroll(g, cx + side * 420, cy + 320, 640, 320, st_l, flip_x=(side < 0))
        draw_ornamental_scroll(g, cx + side * 420, cy - 320, 640, 320, st_l, flip_x=(side > 0))
    draw_lotus(g, cx, cy + 60, 960, 860, st_m, st_f, st_m)
    return scene


def build_peony_garden_bouquet(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "peony_garden_bouquet", "VOL2-EM-012", "Lush Peony & Fern Frond Botanical Tracing Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.52
    draw_fern_frond(g, cx, cy + 120, cx - 860, cy - 560, -160, 7, 150, st_l, st_m)
    draw_fern_frond(g, cx, cy + 120, cx + 860, cy - 560, 160, 7, 150, st_l, st_m)
    draw_fern_frond(g, cx, cy + 180, cx - 720, cy + 720, 120, 6, 135, st_l, st_m)
    draw_fern_frond(g, cx, cy + 180, cx + 720, cy + 720, -120, 6, 135, st_l, st_m)
    draw_peony(g, cx - 420, cy - 180, 290, st_m, st_f, st_m)
    draw_peony(g, cx + 420, cy - 140, 260, st_m, st_f, st_m)
    draw_peony(g, cx, cy + 160, 380, st_m, st_f, st_m)
    return scene


def build_butterfly_floral_vine(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "butterfly_floral_vine", "VOL2-EM-013", "Symmetrical Butterfly & Trailing Floral Vine Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.46
    for side in (-1.0, 1.0):
        draw_eucalyptus_sprig(g, cx + side * 220, cy + 440, cx + side * 980, cy + 720, side * 140, 5, 62, st_l, st_m)
        draw_lily(g, cx + side * 860, cy + 560, 200, st_m, st_f, st_l)
    draw_butterfly(g, cx, cy, 1480, st_m, st_f, st_m)
    return scene


def build_butterfly_corner_sprig(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "butterfly_corner_sprig", "VOL2-EM-014", "Corner Butterfly & Eucalyptus Embroidery Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    draw_eucalyptus_sprig(g, 420, 420, 2460, 420, -140, 7, 66, st_l, st_m)
    draw_eucalyptus_sprig(g, 420, 420, 420, 2460, 140, 7, 66, st_l, st_m)
    draw_rose(g, 520, 520, 260, st_m, st_f, st_m, outline_only=True)
    draw_butterfly(g, 1420, 1380, 920, st_m, st_f, st_m)
    return scene


def build_symmetrical_chest_motif(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "symmetrical_chest_motif", "VOL2-EM-015", "Symmetrical Chest & Yoke Ornamental Embroidery Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.48
    g.add_path(cusped_arch_commands(cx, cy + 540, 1460, 1080, cusps=5), st_m)
    draw_lotus(g, cx, cy + 80, 620, 560, st_m, st_f, st_m)
    for side in (-1.0, 1.0):
        draw_ornate_paisley(g, cx + side * 980, cy + 40, 380, st_m, st_f, st_f, flip_x=(side < 0))
        draw_rose(g, cx + side * 520, cy + 620, 180, st_m, st_f, st_m, outline_only=True)
        draw_ornamental_scroll(g, cx + side * 1120, cy + 660, 620, 240, st_l, flip_x=(side < 0))
    return scene


def build_south_asian_geometric_border(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "south_asian_geometric_border", "VOL2-EM-016", "South Asian Geometric Ajrak & Phulkari Embroidery Border")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cy = h * 0.5
    for dy in (-520, -440, 440, 520):
        g.add_line(180, cy + dy, w - 180, cy + dy, st_l)
    for i in range(5):
        ux = 560 + i * 720
        if i % 2 == 0:
            draw_ajrak_star(g, ux, cy, 320, st_m, st_f, st_m)
        else:
            draw_phulkari_diamond(g, ux, cy, 290, 340, st_m, st_f, st_m)
    return scene


def build_ornate_paisley_duo(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "ornate_paisley_duo", "VOL2-EM-017", "Ornate South Asian Paisley Duo Embroidery Reference")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    draw_ornate_paisley(g, w * 0.31, h * 0.52, 760, st_m, st_f, st_f, flip_x=False)
    draw_ornate_paisley(g, w * 0.69, h * 0.52, 760, st_m, st_f, st_f, flip_x=True)
    draw_lotus(g, w * 0.50, h * 0.28, 420, 380, st_m, st_f, st_f)
    g.add_polygon(diamond_points(w * 0.50, h * 0.78, 120, 180), st_m)
    g.add_circle(w * 0.50, h * 0.78, 32, st_d)
    return scene


def build_minimal_lily_tracing(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_lily_tracing", "VOL2-EM-018", "Minimalist Botanical Lily & Stem Tracing Outline")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx = w * 0.5
    g.add_path([("M", cx - 80, h * 0.86), ("Q", cx + 90, h * 0.58, cx, h * 0.36)], st_l)
    g.add_path(petal_commands(cx + 24, h * 0.68, 460, 120, -35), st_m)
    g.add_path(petal_commands(cx - 10, h * 0.60, 420, 110, -145), st_m)
    draw_lily(g, cx, h * 0.34, 460, st_m, st_f, st_l)
    return scene


def build_vintage_scrollwork_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "vintage_scrollwork_frame", "VOL2-EM-019", "Vintage Scrollwork & Rosebud Monogram Embroidery Frame")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cx, cy = w * 0.5, h * 0.5
    g.add_ellipse(cx, cy, 980, 1180, st_m)
    g.add_ellipse(cx, cy, 880, 1080, st_f)
    for side in (-1.0, 1.0):
        draw_ornamental_scroll(g, cx + side * 460, cy - 1140, 620, 260, st_l, flip_x=(side < 0))
        draw_ornamental_scroll(g, cx + side * 460, cy + 1140, 620, 260, st_l, flip_x=(side < 0))
    draw_rose(g, cx, cy - 1160, 200, st_m, st_f, st_m, outline_only=True)
    draw_rose(g, cx, cy + 1160, 200, st_m, st_f, st_m, outline_only=True)
    return scene


def build_botanical_sampler_sheet(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "botanical_sampler_sheet", "VOL2-EM-020", "Six-Motif Botanical Embroidery Tracing Sampler Sheet")
    g = scene.add_layer("outline")
    st_m, st_f, st_l, st_d = _emb_styles()
    cells = [
        (w * 0.22, h * 0.30), (w * 0.50, h * 0.30), (w * 0.78, h * 0.30),
        (w * 0.22, h * 0.72), (w * 0.50, h * 0.72), (w * 0.78, h * 0.72),
    ]
    for cx, cy in cells:
        g.add_rect(cx - 430, cy - 420, 860, 840, Style(stroke="#BBBBBB", stroke_width=5), rx=24)
    draw_rose(g, *cells[0], 290, st_m, st_f, st_m, outline_only=True)
    draw_lotus(g, cells[1][0], cells[1][1] + 40, 480, 440, st_m, st_f, st_m)
    draw_ornate_paisley(g, *cells[2], 310, st_m, st_f, st_f)
    draw_butterfly(g, *cells[3], 640, st_m, st_f, st_m)
    draw_lily(g, *cells[4], 310, st_m, st_f, st_l)
    draw_peony(g, *cells[5], 290, st_m, st_f, st_m)
    return scene


PRESETS = {
    "floral_neckline_gala": {"builder": build_floral_neckline_gala, "title": "Traditional Floral & Paisley Neckline (Gala) Embroidery Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Symmetrical B&W floral & paisley neckline (gala) embroidery tracing reference."},
    "bridal_paisley_border": {"builder": build_bridal_paisley_border, "title": "Bridal Paisley & Botanical Lace Border Outline", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Clean continuous-line B&W bridal paisley and scalloped lace embroidery border."},
    "beginner_daisy_sprig": {"builder": build_beginner_daisy_sprig, "title": "Beginner Botanical Daisy & Leaf Tracing Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Simple open-spaced beginner-friendly botanical daisy tracing reference."},
    "beginner_rose_bud_motif": {"builder": build_beginner_rose_bud_motif, "title": "Minimal Single Rose & Curved Stem Tracing Pattern", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Clean beginner-friendly single rose and stem hand-embroidery outline."},
    "bridal_rose_neckline": {"builder": build_bridal_rose_neckline, "title": "Bridal Rose & Scalloped Vine Neckline (Gala) Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Intricate symmetrical bridal rose, lotus, and paisley neckline tracing layout."},
    "mughal_arch_neckline": {"builder": build_mughal_arch_neckline, "title": "South Asian Mughal Arch & Lotus Neckline Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Pakistani/South Asian bodice placket neckline with lotus and ornate paisleys."},
    "sleeve_cuff_scallop_border": {"builder": build_sleeve_cuff_scallop_border, "title": "Decorative Sleeve & Cuff Scalloped Floral Border", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Scalloped sleeve and cuff embroidery border alternating roses and lotus."},
    "bridal_cuff_paisley_lace": {"builder": build_bridal_cuff_paisley_lace, "title": "Bridal Sleeve Cuff with Ornate Paisley & Lotus Lace", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Detailed bridal sleeve cuff with interior-ornamented paisley lace band."},
    "mehndi_hand_mandala": {"builder": build_mehndi_hand_mandala, "title": "South Asian Mehndi Palm Mandala & Lotus Outline", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Symmetrical mehndi-inspired palm mandala with scalloped petals and lotus core."},
    "mehndi_wrist_vine_cuff": {"builder": build_mehndi_wrist_vine_cuff, "title": "Mehndi Wrist Cuff & Trailing Vine Tracing Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Traditional mehndi wrist cuff with Mughal cusped arch and trailing vine."},
    "lotus_botanical_medallion": {"builder": build_lotus_botanical_medallion, "title": "Traditional Lotus & Scrollwork Botanical Medallion", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Circular medallion pairing a layered South Asian lotus with S-scrolls."},
    "peony_garden_bouquet": {"builder": build_peony_garden_bouquet, "title": "Lush Peony & Fern Frond Botanical Tracing Outline", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Medium-to-intricate ruffled peony bouquet framed by delicate fern fronds."},
    "butterfly_floral_vine": {"builder": build_butterfly_floral_vine, "title": "Symmetrical Butterfly & Trailing Floral Vine Outline", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Decorative butterfly paired with eucalyptus sprigs and lily blossoms."},
    "butterfly_corner_sprig": {"builder": build_butterfly_corner_sprig, "title": "Corner Butterfly & Eucalyptus Embroidery Outline", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "L-shaped corner rose, eucalyptus, and butterfly outline for collars and linens."},
    "symmetrical_chest_motif": {"builder": build_symmetrical_chest_motif, "title": "Symmetrical Chest & Yoke Ornamental Embroidery Outline", "default_width": 3400, "default_height": 3000, "seamless": False, "description": "Mirrored chest/yoke embroidery ornament with cusped arch, lotus, and paisleys."},
    "south_asian_geometric_border": {"builder": build_south_asian_geometric_border, "title": "South Asian Geometric Ajrak & Phulkari Embroidery Border", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Interlocking geometric embroidery border inspired by regional textile geometry."},
    "ornate_paisley_duo": {"builder": build_ornate_paisley_duo, "title": "Ornate South Asian Paisley Duo Embroidery Reference", "default_width": 3400, "default_height": 3000, "seamless": False, "description": "Large mirrored pair of finely ornamented paisleys with micro-bead trails."},
    "minimal_lily_tracing": {"builder": build_minimal_lily_tracing, "title": "Minimalist Botanical Lily & Stem Tracing Outline", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Clean minimalist single-lily embroidery tracing sheet for beginners."},
    "vintage_scrollwork_frame": {"builder": build_vintage_scrollwork_frame, "title": "Vintage Scrollwork & Rosebud Monogram Embroidery Frame", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Oval embroidery frame with classical S-scrolls and rosebuds for monograms."},
    "botanical_sampler_sheet": {"builder": build_botanical_sampler_sheet, "title": "Six-Motif Botanical Embroidery Tracing Sampler Sheet", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Practice sampler sheet featuring rose, lotus, paisley, butterfly, lily, and peony."},
}
