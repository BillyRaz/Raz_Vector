"""Contact sheet and 3x3 seamless tile preview generators using pycairo."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence, Tuple

import cairo


def _draw_centered_text(
    ctx: cairo.Context,
    text: str,
    x: float,
    y: float,
    size: float,
    color: Tuple[float, float, float],
    bold: bool = True,
) -> None:
    ctx.set_source_rgb(*color)
    ctx.select_font_face(
        "DejaVu Sans",
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
    )
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    ctx.move_to(x - ext.width / 2.0 - ext.x_bearing, y)
    ctx.show_text(text)


def generate_3x3_tiled_preview(
    tile_png: str | Path,
    output_png: str | Path,
    tile_display_size: int = 400,
    show_seam_guides: bool = False,
) -> Path:
    """Create a 3x3 tiled preview from a seamless tile PNG to visually verify continuity."""
    src = cairo.ImageSurface.create_from_png(str(tile_png))
    sw, sh = src.get_width(), src.get_height()
    tw = tile_display_size
    th = max(1, round(tile_display_size * sh / max(1, sw)))

    out_w, out_h = tw * 3, th * 3
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, out_w, out_h)
    ctx = cairo.Context(surf)

    for row in range(3):
        for col in range(3):
            ctx.save()
            ctx.translate(col * tw, row * th)
            ctx.scale(tw / sw, th / sh)
            ctx.set_source_surface(src, 0, 0)
            ctx.paint()
            ctx.restore()

    if show_seam_guides:
        ctx.set_source_rgba(1.0, 0.85, 0.2, 0.35)
        ctx.set_line_width(2.0)
        for i in (1, 2):
            ctx.move_to(i * tw, 0)
            ctx.line_to(i * tw, out_h)
            ctx.move_to(0, i * th)
            ctx.line_to(out_w, i * th)
        ctx.stroke()

    out = Path(output_png)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out))
    return out


def generate_contact_sheet(
    items: Sequence[Tuple[str, str, Path]],  # (title, subtitle, png_path)
    output_png: str | Path,
    sheet_title: str = "RAZ VECTOR STUDIO — CONTACT SHEET",
    sheet_subtitle: str = "Development Samples",
    cols: int = 3,
    thumb_w: int = 560,
    thumb_h: int = 420,
) -> Path:
    """Render a crisp dark-studio contact sheet from actual exported PNG artwork."""
    n = len(items)
    if n == 0:
        raise ValueError("Cannot generate contact sheet with 0 items")
    cols = min(cols, n)
    rows = math.ceil(n / cols)

    pad = 40
    header_h = 130
    footer_h = 56
    label_h = 74
    cell_w = thumb_w + 24
    cell_h = thumb_h + label_h + 24

    width = pad * 2 + cols * cell_w + (cols - 1) * 24
    height = header_h + rows * cell_h + (rows - 1) * 24 + pad + footer_h

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, width, height)
    ctx = cairo.Context(surf)

    # Background
    ctx.set_source_rgb(0.055, 0.065, 0.085)
    ctx.paint()

    # Header accent bar
    ctx.set_source_rgb(0.17, 0.77, 0.75)
    ctx.rectangle(pad, 36, 8, 56)
    ctx.fill()

    ctx.set_source_rgb(0.95, 0.96, 0.98)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(32)
    ctx.move_to(pad + 24, 66)
    ctx.show_text(sheet_title)

    ctx.set_source_rgb(0.62, 0.68, 0.76)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(18)
    ctx.move_to(pad + 24, 94)
    ctx.show_text(sheet_subtitle)

    # Cards
    for idx, (title, subtitle, png_path) in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad + c * (cell_w + 24)
        y = header_h + r * (cell_h + 24)

        # Card container
        ctx.set_source_rgb(0.10, 0.12, 0.15)
        ctx.rectangle(x, y, cell_w, cell_h)
        ctx.fill()

        ctx.set_source_rgb(0.20, 0.24, 0.30)
        ctx.set_line_width(1.5)
        ctx.rectangle(x, y, cell_w, cell_h)
        ctx.stroke()

        # Thumbnail fitted inside thumb_w x thumb_h
        img = cairo.ImageSurface.create_from_png(str(png_path))
        iw, ih = img.get_width(), img.get_height()
        scale = min(thumb_w / iw, thumb_h / ih)
        dw, dh = iw * scale, ih * scale
        ox = x + 12 + (thumb_w - dw) / 2.0
        oy = y + 12 + (thumb_h - dh) / 2.0

        ctx.save()
        ctx.translate(ox, oy)
        ctx.scale(scale, scale)
        ctx.set_source_surface(img, 0, 0)
        ctx.paint()
        ctx.restore()

        _draw_centered_text(ctx, title, x + cell_w / 2.0, y + thumb_h + 44, 17, (0.94, 0.96, 0.98), bold=True)
        _draw_centered_text(ctx, subtitle, x + cell_w / 2.0, y + thumb_h + 68, 13, (0.62, 0.69, 0.77), bold=False)

    # Footer
    ctx.set_source_rgb(0.48, 0.54, 0.62)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(14)
    ctx.move_to(pad, height - 22)
    ctx.show_text("RAZ Vector Studio V1 — Pure-Vector Procedural Design Pipeline (Internal Development Review)")

    out = Path(output_png)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out))
    return out
