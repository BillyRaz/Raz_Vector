"""CPU-Friendly Procedural Game Textures, Derived Maps, Easing & Flipbooks (Profiles D, E, F).

Pure Python + Cairo + stdlib `math`/`struct`/`zlib` — fast on Steam Deck with zero
external NumPy/Pillow dependency requirements.

IMPORTANT DISCLOSURE:
Derived normal maps, roughness maps, and packed channel masks are mathematically
derived from procedural heightfields — NOT physically measured PBR material scans.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cairo


# --- Keyframe Easing Functions (Profile F) ---

def ease_linear(t: float) -> float:
    return max(0.0, min(1.0, t))


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2.0


def ease_sine_loop(t: float) -> float:
    """Smooth periodic pulse in [0, 1] that starts and ends at 0.0 for seamless loops."""
    return 0.5 - 0.5 * math.cos(2.0 * math.pi * t)


# --- Tileable 2D Procedural Noise & Stylized Stone Texture Generator (Profile D) ---

def _hash2(ix: int, iy: int, period: int, seed: int) -> float:
    x = ix % period
    y = iy % period
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _tileable_value_noise(u: float, v: float, period: int, seed: int) -> float:
    fx = u * period
    fy = v * period
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    tx, ty = fx - ix, fy - iy
    sx = tx * tx * (3.0 - 2.0 * tx)
    sy = ty * ty * (3.0 - 2.0 * ty)
    v00 = _hash2(ix, iy, period, seed)
    v10 = _hash2(ix + 1, iy, period, seed)
    v01 = _hash2(ix, iy + 1, period, seed)
    v11 = _hash2(ix + 1, iy + 1, period, seed)
    return (v00 * (1 - sx) + v10 * sx) * (1 - sy) + (v01 * (1 - sx) + v11 * sx) * sy


def _tileable_voronoi_stones(u: float, v: float, cells: int, seed: int) -> tuple[float, float]:
    """Return (edge_distance_height, cell_id_tint) for seamless stylized cobblestones."""
    fx, fy = u * cells, v * cells
    cx, cy = int(math.floor(fx)), int(math.floor(fy))
    d1, d2 = 9.0, 9.0
    best_id = 0.5
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nx, ny = cx + dx, cy + dy
            px = nx + 0.15 + 0.70 * _hash2(nx, ny, cells, seed)
            py = ny + 0.15 + 0.70 * _hash2(nx, ny, cells, seed + 97)
            dist = math.hypot(fx - px, fy - py)
            if dist < d1:
                d2 = d1
                d1 = dist
                best_id = _hash2(nx, ny, cells, seed + 313)
            elif dist < d2:
                d2 = dist
    edge = max(0.0, min(1.0, (d2 - d1) * 3.8))
    return (edge, best_id)


def _write_rgb_png(width: int, height: int, pixels_rgb: bytearray, out_path: Path) -> Path:
    """Write tightly packed RGB/RGBA bytes via Cairo ImageSurface."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    buf = surf.get_data()
    stride = surf.get_stride()
    for y in range(height):
        row_off = y * stride
        src_off = y * width * 3
        for x in range(width):
            r = pixels_rgb[src_off + x * 3]
            g = pixels_rgb[src_off + x * 3 + 1]
            b = pixels_rgb[src_off + x * 3 + 2]
            dst = row_off + x * 4
            buf[dst] = b
            buf[dst + 1] = g
            buf[dst + 2] = r
            buf[dst + 3] = 255
    surf.mark_dirty()
    surf.write_to_png(str(out_path))
    return out_path


def generate_seamless_stone_texture_set(
    out_dir: str | Path,
    stem: str = "stylized_stone",
    *,
    size: int = 512,
    cells: int = 6,
    seed: int = 42,
    normal_strength: float = 2.6,
) -> dict[str, Any]:
    """Generate seamless stylized stone albedo + height + Sobel normal + roughness + packed ORM."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    height_grid = [0.0] * (size * size)
    albedo_buf = bytearray(size * size * 3)
    height_buf = bytearray(size * size * 3)
    rough_buf = bytearray(size * size * 3)
    packed_buf = bytearray(size * size * 3)

    for y in range(size):
        v = y / size
        for x in range(size):
            u = x / size
            edge, cid = _tileable_voronoi_stones(u, v, cells, seed)
            n1 = _tileable_value_noise(u, v, cells * 2, seed + 17)
            n2 = _tileable_value_noise(u, v, cells * 4, seed + 53)
            grain = 0.65 * n1 + 0.35 * n2
            # Smooth stone dome bevel + micro grain
            stone_h = min(1.0, max(0.0, (edge ** 0.65) * 0.78 + grain * 0.22))
            idx = y * size + x
            height_grid[idx] = stone_h

            # Stylized warm/cool mineral stone albedo
            is_mortar = edge < 0.14
            if is_mortar:
                r_f, g_f, b_f = 0.20 + grain * 0.06, 0.22 + grain * 0.06, 0.24 + grain * 0.06
            else:
                tint = (cid - 0.5) * 0.16
                base = 0.38 + stone_h * 0.34 + tint
                r_f = max(0.0, min(1.0, base * 0.96))
                g_f = max(0.0, min(1.0, base * 0.99))
                b_f = max(0.0, min(1.0, base * 1.05))

            rough = max(0.25, min(0.95, 0.88 - stone_h * 0.38 + (0.12 if is_mortar else 0.0)))
            ao = max(0.15, min(1.0, 0.30 + edge * 0.70))

            p3 = idx * 3
            albedo_buf[p3 : p3 + 3] = bytes((int(r_f * 255), int(g_f * 255), int(b_f * 255)))
            hv = int(stone_h * 255)
            height_buf[p3 : p3 + 3] = bytes((hv, hv, hv))
            rv = int(rough * 255)
            rough_buf[p3 : p3 + 3] = bytes((rv, rv, rv))
            packed_buf[p3 : p3 + 3] = bytes((int(ao * 255), rv, hv))

    # Derive tangent-space Sobel normal map with wrap-around indexing (seamless!)
    normal_buf = bytearray(size * size * 3)
    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            tl = height_grid[ym * size + xm]
            t = height_grid[ym * size + x]
            tr = height_grid[ym * size + xp]
            l = height_grid[y * size + xm]
            r = height_grid[y * size + xp]
            bl = height_grid[yp * size + xm]
            b = height_grid[yp * size + x]
            br = height_grid[yp * size + xp]
            dx = (tr + 2 * r + br - (tl + 2 * l + bl)) * normal_strength
            dy = (bl + 2 * b + br - (tl + 2 * t + tr)) * normal_strength
            nx, ny, nz = -dx, -dy, 1.0
            inv = 1.0 / math.hypot(nx, ny, nz)
            p3 = (y * size + x) * 3
            normal_buf[p3] = int((nx * inv * 0.5 + 0.5) * 255)
            normal_buf[p3 + 1] = int((ny * inv * 0.5 + 0.5) * 255)
            normal_buf[p3 + 2] = int((nz * inv * 0.5 + 0.5) * 255)

    albedo_p = _write_rgb_png(size, size, albedo_buf, out / f"{stem}_albedo.png")
    height_p = _write_rgb_png(size, size, height_buf, out / f"{stem}_height.png")
    normal_p = _write_rgb_png(size, size, normal_buf, out / f"{stem}_normal.png")
    rough_p = _write_rgb_png(size, size, rough_buf, out / f"{stem}_roughness.png")
    packed_p = _write_rgb_png(size, size, packed_buf, out / f"{stem}_mask_packed.png")

    return {
        "stem": stem,
        "size": size,
        "seamless": True,
        "material_data_disclosure": "Procedurally derived maps from synthetic heightfield — NOT physically measured PBR scans.",
        "files": {
            "albedo": str(albedo_p),
            "height": str(height_p),
            "normal": str(normal_p),
            "roughness": str(rough_p),
            "mask_packed": str(packed_p),
        },
    }


def build_flipbook_sheet(
    frame_paths: list[Path],
    out_path: str | Path,
    *,
    cols: int = 4,
    rows: int = 4,
    cell_size: int = 256,
    padding: int = 0,
) -> dict[str, Any]:
    """Pack a sequence of transparent PNG frames into a Unity-ready NxM VFX flipbook sprite sheet.

    ``padding`` insets each frame inside its cell, leaving transparent gutters that
    prevent texture bleeding when the sheet is sampled with filtered UVs. Default
    ``0`` preserves the original tight packing behaviour.
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet_w, sheet_h = cols * cell_size, rows * cell_size
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sheet_w, sheet_h)
    ctx = cairo.Context(surf)
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER)

    pad = max(0, min(int(padding), max(0, cell_size // 2 - 1)))
    inner = max(1, cell_size - 2 * pad)
    count = min(len(frame_paths), cols * rows)
    for idx in range(count):
        r, c = divmod(idx, cols)
        img = cairo.ImageSurface.create_from_png(str(frame_paths[idx]))
        iw, ih = img.get_width(), img.get_height()
        sc = min(inner / max(1, iw), inner / max(1, ih))
        ox = c * cell_size + pad + (inner - iw * sc) * 0.5
        oy = r * cell_size + pad + (inner - ih * sc) * 0.5
        ctx.save()
        ctx.translate(ox, oy)
        ctx.scale(sc, sc)
        ctx.set_source_surface(img, 0, 0)
        ctx.paint()
        ctx.restore()

    surf.write_to_png(str(out))
    return {
        "flipbook_path": str(out),
        "frames": count,
        "cols": cols,
        "rows": rows,
        "cell_size": cell_size,
        "padding": pad,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
    }
