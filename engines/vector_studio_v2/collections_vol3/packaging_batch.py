"""RAZ Volume 03 — Packaging Collection Batch (D002–D015)."""

from __future__ import annotations

from pathlib import Path
from math import sin, cos, pi

from core.scene import Scene
from core.style import Style
from core.provenance import ProvenanceRecord
from exporters.svg import export_svg
from exporters.eps import export_eps

W, H = 4000, 3000
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output_vol3"
SVG_DIR = OUT / "svg"
EPS_DIR = OUT / "eps"

for d in (SVG_DIR, EPS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def make_scene(design_id: str, title: str, bg: str, preset: str) -> Scene:
    return Scene(
        width=W,
        height=H,
        background=bg,
        title=title,
        collection="vol3_packaging",
        preset=preset,
        seamless=False,
        metadata={"volume": "Vol. 03", "category": "Luxury Packaging"},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="vol3_packaging",
            preset=preset,
            design_parameters={"width": W, "height": H},
        ),
    )


def line_style(color, sw=10):
    return Style(stroke=color, stroke_width=sw, stroke_linejoin="round", stroke_linecap="round")


def fill_style(color):
    return Style(fill=color)


def rect_frame(g, x, y, w, h, color, sw):
    g.add_rect(x, y, w, h, line_style(color, sw))


def diamond(g, cx, cy, rx, ry, color):
    g.add_polygon([(cx, cy-ry), (cx+rx, cy), (cx, cy+ry), (cx-rx, cy)], fill_style(color))


def octagon(g, cx, cy, w, h, cut, color, sw):
    x0, x1 = cx - w/2, cx + w/2
    y0, y1 = cy - h/2, cy + h/2
    pts = [
        (x0 + cut, y0), (x1 - cut, y0),
        (x1, y0 + cut), (x1, y1 - cut),
        (x1 - cut, y1), (x0 + cut, y1),
        (x0, y1 - cut), (x0, y0 + cut),
    ]
    g.add_polygon(pts, line_style(color, sw))


def rays(g, cx, cy, length, spread, count, upward, color, sw):
    sign = -1 if upward else 1
    for i in range(count):
        t = 0 if count == 1 else i / (count - 1)
        dx = (t - 0.5) * spread
        dy = sign * (length - abs(dx) * 0.35)
        g.add_line(cx, cy, cx + dx, cy + dy, line_style(color, sw))


def corner_steps(g, margin, step, levels, color, sw):
    # top-left
    for i in range(levels):
        x = margin
        y = margin + i * step
        g.add_line(x, y, x + (levels - i) * step, y, line_style(color, sw))
        g.add_line(x, y, x, y + (levels - i) * step, line_style(color, sw))
    # top-right
    for i in range(levels):
        x = W - margin
        y = margin + i * step
        g.add_line(x, y, x - (levels - i) * step, y, line_style(color, sw))
        g.add_line(x, y, x, y + (levels - i) * step, line_style(color, sw))
    # bottom-left
    for i in range(levels):
        x = margin
        y = H - margin - i * step
        g.add_line(x, y, x + (levels - i) * step, y, line_style(color, sw))
        g.add_line(x, y, x, y - (levels - i) * step, line_style(color, sw))
    # bottom-right
    for i in range(levels):
        x = W - margin
        y = H - margin - i * step
        g.add_line(x, y, x - (levels - i) * step, y, line_style(color, sw))
        g.add_line(x, y, x, y - (levels - i) * step, line_style(color, sw))


def side_diamonds(g, x, ys, rx, ry, color):
    for y in ys:
        diamond(g, x, y, rx, ry, color)


def ring_of_dots(g, cx, cy, radius, dot_r, count, color):
    for i in range(count):
        a = 2 * pi * i / count
        g.add_circle(cx + cos(a) * radius, cy + sin(a) * radius, dot_r, fill_style(color))


def label_panel(g, x, y, w, h, color, sw):
    g.add_rect(x, y, w, h, line_style(color, sw))
    g.add_rect(x + 60, y + 60, w - 120, h - 120, line_style(color, max(4, sw * 0.45)))


def banner(g, x, y, w, h, color):
    g.add_rect(x, y, w, h, fill_style(color))


def medallion(g, cx, cy, r1, r2, petals, stroke_col, fill_col):
    pts = []
    total = petals * 2
    for i in range(total):
        ang = i * pi / petals - pi / 2
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + cos(ang) * r, cy + sin(ang) * r))
    g.add_polygon(pts, Style(fill=fill_col, stroke=stroke_col, stroke_width=8, stroke_linejoin="round"))


def vertical_leaf_chain(g, x, y0, y1, leaf_w, leaf_h, stroke_col):
    steps = 6
    span = (y1 - y0) / (steps - 1)
    g.add_line(x, y0 - 80, x, y1 + 80, line_style(stroke_col, 8))
    for i in range(steps):
        cy = y0 + i * span
        g.add_ellipse(x - leaf_w * 0.55, cy, leaf_w, leaf_h, line_style(stroke_col, 7))
        g.add_ellipse(x + leaf_w * 0.55, cy, leaf_w, leaf_h, line_style(stroke_col, 7))


def tiled_border_dots(g, x0, y0, x1, y1, spacing, r, color):
    x = x0
    while x <= x1:
        g.add_circle(x, y0, r, fill_style(color))
        g.add_circle(x, y1, r, fill_style(color))
        x += spacing
    y = y0
    while y <= y1:
        g.add_circle(x0, y, r, fill_style(color))
        g.add_circle(x1, y, r, fill_style(color))
        y += spacing


def build_d002():
    scene = make_scene("VOL3-D-002", "Botanical Luxury Label Frame", "#163126", "botanical_luxury_label")
    g = scene.add_layer("art")
    gold, cream = "#D9BB74", "#F4EAD6"
    rect_frame(g, 160, 160, 3680, 2680, gold, 14)
    rect_frame(g, 240, 240, 3520, 2520, gold, 6)
    label_panel(g, 900, 620, 2200, 1760, gold, 12)
    vertical_leaf_chain(g, 640, 700, 2300, 120, 220, gold)
    vertical_leaf_chain(g, 3360, 700, 2300, 120, 220, gold)
    medallion(g, 2000, 620, 120, 60, 12, gold, cream)
    medallion(g, 2000, 2380, 120, 60, 12, gold, cream)
    return scene

def build_d003():
    scene = make_scene("VOL3-D-003", "Victorian Ornamental Frame", "#2B1E16", "victorian_ornamental_frame")
    g = scene.add_layer("art")
    gold, burg = "#D1B06A", "#6F2A28"
    rect_frame(g, 140, 140, 3720, 2720, gold, 16)
    rect_frame(g, 220, 220, 3560, 2560, gold, 6)
    octagon(g, 2000, 1500, 2200, 1500, 220, gold, 14)
    for x in (850, 3150):
        for y in (720, 1500, 2280):
            medallion(g, x, y, 90, 45, 8, gold, burg)
    for y in (740, 2260):
        banner(g, 1250, y, 1500, 70, gold)
    return scene

def build_d004():
    scene = make_scene("VOL3-D-004", "Minimal Luxury Gold Frame", "#F7F2E8", "minimal_luxury_gold_frame")
    g = scene.add_layer("art")
    gold, dark = "#B99042", "#2E2A22"
    rect_frame(g, 220, 220, 3560, 2560, gold, 10)
    rect_frame(g, 310, 310, 3380, 2380, gold, 4)
    label_panel(g, 980, 760, 2040, 1480, dark, 8)
    side_diamonds(g, 650, [1200, 1500, 1800], 45, 55, gold)
    side_diamonds(g, 3350, [1200, 1500, 1800], 45, 55, gold)
    return scene

def build_d005():
    scene = make_scene("VOL3-D-005", "Japanese Geometric Packaging Frame", "#EEE5D2", "japanese_geometric_packaging")
    g = scene.add_layer("art")
    red, ink = "#9F2F2F", "#1D1D1D"
    rect_frame(g, 180, 180, 3640, 2640, ink, 12)
    rect_frame(g, 260, 260, 3480, 2480, red, 6)
    label_panel(g, 980, 620, 2040, 1760, ink, 10)
    for y in (560, 2440):
        for x in range(840, 3161, 180):
            diamond(g, x, y, 32, 32, red)
    for x in (700, 3300):
        for y in range(760, 2241, 180):
            diamond(g, x, y, 32, 32, red)
    return scene

def build_d006():
    scene = make_scene("VOL3-D-006", "Baroque Decorative Crest Frame", "#1F2231", "baroque_decorative_crest")
    g = scene.add_layer("art")
    gold, ivory = "#D6B367", "#F6F0E0"
    rect_frame(g, 150, 150, 3700, 2700, gold, 16)
    octagon(g, 2000, 1500, 2400, 1640, 260, gold, 14)
    medallion(g, 2000, 560, 130, 55, 16, gold, ivory)
    medallion(g, 2000, 2440, 130, 55, 16, gold, ivory)
    for x in (760, 3240):
        medallion(g, x, 1500, 110, 50, 10, gold, ivory)
    return scene

def build_d007():
    scene = make_scene("VOL3-D-007", "Luxury Perfume Label", "#F3E7E0", "luxury_perfume_label")
    g = scene.add_layer("art")
    rose, dark = "#B37B86", "#2A2023"
    rect_frame(g, 180, 180, 3640, 2640, dark, 8)
    g.add_ellipse(2000, 1500, 1800, 2100, line_style(rose, 12))
    g.add_ellipse(2000, 1500, 1560, 1860, line_style(dark, 5))
    banner(g, 1300, 1390, 1400, 220, rose)
    ring_of_dots(g, 2000, 1500, 980, 12, 36, dark)
    return scene

def build_d008():
    scene = make_scene("VOL3-D-008", "Vintage Coffee Label", "#E6D5B8", "vintage_coffee_label")
    g = scene.add_layer("art")
    brown, rust = "#4B2E20", "#915532"
    rect_frame(g, 170, 170, 3660, 2660, brown, 14)
    rect_frame(g, 270, 270, 3460, 2460, rust, 6)
    octagon(g, 2000, 1500, 2200, 1500, 220, brown, 12)
    banner(g, 1200, 1325, 1600, 350, rust)
    for y in (900, 2100):
        for x in range(1100, 2901, 220):
            diamond(g, x, y, 28, 40, brown)
    return scene

def build_d009():
    scene = make_scene("VOL3-D-009", "Premium Cosmetics Packaging Frame", "#F8F4F6", "premium_cosmetics_packaging")
    g = scene.add_layer("art")
    mauve, plum = "#B183A1", "#4A3140"
    rect_frame(g, 190, 190, 3620, 2620, mauve, 10)
    rect_frame(g, 260, 260, 3480, 2480, plum, 4)
    label_panel(g, 1000, 700, 2000, 1600, mauve, 8)
    for x in (820, 3180):
        ring_of_dots(g, x, 1500, 220, 14, 18, mauve)
    return scene

def build_d010():
    scene = make_scene("VOL3-D-010", "Islamic Geometric Ornamental Frame", "#0B2D38", "islamic_geometric_ornamental_frame")
    g = scene.add_layer("art")
    gold, teal = "#D4B066", "#1D5A63"
    rect_frame(g, 150, 150, 3700, 2700, gold, 14)
    rect_frame(g, 240, 240, 3520, 2520, gold, 6)
    octagon(g, 2000, 1500, 2300, 1650, 250, gold, 14)
    for x in (1000, 2000, 3000):
        for y in (760, 2240):
            medallion(g, x, y, 80, 38, 8, gold, teal)
    for x in (760, 3240):
        for y in (1100, 1500, 1900):
            diamond(g, x, y, 34, 48, gold)
    return scene

def build_d011():
    scene = make_scene("VOL3-D-011", "Mediterranean Ceramic Border", "#F8F2E5", "mediterranean_ceramic_border")
    g = scene.add_layer("art")
    cobalt, terr = "#25589A", "#C96A3C"
    rect_frame(g, 160, 160, 3680, 2680, cobalt, 12)
    rect_frame(g, 240, 240, 3520, 2520, terr, 5)
    label_panel(g, 1040, 760, 1920, 1480, cobalt, 8)
    tiled_border_dots(g, 420, 420, 3580, 2580, 140, 10, terr)
    for x in (760, 3240):
        for y in (860, 1500, 2140):
            medallion(g, x, y, 72, 36, 10, cobalt, terr)
    return scene

def build_d012():
    scene = make_scene("VOL3-D-012", "Luxury Monogram Ornament", "#16252B", "luxury_monogram_ornament")
    g = scene.add_layer("art")
    gold, cream = "#D9BA73", "#F1E8D3"
    rect_frame(g, 180, 180, 3640, 2640, gold, 12)
    octagon(g, 2000, 1500, 1800, 1400, 180, gold, 10)
    g.add_circle(2000, 1500, 420, line_style(gold, 10))
    g.add_circle(2000, 1500, 320, line_style(gold, 4))
    ring_of_dots(g, 2000, 1500, 510, 12, 28, gold)
    medallion(g, 2000, 860, 70, 32, 12, gold, cream)
    medallion(g, 2000, 2140, 70, 32, 12, gold, cream)
    return scene

def build_d013():
    scene = make_scene("VOL3-D-013", "Gothic Architectural Frame", "#1A1E26", "gothic_architectural_frame")
    g = scene.add_layer("art")
    stone, pale = "#C8B38A", "#E7DDC6"
    rect_frame(g, 150, 150, 3700, 2700, stone, 14)
    for x in (980, 3020):
        g.add_line(x, 700, x, 2300, line_style(stone, 10))
    for y in (740, 2260):
        g.add_line(980, y, 3020, y, line_style(stone, 10))
    octagon(g, 2000, 1500, 1900, 1500, 180, stone, 12)
    medallion(g, 2000, 620, 90, 40, 8, stone, pale)
    medallion(g, 2000, 2380, 90, 40, 8, stone, pale)
    return scene

def build_d014():
    scene = make_scene("VOL3-D-014", "Art Nouveau Floral Border", "#F0EFE8", "art_nouveau_floral_border")
    g = scene.add_layer("art")
    olive, gold = "#5C6B3E", "#B9A15B"
    rect_frame(g, 180, 180, 3640, 2640, olive, 10)
    rect_frame(g, 260, 260, 3480, 2480, gold, 4)
    label_panel(g, 980, 720, 2040, 1560, olive, 8)
    vertical_leaf_chain(g, 700, 760, 2240, 130, 200, olive)
    vertical_leaf_chain(g, 3300, 760, 2240, 130, 200, olive)
    medallion(g, 2000, 660, 110, 48, 10, gold, olive)
    medallion(g, 2000, 2340, 110, 48, 10, gold, olive)
    return scene

def build_d015():
    scene = make_scene("VOL3-D-015", "Vintage Apothecary Label", "#EEE4D0", "vintage_apothecary_label")
    g = scene.add_layer("art")
    brown, green = "#4A3425", "#68754A"
    rect_frame(g, 150, 150, 3700, 2700, brown, 14)
    rect_frame(g, 240, 240, 3520, 2520, brown, 5)
    octagon(g, 2000, 1500, 2200, 1500, 220, brown, 12)
    banner(g, 1260, 1270, 1480, 460, green)
    for x in (760, 3240):
        side_diamonds(g, x, [1080, 1320, 1680, 1920], 28, 42, brown)
    for y in (760, 2240):
        for x in range(1180, 2821, 240):
            diamond(g, x, y, 24, 34, green)
    return scene


BUILDERS = [
    build_d002, build_d003, build_d004, build_d005, build_d006, build_d007, build_d008,
    build_d009, build_d010, build_d011, build_d012, build_d013, build_d014, build_d015
]

for builder in BUILDERS:
    scene = builder()
    name = scene.provenance.design_id.lower().replace("-", "_") + "_" + scene.preset
    svg_path = SVG_DIR / f"{name}.svg"
    eps_path = EPS_DIR / f"{name}.eps"
    export_svg(scene, svg_path)
    eps_result = export_eps(scene, eps_path)
    print(f"[OK] {scene.provenance.design_id} -> {svg_path.name} | {eps_path.name} | paths={eps_result.path_count}")
