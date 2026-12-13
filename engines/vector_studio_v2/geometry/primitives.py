"""Reusable geometric primitive path builders."""

from __future__ import annotations

import math
from typing import Tuple

from core.scene import PathCmd, _kappa_circle_commands
from geometry.curves import arc_to_cubic

Point = Tuple[float, float]


def regular_polygon_points(
    cx: float,
    cy: float,
    radius: float,
    sides: int,
    rotation_deg: float = -90.0,
) -> list[Point]:
    pts: list[Point] = []
    for i in range(sides):
        ang = math.radians(rotation_deg + (360.0 * i) / sides)
        pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
    return pts


def star_polygon_points(
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    points_count: int,
    rotation_deg: float = -90.0,
) -> list[Point]:
    pts: list[Point] = []
    total = points_count * 2
    for i in range(total):
        r = outer_r if i % 2 == 0 else inner_r
        ang = math.radians(rotation_deg + (360.0 * i) / total)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def ring_compound_commands(cx: float, cy: float, outer_r: float, inner_r: float) -> list[PathCmd]:
    """Annulus / ring as a compound path (use fill_rule='evenodd')."""
    return _kappa_circle_commands(cx, cy, outer_r, outer_r) + _kappa_circle_commands(cx, cy, inner_r, inner_r)


def annular_sector_commands(
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    start_deg: float,
    end_deg: float,
) -> list[PathCmd]:
    """Closed ring segment (ideal for HUD gauges, radial charts, arcane rings)."""
    outer_arc = arc_to_cubic(cx, cy, outer_r, outer_r, start_deg, end_deg, move_to=True)
    inner_arc = arc_to_cubic(cx, cy, inner_r, inner_r, end_deg, start_deg, move_to=False)
    end_rad = math.radians(end_deg)
    ix = cx + inner_r * math.cos(end_rad)
    iy = cy + inner_r * math.sin(end_rad)
    return outer_arc + [("L", ix, iy)] + inner_arc + [("Z",)]


def chamfered_rect_points(
    x: float,
    y: float,
    w: float,
    h: float,
    chamfer: float,
) -> list[Point]:
    c = min(chamfer, w / 2.0, h / 2.0)
    return [
        (x + c, y),
        (x + w - c, y),
        (x + w, y + c),
        (x + w, y + h - c),
        (x + w - c, y + h),
        (x + c, y + h),
        (x, y + h - c),
        (x, y + c),
    ]


def diamond_points(cx: float, cy: float, rx: float, ry: float) -> list[Point]:
    return [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]


def shield_commands(cx: float, cy: float, w: float, h: float) -> list[PathCmd]:
    """Classic crisp geometric heraldic/cyber shield."""
    hw = w / 2.0
    top = cy - h * 0.48
    mid = cy + h * 0.06
    bot = cy + h * 0.52
    return [
        ("M", cx, top),
        ("L", cx + hw, top + h * 0.14),
        ("L", cx + hw * 0.94, mid),
        ("C", cx + hw * 0.88, cy + h * 0.32, cx + hw * 0.44, cy + h * 0.44, cx, bot),
        ("C", cx - hw * 0.44, cy + h * 0.44, cx - hw * 0.88, cy + h * 0.32, cx - hw * 0.94, mid),
        ("L", cx - hw, top + h * 0.14),
        ("Z",),
    ]


def petal_commands(cx: float, cy: float, length: float, width: float, angle_deg: float = -90.0) -> list[PathCmd]:
    """Pointed botanical / ornamental petal starting at (cx, cy)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def pt(along: float, across: float) -> Point:
        return (cx + along * ca + across * nx, cy + along * sa + across * ny)

    p0 = pt(0.0, 0.0)
    p_tip = pt(length, 0.0)
    c1 = pt(length * 0.32, width * 0.55)
    c2 = pt(length * 0.72, width * 0.42)
    c3 = pt(length * 0.72, -width * 0.42)
    c4 = pt(length * 0.32, -width * 0.55)

    return [
        ("M", p0[0], p0[1]),
        ("C", c1[0], c1[1], c2[0], c2[1], p_tip[0], p_tip[1]),
        ("C", c3[0], c3[1], c4[0], c4[1], p0[0], p0[1]),
        ("Z",),
    ]
