"""Sprite Atlas Packer with Padding, Edge Extrusion & Unity Slicing Metadata.

Packs transparent PNG sprites into power-of-two (POT) atlases using a clean
height-sorted shelf packer, computes exact Unity bottom-left UV/pixel rects,
and reports atlas memory footprint (uncompressed RGBA32 & estimated ASTC/DXT5).
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import cairo


@dataclass
class AtlasSpriteInput:
    name: str
    png_path: Path
    pivot: tuple[float, float] = (0.5, 0.5)
    nine_slice_border: tuple[int, int, int, int] = (0, 0, 0, 0)  # L, B, R, T
    category: str = "sprite"


def _next_pot(v: int, min_val: int = 256) -> int:
    p = min_val
    while p < v:
        p *= 2
    return p


def pack_sprite_atlas(
    sprites: Sequence[AtlasSpriteInput],
    out_png: str | Path,
    out_meta_json: str | Path,
    *,
    padding: int = 4,
    extrude: int = 1,
    max_size: int = 2048,
    atlas_name: str = "RAZ_Game_Atlas",
) -> dict[str, Any]:
    """Pack sprites into a power-of-two RGBA PNG atlas + Unity slicing metadata."""
    if not sprites:
        raise ValueError("No sprites provided to pack_sprite_atlas")

    loaded: list[tuple[AtlasSpriteInput, cairo.ImageSurface, int, int]] = []
    total_area = 0
    max_w = 0
    for sp in sprites:
        surf = cairo.ImageSurface.create_from_png(str(sp.png_path))
        w, h = surf.get_width(), surf.get_height()
        loaded.append((sp, surf, w, h))
        total_area += (w + padding + extrude * 2) * (h + padding + extrude * 2)
        max_w = max(max_w, w + padding * 2 + extrude * 2)

    # Sort tallest first for tight shelf packing
    loaded.sort(key=lambda item: (-item[3], -item[2], item[0].name))

    # Choose smallest POT width that fits comfortably
    est_side = _next_pot(int(math.ceil(math.sqrt(total_area * 1.18))), min_val=256)
    atlas_w = min(max_size, max(_next_pot(max_w, min_val=256), est_side))

    def _layout(width: int) -> tuple[list[tuple[AtlasSpriteInput, cairo.ImageSurface, int, int, int, int]], int]:
        placements = []
        x = padding
        y = padding
        row_h = 0
        for sp, surf, w, h in loaded:
            cell_w = w + extrude * 2
            cell_h = h + extrude * 2
            if x + cell_w + padding > width:
                x = padding
                y += row_h + padding
                row_h = 0
            placements.append((sp, surf, x + extrude, y + extrude, w, h))
            x += cell_w + padding
            row_h = max(row_h, cell_h)
        needed_h = y + row_h + padding
        return placements, needed_h

    placements, needed_h = _layout(atlas_w)
    while needed_h > max_size and atlas_w < max_size:
        atlas_w = min(max_size, atlas_w * 2)
        placements, needed_h = _layout(atlas_w)

    atlas_h = min(max_size, _next_pot(needed_h, min_val=256))
    if needed_h > atlas_h:
        atlas_h = _next_pot(needed_h, min_val=256)

    atlas_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, atlas_w, atlas_h)
    ctx = cairo.Context(atlas_surf)
    ctx.set_operator(cairo.OPERATOR_SOURCE)
    ctx.set_source_rgba(0, 0, 0, 0)
    ctx.paint()

    sprite_records: list[dict[str, Any]] = []
    used_pixels = 0

    for sp, surf, px, py, w, h in placements:
        # Optional 1px edge extrusion for seamless sampling
        if extrude > 0:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ctx.save()
                ctx.rectangle(px + (dx if dx < 0 else (w if dx > 0 else 0)),
                              py + (dy if dy < 0 else (h if dy > 0 else 0)),
                              1 if dx != 0 else w,
                              1 if dy != 0 else h)
                ctx.clip()
                ctx.set_source_surface(surf, px + dx, py + dy)
                ctx.paint()
                ctx.restore()

        ctx.save()
        ctx.rectangle(px, py, w, h)
        ctx.clip()
        ctx.set_source_surface(surf, px, py)
        ctx.paint()
        ctx.restore()

        used_pixels += w * h
        # Unity uses bottom-left origin for SpriteRect
        unity_y = atlas_h - py - h
        sprite_records.append(
            {
                "name": sp.name,
                "category": sp.category,
                "source_file": sp.png_path.name,
                "x": px,
                "y_top_left": py,
                "y_unity_bottom_left": unity_y,
                "width": w,
                "height": h,
                "pivot": list(sp.pivot),
                "nine_slice_border": list(sp.nine_slice_border),
            }
        )

    out_p = Path(out_png)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    atlas_surf.write_to_png(str(out_p))

    rgba32_bytes = atlas_w * atlas_h * 4
    dxt5_est_bytes = atlas_w * atlas_h  # ~1 byte/pixel for BC3/DXT5 or ASTC 4x4
    occupancy = round(used_pixels / max(1, atlas_w * atlas_h), 4)

    meta = {
        "atlas_name": atlas_name,
        "image_file": out_p.name,
        "width": atlas_w,
        "height": atlas_h,
        "padding": padding,
        "extrude": extrude,
        "sprite_count": len(sprite_records),
        "occupancy_ratio": occupancy,
        "memory_rgba32_mb": round(rgba32_bytes / (1024 * 1024), 3),
        "memory_compressed_est_mb": round(dxt5_est_bytes / (1024 * 1024), 3),
        "sprites": sprite_records,
    }
    meta_p = Path(out_meta_json)
    meta_p.parent.mkdir(parents=True, exist_ok=True)
    meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
