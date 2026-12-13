"""Game Art Visual QA Contact Sheets.

Generates:
1. Multi-resolution readability strips (256 / 128 / 64 / 48 / 32 px) on dark,
   light, and colored game backgrounds to verify silhouette clarity and alpha edges.
2. Category grid contact sheets for artistic review before scaling production.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence, Tuple

import cairo


def _hex_to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0


def _draw_text(ctx: cairo.Context, text: str, x: float, y: float, size: float, rgb: tuple[float, float, float], bold: bool = False) -> None:
    ctx.set_source_rgb(*rgb)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ctx.move_to(x, y)
    ctx.show_text(text)


def _draw_checker(ctx: cairo.Context, x: float, y: float, w: float, h: float, cell: int = 12, c1=(0.14, 0.14, 0.17), c2=(0.18, 0.18, 0.22)) -> None:
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    for row in range(int(math.ceil(h / cell))):
        for col in range(int(math.ceil(w / cell))):
            ctx.set_source_rgb(*(c1 if (row + col) % 2 == 0 else c2))
            ctx.rectangle(x + col * cell, y + row * cell, cell, cell)
            ctx.fill()
    ctx.restore()


def generate_game_contact_sheet(
    items: Sequence[Tuple[str, str, Path]],  # (name, category, png_path)
    out_png: str | Path,
    *,
    title: str = "RAZ GAME ART STUDIO — VISUAL QA SHEET",
    subtitle: str = "Native + Gameplay Size & Multi-Background Inspection",
    cols: int = 4,
    cell_w: int = 340,
    cell_h: int = 320,
    show_multi_bg: bool = True,
) -> Path:
    """Create a rich visual QA sheet showing each sprite on dark, light, and colored backdrops + 64px & 32px inlays."""
    if not items:
        raise ValueError("No items for contact sheet")
    cols = min(cols, len(items))
    rows = math.ceil(len(items) / cols)

    pad = 28
    gap = 18
    header_h = 96
    footer_h = 44
    w = pad * 2 + cols * cell_w + (cols - 1) * gap
    h = header_h + rows * cell_h + (rows - 1) * gap + pad + footer_h

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.06, 0.06, 0.08)
    ctx.paint()

    # Header
    _draw_text(ctx, title, pad, 42, 22, (0.95, 0.91, 0.82), bold=True)
    _draw_text(ctx, subtitle, pad, 70, 13, (0.65, 0.67, 0.74), bold=False)

    for idx, (name, cat, png_path) in enumerate(items):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (cell_w + gap)
        cy = header_h + r * (cell_h + gap)

        # Card container
        ctx.set_source_rgb(0.11, 0.11, 0.14)
        ctx.rectangle(cx, cy, cell_w, cell_h)
        ctx.fill()
        ctx.set_source_rgb(0.24, 0.24, 0.30)
        ctx.set_line_width(1.2)
        ctx.rectangle(cx + 0.5, cy + 0.5, cell_w - 1, cell_h - 1)
        ctx.stroke()

        src = cairo.ImageSurface.create_from_png(str(png_path))
        sw, sh = src.get_width(), src.get_height()

        # Primary preview area (left/top)
        main_w = cell_w - (112 if show_multi_bg else 20)
        main_h = cell_h - 58
        mx, my = cx + 10, cy + 10
        _draw_checker(ctx, mx, my, main_w, main_h, cell=12)

        sc = min((main_w - 16) / max(1, sw), (main_h - 16) / max(1, sh))
        dw, dh = sw * sc, sh * sc
        ctx.save()
        ctx.translate(mx + (main_w - dw) / 2.0, my + (main_h - dh) / 2.0)
        ctx.scale(sc, sc)
        ctx.set_source_surface(src, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BEST)
        ctx.paint()
        ctx.restore()

        if show_multi_bg:
            # Right strip: Light backdrop (64px box), Colored RPG backdrop (64px box), 32px actual-size dark box
            sx = cx + main_w + 18
            strip_w = cell_w - main_w - 28
            boxes = [
                (cy + 10, 78, (0.90, 0.90, 0.92), 64),     # Light bg @ 64px
                (cy + 96, 78, (0.16, 0.26, 0.34), 64),     # Colored bg @ 64px
                (cy + 182, 78, (0.08, 0.08, 0.11), 32),    # Dark bg @ 32px actual gameplay size
            ]
            for by, bh, bg_rgb, target_sz in boxes:
                ctx.set_source_rgb(*bg_rgb)
                ctx.rectangle(sx, by, strip_w, bh)
                ctx.fill()
                # Fit within target_sz (preserving aspect)
                bsc = min(target_sz / max(1, sw), target_sz / max(1, sh), (strip_w - 8) / max(1, sw), (bh - 8) / max(1, sh))
                bw, bhh = sw * bsc, sh * bsc
                ctx.save()
                ctx.translate(sx + (strip_w - bw) / 2.0, by + (bh - bhh) / 2.0)
                ctx.scale(bsc, bsc)
                ctx.set_source_surface(src, 0, 0)
                ctx.get_source().set_filter(cairo.FILTER_BEST)
                ctx.paint()
                ctx.restore()

        # Labels
        _draw_text(ctx, name[:34], cx + 10, cy + cell_h - 26, 12.5, (0.93, 0.92, 0.88), bold=True)
        _draw_text(ctx, f"{cat}  ({sw}x{sh})", cx + 10, cy + cell_h - 10, 10.5, (0.60, 0.64, 0.72), bold=False)

    _draw_text(ctx, f"RAZ Game Art Studio — {len(items)} assets | Multi-BG (Checker / Light 64 / Slate 64 / Dark 32)", pad, h - 16, 11, (0.55, 0.58, 0.65))
    out = Path(out_png)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out))
    return out


def generate_size_readability_sheet(
    items: Sequence[Tuple[str, dict[str, Path]]],  # (name, {"256": p, "128": p, "64": p, "48": p, "32": p})
    out_png: str | Path,
    title: str = "RAZ GAME ART STUDIO — MULTI-SIZE READABILITY CHECK (256 / 128 / 64 / 48 / 32 px)",
) -> Path:
    """Render an exact 1:1 pixel readability comparison strip for 256, 128, 64, 48, 32 px."""
    sizes = ["256", "128", "64", "48", "32"]
    row_h = 276
    pad = 24
    header_h = 74
    label_w = 230
    w = pad * 2 + label_w + 256 + 128 + 64 + 48 + 32 + 5 * 24 + 40
    h = header_h + len(items) * row_h + pad

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.07, 0.07, 0.09)
    ctx.paint()
    _draw_text(ctx, title, pad, 42, 18, (0.95, 0.91, 0.82), bold=True)

    for idx, (name, sz_map) in enumerate(items):
        ry = header_h + idx * row_h
        ctx.set_source_rgb(0.11, 0.11, 0.14)
        ctx.rectangle(pad, ry, w - pad * 2, row_h - 10)
        ctx.fill()
        _draw_text(ctx, name[:26], pad + 12, ry + row_h // 2, 13, (0.93, 0.90, 0.84), bold=True)

        x_cur = pad + label_w
        for sz in sizes:
            box = int(sz)
            p = sz_map.get(sz)
            if p and p.is_file():
                src = cairo.ImageSurface.create_from_png(str(p))
                sw, sh = src.get_width(), src.get_height()
                by = ry + (row_h - 10 - sh) / 2.0
                _draw_checker(ctx, x_cur - 2, by - 2, sw + 4, sh + 4, cell=8)
                ctx.set_source_surface(src, x_cur, by)
                ctx.paint()
                _draw_text(ctx, f"{sw}x{sh}", x_cur, ry + row_h - 18, 10, (0.65, 0.68, 0.75))
                x_cur += max(box, sw) + 24
            else:
                x_cur += box + 24

    out = Path(out_png)
    out.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out))
    return out
