"""Collection A — Business and Finance (10 distinct commercial compositions).

Consistent geometric icon grid, unified stroke weight, rounded-corner grammar,
and pure-vector outlined typography (zero <text> tags).
"""

from __future__ import annotations

import math
import random

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.curves import catmull_rom_to_cubic, closed_wave_band
from geometry.primitives import annular_sector_commands, regular_polygon_points, shield_commands
from geometry.typography import text_to_path_commands
from palettes import get_palette


def _make_scene(controls: DesignControls, preset: str, design_id: str, title: str) -> tuple[Scene, object, str]:
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    scene = Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="business_finance",
        preset=preset,
        seamless=False,
        metadata={"category": "Business & Finance", "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="business_finance",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    return scene, pal, bg


def _card(parent: Group, x: float, y: float, w: float, h: float, surface: str, border: str, shadow: str, sw: float, rx: float = 34.0) -> Group:
    g = parent.add_group(name="card")
    g.add_rect(x + 12, y + 16, w, h, Style(fill=shadow), rx=rx)
    g.add_rect(x, y, w, h, Style(fill=surface, stroke=border, stroke_width=sw * 0.42), rx=rx)
    return g


def _bg_grid(scene: Scene, bg: str, muted: str, sw: float) -> None:
    layer = scene.add_layer("Architectural Grid")
    w, h = scene.width, scene.height
    grid_col = mix_hex(bg, muted, 0.22)
    st = Style(stroke=grid_col, stroke_width=2.0)
    for gx in range(160, w, 160):
        layer.add_line(gx, 120, gx, h - 120, st)
    for gy in range(160, h, 160):
        layer.add_line(120, gy, w - 120, gy, st)
    bst = Style(stroke=muted, stroke_width=sw * 0.38, stroke_linecap="round")
    m, bl = 100, 64
    for bx, by, dx, dy in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
        layer.add_polyline([(bx + dx * bl, by), (bx, by), (bx, by + dy * bl)], bst)


# 1. Executive Financial Analytics Suite (Hero)
def build_executive_analytics_suite(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "executive_analytics_suite", "bf_01_executive_analytics_suite", "Executive Financial Analytics & Business Icon Suite")
    w, h = scene.width, scene.height
    rng = random.Random(controls.seed)
    sw = max(6.0, controls.stroke_width * controls.shape_scale)
    _bg_grid(scene, bg, pal.muted, sw)

    border = mix_hex(bg, pal.muted, 0.55)
    shadow = mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.10)

    hero = scene.add_layer("Hero Financial Dashboard")
    hx, hy, hw, hh = w * 0.29, h * 0.14, w * 0.42, h * 0.72
    _card(hero, hx, hy, hw, hh, pal.surface, border, shadow, sw, rx=38)

    hero.add_rect(hx + 64, hy + 64, hw - 128, 120, Style(fill=tint), rx=24)
    hero.add_circle(hx + 124, hy + 124, 24, Style(fill=pal.accent))
    hero.add_circle(hx + 188, hy + 124, 16, Style(fill=pal.secondary))
    hero.add_rect(hx + 236, hy + 104, 340, 20, Style(fill=pal.primary), rx=10)
    hero.add_rect(hx + 236, hy + 136, 210, 14, Style(fill=pal.muted), rx=7)

    badge_x, badge_y = hx + hw - 330, hy + 88
    hero.add_rect(badge_x, badge_y, 230, 72, Style(fill=pal.accent), rx=36)
    hero.add_path(text_to_path_commands("+28.4%", badge_x + 115, badge_y + 37, size=34, bold=True), Style(fill=pal.surface))

    chart_x, chart_y, chart_w, chart_h = hx + 96, hy + 260, hw - 192, hh * 0.38
    for i in range(5):
        gy = chart_y + (chart_h * i) / 4.0
        hero.add_line(chart_x, gy, chart_x + chart_w, gy, Style(stroke=mix_hex(bg, pal.muted, 0.28), stroke_width=3.0))

    bar_ratios = [0.34, 0.48, 0.42, 0.64, 0.58, 0.78, 0.90]
    slot_w = chart_w / len(bar_ratios)
    bar_w = slot_w * 0.52
    curve_pts = []
    for idx, ratio in enumerate(bar_ratios):
        r_val = max(0.2, min(0.95, ratio + rng.uniform(-0.02, 0.02)))
        bh = chart_h * r_val
        bx = chart_x + idx * slot_w + (slot_w - bar_w) / 2.0
        by = chart_y + chart_h - bh
        col = pal.accent if idx == len(bar_ratios) - 1 else (pal.secondary if idx >= 4 else pal.primary)
        hero.add_rect(bx, by, bar_w, bh, Style(fill=col), rx=16)
        curve_pts.append((bx + bar_w / 2.0, by - 46))

    hero.add_path(catmull_rom_to_cubic(curve_pts, closed=False, tension=0.55), Style(stroke=pal.highlight, stroke_width=sw * 1.05, stroke_linecap="round"))
    for px, py in curve_pts:
        hero.add_circle(px, py, sw * 1.3, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.65))

    kpi_y = chart_y + chart_h + 74
    pill_w = (chart_w - 68) / 3.0
    for idx, (k_lbl, k_val, k_col) in enumerate((("REVENUE", "$4.8M", pal.primary), ("MARGIN", "34.2%", pal.secondary), ("GROWTH", "+28.4%", pal.accent))):
        px = chart_x + idx * (pill_w + 34)
        hero.add_rect(px, kpi_y, pill_w, 152, Style(fill=tint, stroke=border, stroke_width=3.0), rx=22)
        hero.add_rect(px + 24, kpi_y + 24, 12, 104, Style(fill=k_col), rx=6)
        hero.add_path(text_to_path_commands(k_lbl, px + 56, kpi_y + 50, size=24, bold=True, align="left"), Style(fill=pal.muted))
        hero.add_path(text_to_path_commands(k_val, px + 56, kpi_y + 106, size=44, bold=True, align="left"), Style(fill=pal.primary))

    donut_cx, donut_cy = hx + 290, hy + hh - 295
    for a0, a1, col in ((-90, 62, pal.primary), (66, 168, pal.secondary), (172, 232, pal.accent), (236, 266, pal.highlight)):
        hero.add_path(annular_sector_commands(donut_cx, donut_cy, 170, 104, a0, a1), Style(fill=col))
    hero.add_path(text_to_path_commands("Q4", donut_cx, donut_cy, size=54, bold=True), Style(fill=pal.primary))

    leg_x, leg_y = hx + 540, hy + hh - 425
    for i, (lc, ll) in enumerate(((pal.primary, 0.88), (pal.secondary, 0.72), (pal.accent, 0.60), (pal.highlight, 0.44))):
        ry = leg_y + i * 72
        hero.add_rect(leg_x, ry, 40, 40, Style(fill=lc), rx=12)
        hero.add_rect(leg_x + 64, ry + 6, 460 * ll, 15, Style(fill=pal.primary), rx=7)
        hero.add_rect(leg_x + 64, ry + 28, 310 * ll, 10, Style(fill=pal.muted), rx=5)

    icons = scene.add_layer("Business Icon Suite")
    cw, ch = w * 0.19, h * 0.21
    left_x, right_x = w * 0.06, w * 0.75
    row_ys = [h * 0.14, h * 0.395, h * 0.65]
    st_p = Style(stroke=pal.primary, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round")

    # 6 flanking icons
    c1 = _card(icons, left_x, row_ys[0], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = left_x + cw / 2, row_ys[0] + ch / 2
    c1.add_rect(cx - 175, cy - 110, 350, 220, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=26)
    c1.add_rect(cx - 175, cy - 55, 350, 44, Style(fill=pal.primary))
    c1.add_rect(cx - 135, cy + 28, 76, 48, Style(fill=pal.accent), rx=10)
    c1.add_line(cx - 25, cy + 52, cx + 125, cy + 52, Style(stroke=pal.secondary, stroke_width=sw * 0.85, stroke_linecap="round"))

    c2 = _card(icons, left_x, row_ys[1], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = left_x + cw / 2, row_ys[1] + ch / 2
    c2.add_polygon([(cx, cy - 145), (cx + 185, cy - 55), (cx - 185, cy - 55)], Style(fill=tint, stroke=pal.primary, stroke_width=sw, stroke_linejoin="round"))
    c2.add_rect(cx - 180, cy + 95, 360, 36, Style(fill=pal.primary), rx=10)
    for dx in (-120, -40, 40, 120):
        c2.add_rect(cx + dx - 18, cy - 42, 36, 128, Style(fill=pal.secondary), rx=6)
    c2.add_circle(cx, cy - 92, 18, Style(fill=pal.accent))

    c3 = _card(icons, left_x, row_ys[2], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = left_x + cw / 2, row_ys[2] + ch / 2
    c3.add_rect(cx - 70, cy - 138, 140, 56, st_p, rx=18)
    c3.add_rect(cx - 170, cy - 92, 340, 224, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=28)
    c3.add_polyline([(cx - 170, cy - 6), (cx, cy + 26), (cx + 170, cy - 6)], st_p)
    c3.add_rect(cx - 26, cy - 4, 52, 54, Style(fill=pal.accent), rx=10)

    c4 = _card(icons, right_x, row_ys[0], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = right_x + cw / 2, row_ys[0] + ch / 2
    c4.add_polyline([(cx - 175, cy - 100), (cx - 115, cy - 100), (cx - 65, cy + 52), (cx + 135, cy + 52)], st_p)
    c4.add_polygon([(cx - 102, cy - 58), (cx + 160, cy - 58), (cx + 132, cy + 48), (cx - 68, cy + 48)], Style(fill=tint, stroke=pal.primary, stroke_width=sw, stroke_linejoin="round"))
    c4.add_circle(cx - 48, cy + 106, 26, Style(fill=pal.accent, stroke=pal.primary, stroke_width=sw * 0.7))
    c4.add_circle(cx + 104, cy + 106, 26, Style(fill=pal.accent, stroke=pal.primary, stroke_width=sw * 0.7))

    c5 = _card(icons, right_x, row_ys[1], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = right_x + cw / 2, row_ys[1] + ch / 2
    c5.add_circle(cx, cy, 134, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
    c5.add_ellipse(cx, cy, 62, 134, Style(stroke=pal.secondary, stroke_width=sw * 0.8))
    c5.add_line(cx - 134, cy, cx + 134, cy, Style(stroke=pal.secondary, stroke_width=sw * 0.8))
    for ang in (-35, 45, 145):
        rad = math.radians(ang)
        c5.add_circle(cx + 134 * math.cos(rad), cy + 134 * math.sin(rad), 20, Style(fill=pal.accent, stroke=pal.surface, stroke_width=sw * 0.5))

    c6 = _card(icons, right_x, row_ys[2], cw, ch, pal.surface, border, shadow, sw)
    cx, cy = right_x + cw / 2, row_ys[2] + ch / 2
    c6.add_rect(cx - 125, cy - 145, 250, 290, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=24)
    for dy_bar, bw in ((-84, 150), (-34, 170), (16, 120)):
        c6.add_line(cx - 82, cy + dy_bar, cx - 82 + bw, cy + dy_bar, Style(stroke=pal.secondary, stroke_width=sw * 0.9, stroke_linecap="round"))
    c6.add_circle(cx + 92, cy + 88, 56, Style(fill=pal.accent, stroke=pal.surface, stroke_width=sw * 0.7))
    c6.add_polyline([(cx + 68, cy + 88), (cx + 86, cy + 106), (cx + 118, cy + 70)], Style(stroke=pal.surface, stroke_width=sw * 0.85, stroke_linecap="round", stroke_linejoin="round"))

    conn = scene.add_layer("Connector Lines")
    cst = Style(stroke=pal.muted, stroke_width=sw * 0.42, stroke_dasharray=[18, 14], stroke_linecap="round")
    for ry in row_ys:
        cy = ry + ch / 2
        conn.add_line(left_x + cw + 14, cy, hx - 18, cy, cst)
        conn.add_line(hx + hw + 18, cy, right_x - 14, cy, cst)
    return scene


# 2. Financial Growth Charts & Forecast Suite
def build_financial_growth_charts(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "financial_growth_charts", "bf_02_financial_growth_charts", "Financial Growth Charts & Forecast Report")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width * controls.shape_scale)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.12)

    # Top wide area chart card
    top_l = scene.add_layer("Area Growth Chart")
    _card(top_l, 220, 180, 3560, 1220, pal.surface, border, shadow, sw, rx=40)
    top_l.add_path(text_to_path_commands("ANNUAL REVENUE TRAJECTORY", 340, 290, size=48, bold=True, align="left"), Style(fill=pal.primary))
    top_l.add_rect(3220, 248, 420, 84, Style(fill=pal.accent), rx=42)
    top_l.add_path(text_to_path_commands("YOY +42.6%", 3430, 292, size=36, bold=True), Style(fill=pal.surface))

    cx0, cy0, cw0, ch0 = 340, 420, 3300, 840
    for i in range(5):
        gy = cy0 + ch0 * i / 4.0
        top_l.add_line(cx0, gy, cx0 + cw0, gy, Style(stroke=mix_hex(bg, pal.muted, 0.30), stroke_width=3.0))
    pts1 = [(cx0 + cw0 * i / 9.0, cy0 + ch0 * (0.82 - 0.075 * i - 0.08 * math.sin(i * 1.1))) for i in range(10)]
    pts2 = [(cx0 + cw0 * i / 9.0, cy0 + ch0 * (0.90 - 0.045 * i - 0.05 * math.cos(i * 0.9))) for i in range(10)]
    top_l.add_path(closed_wave_band(pts1, cy0 + ch0, tension=0.55), Style(fill=mix_hex(pal.surface, pal.secondary, 0.22)))
    top_l.add_path(closed_wave_band(pts2, cy0 + ch0, tension=0.55), Style(fill=mix_hex(pal.surface, pal.accent, 0.28)))
    top_l.add_path(catmull_rom_to_cubic(pts1, False, 0.55), Style(stroke=pal.primary, stroke_width=sw * 1.1, stroke_linecap="round"))
    top_l.add_path(catmull_rom_to_cubic(pts2, False, 0.55), Style(stroke=pal.accent, stroke_width=sw * 0.95, stroke_linecap="round"))
    for px, py in pts1:
        top_l.add_circle(px, py, 16, Style(fill=pal.surface, stroke=pal.primary, stroke_width=7.0))

    # Bottom left: Stacked Quarterly Bars
    bot_l = scene.add_layer("Quarterly Breakdown & Gauges")
    _card(bot_l, 220, 1500, 1720, 1300, pal.surface, border, shadow, sw, rx=40)
    bot_l.add_path(text_to_path_commands("QUARTERLY MARGIN SPLIT", 320, 1610, size=42, bold=True, align="left"), Style(fill=pal.primary))
    for i, (h1, h2, h3, q) in enumerate(((320, 210, 150, "Q1"), (380, 240, 170, "Q2"), (420, 260, 210, "Q3"), (490, 290, 230, "Q4"))):
        bx = 380 + i * 380
        base = 2620
        bot_l.add_rect(bx, base - h1, 180, h1, Style(fill=pal.primary), rx=14)
        bot_l.add_rect(bx, base - h1 - h2 - 14, 180, h2, Style(fill=pal.secondary), rx=14)
        bot_l.add_rect(bx, base - h1 - h2 - h3 - 28, 180, h3, Style(fill=pal.accent), rx=14)
        bot_l.add_path(text_to_path_commands(q, bx + 90, base + 64, size=36, bold=True), Style(fill=pal.muted))

    # Bottom right: 3 Radial Performance Gauges
    _card(bot_l, 2060, 1500, 1720, 1300, pal.surface, border, shadow, sw, rx=40)
    bot_l.add_path(text_to_path_commands("CAPITAL EFFICIENCY", 2160, 1610, size=42, bold=True, align="left"), Style(fill=pal.primary))
    for idx, (gx, pct, lbl, col) in enumerate(((2400, 0.84, "ROI", pal.primary), (2920, 0.72, "EBITDA", pal.secondary), (3440, 0.91, "CASH", pal.accent))):
        gy = 2160
        bot_l.add_path(annular_sector_commands(gx, gy, 210, 148, -220, 40), Style(fill=tint))
        end_deg = -220 + 260 * pct
        bot_l.add_path(annular_sector_commands(gx, gy, 210, 148, -220, end_deg), Style(fill=col))
        bot_l.add_path(text_to_path_commands(f"{int(pct*100)}%", gx, gy - 8, size=56, bold=True), Style(fill=pal.primary))
        bot_l.add_path(text_to_path_commands(lbl, gx, gy + 58, size=28, bold=True), Style(fill=pal.muted))
        bot_l.add_rect(gx - 140, 2500, 280, 18, Style(fill=tint), rx=9)
        bot_l.add_rect(gx - 140, 2500, 280 * pct, 18, Style(fill=col), rx=9)
    return scene


# 3. Payment & FinTech Icon Grid (8 modular icons on 4x2 grid)
def build_payment_banking_grid(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "payment_banking_grid", "bf_03_payment_banking_grid", "Payment, FinTech & Banking Icon System")
    w, h = scene.width, scene.height
    sw = max(8.0, controls.stroke_width * 1.15)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.11)
    st = Style(stroke=pal.primary, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round")
    st_acc = Style(stroke=pal.accent, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round")

    layer = scene.add_layer("FinTech Icon Grid")
    cols, rows = 4, 2
    cw, ch = 780, 1080
    gap_x, gap_y = 120, 160
    ox = (w - (cols * cw + (cols - 1) * gap_x)) / 2
    oy = (h - (rows * ch + (rows - 1) * gap_y)) / 2

    labels = ["CARD PAY", "BANK VAULT", "MOBILE WALLET", "SECURITY", "COIN RESERVE", "WIRE TRANSFER", "INVOICE", "ANALYTICS"]
    for idx in range(8):
        r, c = divmod(idx, cols)
        x, y = ox + c * (cw + gap_x), oy + r * (ch + gap_y)
        card = _card(layer, x, y, cw, ch, pal.surface, border, shadow, sw, rx=44)
        cx, cy = x + cw / 2, y + ch * 0.44
        card.add_path(text_to_path_commands(labels[idx], cx, y + ch - 115, size=34, bold=True), Style(fill=pal.primary))
        card.add_rect(cx - 120, y + ch - 68, 240, 10, Style(fill=tint), rx=5)

        if idx == 0:  # Contactless Card
            card.add_rect(cx - 210, cy - 135, 420, 270, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=30)
            card.add_rect(cx - 210, cy - 75, 420, 54, Style(fill=pal.primary))
            card.add_rect(cx - 165, cy + 28, 92, 62, Style(fill=pal.accent), rx=12)
            for rr in (48, 86, 124):
                card.add_path(annular_sector_commands(cx + 85, cy + 56, rr + 12, rr, -42, 42), Style(fill=pal.secondary))
        elif idx == 1:  # Vault Safe
            card.add_rect(cx - 190, cy - 190, 380, 380, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=44)
            card.add_circle(cx, cy, 108, Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw))
            for a in range(0, 360, 45):
                rad = math.radians(a)
                card.add_line(cx + 35 * math.cos(rad), cy + 35 * math.sin(rad), cx + 100 * math.cos(rad), cy + 100 * math.sin(rad), st)
            card.add_circle(cx, cy, 34, Style(fill=pal.accent, stroke=pal.primary, stroke_width=sw * 0.7))
        elif idx == 2:  # Mobile Wallet
            card.add_rect(cx - 130, cy - 210, 260, 420, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=38)
            card.add_rect(cx - 96, cy - 140, 192, 240, Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw * 0.65), rx=16)
            card.add_circle(cx, cy - 20, 56, Style(fill=pal.accent))
            card.add_polyline([(cx - 24, cy - 20), (cx - 6, cy - 2), (cx + 28, cy - 38)], Style(stroke=pal.surface, stroke_width=sw * 0.85, stroke_linecap="round", stroke_linejoin="round"))
            card.add_line(cx - 42, cy + 154, cx + 42, cy + 154, st)
        elif idx == 3:  # FinTech Shield
            card.add_path(shield_commands(cx, cy, 340, 400), Style(fill=tint, stroke=pal.primary, stroke_width=sw, stroke_linejoin="round"))
            card.add_circle(cx, cy - 10, 74, Style(fill=pal.accent))
            card.add_polyline([(cx - 32, cy - 10), (cx - 8, cy + 16), (cx + 38, cy - 34)], Style(stroke=pal.surface, stroke_width=sw * 0.9, stroke_linecap="round", stroke_linejoin="round"))
        elif idx == 4:  # Coin Reserve Stack
            for k in range(3):
                yy = cy + 95 - k * 88
                card.add_ellipse(cx, yy + 32, 165, 58, Style(fill=pal.secondary if k < 2 else pal.accent, stroke=pal.primary, stroke_width=sw * 0.85))
                card.add_ellipse(cx, yy, 165, 58, Style(fill=tint if k < 2 else pal.highlight, stroke=pal.primary, stroke_width=sw * 0.85))
        elif idx == 5:  # Wire Transfer Bidirectional Arrows
            card.add_circle(cx, cy, 185, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_line(cx - 105, cy - 48, cx + 95, cy - 48, st)
            card.add_polyline([(cx + 42, cy - 98), (cx + 98, cy - 48), (cx + 42, cy + 2)], st)
            card.add_line(cx + 105, cy + 52, cx - 95, cy + 52, st_acc)
            card.add_polyline([(cx - 42, cy + 2), (cx - 98, cy + 52), (cx - 42, cy + 102)], st_acc)
        elif idx == 6:  # Invoice Ledger
            card.add_rect(cx - 150, cy - 195, 300, 390, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=28)
            card.add_rect(cx - 102, cy - 140, 204, 62, Style(fill=pal.accent), rx=14)
            for dy in (-28, 36, 100):
                card.add_line(cx - 102, cy + dy, cx + 102, cy + dy, Style(stroke=pal.secondary, stroke_width=sw * 0.85, stroke_linecap="round"))
        else:  # Pie & Bar Mini-Analytics
            card.add_circle(cx, cy, 175, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_path(annular_sector_commands(cx, cy, 175, 0, -90, 25), Style(fill=pal.accent, stroke=pal.primary, stroke_width=sw * 0.7))
            card.add_path(annular_sector_commands(cx, cy, 175, 0, 25, 145), Style(fill=pal.secondary, stroke=pal.primary, stroke_width=sw * 0.7))
    return scene


# 4. E-Commerce Conversion Funnel Infographic
def build_ecommerce_conversion_funnel(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "ecommerce_conversion_funnel", "bf_04_ecommerce_conversion_funnel", "E-Commerce Conversion Funnel & Metrics")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)

    layer = scene.add_layer("Conversion Funnel")
    stages = [
        ("AWARENESS", "100%", 1800, pal.primary),
        ("INTEREST", "68%", 1480, pal.secondary),
        ("CART ADD", "42%", 1160, mix_hex(pal.secondary, pal.accent, 0.5)),
        ("CHECKOUT", "26%", 860, pal.accent),
        ("LOYALTY", "18%", 620, pal.highlight),
    ]
    cx = w * 0.36
    top_y = 320
    stage_h = 410
    gap = 46
    for i, (lbl, pct, width_top, col) in enumerate(stages):
        width_bot = stages[i + 1][2] if i + 1 < len(stages) else width_top * 0.78
        y0 = top_y + i * (stage_h + gap)
        y1 = y0 + stage_h
        pts = [(cx - width_top / 2, y0), (cx + width_top / 2, y0), (cx + width_bot / 2, y1), (cx - width_bot / 2, y1)]
        layer.add_polygon(pts, Style(fill=col, stroke=pal.surface, stroke_width=8.0, stroke_linejoin="round"))
        txt_col = pal.primary if i == len(stages) - 1 else pal.surface
        layer.add_path(text_to_path_commands(lbl, cx, (y0 + y1) / 2 - 22, size=46, bold=True), Style(fill=txt_col))
        layer.add_path(text_to_path_commands(pct, cx, (y0 + y1) / 2 + 44, size=56, bold=True), Style(fill=txt_col))

        # Right-side metric explanation card
        rx = w * 0.63
        card = _card(layer, rx, y0 + 25, 1220, stage_h - 50, pal.surface, border, shadow, sw, rx=30)
        layer.add_line(cx + (width_top + width_bot) / 4 + 24, (y0 + y1) / 2, rx - 18, (y0 + y1) / 2, Style(stroke=col, stroke_width=6.0, stroke_dasharray=[14, 10]))
        card.add_rect(rx + 44, y0 + 70, 18, stage_h - 140, Style(fill=col), rx=9)
        card.add_path(text_to_path_commands(f"STAGE 0{i+1} — {lbl}", rx + 96, y0 + 135, size=34, bold=True, align="left"), Style(fill=pal.primary))
        card.add_rect(rx + 96, y0 + 188, 760 * (1.0 - i * 0.12), 20, Style(fill=pal.muted), rx=10)
        card.add_rect(rx + 96, y0 + 232, 540 * (1.0 - i * 0.10), 16, Style(fill=mix_hex(bg, pal.muted, 0.5)), rx=8)
        card.add_path(text_to_path_commands(pct, rx + 1060, (y0 + y1) / 2 + 6, size=52, bold=True), Style(fill=col))
    return scene


# 5. Corporate Strategy & Process Roadmap
def build_corporate_org_workflow(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "corporate_org_workflow", "bf_05_corporate_org_workflow", "Corporate Strategy & Process Roadmap")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)

    layer = scene.add_layer("Process Pipeline")
    steps = [
        ("01", "DISCOVERY", pal.primary),
        ("02", "STRATEGY", pal.secondary),
        ("03", "EXECUTION", mix_hex(pal.secondary, pal.accent, 0.5)),
        ("04", "SCALE", pal.accent),
    ]
    # Horizontal chevron spine across middle
    cy = h * 0.50
    step_w = 820
    ox = (w - step_w * 4 - 90) / 2
    for i, (num, title, col) in enumerate(steps):
        x0 = ox + i * (step_w + 30)
        tip = 75
        pts = [(x0, cy - 110), (x0 + step_w - tip, cy - 110), (x0 + step_w, cy), (x0 + step_w - tip, cy + 110), (x0, cy + 110), (x0 + tip, cy)]
        layer.add_polygon(pts, Style(fill=col, stroke=pal.surface, stroke_width=8.0, stroke_linejoin="round"))
        layer.add_path(text_to_path_commands(f"{num}  {title}", x0 + step_w / 2 + 12, cy + 4, size=44, bold=True), Style(fill=pal.surface))

        # Alternating top & bottom milestone detail cards
        above = (i % 2 == 0)
        card_y = 260 if above else 1880
        card = _card(layer, x0 + 30, card_y, step_w - 60, 820, pal.surface, border, shadow, sw, rx=36)
        conn_y0 = card_y + 820 if above else cy + 110
        conn_y1 = cy - 110 if above else card_y
        layer.add_line(x0 + step_w / 2, conn_y0, x0 + step_w / 2, conn_y1, Style(stroke=col, stroke_width=8.0))
        layer.add_circle(x0 + step_w / 2, conn_y0 if not above else conn_y1, 20, Style(fill=col, stroke=pal.surface, stroke_width=6.0))

        card.add_circle(x0 + 135, card_y + 130, 58, Style(fill=col))
        card.add_path(text_to_path_commands(num, x0 + 135, card_y + 134, size=44, bold=True), Style(fill=pal.surface))
        card.add_path(text_to_path_commands(title, x0 + 230, card_y + 134, size=40, bold=True, align="left"), Style(fill=pal.primary))
        for k in range(4):
            by = card_y + 290 + k * 112
            card.add_circle(x0 + 110, by + 12, 14, Style(fill=col))
            card.add_rect(x0 + 154, by, 480 - k * 45, 22, Style(fill=pal.primary if k == 0 else pal.muted), rx=11)
            card.add_rect(x0 + 154, by + 36, 360 - k * 30, 14, Style(fill=mix_hex(bg, pal.muted, 0.45)), rx=7)
    return scene


# 6. Investment Portfolio & Asset Allocation Wheel
def build_investment_portfolio_wheel(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "investment_portfolio_wheel", "bf_06_investment_portfolio_wheel", "Investment Portfolio & Asset Allocation Diagram")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)

    layer = scene.add_layer("Sunburst Allocation Wheel")
    _card(layer, 200, 200, 2100, 2600, pal.surface, border, shadow, sw, rx=44)
    cx, cy = 1250, 1520
    outer_segs = [(-90, 40, pal.primary), (44, 140, pal.secondary), (144, 215, pal.accent), (219, 266, pal.highlight)]
    for a0, a1, col in outer_segs:
        layer.add_path(annular_sector_commands(cx, cy, 860, 620, a0, a1), Style(fill=col))
        layer.add_path(annular_sector_commands(cx, cy, 580, 390, a0 + 4, a1 - 4), Style(fill=mix_hex(col, pal.surface, 0.35)))
    layer.add_circle(cx, cy, 340, Style(fill=pal.surface, stroke=border, stroke_width=6.0))
    layer.add_path(text_to_path_commands("$12.4M", cx, cy - 20, size=86, bold=True), Style(fill=pal.primary))
    layer.add_path(text_to_path_commands("TOTAL AUM", cx, cy + 68, size=34, bold=True), Style(fill=pal.muted))

    # Right panel: Asset class breakdown cards
    classes = [("EQUITIES", "36%", pal.primary), ("FIXED INCOME", "27%", pal.secondary), ("REAL ASSETS", "20%", pal.accent), ("LIQUIDITY", "17%", pal.highlight)]
    for i, (name, pct, col) in enumerate(classes):
        y = 240 + i * 640
        card = _card(layer, 2420, y, 1380, 560, pal.surface, border, shadow, sw, rx=36)
        card.add_rect(2470, y + 60, 24, 440, Style(fill=col), rx=12)
        card.add_path(text_to_path_commands(name, 2540, y + 140, size=44, bold=True, align="left"), Style(fill=pal.primary))
        card.add_path(text_to_path_commands(pct, 3680, y + 140, size=64, bold=True, align="right"), Style(fill=col))
        card.add_rect(2540, y + 250, 1140, 34, Style(fill=mix_hex(bg, pal.muted, 0.3)), rx=17)
        card.add_rect(2540, y + 250, 1140 * (int(pct[:-1]) / 50.0), 34, Style(fill=col), rx=17)
        card.add_rect(2540, y + 350, 760, 18, Style(fill=pal.muted), rx=9)
        card.add_rect(2540, y + 400, 520, 14, Style(fill=mix_hex(bg, pal.muted, 0.45)), rx=7)
    return scene


# 7. Office Equipment & Productivity Icon Suite
def build_office_workspace_grid(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "office_workspace_grid", "bf_07_office_workspace_grid", "Modern Office Equipment & Productivity Icons")
    w, h = scene.width, scene.height
    sw = max(8.0, controls.stroke_width * 1.1)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.10)
    st = Style(stroke=pal.primary, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round")

    layer = scene.add_layer("Office Icon Grid")
    cw, ch, gx, gy = 780, 1080, 120, 160
    ox = (w - (4 * cw + 3 * gx)) / 2
    oy = (h - (2 * ch + gy)) / 2
    titles = ["LAPTOP", "CALENDAR", "PRESENTATION", "TARGET KPI", "CLOCK", "HEADSET", "CLOUD DOCS", "FOLDER"]

    for idx in range(8):
        r, c = divmod(idx, 4)
        x, y = ox + c * (cw + gx), oy + r * (ch + gy)
        card = _card(layer, x, y, cw, ch, pal.surface, border, shadow, sw, rx=44)
        cx, cy = x + cw / 2, y + ch * 0.44
        card.add_path(text_to_path_commands(titles[idx], cx, y + ch - 110, size=34, bold=True), Style(fill=pal.primary))

        if idx == 0:  # Laptop
            card.add_rect(cx - 180, cy - 135, 360, 230, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=20)
            card.add_rect(cx - 230, cy + 100, 460, 38, Style(fill=pal.primary), rx=16)
            card.add_rect(cx - 120, cy - 75, 240, 24, Style(fill=pal.accent), rx=10)
            card.add_rect(cx - 120, cy - 20, 160, 18, Style(fill=pal.secondary), rx=8)
        elif idx == 1:  # Calendar
            card.add_rect(cx - 180, cy - 150, 360, 320, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=28)
            card.add_rect(cx - 180, cy - 150, 360, 82, Style(fill=pal.primary), rx=24)
            for dx in (-95, 95):
                card.add_line(cx + dx, cy - 190, cx + dx, cy - 115, st)
            for rr in range(2):
                for cc in range(3):
                    card.add_rect(cx - 120 + cc * 92, cy - 22 + rr * 78, 54, 46, Style(fill=pal.accent if (rr == 1 and cc == 1) else pal.secondary), rx=10)
        elif idx == 2:  # Presentation Board
            card.add_rect(cx - 195, cy - 165, 390, 250, Style(fill=tint, stroke=pal.primary, stroke_width=sw), rx=22)
            card.add_line(cx, cy + 85, cx, cy + 185, st)
            card.add_line(cx, cy + 85, cx - 105, cy + 185, st)
            card.add_line(cx, cy + 85, cx + 105, cy + 185, st)
            card.add_polyline([(cx - 125, cy + 25), (cx - 45, cy - 45), (cx + 25, cy - 5), (cx + 125, cy - 95)], Style(stroke=pal.accent, stroke_width=sw * 1.1, stroke_linecap="round", stroke_linejoin="round"))
        elif idx == 3:  # Target Bullseye
            for rr, col in ((175, tint), (118, pal.secondary), (58, pal.accent)):
                card.add_circle(cx, cy, rr, Style(fill=col, stroke=pal.primary, stroke_width=sw * 0.85))
            card.add_line(cx + 185, cy - 185, cx + 18, cy - 18, st)
        elif idx == 4:  # Clock
            card.add_circle(cx, cy, 175, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_line(cx, cy, cx, cy - 105, st)
            card.add_line(cx, cy, cx + 82, cy + 42, Style(stroke=pal.accent, stroke_width=sw, stroke_linecap="round"))
            card.add_circle(cx, cy, 18, Style(fill=pal.primary))
        elif idx == 5:  # Support Headset
            card.add_path(annular_sector_commands(cx, cy, 170, 142, 180, 360), Style(fill=pal.primary))
            card.add_rect(cx - 195, cy - 15, 64, 130, Style(fill=pal.secondary, stroke=pal.primary, stroke_width=sw * 0.7), rx=24)
            card.add_rect(cx + 131, cy - 15, 64, 130, Style(fill=pal.secondary, stroke=pal.primary, stroke_width=sw * 0.7), rx=24)
            card.add_polyline([(cx + 162, cy + 115), (cx + 110, cy + 175), (cx + 20, cy + 175)], st)
            card.add_circle(cx + 12, cy + 175, 22, Style(fill=pal.accent))
        elif idx == 6:  # Cloud Docs
            card.add_circle(cx - 75, cy + 10, 88, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_circle(cx + 75, cy + 25, 76, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_circle(cx + 5, cy - 45, 102, Style(fill=tint, stroke=pal.primary, stroke_width=sw))
            card.add_rect(cx - 95, cy - 5, 190, 106, Style(fill=tint))
            card.add_line(cx - 100, cy + 100, cx + 100, cy + 100, st)
            card.add_line(cx, cy + 55, cx, cy - 45, Style(stroke=pal.accent, stroke_width=sw, stroke_linecap="round"))
            card.add_polyline([(cx - 42, cy - 5), (cx, cy - 48), (cx + 42, cy - 5)], Style(stroke=pal.accent, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round"))
        else:  # Archive Folder
            card.add_polygon([(cx - 195, cy - 135), (cx - 45, cy - 135), (cx - 5, cy - 85), (cx + 195, cy - 85), (cx + 195, cy + 145), (cx - 195, cy + 145)], Style(fill=tint, stroke=pal.primary, stroke_width=sw, stroke_linejoin="round"))
            card.add_rect(cx - 140, cy - 25, 280, 26, Style(fill=pal.accent), rx=12)
            card.add_rect(cx - 140, cy + 32, 190, 20, Style(fill=pal.secondary), rx=10)
    return scene


# 8. Revenue Comparison Matrix & Scorecard
def build_revenue_comparison_matrix(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "revenue_comparison_matrix", "bf_08_revenue_comparison_matrix", "Revenue Comparison Matrix & Executive Scorecard")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)

    layer = scene.add_layer("Comparison Scorecard")
    # 4 Top KPI Summary Tiles
    kpis = [("ARR", "$18.6M", "+24%", pal.primary), ("NET RETENTION", "118%", "+6%", pal.secondary), ("GROSS MARGIN", "76.4%", "+3.1%", pal.accent), ("CAC PAYBACK", "9.2 MO", "-1.4 MO", pal.highlight)]
    for i, (lbl, val, delta, col) in enumerate(kpis):
        kx = 220 + i * 910
        card = _card(layer, kx, 180, 830, 480, pal.surface, border, shadow, sw, rx=34)
        card.add_rect(kx + 48, 228, 734, 16, Style(fill=col), rx=8)
        card.add_path(text_to_path_commands(lbl, kx + 52, 320, size=30, bold=True, align="left"), Style(fill=pal.muted))
        card.add_path(text_to_path_commands(val, kx + 52, 440, size=76, bold=True, align="left"), Style(fill=pal.primary))
        card.add_rect(kx + 52, 520, 210, 62, Style(fill=col), rx=31)
        card.add_path(text_to_path_commands(delta, kx + 157, 553, size=30, bold=True), Style(fill=pal.primary if i == 3 else pal.surface))

    # Main Grouped Bar Comparison Card
    _card(layer, 220, 760, 3560, 2040, pal.surface, border, shadow, sw, rx=44)
    layer.add_path(text_to_path_commands("REGIONAL PERFORMANCE — ACTUAL VS TARGET", 340, 900, size=48, bold=True, align="left"), Style(fill=pal.primary))
    regions = [("NORTH AMERICA", 0.92, 0.78), ("EMEA", 0.76, 0.68), ("APAC", 0.84, 0.64), ("LATAM", 0.58, 0.52), ("ENTERPRISE", 0.96, 0.82)]
    base_y = 2520
    max_h = 1360
    for i in range(5):
        gy = base_y - max_h * i / 4.0
        layer.add_line(340, gy, 3640, gy, Style(stroke=mix_hex(bg, pal.muted, 0.28), stroke_width=3.0))
    for i, (r_lbl, act, tgt) in enumerate(regions):
        gx = 460 + i * 640
        ah, th = max_h * act, max_h * tgt
        layer.add_rect(gx, base_y - th, 160, th, Style(fill=pal.secondary), rx=18)
        layer.add_rect(gx + 190, base_y - ah, 160, ah, Style(fill=pal.accent if act > 0.85 else pal.primary), rx=18)
        layer.add_path(text_to_path_commands(r_lbl, gx + 175, base_y + 78, size=30, bold=True), Style(fill=pal.primary))
    return scene


# 9. Global Trade & Logistics Network
def build_global_trade_logistics(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "global_trade_logistics", "bf_09_global_trade_logistics", "Global Trade & Supply Chain Network")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.12)

    layer = scene.add_layer("Global Trade Hub")
    cx, cy = w / 2, h / 2
    # Central stylized meridian globe
    for r in (620, 860, 1120):
        layer.add_circle(cx, cy, r, Style(stroke=mix_hex(bg, pal.muted, 0.4), stroke_width=4.0, stroke_dasharray=[20, 14]))
    layer.add_circle(cx, cy, 460, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.25))
    layer.add_ellipse(cx, cy, 230, 460, Style(stroke=pal.secondary, stroke_width=sw * 0.8))
    layer.add_ellipse(cx, cy, 380, 460, Style(stroke=mix_hex(pal.secondary, pal.muted, 0.5), stroke_width=sw * 0.5))
    layer.add_line(cx - 460, cy, cx + 460, cy, Style(stroke=pal.secondary, stroke_width=sw * 0.8))
    layer.add_line(cx - 400, cy - 220, cx + 400, cy - 220, Style(stroke=pal.secondary, stroke_width=sw * 0.65))
    layer.add_line(cx - 400, cy + 220, cx + 400, cy + 220, Style(stroke=pal.secondary, stroke_width=sw * 0.65))
    layer.add_circle(cx, cy, 110, Style(fill=pal.accent, stroke=pal.surface, stroke_width=12.0))
    layer.add_path(text_to_path_commands("HUB", cx, cy + 4, size=44, bold=True), Style(fill=pal.surface))

    # 6 Regional Trade Nodes orbiting the globe
    hubs = [
        (760, 560, "AMERICAS", "$4.2B"),
        (3240, 560, "EUROPE", "$3.9B"),
        (560, 1500, "FREIGHT", "99.4%"),
        (3440, 1500, "CUSTOMS", "FAST"),
        (760, 2440, "APAC", "$5.1B"),
        (3240, 2440, "SETTLEMENT", "T+0"),
    ]
    for hx, hy, h_lbl, h_val in hubs:
        layer.add_line(cx, cy, hx, hy, Style(stroke=pal.secondary, stroke_width=sw * 0.65))
        card = _card(layer, hx - 340, hy - 180, 680, 360, pal.surface, border, shadow, sw, rx=34)
        card.add_rect(hx - 300, hy - 140, 140, 280, Style(fill=tint), rx=22)
        card.add_circle(hx - 230, hy, 42, Style(fill=pal.accent))
        card.add_path(text_to_path_commands(h_lbl, hx - 125, hy - 48, size=34, bold=True, align="left"), Style(fill=pal.muted))
        card.add_path(text_to_path_commands(h_val, hx - 125, hy + 46, size=64, bold=True, align="left"), Style(fill=pal.primary))
    return scene


# 10. Enterprise Communication & Collaboration Hub
def build_business_communication_hub(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "business_communication_hub", "bf_10_business_communication_hub", "Enterprise Communication & Collaboration Hub")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width)
    _bg_grid(scene, bg, pal.muted, sw)
    border, shadow = mix_hex(bg, pal.muted, 0.55), mix_hex(bg, pal.primary, 0.12)
    tint = mix_hex(pal.surface, pal.secondary, 0.10)

    layer = scene.add_layer("Communication Architecture")
    cx, cy = w / 2, h / 2
    # Central Collaboration Workspace Card
    _card(layer, cx - 540, cy - 420, 1080, 840, pal.surface, border, shadow, sw, rx=44)
    layer.add_rect(cx - 480, cy - 360, 960, 120, Style(fill=pal.primary), rx=24)
    layer.add_path(text_to_path_commands("WORKSPACE SYNC", cx, cy - 296, size=44, bold=True), Style(fill=pal.surface))
    # Chat / message bubbles inside central hub
    layer.add_rect(cx - 440, cy - 180, 620, 130, Style(fill=tint, stroke=border, stroke_width=4.0), rx=28)
    layer.add_rect(cx - 180, cy + 10, 620, 130, Style(fill=pal.accent), rx=28)
    layer.add_rect(cx - 440, cy + 200, 520, 130, Style(fill=tint, stroke=border, stroke_width=4.0), rx=28)

    # 6 Hexagonal Communication Channel Nodes around the workspace
    channels = [
        (cx - 1260, cy - 780, "VIDEO"),
        (cx, cy - 960, "CLOUD"),
        (cx + 1260, cy - 780, "MAIL"),
        (cx - 1260, cy + 780, "DOCS"),
        (cx, cy + 960, "TEAM"),
        (cx + 1260, cy + 780, "VOICE"),
    ]
    for nx, ny, lbl in channels:
        layer.add_line(cx, cy, nx, ny, Style(stroke=pal.secondary, stroke_width=sw * 0.7, stroke_dasharray=[18, 12]))
        layer.add_polygon(regular_polygon_points(nx, ny, 280, 6, rotation_deg=-90), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1, stroke_linejoin="round"))
        layer.add_polygon(regular_polygon_points(nx, ny, 224, 6, rotation_deg=-90), Style(fill=tint))
        layer.add_circle(nx, ny - 46, 54, Style(fill=pal.accent))
        layer.add_path(text_to_path_commands(lbl, nx, ny + 84, size=42, bold=True), Style(fill=pal.primary))
    return scene


PRESETS = {
    "executive_analytics_suite": {"builder": build_executive_analytics_suite, "title": "Executive Financial Analytics & Business Icon Suite", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "Hero financial dashboard with 6 cohesive corporate icons."},
    "financial_growth_charts": {"builder": build_financial_growth_charts, "title": "Financial Growth Charts & Forecast Report", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "Multi-chart executive report with area trajectory, stacked bars, and gauges."},
    "payment_banking_grid": {"builder": build_payment_banking_grid, "title": "Payment, FinTech & Banking Icon System", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "8 modular FinTech and banking vector icons on a uniform grid."},
    "ecommerce_conversion_funnel": {"builder": build_ecommerce_conversion_funnel, "title": "E-Commerce Conversion Funnel & Metrics", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "5-stage e-commerce conversion funnel with paired KPI breakdown cards."},
    "corporate_org_workflow": {"builder": build_corporate_org_workflow, "title": "Corporate Strategy & Process Roadmap", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "4-phase chevron roadmap with alternating milestone cards."},
    "investment_portfolio_wheel": {"builder": build_investment_portfolio_wheel, "title": "Investment Portfolio & Asset Allocation Diagram", "default_palette": "emerald_cream", "default_width": 4000, "default_height": 3000, "description": "Concentric sunburst AUM allocation wheel with asset-class bars."},
    "office_workspace_grid": {"builder": build_office_workspace_grid, "title": "Modern Office Equipment & Productivity Icons", "default_palette": "pastel_minimal", "default_width": 4000, "default_height": 3000, "description": "8 productivity and office equipment icons in unified stroke style."},
    "revenue_comparison_matrix": {"builder": build_revenue_comparison_matrix, "title": "Revenue Comparison Matrix & Executive Scorecard", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "Executive KPI header tiles and regional actual-vs-target comparison bars."},
    "global_trade_logistics": {"builder": build_global_trade_logistics, "title": "Global Trade & Supply Chain Network", "default_palette": "ocean_blue", "default_width": 4000, "default_height": 3000, "description": "Central meridian globe connected to 6 regional supply-chain hubs."},
    "business_communication_hub": {"builder": build_business_communication_hub, "title": "Enterprise Communication & Collaboration Hub", "default_palette": "corporate_blue", "default_width": 4000, "default_height": 3000, "description": "Central workspace messaging hub with 6 hexagonal channel nodes."},
}
