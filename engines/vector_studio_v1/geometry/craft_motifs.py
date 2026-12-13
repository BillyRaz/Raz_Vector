"""Reusable artist-directed craft, seasonal, botanical, embroidery & cultural geometry builders.

Pure canonical PathCmd builders (quadratic/cubic Bézier curves & closed polygons)
for Volume 02: Christmas/Winter, Embroidery Outlines, Ramadan/Eid, Valentine's,
Stencils/Cutting, Wedding/Floral, and Traditional Textiles.
"""

from __future__ import annotations

import math
from typing import Tuple

from core.scene import Group, PathCmd
from core.style import Style
from core.transform import Transform
from geometry.curves import arc_to_cubic, catmull_rom_to_cubic
from geometry.primitives import diamond_points, petal_commands

Point = Tuple[float, float]


def heart_commands(cx: float, cy: float, width: float, height: float) -> list[PathCmd]:
    """Smooth, classic commercial cubic Bézier heart centered around (cx, cy)."""
    hw = width * 0.5
    top_dip = cy - height * 0.24
    top_lobe = cy - height * 0.52
    bot_tip = cy + height * 0.50
    return [
        ("M", cx, top_dip),
        ("C", cx - hw * 0.15, top_lobe - height * 0.08, cx - hw * 0.98, top_lobe - height * 0.04, cx - hw, cy - height * 0.12),
        ("C", cx - hw * 1.02, cy + height * 0.18, cx - hw * 0.44, cy + height * 0.34, cx, bot_tip),
        ("C", cx + hw * 0.44, cy + height * 0.34, cx + hw * 1.02, cy + height * 0.18, cx + hw, cy - height * 0.12),
        ("C", cx + hw * 0.98, top_lobe - height * 0.04, cx + hw * 0.15, top_lobe - height * 0.08, cx, top_dip),
        ("Z",),
    ]


def paisley_commands(cx: float, cy: float, scale: float, flip_x: bool = False) -> list[PathCmd]:
    """Classic South Asian / Persian curved teardrop paisley (boteh/kairi) as smooth cubic Béziers."""
    sx = -scale if flip_x else scale
    sy = scale

    def p(dx: float, dy: float) -> Point:
        return (cx + dx * sx, cy + dy * sy)

    # Bottom round belly -> sweeping right curve -> curled top beak -> concave inner waist
    p0 = p(0.05, 0.95)
    p1 = p(0.78, 0.30)
    p2 = p(0.42, -0.78)
    p3 = p(-0.46, -0.78)  # curled boteh beak tip
    p4 = p(-0.08, -0.48)  # tucked inner neck under hook
    p5 = p(-0.64, 0.32)

    return [
        ("M", *p0),
        ("C", *p(0.58, 0.95), *p(0.88, 0.65), *p1),
        ("C", *p(0.68, -0.05), *p(0.72, -0.42), *p2),
        ("C", *p(0.14, -1.08), *p(-0.28, -1.06), *p3),
        ("C", *p(-0.24, -0.84), *p(-0.02, -0.72), *p4),
        ("C", *p(-0.16, -0.22), *p(-0.68, -0.06), *p5),
        ("C", *p(-0.60, 0.72), *p(-0.36, 0.95), *p0),
        ("Z",),
    ]


def ogee_arch_commands(cx: float, bottom_y: float, width: float, height: float) -> list[PathCmd]:
    """Traditional Islamic pointed ogee architectural arch (closed silhouette)."""
    hw = width * 0.5
    spring_y = bottom_y - height * 0.54
    top_y = bottom_y - height
    return [
        ("M", cx - hw, bottom_y),
        ("L", cx - hw, spring_y),
        ("C", cx - hw, spring_y - height * 0.22, cx - hw * 0.38, top_y + height * 0.16, cx, top_y),
        ("C", cx + hw * 0.38, top_y + height * 0.16, cx + hw, spring_y - height * 0.22, cx + hw, spring_y),
        ("L", cx + hw, bottom_y),
        ("Z",),
    ]


def crescent_moon_commands(cx: float, cy: float, r_outer: float, r_inner: float, offset_x: float, offset_y: float = 0.0) -> list[PathCmd]:
    """Clean geometric crescent moon constructed from two smooth cubic Bézier arcs."""
    # Compute exact intersection points of outer circle (cx, cy, r_outer) and inner circle (cx+offset_x, cy+offset_y, r_inner)
    d = math.hypot(offset_x, offset_y)
    if d <= abs(r_outer - r_inner) or d >= (r_outer + r_inner):
        # Fallback safe geometry
        offset_x = r_outer * 0.42
        offset_y = -r_outer * 0.12
        r_inner = r_outer * 0.84
        d = math.hypot(offset_x, offset_y)

    a = (r_outer * r_outer - r_inner * r_inner + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r_outer * r_outer - a * a))
    ux, uy = offset_x / d, offset_y / d
    px, py = cx + a * ux, cy + a * uy
    i1x, i1y = px + h * (-uy), py + h * ux
    i2x, i2y = px - h * (-uy), py - h * ux

    icx, icy = cx + offset_x, cy + offset_y

    a1_out = math.degrees(math.atan2(i1y - cy, i1x - cx))
    a2_out = math.degrees(math.atan2(i2y - cy, i2x - cx))
    # Choose the outer arc sweep whose midpoint lies OUTSIDE the inner circle
    d_out_pos = (a2_out - a1_out) % 360.0
    d_out_neg = d_out_pos - 360.0
    mid_out_pos = math.radians(a1_out + d_out_pos * 0.5)
    mx_o, my_o = cx + r_outer * math.cos(mid_out_pos), cy + r_outer * math.sin(mid_out_pos)
    diff_out = d_out_pos if math.hypot(mx_o - icx, my_o - icy) > r_inner else d_out_neg

    a1_in = math.degrees(math.atan2(i2y - icy, i2x - icx))
    a2_in = math.degrees(math.atan2(i1y - icy, i1x - icx))
    # Choose the inner arc sweep whose midpoint lies INSIDE the outer circle (concave cutout)
    d_in_pos = (a2_in - a1_in) % 360.0
    d_in_neg = d_in_pos - 360.0
    mid_in_pos = math.radians(a1_in + d_in_pos * 0.5)
    mx_i, my_i = icx + r_inner * math.cos(mid_in_pos), icy + r_inner * math.sin(mid_in_pos)
    diff_in = d_in_pos if math.hypot(mx_i - cx, my_i - cy) < r_outer else d_in_neg

    outer_arc = arc_to_cubic(cx, cy, r_outer, r_outer, a1_out, a1_out + diff_out, move_to=True)
    inner_arc = arc_to_cubic(icx, icy, r_inner, r_inner, a1_in, a1_in + diff_in, move_to=False)
    return outer_arc + inner_arc + [("Z",)]


def draw_snowflake(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    style: Style,
    accent_style: Style | None = None,
    detail: int = 2,
) -> None:
    """Crisp 6-fold crystalline vector snowflake with chevron branches and center hex."""
    for i in range(6):
        ang = math.radians(i * 60.0 - 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        # Main crystal arm
        g.add_line(cx, cy, cx + radius * ca, cy + radius * sa, style)
        # Chevron branches
        for frac, blen in ((0.42, 0.24), (0.70, 0.20))[:detail]:
            bx, by = cx + radius * frac * ca, cy + radius * frac * sa
            tip_l = (bx + radius * blen * (0.55 * ca + 0.82 * nx), by + radius * blen * (0.55 * sa + 0.82 * ny))
            tip_r = (bx + radius * blen * (0.55 * ca - 0.82 * nx), by + radius * blen * (0.55 * sa - 0.82 * ny))
            g.add_polyline([tip_l, (bx, by), tip_r], style)
        # Diamond crystal tip
        if accent_style:
            tx, ty = cx + radius * 0.92 * ca, cy + radius * 0.92 * sa
            g.add_polygon(diamond_points(tx, ty, radius * 0.08, radius * 0.08), accent_style)


def draw_botanical_sprig(
    g: Group,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    bend: float,
    leaf_count: int,
    leaf_len: float,
    stem_style: Style,
    leaf_style: Style,
) -> None:
    """Graceful curved botanical stem with paired leaves along a quadratic Bézier spine."""
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    dx, dy = x1 - x0, y1 - y0
    dist = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / dist, dx / dist
    qcx, qcy = mx + nx * bend, my + ny * bend

    g.add_path([("M", x0, y0), ("Q", qcx, qcy, x1, y1)], stem_style)

    for i in range(1, leaf_count + 1):
        t = i / (leaf_count + 0.6)
        mt = 1.0 - t
        px = mt * mt * x0 + 2 * mt * t * qcx + t * t * x1
        py = mt * mt * y0 + 2 * mt * t * qcy + t * t * y1
        tx = 2 * mt * (qcx - x0) + 2 * t * (x1 - qcx)
        ty = 2 * mt * (qcy - y0) + 2 * t * (y1 - qcy)
        base_ang = math.degrees(math.atan2(ty, tx))
        sz = leaf_len * (1.0 - 0.35 * abs(t - 0.45))
        g.add_path(petal_commands(px, py, sz, sz * 0.42, base_ang - 42.0), leaf_style)
        g.add_path(petal_commands(px, py, sz, sz * 0.42, base_ang + 42.0), leaf_style)
    # Terminal leaf at tip
    end_ang = math.degrees(math.atan2(y1 - qcy, x1 - qcx))
    g.add_path(petal_commands(x1, y1, leaf_len * 0.78, leaf_len * 0.32, end_ang), leaf_style)


def draw_floral_rosette(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    petals: int,
    outer_style: Style,
    inner_style: Style,
    core_style: Style,
) -> None:
    """Multi-tier botanical blossom rosette suitable for both color artwork and outline embroidery."""
    step = 360.0 / max(4, petals)
    for i in range(petals):
        g.add_path(petal_commands(cx, cy, radius, radius * 0.42, i * step - 90.0), outer_style)
    for i in range(petals):
        g.add_path(petal_commands(cx, cy, radius * 0.62, radius * 0.28, i * step - 90.0 + step * 0.5), inner_style)
    g.add_circle(cx, cy, radius * 0.20, core_style)


# ---------------------------------------------------------------------------
# Expanded Volume 02 Motif Library (Botanical, Cultural, Holiday, Ornamental)
# ---------------------------------------------------------------------------

def draw_rose(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    outer_style: Style,
    mid_style: Style,
    inner_style: Style,
    outline_only: bool = False,
) -> None:
    """Layered spiral cupped rose blossom (distinct from flat radial rosettes).

    When outline_only=True, petals are drawn with white-filled occluding strokes or
    cleanly spaced concentric arcs so tracing lines never tangle.
    """
    # Outer 5 cupped petals
    for i in range(5):
        ang = math.radians(i * 72.0 - 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        p0 = (cx + radius * 0.28 * ca - radius * 0.34 * nx, cy + radius * 0.28 * sa - radius * 0.34 * ny)
        p1 = (cx + radius * 0.96 * ca - radius * 0.56 * nx, cy + radius * 0.96 * sa - radius * 0.56 * ny)
        p2 = (cx + radius * 0.96 * ca + radius * 0.56 * nx, cy + radius * 0.96 * sa + radius * 0.56 * ny)
        p3 = (cx + radius * 0.28 * ca + radius * 0.34 * nx, cy + radius * 0.28 * sa + radius * 0.34 * ny)
        g.add_path([("M", *p0), ("C", *p1, *p2, *p3), ("Z",)], outer_style)

    # Middle 5 staggered cupped petals
    r2 = radius * 0.68
    for i in range(5):
        ang = math.radians(i * 72.0 - 54.0)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        p0 = (cx + r2 * 0.20 * ca - r2 * 0.32 * nx, cy + r2 * 0.20 * sa - r2 * 0.32 * ny)
        p1 = (cx + r2 * 0.98 * ca - r2 * 0.54 * nx, cy + r2 * 0.98 * sa - r2 * 0.54 * ny)
        p2 = (cx + r2 * 0.98 * ca + r2 * 0.54 * nx, cy + r2 * 0.98 * sa + r2 * 0.54 * ny)
        p3 = (cx + r2 * 0.20 * ca + r2 * 0.32 * nx, cy + r2 * 0.20 * sa + r2 * 0.32 * ny)
        g.add_path([("M", *p0), ("C", *p1, *p2, *p3), ("Z",)], mid_style)

    # Inner spiral bud (3 tight petals + spiral core)
    r3 = radius * 0.38
    g.add_circle(cx, cy, r3, inner_style)
    if not outline_only:
        # Clean spiral curl inside bud
        pts: list[Point] = []
        for k in range(28):
            t = k / 27.0
            a = t * 3.6 * math.pi
            rr = r3 * 0.78 * (1.0 - t * 0.85)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        g.add_path(catmull_rom_to_cubic(pts, closed=False), outer_style)
    else:
        # Clean concentric swirl stroke for tracing clarity
        pts = []
        for k in range(22):
            t = k / 21.0
            a = t * 2.8 * math.pi
            rr = r3 * 0.72 * (1.0 - t * 0.82)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        g.add_path(catmull_rom_to_cubic(pts, closed=False), Style(stroke=outer_style.stroke, stroke_width=outer_style.stroke_width * 0.85))


def draw_lotus(
    g: Group,
    cx: float,
    cy: float,
    width: float,
    height: float,
    outer_style: Style,
    inner_style: Style,
    base_style: Style | None = None,
) -> None:
    """Traditional symmetrical Indian/South Asian lotus blossom with layered pointed petals."""
    by = cy + height * 0.38
    # Outer wide flanking petals
    for side in (-1.0, 1.0):
        g.add_path([
            ("M", cx, by),
            ("C", cx + side * width * 0.36, by - height * 0.04, cx + side * width * 0.56, by - height * 0.30, cx + side * width * 0.50, by - height * 0.54),
            ("C", cx + side * width * 0.30, by - height * 0.44, cx + side * width * 0.14, by - height * 0.24, cx, by),
            ("Z",),
        ], outer_style)
    # Mid upright flanking petals
    for side in (-1.0, 1.0):
        g.add_path([
            ("M", cx, by),
            ("C", cx + side * width * 0.32, by - height * 0.24, cx + side * width * 0.38, by - height * 0.62, cx + side * width * 0.24, by - height * 0.84),
            ("C", cx + side * width * 0.10, by - height * 0.62, cx + side * width * 0.06, by - height * 0.30, cx, by),
            ("Z",),
        ], inner_style)
    # Central tall pointed crown petal
    g.add_path([
        ("M", cx, by),
        ("C", cx - width * 0.18, by - height * 0.30, cx - width * 0.16, by - height * 0.72, cx, by - height),
        ("C", cx + width * 0.16, by - height * 0.72, cx + width * 0.18, by - height * 0.30, cx, by),
        ("Z",),
    ], outer_style)
    # Calyx base
    if base_style is not None:
        g.add_path([
            ("M", cx - width * 0.16, by + height * 0.04),
            ("Q", cx, by + height * 0.18, cx + width * 0.16, by + height * 0.04),
            ("Q", cx, by - height * 0.04, cx - width * 0.16, by + height * 0.04),
            ("Z",),
        ], base_style)


def draw_peony(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    outer_style: Style,
    mid_style: Style,
    core_style: Style,
) -> None:
    """Lush ruffled peony blossom with scalloped multi-lobed petals."""
    # Outer 7 ruffled petals
    for i in range(7):
        ang = math.radians(i * (360.0 / 7.0) - 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        tip_x, tip_y = cx + radius * ca, cy + radius * sa
        l_x, l_y = cx + radius * 0.84 * ca - radius * 0.38 * nx, cy + radius * 0.84 * sa - radius * 0.38 * ny
        r_x, r_y = cx + radius * 0.84 * ca + radius * 0.38 * nx, cy + radius * 0.84 * sa + radius * 0.38 * ny
        g.add_path([
            ("M", cx, cy),
            ("C", cx + radius * 0.34 * ca - radius * 0.42 * nx, cy + radius * 0.34 * sa - radius * 0.42 * ny, l_x, l_y, tip_x, tip_y),
            ("C", r_x, r_y, cx + radius * 0.34 * ca + radius * 0.42 * nx, cy + radius * 0.34 * sa + radius * 0.42 * ny, cx, cy),
            ("Z",),
        ], outer_style)
    # Inner 5 lush petals
    r2 = radius * 0.64
    for i in range(5):
        ang = math.radians(i * 72.0 - 54.0)
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        tip_x, tip_y = cx + r2 * ca, cy + r2 * sa
        g.add_path([
            ("M", cx, cy),
            ("C", cx + r2 * 0.45 * ca - r2 * 0.46 * nx, cy + r2 * 0.45 * sa - r2 * 0.46 * ny,
             cx + r2 * 0.90 * ca - r2 * 0.34 * nx, cy + r2 * 0.90 * sa - r2 * 0.34 * ny, tip_x, tip_y),
            ("C", cx + r2 * 0.90 * ca + r2 * 0.34 * nx, cy + r2 * 0.90 * sa + r2 * 0.34 * ny,
             cx + r2 * 0.45 * ca + r2 * 0.46 * nx, cy + r2 * 0.45 * sa + r2 * 0.46 * ny, cx, cy),
            ("Z",),
        ], mid_style)
    # Stamen cluster core
    g.add_circle(cx, cy, radius * 0.22, core_style)


def draw_lily(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    petal_style: Style,
    accent_style: Style,
    stamen_style: Style,
) -> None:
    """Elegant 6-petal reflexed lily with slender radiating stamens."""
    for i in range(6):
        ang = i * 60.0 - 90.0
        st = petal_style if i % 2 == 0 else accent_style
        g.add_path(petal_commands(cx, cy, radius, radius * 0.30, ang), st)
    for i in range(6):
        ang = math.radians(i * 60.0 - 60.0)
        tx = cx + radius * 0.48 * math.cos(ang)
        ty = cy + radius * 0.48 * math.sin(ang)
        g.add_line(cx, cy, tx, ty, stamen_style)
        g.add_circle(tx, ty, radius * 0.045, stamen_style)


def draw_eucalyptus_sprig(
    g: Group,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    bend: float,
    pairs: int,
    leaf_r: float,
    stem_style: Style,
    leaf_style: Style,
) -> None:
    """Modern wedding/editorial eucalyptus branch with round/oval silver-dollar leaves."""
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    dx, dy = x1 - x0, y1 - y0
    dist = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / dist, dx / dist
    qcx, qcy = mx + nx * bend, my + ny * bend
    g.add_path([("M", x0, y0), ("Q", qcx, qcy, x1, y1)], stem_style)

    for i in range(1, pairs + 1):
        t = i / (pairs + 0.7)
        mt = 1.0 - t
        px = mt * mt * x0 + 2 * mt * t * qcx + t * t * x1
        py = mt * mt * y0 + 2 * mt * t * qcy + t * t * y1
        tx = 2 * mt * (qcx - x0) + 2 * t * (x1 - qcx)
        ty = 2 * mt * (qcy - y0) + 2 * t * (y1 - qcy)
        td = max(1.0, math.hypot(tx, ty))
        lnx, lny = -ty / td, tx / td
        r = leaf_r * (1.0 - 0.35 * t)
        for side in (-1.0, 1.0):
            lx = px + side * lnx * r * 1.15
            ly = py + side * lny * r * 1.15
            g.add_circle(lx, ly, r, leaf_style)
    g.add_circle(x1, y1, leaf_r * 0.65, leaf_style)


def draw_fern_frond(
    g: Group,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    bend: float,
    leaflets: int,
    max_len: float,
    stem_style: Style,
    leaf_style: Style,
) -> None:
    """Delicate tapered fern frond with slender paired pinnae."""
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    dx, dy = x1 - x0, y1 - y0
    dist = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / dist, dx / dist
    qcx, qcy = mx + nx * bend, my + ny * bend
    g.add_path([("M", x0, y0), ("Q", qcx, qcy, x1, y1)], stem_style)

    for i in range(1, leaflets + 1):
        t = i / (leaflets + 0.5)
        mt = 1.0 - t
        px = mt * mt * x0 + 2 * mt * t * qcx + t * t * x1
        py = mt * mt * y0 + 2 * mt * t * qcy + t * t * y1
        tx = 2 * mt * (qcx - x0) + 2 * t * (x1 - qcx)
        ty = 2 * mt * (qcy - y0) + 2 * t * (y1 - qcy)
        base_ang = math.degrees(math.atan2(ty, tx))
        sz = max_len * math.sin(t * math.pi * 0.85 + 0.2)
        g.add_path(petal_commands(px, py, sz, sz * 0.24, base_ang - 58.0), leaf_style)
        g.add_path(petal_commands(px, py, sz, sz * 0.24, base_ang + 58.0), leaf_style)


def draw_ornamental_scroll(
    g: Group,
    cx: float,
    cy: float,
    width: float,
    height: float,
    style: Style,
    flip_x: bool = False,
) -> None:
    """Classical S-curve scrollwork flourish with spiral terminal curls."""
    sx = -1.0 if flip_x else 1.0
    hw, hh = width * 0.5, height * 0.5
    pts = [
        (cx - sx * hw * 0.85, cy + hh * 0.25),
        (cx - sx * hw * 0.95, cy - hh * 0.20),
        (cx - sx * hw * 0.55, cy - hh * 0.65),
        (cx - sx * hw * 0.08, cy - hh * 0.15),
        (cx + sx * hw * 0.35, cy + hh * 0.55),
        (cx + sx * hw * 0.85, cy + hh * 0.42),
        (cx + sx * hw * 0.92, cy - hh * 0.05),
        (cx + sx * hw * 0.65, cy - hh * 0.22),
    ]
    g.add_path(catmull_rom_to_cubic(pts, closed=False), style)


def draw_butterfly(
    g: Group,
    cx: float,
    cy: float,
    span: float,
    wing_style: Style,
    inner_style: Style,
    body_style: Style,
) -> None:
    """Symmetrical decorative butterfly with upper/lower wings, inner cutouts, and antennae."""
    hw = span * 0.5
    for side in (-1.0, 1.0):
        # Upper wing
        g.add_path([
            ("M", cx + side * hw * 0.06, cy - hw * 0.08),
            ("C", cx + side * hw * 0.45, cy - hw * 0.72, cx + side * hw * 1.05, cy - hw * 0.68, cx + side * hw * 0.96, cy - hw * 0.12),
            ("C", cx + side * hw * 0.90, cy + hw * 0.18, cx + side * hw * 0.40, cy + hw * 0.14, cx + side * hw * 0.06, cy + hw * 0.06),
            ("Z",),
        ], wing_style)
        # Lower wing
        g.add_path([
            ("M", cx + side * hw * 0.06, cy + hw * 0.08),
            ("C", cx + side * hw * 0.55, cy + hw * 0.14, cx + side * hw * 0.78, cy + hw * 0.52, cx + side * hw * 0.54, cy + hw * 0.70),
            ("C", cx + side * hw * 0.30, cy + hw * 0.84, cx + side * hw * 0.10, cy + hw * 0.52, cx + side * hw * 0.05, cy + hw * 0.24),
            ("Z",),
        ], wing_style)
        # Inner ornamental eyespots
        g.add_circle(cx + side * hw * 0.58, cy - hw * 0.24, hw * 0.14, inner_style)
        g.add_circle(cx + side * hw * 0.38, cy + hw * 0.44, hw * 0.10, inner_style)
        # Antenna
        g.add_path([
            ("M", cx + side * hw * 0.03, cy - hw * 0.26),
            ("Q", cx + side * hw * 0.14, cy - hw * 0.54, cx + side * hw * 0.26, cy - hw * 0.60),
        ], body_style)
        g.add_circle(cx + side * hw * 0.26, cy - hw * 0.60, hw * 0.03, body_style)
    # Thorax & abdomen
    g.add_ellipse(cx, cy + hw * 0.06, hw * 0.06, hw * 0.34, body_style)
    g.add_circle(cx, cy - hw * 0.26, hw * 0.065, body_style)


def draw_ornate_paisley(
    g: Group,
    cx: float,
    cy: float,
    scale: float,
    outer_style: Style,
    inner_style: Style,
    detail_style: Style,
    flip_x: bool = False,
) -> None:
    """Richly ornamented South Asian paisley with nested inner contour, micro-beads & floral core."""
    g.add_path(paisley_commands(cx, cy, scale, flip_x=flip_x), outer_style)
    sx = -1.0 if flip_x else 1.0
    g.add_path(paisley_commands(cx + sx * scale * 0.02, cy + scale * 0.06, scale * 0.72, flip_x=flip_x), inner_style)
    # Interior floral core inside belly
    by = cy + scale * 0.34
    bx = cx + sx * scale * 0.04
    for i in range(6):
        g.add_path(petal_commands(bx, by, scale * 0.26, scale * 0.11, i * 60.0), detail_style)
    g.add_circle(bx, by, scale * 0.08, inner_style)
    # Delicate bead trail climbing toward the curled beak
    for dx, dy, r in ((0.18, -0.08, 0.055), (0.20, -0.28, 0.045), (0.12, -0.46, 0.038)):
        g.add_circle(cx + sx * scale * dx, cy + scale * dy, scale * r, detail_style)


def cusped_arch_commands(cx: float, bottom_y: float, width: float, height: float, cusps: int = 5) -> list[PathCmd]:
    """Mughal / South Asian multifoil scalloped architectural arch (closed path)."""
    hw = width * 0.5
    spring_y = bottom_y - height * 0.56
    top_y = bottom_y - height
    cmds: list[PathCmd] = [("M", cx - hw, bottom_y), ("L", cx - hw, spring_y)]
    # Left rising cusped curve from (cx - hw, spring_y) to (cx, top_y)
    for i in range(cusps):
        t0 = i / cusps
        t1 = (i + 1) / cusps
        x0 = cx - hw * (1.0 - t0)
        y0 = spring_y - (spring_y - top_y) * (t0 ** 0.78)
        x1 = cx - hw * (1.0 - t1)
        y1 = spring_y - (spring_y - top_y) * (t1 ** 0.78)
        mx = (x0 + x1) * 0.5 - width * 0.035
        my = (y0 + y1) * 0.5 - height * 0.045
        cmds.append(("Q", mx, my, x1, y1))
    # Right descending cusped curve from (cx, top_y) to (cx + hw, spring_y)
    for i in range(cusps):
        t0 = i / cusps
        t1 = (i + 1) / cusps
        x0 = cx + hw * t0
        y0 = top_y + (spring_y - top_y) * (t0 ** 1.28)
        x1 = cx + hw * t1
        y1 = top_y + (spring_y - top_y) * (t1 ** 1.28)
        mx = (x0 + x1) * 0.5 + width * 0.035
        my = (y0 + y1) * 0.5 - height * 0.045
        cmds.append(("Q", mx, my, x1, y1))
    cmds.extend([("L", cx + hw, bottom_y), ("Z",)])
    return cmds


def draw_ajrak_star(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    primary_style: Style,
    secondary_style: Style,
    center_style: Style,
) -> None:
    """Traditional Sindhi/Ajrak-inspired 8-fold interlocking geometric star tile motif."""
    # Two rotated squares forming an 8-point star (Rub el Hizb)
    for rot in (0.0, 45.0):
        pts = []
        for i in range(4):
            ang = math.radians(rot + i * 90.0 + 45.0)
            pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
        g.add_polygon(pts, primary_style)
    # Inner 8-pointed star
    spts = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90.0)
        r = radius * (0.68 if i % 2 == 0 else 0.34)
        spts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    g.add_polygon(spts, secondary_style)
    g.add_circle(cx, cy, radius * 0.18, center_style)


def draw_phulkari_diamond(
    g: Group,
    cx: float,
    cy: float,
    half_w: float,
    half_h: float,
    outer_style: Style,
    mid_style: Style,
    inner_style: Style,
) -> None:
    """Stepped geometric diamond inspired by traditional Punjabi Phulkari textile geometry."""
    steps = 4
    pts: list[Point] = []
    # Top-right stepped edge
    for i in range(steps):
        x0 = cx + half_w * (i / steps)
        y0 = cy - half_h * (1.0 - i / steps)
        x1 = cx + half_w * ((i + 1) / steps)
        pts.extend([(x0, y0), (x1, y0)])
    pts.append((cx + half_w, cy))
    # Bottom-right stepped edge
    for i in range(steps):
        x0 = cx + half_w * (1.0 - i / steps)
        y0 = cy + half_h * (i / steps)
        y1 = cy + half_h * ((i + 1) / steps)
        pts.extend([(x0, y0), (x0, y1)])
    pts.append((cx, cy + half_h))
    # Bottom-left stepped edge
    for i in range(steps):
        x0 = cx - half_w * (i / steps)
        y0 = cy + half_h * (1.0 - i / steps)
        x1 = cx - half_w * ((i + 1) / steps)
        pts.extend([(x0, y0), (x1, y0)])
    pts.append((cx - half_w, cy))
    # Top-left stepped edge
    for i in range(steps):
        x0 = cx - half_w * (1.0 - i / steps)
        y0 = cy - half_h * (i / steps)
        y1 = cy - half_h * ((i + 1) / steps)
        pts.extend([(x0, y0), (x0, y1)])
    g.add_polygon(pts, outer_style)
    g.add_polygon(diamond_points(cx, cy, half_w * 0.56, half_h * 0.56), mid_style)
    g.add_polygon(diamond_points(cx, cy, half_w * 0.24, half_h * 0.24), inner_style)


def draw_pine_tree(
    g: Group,
    cx: float,
    bottom_y: float,
    width: float,
    height: float,
    foliage_style: Style,
    trunk_style: Style,
    tiers: int = 4,
    star_style: Style | None = None,
) -> None:
    """Clean layered festive pine tree with crisp tiered branches and optional star topper."""
    trunk_h = height * 0.14
    trunk_w = width * 0.14
    g.add_rect(cx - trunk_w * 0.5, bottom_y - trunk_h, trunk_w, trunk_h, trunk_style)
    tree_h = height - trunk_h
    top_y = bottom_y - height
    for t in range(tiers):
        frac0 = t / tiers
        frac1 = min(1.0, (t + 1.38) / tiers)
        y_top = top_y + tree_h * frac0 * 0.85
        y_bot = top_y + tree_h * frac1
        if t == tiers - 1:
            y_bot = bottom_y - trunk_h + height * 0.02
        hw = width * 0.5 * (0.34 + 0.66 * (t / max(1, tiers - 1)))
        g.add_path([
            ("M", cx, y_top),
            ("Q", cx + hw * 0.52, (y_top + y_bot) * 0.55, cx + hw, y_bot),
            ("Q", cx, y_bot - height * 0.03, cx - hw, y_bot),
            ("Q", cx - hw * 0.52, (y_top + y_bot) * 0.55, cx, y_top),
            ("Z",),
        ], foliage_style)
    if star_style is not None:
        spts = []
        sr = width * 0.12
        for i in range(10):
            ang = math.radians(i * 36.0 - 90.0)
            r = sr if i % 2 == 0 else sr * 0.44
            spts.append((cx + r * math.cos(ang), top_y - sr * 0.2 + r * math.sin(ang)))
        g.add_polygon(spts, star_style)


def draw_reindeer_silhouette(
    g: Group,
    cx: float,
    cy: float,
    scale: float,
    style: Style,
    flip_x: bool = False,
) -> None:
    """Graceful standing stag/reindeer silhouette with branched antlers."""
    sx = -scale if flip_x else scale
    sy = scale

    def p(dx: float, dy: float) -> Point:
        return (cx + dx * sx, cy + dy * sy)

    # Smooth closed body + neck + head + legs silhouette
    body = [
        ("M", *p(-0.62, 0.02)),   # tail base
        ("C", *p(-0.74, -0.06), *p(-0.78, -0.14), *p(-0.70, -0.16)),  # tail
        ("C", *p(-0.56, -0.10), *p(-0.22, -0.14), *p(0.18, -0.16)),   # back
        ("C", *p(0.32, -0.26), *p(0.40, -0.48), *p(0.44, -0.66)),     # neck back
        ("C", *p(0.50, -0.74), *p(0.62, -0.72), *p(0.76, -0.62)),     # snout top
        ("C", *p(0.80, -0.58), *p(0.76, -0.50), *p(0.60, -0.48)),     # jaw
        ("C", *p(0.54, -0.34), *p(0.52, -0.12), *p(0.46, 0.08)),      # chest
        ("L", *p(0.52, 0.46)),    # front leg 1
        ("L", *p(0.60, 0.86)),
        ("L", *p(0.50, 0.86)),
        ("L", *p(0.40, 0.46)),
        ("L", *p(0.34, 0.16)),
        ("L", *p(0.24, 0.86)),    # front leg 2
        ("L", *p(0.14, 0.86)),
        ("L", *p(0.20, 0.22)),
        ("C", *p(0.02, 0.26), *p(-0.24, 0.24), *p(-0.38, 0.18)),      # belly
        ("L", *p(-0.46, 0.50)),   # hind leg 1
        ("L", *p(-0.36, 0.86)),
        ("L", *p(-0.46, 0.86)),
        ("L", *p(-0.58, 0.50)),
        ("L", *p(-0.56, 0.20)),
        ("L", *p(-0.74, 0.86)),   # hind leg 2
        ("L", *p(-0.84, 0.86)),
        ("L", *p(-0.68, 0.22)),
        ("C", *p(-0.68, 0.10), *p(-0.66, 0.04), *p(-0.62, 0.02)),
        ("Z",),
    ]
    g.add_path(body, style)
    # Antlers (thick rounded strokes matching fill)
    antler_col = style.fill if (style.fill and not style.fill.startswith("url(")) else style.stroke
    ast = Style(stroke=antler_col, stroke_width=max(10.0, scale * 0.055))
    g.add_path([("M", *p(0.46, -0.68)), ("Q", *p(0.38, -0.92), *p(0.20, -1.04))], ast)
    g.add_path([("M", *p(0.36, -0.86)), ("L", *p(0.46, -1.04))], ast)
    g.add_path([("M", *p(0.28, -0.96)), ("L", *p(0.30, -1.12))], ast)
    g.add_path([("M", *p(0.52, -0.68)), ("Q", *p(0.54, -0.92), *p(0.44, -1.08))], ast)
    g.add_path([("M", *p(0.52, -0.88)), ("L", *p(0.66, -0.98))], ast)


def draw_snowman(
    g: Group,
    cx: float,
    bottom_y: float,
    height: float,
    snow_style: Style,
    hat_style: Style,
    scarf_style: Style,
    carrot_style: Style,
    dark_style: Style,
) -> None:
    """Charming festive snowman with top hat, scarf, buttons, carrot nose, and stick arms."""
    r1 = height * 0.23
    r2 = height * 0.165
    r3 = height * 0.12
    y1 = bottom_y - r1
    y2 = y1 - r1 * 0.80 - r2 * 0.72
    y3 = y2 - r2 * 0.76 - r3 * 0.74
    # Stick arms
    arm_st = Style(stroke=dark_style.fill or dark_style.stroke, stroke_width=max(6.0, height * 0.015))
    for side in (-1.0, 1.0):
        g.add_line(cx + side * r2 * 0.85, y2 - r2 * 0.1, cx + side * r1 * 1.45, y2 - r2 * 0.65, arm_st)
        g.add_line(cx + side * r1 * 1.22, y2 - r2 * 0.45, cx + side * r1 * 1.38, y2 - r2 * 0.88, arm_st)
    # Snowballs
    g.add_circle(cx, y1, r1, snow_style)
    g.add_circle(cx, y2, r2, snow_style)
    g.add_circle(cx, y3, r3, snow_style)
    # Scarf
    g.add_rect(cx - r3 * 0.92, y3 + r3 * 0.66, r3 * 1.84, r3 * 0.42, scarf_style, rx=r3 * 0.16)
    g.add_rect(cx + r3 * 0.25, y3 + r3 * 0.95, r3 * 0.48, r2 * 1.05, scarf_style, rx=r3 * 0.12)
    # Top hat
    hat_y = y3 - r3 * 0.82
    g.add_rect(cx - r3 * 1.20, hat_y - r3 * 0.18, r3 * 2.40, r3 * 0.24, hat_style, rx=r3 * 0.10)
    g.add_rect(cx - r3 * 0.76, hat_y - r3 * 1.25, r3 * 1.52, r3 * 1.12, hat_style, rx=r3 * 0.08)
    g.add_rect(cx - r3 * 0.76, hat_y - r3 * 0.42, r3 * 1.52, r3 * 0.24, scarf_style)
    # Eyes, buttons & carrot nose
    g.add_circle(cx - r3 * 0.34, y3 - r3 * 0.18, r3 * 0.11, dark_style)
    g.add_circle(cx + r3 * 0.34, y3 - r3 * 0.18, r3 * 0.11, dark_style)
    g.add_polygon([(cx, y3 + r3 * 0.02), (cx + r3 * 0.76, y3 + r3 * 0.14), (cx, y3 + r3 * 0.24)], carrot_style)
    for dy in (-0.20, 0.22, 0.62):
        g.add_circle(cx, y2 + r2 * dy, r3 * 0.11, dark_style)


def draw_gift_box(
    g: Group,
    cx: float,
    bottom_y: float,
    width: float,
    height: float,
    box_style: Style,
    lid_style: Style,
    ribbon_style: Style,
) -> None:
    """Wrapped holiday gift box with lid, vertical/horizontal ribbons, and double-loop bow."""
    lid_h = height * 0.22
    body_h = height - lid_h
    bx = cx - width * 0.5
    by = bottom_y - body_h
    g.add_rect(bx, by, width, body_h, box_style, rx=width * 0.04)
    g.add_rect(bx - width * 0.04, by - lid_h, width * 1.08, lid_h, lid_style, rx=width * 0.04)
    # Ribbons
    rw = width * 0.16
    g.add_rect(cx - rw * 0.5, by - lid_h, rw, height, ribbon_style)
    g.add_rect(bx, by + body_h * 0.42, width, rw * 0.85, ribbon_style)
    # Bow loops
    bow_y = by - lid_h
    for side in (-1.0, 1.0):
        g.add_path([
            ("M", cx, bow_y),
            ("C", cx + side * width * 0.16, bow_y - height * 0.28, cx + side * width * 0.42, bow_y - height * 0.24, cx + side * width * 0.34, bow_y - height * 0.04),
            ("C", cx + side * width * 0.26, bow_y + height * 0.04, cx + side * width * 0.10, bow_y + height * 0.02, cx, bow_y),
            ("Z",),
        ], ribbon_style)
    g.add_circle(cx, bow_y - height * 0.02, rw * 0.52, ribbon_style)


def draw_moroccan_lantern(
    g: Group,
    cx: float,
    top_y: float,
    width: float,
    height: float,
    metal_style: Style,
    glass_style: Style,
    glow_style: Style,
) -> None:
    """Ornate hexagonal Moroccan Fanoos lantern with dome, pierced arch panes, and tassel finial."""
    hw = width * 0.5
    ring_r = width * 0.10
    g.add_circle(cx, top_y + ring_r, ring_r, Style(stroke=metal_style.stroke or metal_style.fill, stroke_width=max(6.0, width * 0.03)))
    # Dome cap
    dome_top = top_y + ring_r * 1.9
    dome_bot = dome_top + height * 0.24
    g.add_path([
        ("M", cx - hw * 0.88, dome_bot),
        ("C", cx - hw * 0.84, dome_bot - height * 0.14, cx - hw * 0.26, dome_top + height * 0.04, cx, dome_top),
        ("C", cx + hw * 0.26, dome_top + height * 0.04, cx + hw * 0.84, dome_bot - height * 0.14, cx + hw * 0.88, dome_bot),
        ("Z",),
    ], metal_style)
    # Lantern body
    body_bot = dome_bot + height * 0.48
    g.add_polygon([
        (cx - hw * 0.94, dome_bot),
        (cx + hw * 0.94, dome_bot),
        (cx + hw * 0.72, body_bot),
        (cx - hw * 0.72, body_bot),
    ], glass_style)
    # Central arched window
    g.add_path(ogee_arch_commands(cx, body_bot - height * 0.05, width * 0.44, height * 0.36), glow_style)
    # Frame mullions
    g.add_line(cx - hw * 0.46, dome_bot, cx - hw * 0.36, body_bot, metal_style)
    g.add_line(cx + hw * 0.46, dome_bot, cx + hw * 0.36, body_bot, metal_style)
    # Base & pointed finial
    base_bot = body_bot + height * 0.11
    g.add_polygon([
        (cx - hw * 0.76, body_bot),
        (cx + hw * 0.76, body_bot),
        (cx + hw * 0.90, base_bot),
        (cx - hw * 0.90, base_bot),
    ], metal_style)
    g.add_polygon([
        (cx - hw * 0.22, base_bot),
        (cx + hw * 0.22, base_bot),
        (cx, top_y + height),
    ], metal_style)


def draw_ottoman_lantern(
    g: Group,
    cx: float,
    top_y: float,
    width: float,
    height: float,
    metal_style: Style,
    glass_style: Style,
    glow_style: Style,
) -> None:
    """Bulbous teardrop Ottoman lantern with lattice bands and spire."""
    hw = width * 0.5
    spire_bot = top_y + height * 0.22
    g.add_polygon([(cx, top_y), (cx + hw * 0.42, spire_bot), (cx - hw * 0.42, spire_bot)], metal_style)
    # Bulbous lantern body
    mid_y = spire_bot + height * 0.28
    bot_y = spire_bot + height * 0.58
    g.add_path([
        ("M", cx - hw * 0.44, spire_bot),
        ("C", cx - hw * 1.06, spire_bot + height * 0.16, cx - hw * 0.96, mid_y + height * 0.18, cx - hw * 0.36, bot_y),
        ("L", cx + hw * 0.36, bot_y),
        ("C", cx + hw * 0.96, mid_y + height * 0.18, cx + hw * 1.06, spire_bot + height * 0.16, cx + hw * 0.44, spire_bot),
        ("Z",),
    ], glass_style)
    # Inner glow core
    g.add_ellipse(cx, mid_y, hw * 0.46, height * 0.18, glow_style)
    # Decorative metal collars
    g.add_rect(cx - hw * 0.52, spire_bot - height * 0.02, width * 0.52, height * 0.05, metal_style, rx=4)
    g.add_rect(cx - hw * 0.44, bot_y - height * 0.02, width * 0.44, height * 0.05, metal_style, rx=4)
    g.add_polygon([(cx - hw * 0.22, bot_y + height * 0.03), (cx + hw * 0.22, bot_y + height * 0.03), (cx, top_y + height)], metal_style)


def gift_tag_commands(cx: float, cy: float, width: float, height: float) -> list[PathCmd]:
    """Classic beveled/pointed commercial gift tag outline."""
    hw, hh = width * 0.5, height * 0.5
    sh = height * 0.20
    return [
        ("M", cx - hw * 0.46, cy - hh),
        ("L", cx + hw * 0.46, cy - hh),
        ("L", cx + hw, cy - hh + sh),
        ("L", cx + hw, cy + hh),
        ("L", cx - hw, cy + hh),
        ("L", cx - hw, cy - hh + sh),
        ("Z",),
    ]
