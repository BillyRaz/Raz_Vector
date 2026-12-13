"""Bézier curve utilities: Catmull-Rom splines, smooth closed loops, quadratic/cubic arcs."""

from __future__ import annotations

import math
from typing import Sequence, Tuple

from core.scene import PathCmd

Point = Tuple[float, float]


def catmull_rom_to_cubic(
    points: Sequence[Point],
    closed: bool = False,
    tension: float = 0.5,
) -> list[PathCmd]:
    """Convert a sequence of control points into smooth C1 cubic Bézier commands."""
    n = len(points)
    if n < 2:
        return []
    if n == 2:
        return [("M", points[0][0], points[0][1]), ("L", points[1][0], points[1][1])]

    cmds: list[PathCmd] = [("M", float(points[0][0]), float(points[0][1]))]
    scale = tension / 3.0

    seg_count = n if closed else n - 1
    for i in range(seg_count):
        if closed:
            p0 = points[(i - 1) % n]
            p1 = points[i % n]
            p2 = points[(i + 1) % n]
            p3 = points[(i + 2) % n]
        else:
            p0 = points[max(0, i - 1)]
            p1 = points[i]
            p2 = points[i + 1]
            p3 = points[min(n - 1, i + 2)]

        c1x = p1[0] + (p2[0] - p0[0]) * scale
        c1y = p1[1] + (p2[1] - p0[1]) * scale
        c2x = p2[0] - (p3[0] - p1[0]) * scale
        c2y = p2[1] - (p3[1] - p1[1]) * scale
        cmds.append(("C", c1x, c1y, c2x, c2y, p2[0], p2[1]))

    if closed:
        cmds.append(("Z",))
    return cmds


def arc_to_cubic(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    start_deg: float,
    end_deg: float,
    move_to: bool = True,
) -> list[PathCmd]:
    """Convert an elliptical arc (in degrees, clockwise in SVG +Y-down space) to exact cubic Bézier segments."""
    total_deg = end_deg - start_deg
    if abs(total_deg) < 1e-6:
        return []
    steps = max(1, int(math.ceil(abs(total_deg) / 90.0)))
    step_rad = math.radians(total_deg / steps)
    start_rad = math.radians(start_deg)
    alpha = (4.0 / 3.0) * math.tan(step_rad / 4.0)

    cmds: list[PathCmd] = []
    for i in range(steps):
        t0 = start_rad + i * step_rad
        t1 = t0 + step_rad
        cos0, sin0 = math.cos(t0), math.sin(t0)
        cos1, sin1 = math.cos(t1), math.sin(t1)

        x0, y0 = cx + rx * cos0, cy + ry * sin0
        x1, y1 = cx + rx * cos1, cy + ry * sin1

        if i == 0 and move_to:
            cmds.append(("M", x0, y0))

        c1x = x0 - alpha * rx * sin0
        c1y = y0 + alpha * ry * cos0
        c2x = x1 + alpha * rx * sin1
        c2y = y1 - alpha * ry * cos1
        cmds.append(("C", c1x, c1y, c2x, c2y, x1, y1))

    return cmds


def quadratic_wave_ribbon(
    points_top: Sequence[Point],
    points_bottom: Sequence[Point],
    tension: float = 0.5,
) -> list[PathCmd]:
    """Closed smooth ribbon between top and bottom point sequences."""
    top_cmds = catmull_rom_to_cubic(points_top, closed=False, tension=tension)
    bot_rev = list(reversed(points_bottom))
    bot_cmds = catmull_rom_to_cubic(bot_rev, closed=False, tension=tension)
    if not top_cmds or not bot_cmds:
        return []
    # Connect end of top to start of reversed bottom
    cmds = list(top_cmds)
    bx0, by0 = bot_rev[0]
    cmds.append(("L", float(bx0), float(by0)))
    cmds.extend(bot_cmds[1:])
    cmds.append(("Z",))
    return cmds


def closed_wave_band(
    points: Sequence[Point],
    bottom_y: float,
    tension: float = 0.5,
) -> list[PathCmd]:
    """Smooth Bézier wave crest closed along bottom_y."""
    if len(points) < 2:
        return []
    cmds = catmull_rom_to_cubic(points, closed=False, tension=tension)
    cmds.append(("L", float(points[-1][0]), float(bottom_y)))
    cmds.append(("L", float(points[0][0]), float(bottom_y)))
    cmds.append(("Z",))
    return cmds
