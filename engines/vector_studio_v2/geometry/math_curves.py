"""Mathematical geometry generators: rose curves, guilloché, isometric, Lissajous."""

from __future__ import annotations

import math
from typing import Tuple

from core.scene import PathCmd
from geometry.curves import catmull_rom_to_cubic

Point = Tuple[float, float]


def rose_curve_points(
    cx: float,
    cy: float,
    radius: float,
    petals_k: int,
    samples: int = 180,
    phase_deg: float = 0.0,
) -> list[Point]:
    pts: list[Point] = []
    phase = math.radians(phase_deg)
    for i in range(samples):
        t = (2.0 * math.pi * i) / samples
        r = radius * math.cos(petals_k * t)
        pts.append((cx + r * math.cos(t + phase), cy + r * math.sin(t + phase)))
    return pts


def guilloche_epitrochoid(
    cx: float,
    cy: float,
    big_r: float,
    small_r: float,
    pen_d: float,
    samples: int = 360,
    rotations: int = 1,
    phase_deg: float = 0.0,
) -> list[PathCmd]:
    """Smooth closed guilloché epitrochoid curve as cubic Bézier commands."""
    pts: list[Point] = []
    phase = math.radians(phase_deg)
    ratio = (big_r + small_r) / small_r
    for i in range(samples):
        t = (2.0 * math.pi * rotations * i) / samples
        x = (big_r + small_r) * math.cos(t) - pen_d * math.cos(ratio * t)
        y = (big_r + small_r) * math.sin(t) - pen_d * math.sin(ratio * t)
        rx = x * math.cos(phase) - y * math.sin(phase)
        ry = x * math.sin(phase) + y * math.cos(phase)
        pts.append((cx + rx, cy + ry))
    return catmull_rom_to_cubic(pts, closed=True, tension=0.5)


def iso_project(u: float, v: float, z: float, origin_x: float, origin_y: float, scale: float) -> Point:
    """Isometric 30-degree projection from (u, v, z) to 2D canvas coordinates."""
    cos30 = 0.8660254037844386
    sin30 = 0.5
    x = origin_x + (u - v) * cos30 * scale
    y = origin_y + (u + v) * sin30 * scale - z * scale
    return (x, y)
