"""Authentic marketing asset generator using actual exported artwork."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence, Tuple

import cairo

from exporters.raster import png_to_jpeg


def _fit_image(ctx: cairo.Context, png_path: Path, x: float, y: float, w: float, h: float) -> None:
    img = cairo.ImageSurface.create_from_png(str(png_path))
    iw, ih = img.get_width(), img.get_height()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    ctx.save()
    ctx.translate(x + (w - dw) / 2.0, y + (h - dh) / 2.0)
    ctx.scale(scale, scale)
    ctx.set_source_surface(img, 0, 0)
    ctx.paint()
    ctx.restore()


def generate_marketing_kit(
    collection_title: str,
    artwork_items: Sequence[Tuple[str, Path]],  # (title, full_png)
    out_dir: str | Path,
) -> dict[str, str]:
    """Generate 1920x1080 showcase, 1080x1080 square thumbnail, 1080x1920 vertical promo, and draft metadata."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, str] = {}
    if not artwork_items:
        return outputs

    # 1. 1920x1080 Landscape Showcase
    w, h = 1920, 1080
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.045, 0.055, 0.075)
    ctx.paint()
    ctx.set_source_rgb(0.17, 0.77, 0.75)
    ctx.rectangle(64, 52, 8, 44)
    ctx.fill()
    ctx.set_source_rgb(0.95, 0.96, 0.98)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(40)
    ctx.move_to(88, 88)
    ctx.show_text(collection_title)
    ctx.set_source_rgb(0.62, 0.69, 0.77)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(20)
    ctx.move_to(88, 122)
    ctx.show_text("Pure-Vector SVG & EPS Artwork | RAZ Vector Studio")

    shown = artwork_items[:3]
    slot_w = (w - 128 - (len(shown) - 1) * 24) / len(shown)
    for idx, (label, png_p) in enumerate(shown):
        sx = 64 + idx * (slot_w + 24)
        _fit_image(ctx, png_p, sx, 160, slot_w, 760)
        ctx.set_source_rgb(0.85, 0.89, 0.94)
        ctx.set_font_size(18)
        ctx.move_to(sx + 8, 960)
        ctx.show_text(label)

    land_png = out / "showcase_1920x1080.png"
    surf.write_to_png(str(land_png))
    land_jpg = png_to_jpeg(land_png, out / "showcase_1920x1080.jpg", quality=94)
    outputs["landscape_1920x1080"] = str(land_jpg)

    # 2. 1080x1080 Square Product Thumbnail
    sq = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1080)
    sc = cairo.Context(sq)
    sc.set_source_rgb(0.05, 0.06, 0.08)
    sc.paint()
    _fit_image(sc, artwork_items[0][1], 60, 120, 960, 760)
    sc.set_source_rgb(0.95, 0.96, 0.98)
    sc.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    sc.set_font_size(34)
    sc.move_to(64, 78)
    sc.show_text(collection_title[:42])
    sc.set_source_rgb(0.62, 0.69, 0.77)
    sc.set_font_size(20)
    sc.move_to(64, 960)
    sc.show_text("Editable SVG + Pure-Vector EPS + High-Res PNG")
    sq_png = out / "thumbnail_1080x1080.png"
    sq.write_to_png(str(sq_png))
    outputs["square_1080x1080"] = str(png_to_jpeg(sq_png, out / "thumbnail_1080x1080.jpg", quality=94))

    # 3. 1080x1920 Vertical Promotional Artwork
    vt = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920)
    vc = cairo.Context(vt)
    vc.set_source_rgb(0.05, 0.06, 0.08)
    vc.paint()
    vc.set_source_rgb(0.95, 0.96, 0.98)
    vc.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    vc.set_font_size(42)
    vc.move_to(64, 110)
    vc.show_text(collection_title[:34])
    for idx, (_, png_p) in enumerate(artwork_items[:2]):
        _fit_image(vc, png_p, 64, 180 + idx * 780, 952, 720)
    vt_png = out / "vertical_1080x1920.png"
    vt.write_to_png(str(vt_png))
    outputs["vertical_1080x1920"] = str(png_to_jpeg(vt_png, out / "vertical_1080x1920.jpg", quality=94))

    # 4. Draft marketplace metadata
    meta_path = out / "marketplace_metadata_draft.json"
    meta_path.write_text(
        json.dumps(
            {
                "title": collection_title,
                "status": "DRAFT — Verify marketplace eligibility & Illustrator compatibility before use",
                "formats_overview": [
                    "Editable SVG 1.1 master files (layered, pure vector)",
                    "EPSF-3.0 LanguageLevel 2 vector files (pure vector, no embedded bitmaps)",
                    "High-resolution PNG (full composition and transparent variants)",
                    "High-quality JPEG previews",
                ],
                "keywords_draft": [
                    "vector",
                    "scalable",
                    "geometric",
                    "clean design",
                    "editable svg",
                    "eps",
                    "digital asset",
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    outputs["metadata_draft"] = str(meta_path)
    return outputs
