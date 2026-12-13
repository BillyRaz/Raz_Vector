"""Symmetry, repetition, and seamless tile placement utilities."""

from __future__ import annotations

from typing import Callable, Iterable, Tuple

from core.scene import Group
from core.transform import Transform


def radial_repeat(
    parent: Group,
    cx: float,
    cy: float,
    count: int,
    builder: Callable[[Group, int, float], None],
    start_deg: float = 0.0,
    mirror: bool = False,
) -> Group:
    """Repeat geometry around (cx, cy) with rotational (or dihedral) symmetry."""
    container = parent.add_group(name=f"radial_{count}")
    step = 360.0 / max(1, count)
    for i in range(count):
        angle = start_deg + i * step
        g = container.add_group(
            name=f"spoke_{i}",
            transform=Transform.rotate(angle, cx, cy),
        )
        builder(g, i, angle)
        if mirror:
            mg = container.add_group(
                name=f"spoke_{i}_mirror",
                transform=Transform.rotate(angle, cx, cy).compose(Transform.scale(-1.0, 1.0, cx, cy)),
            )
            builder(mg, i, angle)
    return container


def seamless_offsets(width: float, height: float) -> list[Tuple[float, float]]:
    """9-cell periodic wrap offsets (3x3 neighborhood) for mathematically seamless tiles."""
    return [
        (dx * width, dy * height)
        for dy in (-1, 0, 1)
        for dx in (-1, 0, 1)
    ]


def place_seamless_motif(
    parent: Group,
    cx: float,
    cy: float,
    tile_w: float,
    tile_h: float,
    motif_radius: float,
    builder: Callable[[Group, float, float], None],
) -> None:
    """Place a motif at (cx, cy) and automatically wrap copies across tile edges if near boundary."""
    for ox, oy in seamless_offsets(tile_w, tile_h):
        px = cx + ox
        py = cy + oy
        if (
            -motif_radius <= px <= tile_w + motif_radius
            and -motif_radius <= py <= tile_h + motif_radius
        ):
            builder(parent, px, py)


def grid_positions(
    x: float,
    y: float,
    w: float,
    h: float,
    cols: int,
    rows: int,
) -> Iterable[Tuple[int, int, float, float, float, float]]:
    """Yield (col, row, cell_x, cell_y, cell_w, cell_h) for uniform grids."""
    cw = w / max(1, cols)
    ch = h / max(1, rows)
    for r in range(rows):
        for c in range(cols):
            yield (c, r, x + c * cw, y + r * ch, cw, ch)
