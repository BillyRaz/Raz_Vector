"""Professional Game Sprite Renderer.

Provides CPU-friendly Steam Deck rendering from canonical V2 Scenes to
game-ready transparent PNG sprites with:
- Configurable supersampling (2x / 4x via rsvg-convert) and controlled downsampling
- Pixel-aware stroke alignment helper (snap_px)
- Configurable edge sharpness (controlled unsharp pass without halo artifacts)
- Alpha-safe rendering with clean transparent backgrounds
- Edge color dilation (bleeding opaque edge RGB into transparent neighbors so
  bilinear filtering and mipmaps in Unity never produce dark fringes)
- Multi-resolution sprite export (e.g., 256, 128, 64, 48, 32 px)
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import cairo

from engine.v2_bridge import Scene, export_svg


@dataclass(frozen=True)
class RenderConfig:
    """Game sprite rasterization configuration."""

    width: int = 256
    height: int = 256
    supersample: int = 2  # 2x or 4x oversampling before downsampling
    edge_sharpness: float = 0.22  # 0.0 (none) .. 0.45 (crisp, avoids harsh halos)
    dilate_alpha_edges: bool = True
    dilation_radius: int = 2  # pixels of RGB bleed into alpha==0 neighbors
    transparent_background: bool = True
    background_hex: str | None = None
    preserve_svg: bool = True
    raster_grain: float = 0.0  # 0.0 (none) .. 0.05 (subtle painterly surface texture at >=96px)


def snap_px(value: float, stroke_width: float = 1.0) -> float:
    """Pixel-aware coordinate snapping for crisp horizontal/vertical game UI strokes."""
    if int(round(stroke_width)) % 2 == 1:
        return round(value) + 0.5
    return round(value)


def _render_svg_raw(svg_path: Path, out_png: Path, width: int, height: int, bg: str | None = None) -> Path:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        raise RuntimeError("rsvg-convert is required for game sprite rendering")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [rsvg, "-f", "png", "-w", str(width), "-h", str(height), "-o", str(out_png)]
    if bg and bg.lower() not in ("none", "transparent"):
        cmd.extend(["-b", bg])
    cmd.append(str(svg_path))
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"rsvg-convert failed: {proc.stderr.strip()}")
    return out_png


def _downsample_cairo(src_surf: cairo.ImageSurface, target_w: int, target_h: int) -> cairo.ImageSurface:
    """High-quality stepped Cairo downsampling (box/lanczos-like mip halving for crisp small icons)."""
    cur = src_surf
    cw, ch = cur.get_width(), cur.get_height()
    # Multi-step halving avoids aliasing when dropping from 512 -> 32 or 48
    while cw > target_w * 2 and ch > target_h * 2:
        nw, nh = max(target_w, cw // 2), max(target_h, ch // 2)
        nxt = cairo.ImageSurface(cairo.FORMAT_ARGB32, nw, nh)
        ctx = cairo.Context(nxt)
        ctx.set_operator(cairo.OPERATOR_SOURCE)
        ctx.scale(nw / cw, nh / ch)
        ctx.set_source_surface(cur, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BEST)
        ctx.paint()
        nxt.flush()
        cur, cw, ch = nxt, nw, nh

    if cw == target_w and ch == target_h:
        return cur

    dst = cairo.ImageSurface(cairo.FORMAT_ARGB32, target_w, target_h)
    ctx = cairo.Context(dst)
    ctx.set_operator(cairo.OPERATOR_SOURCE)
    ctx.scale(target_w / cw, target_h / ch)
    ctx.set_source_surface(cur, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST)
    ctx.paint()
    dst.flush()
    return dst


def _apply_controlled_sharpen(surf: cairo.ImageSurface, amount: float) -> None:
    """Apply subtle alpha-aware unsharp mask to preserve icon crispness at small sizes.

    Operates on premultiplied BGRA Cairo buffer, clamping strictly within alpha
    bounds so transparent fringes and halo ringing never appear.
    """
    if amount <= 0.001:
        return
    amount = min(0.45, max(0.0, amount))
    w, h = surf.get_width(), surf.get_height()
    stride = surf.get_stride()
    buf = surf.get_data()
    src = bytes(buf)

    for y in range(1, h - 1):
        row = y * stride
        up = (y - 1) * stride
        dn = (y + 1) * stride
        for x in range(1, w - 1):
            i = row + x * 4
            a = src[i + 3]
            if a < 16:
                continue
            # 4-neighbor Laplacian sharpen on RGB channels only, clamped to [0, a] (premultiplied)
            for c in range(3):
                center = src[i + c]
                avg = (
                    src[up + x * 4 + c]
                    + src[dn + x * 4 + c]
                    + src[row + (x - 1) * 4 + c]
                    + src[row + (x + 1) * 4 + c]
                ) * 0.25
                val = center + amount * (center - avg)
                if val < 0:
                    val = 0
                elif val > a:
                    val = a
                buf[i + c] = int(val + 0.5)
    surf.mark_dirty()


def _apply_painterly_grain(surf: cairo.ImageSurface, amount: float) -> None:
    """Apply subtle deterministic luminance micro-grain strictly inside opaque pixels.

    Adds tactile hand-painted / hammered-metal finish at native resolution (>=96px)
    while leaving alpha untouched and never creating dark halos or noisy 32-64px sprites.
    """
    if amount <= 0.001:
        return
    w, h = surf.get_width(), surf.get_height()
    if min(w, h) < 96:
        return
    amount = min(0.06, max(0.0, amount))
    stride = surf.get_stride()
    buf = surf.get_data()
    scale = amount * 255.0

    for y in range(h):
        row = y * stride
        # Fast deterministic 2D integer hash (no random state drift)
        hy = ((y * 73856093) ^ 0x9E3779B9) & 0xFFFFFFFF
        for x in range(w):
            i = row + x * 4
            a = buf[i + 3]
            if a < 180:
                continue
            hval = (((x * 19349663) ^ hy) * 0x27D4EB2D) & 0xFFFFFFFF
            hval ^= (hval >> 15)
            # Signed noise in [-1.0, +1.0]
            n = ((hval & 0xFF) / 127.5) - 1.0
            delta = int(n * scale * (a / 255.0))
            if delta == 0:
                continue
            for c in range(3):
                v = buf[i + c] + delta
                if v < 0:
                    v = 0
                elif v > a:
                    v = a
                buf[i + c] = v
    surf.mark_dirty()


def _dilate_alpha_edges_png(png_path: Path, radius: int = 2) -> None:
    """Write non-premultiplied PNG with edge color dilation for Unity texture atlas safety.

    Cairo's ImageSurface is premultiplied ARGB32 (so alpha==0 pixels always serialize
    as RGB=(0,0,0) in PNG). To prevent black fringing during GPU bilinear filtering
    and mipmapping in Unity, we read the PNG's raw RGBA pixels, bleed adjacent opaque
    RGB into transparent neighbors (leaving alpha=0), and rewrite a clean RGBA PNG.
    """
    if radius <= 0:
        return
    import struct
    import zlib

    raw_bytes = png_path.read_bytes()
    if not raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return

    # Parse IHDR and IDAT chunks
    pos = 8
    w = h = bit_depth = color_type = 0
    idat_parts: list[bytes] = []
    while pos < len(raw_bytes):
        length = struct.unpack(">I", raw_bytes[pos : pos + 4])[0]
        ctype = raw_bytes[pos + 4 : pos + 8]
        cdata = raw_bytes[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", cdata)
        elif ctype == b"IDAT":
            idat_parts.append(cdata)
        elif ctype == b"IEND":
            break

    if bit_depth != 8 or color_type != 6 or w <= 0 or h <= 0:
        # Only dilate standard 8-bit RGBA PNGs
        return

    decompressed = zlib.decompress(b"".join(idat_parts))
    bpp = 4
    row_bytes = w * bpp
    # Reconstruct scanlines
    pixels = bytearray(w * h * 4)
    in_pos = 0
    for y in range(h):
        ftype = decompressed[in_pos]
        in_pos += 1
        row_start = y * row_bytes
        prev_start = (y - 1) * row_bytes
        for x in range(row_bytes):
            raw = decompressed[in_pos]
            in_pos += 1
            a = pixels[row_start + x - bpp] if x >= bpp else 0
            b = pixels[prev_start + x] if y > 0 else 0
            c = pixels[prev_start + x - bpp] if (y > 0 and x >= bpp) else 0
            if ftype == 0:
                val = raw
            elif ftype == 1:
                val = (raw + a) & 0xFF
            elif ftype == 2:
                val = (raw + b) & 0xFF
            elif ftype == 3:
                val = (raw + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                val = (raw + pr) & 0xFF
            else:
                val = raw
            pixels[row_start + x] = val

    # Iterative RGB bleed from opaque/semi-opaque pixels into fully transparent neighbors
    filled = bytearray(w * h)
    for idx in range(w * h):
        if pixels[idx * 4 + 3] > 8:
            filled[idx] = 1

    for _ in range(radius):
        next_filled = bytearray(filled)
        updates: list[tuple[int, int, int, int]] = []
        for y in range(h):
            y_off = y * w
            for x in range(w):
                idx = y_off + x
                if filled[idx]:
                    continue
                r_sum = g_sum = b_sum = cnt = 0
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    ny_off = ny * w
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx = x + dx
                        if nx < 0 or nx >= w:
                            continue
                        nidx = ny_off + nx
                        if filled[nidx]:
                            p4 = nidx * 4
                            r_sum += pixels[p4]
                            g_sum += pixels[p4 + 1]
                            b_sum += pixels[p4 + 2]
                            cnt += 1
                if cnt > 0:
                    updates.append((idx, r_sum // cnt, g_sum // cnt, b_sum // cnt))
                    next_filled[idx] = 1
        for idx, r, g, b in updates:
            p4 = idx * 4
            pixels[p4] = r
            pixels[p4 + 1] = g
            pixels[p4 + 2] = b
            # Keep alpha strictly 0!
        filled = next_filled
        if not updates:
            break

    # Encode clean RGBA PNG (filter type 0 for speed & determinism)
    out_raw = bytearray()
    for y in range(h):
        out_raw.append(0)
        start = y * row_bytes
        out_raw.extend(pixels[start : start + row_bytes])

    def _chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    compressed = zlib.compress(bytes(out_raw), level=6)
    png_out = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", compressed)
        + _chunk(b"IEND", b"")
    )
    png_path.write_bytes(png_out)


def render_scene_sprite(
    scene: Scene,
    out_png: str | Path,
    config: RenderConfig | None = None,
    svg_out: str | Path | None = None,
) -> Path:
    """Render a V2 Scene to a crisp, alpha-safe, edge-dilated game PNG sprite."""
    cfg = config or RenderConfig()
    out = Path(out_png)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Ensure transparent background if requested
    orig_bg = scene.background
    if cfg.transparent_background:
        scene.background = None
    elif cfg.background_hex:
        scene.background = cfg.background_hex

    with tempfile.TemporaryDirectory(prefix="raz_game_render_") as tmpdir:
        tmp = Path(tmpdir)
        svg_path = Path(svg_out) if svg_out else (tmp / "scene.svg")
        svg_path.parent.mkdir(parents=True, exist_ok=True)
        export_svg(scene, svg_path)

        ss = max(1, min(4, int(cfg.supersample)))
        hi_w = cfg.width * ss
        hi_h = cfg.height * ss
        hi_png = tmp / "hi.png"
        _render_svg_raw(svg_path, hi_png, hi_w, hi_h, bg=None if cfg.transparent_background else cfg.background_hex)

        hi_surf = cairo.ImageSurface.create_from_png(str(hi_png))
        final_surf = _downsample_cairo(hi_surf, cfg.width, cfg.height)
        if cfg.raster_grain > 0:
            _apply_painterly_grain(final_surf, cfg.raster_grain)
        if cfg.edge_sharpness > 0:
            _apply_controlled_sharpen(final_surf, cfg.edge_sharpness)
        final_surf.write_to_png(str(out))

    scene.background = orig_bg

    if cfg.dilate_alpha_edges and cfg.transparent_background:
        _dilate_alpha_edges_png(out, radius=cfg.dilation_radius)

    return out


def export_multi_resolution_sprite(
    scene: Scene,
    out_dir: str | Path,
    base_name: str,
    sizes: Sequence[int] = (256, 128, 64, 48, 32),
    *,
    aspect_w: int | None = None,
    aspect_h: int | None = None,
    supersample: int = 2,
    edge_sharpness: float = 0.22,
    raster_grain: float = 0.0,
    dilate_alpha_edges: bool = True,
    save_svg: bool = True,
) -> dict[str, Path]:
    """Render a Scene once at high resolution, then produce clean downsampled multi-res PNGs."""
    out_root = Path(out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    orig_bg = scene.background
    scene.background = None

    svg_path = out_root / f"{base_name}.svg"
    with tempfile.TemporaryDirectory(prefix="raz_game_multires_") as tmpdir:
        tmp = Path(tmpdir)
        work_svg = svg_path if save_svg else (tmp / f"{base_name}.svg")
        export_svg(scene, work_svg)

        max_size = max(sizes)
        ss = max(1, min(4, supersample))
        if aspect_w and aspect_h and aspect_w != aspect_h:
            scale_base = max(aspect_w, aspect_h)
            hi_w = max(8, int(round(max_size * ss * (aspect_w / scale_base))))
            hi_h = max(8, int(round(max_size * ss * (aspect_h / scale_base))))
        else:
            hi_w = max_size * ss
            hi_h = max_size * ss

        hi_png = tmp / "hi.png"
        _render_svg_raw(work_svg, hi_png, hi_w, hi_h, bg=None)
        hi_surf = cairo.ImageSurface.create_from_png(str(hi_png))

        outputs: dict[str, Path] = {}
        if save_svg:
            outputs["svg"] = svg_path

        for sz in sorted(set(sizes), reverse=True):
            if aspect_w and aspect_h and aspect_w != aspect_h:
                scale_base = max(aspect_w, aspect_h)
                tw = max(8, int(round(sz * (aspect_w / scale_base))))
                th = max(8, int(round(sz * (aspect_h / scale_base))))
            else:
                tw = th = sz
            surf = _downsample_cairo(hi_surf, tw, th)
            if raster_grain > 0 and sz >= 96:
                _apply_painterly_grain(surf, raster_grain)
            # Slightly gentler sharpening on 32px so micro-details don't buzz
            sharp = edge_sharpness * (0.65 if sz <= 32 else (0.85 if sz <= 48 else 1.0))
            if sharp > 0:
                _apply_controlled_sharpen(surf, sharp)
            png_path = out_root / f"{base_name}_{sz}.png"
            surf.write_to_png(str(png_path))
            if dilate_alpha_edges:
                _dilate_alpha_edges_png(png_path, radius=2 if sz >= 64 else 1)
            outputs[str(sz)] = png_path

    scene.background = orig_bg
    return outputs
