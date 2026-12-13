"""Pure-vector printable A4 and US Letter PDF tracing sheets for Collection B (Embroidery Outlines).

Renders canonical Scene vector geometry directly onto Cairo PDFSurface (100% vector paths,
zero rasterization) with a clean printable header, registration border, 5 cm scale bar,
and an explicit non-stitch-file notice ("Design Reference Only — Not a Digitized Machine Stitch File").
"""

from __future__ import annotations

from pathlib import Path

import cairo

from core.color import Color
from core.scene import Group, PathNode, Scene
from core.style import Style

PAGE_SIZES = {
    "A4": (595.28, 841.89),       # 210 x 297 mm
    "Letter": (612.0, 792.0),     # 8.5 x 11 in
}


def _apply_style(ctx: cairo.Context, style: Style) -> None:
    if style.has_fill() and style.fill and not style.fill.startswith("url("):
        c = Color.from_hex(style.fill)
        ctx.set_source_rgba(c.r, c.g, c.b, c.a * style.fill_opacity)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if style.fill_rule == "evenodd" else cairo.FILL_RULE_WINDING)
        if style.has_stroke():
            ctx.fill_preserve()
        else:
            ctx.fill()
    if style.has_stroke() and style.stroke and not style.stroke.startswith("url("):
        c = Color.from_hex(style.stroke)
        ctx.set_source_rgba(c.r, c.g, c.b, c.a * style.stroke_opacity)
        ctx.set_line_width(max(0.25, style.stroke_width))
        cap_map = {"butt": cairo.LINE_CAP_BUTT, "round": cairo.LINE_CAP_ROUND, "square": cairo.LINE_CAP_SQUARE}
        join_map = {"miter": cairo.LINE_JOIN_MITER, "round": cairo.LINE_JOIN_ROUND, "bevel": cairo.LINE_JOIN_BEVEL}
        ctx.set_line_cap(cap_map.get(style.stroke_linecap, cairo.LINE_CAP_ROUND))
        ctx.set_line_join(join_map.get(style.stroke_linejoin, cairo.LINE_JOIN_ROUND))
        ctx.set_dash(list(style.stroke_dasharray), style.stroke_dashoffset)
        ctx.stroke()
    else:
        ctx.new_path()


def _render_group(ctx: cairo.Context, group: Group) -> None:
    ctx.save()
    if group.transform is not None and not group.transform.is_identity():
        t = group.transform
        ctx.transform(cairo.Matrix(t.a, t.b, t.c, t.d, t.e, t.f))
    for child in group.children:
        if isinstance(child, Group):
            _render_group(ctx, child)
        elif isinstance(child, PathNode):
            ctx.save()
            if child.transform is not None and not child.transform.is_identity():
                t = child.transform
                ctx.transform(cairo.Matrix(t.a, t.b, t.c, t.d, t.e, t.f))
            for cmd in child.to_cubic_commands():
                op = cmd[0]
                if op == "M":
                    ctx.move_to(float(cmd[1]), float(cmd[2]))
                elif op == "L":
                    ctx.line_to(float(cmd[1]), float(cmd[2]))
                elif op == "C":
                    ctx.curve_to(
                        float(cmd[1]), float(cmd[2]),
                        float(cmd[3]), float(cmd[4]),
                        float(cmd[5]), float(cmd[6]),
                    )
                elif op == "Z":
                    ctx.close_path()
            _apply_style(ctx, child.style)
            ctx.restore()
    ctx.restore()


def export_embroidery_tracing_pdfs(
    scene: Scene,
    out_dir: str | Path,
    stem: str,
) -> dict[str, Path]:
    """Export pure-vector printable A4 and US Letter PDF tracing sheets for an embroidery outline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}
    landscape = scene.width > scene.height * 1.15

    for label, (pw, ph) in PAGE_SIZES.items():
        page_w, page_h = (ph, pw) if landscape else (pw, ph)
        pdf_path = out / f"{stem}_{label}.pdf"
        surf = cairo.PDFSurface(str(pdf_path), page_w, page_h)
        ctx = cairo.Context(surf)

        ctx.set_source_rgb(1.0, 1.0, 1.0)
        ctx.paint()

        margin = 36.0
        header_h = 44.0
        footer_h = 34.0

        ctx.set_source_rgb(0.10, 0.10, 0.12)
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(11.5)
        ctx.move_to(margin, margin + 14.0)
        ctx.show_text(f"RAZ VECTOR STUDIO — {scene.title}")

        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(8.2)
        ctx.set_source_rgb(0.32, 0.32, 0.36)
        ctx.move_to(margin, margin + 29.0)
        ctx.show_text(f"Printable Tracing Sheet ({label})  •  Print at 100% Scale  •  Clean Black & White Outline Reference")

        ctx.set_source_rgb(0.80, 0.80, 0.84)
        ctx.set_line_width(0.6)
        ctx.move_to(margin, margin + header_h - 6.0)
        ctx.line_to(page_w - margin, margin + header_h - 6.0)
        ctx.stroke()

        box_x = margin
        box_y = margin + header_h
        box_w = page_w - 2 * margin
        box_h = page_h - 2 * margin - header_h - footer_h

        ctx.set_source_rgb(0.86, 0.86, 0.88)
        ctx.set_line_width(0.5)
        ctx.rectangle(box_x, box_y, box_w, box_h)
        ctx.stroke()

        pad = 12.0
        scale = min((box_w - 2 * pad) / max(1.0, scene.width), (box_h - 2 * pad) / max(1.0, scene.height))
        draw_w = scene.width * scale
        draw_h = scene.height * scale
        ox = box_x + (box_w - draw_w) * 0.5
        oy = box_y + (box_h - draw_h) * 0.5

        ctx.save()
        ctx.rectangle(box_x, box_y, box_w, box_h)
        ctx.clip()
        ctx.translate(ox, oy)
        ctx.scale(scale, scale)
        for layer in scene.layers:
            _render_group(ctx, layer)
        ctx.restore()

        foot_y = page_h - margin - 14.0
        bar_pt = 141.732  # exact 5 cm at 72 pt/in
        ctx.set_source_rgb(0.15, 0.15, 0.18)
        ctx.set_line_width(0.8)
        ctx.move_to(margin, foot_y)
        ctx.line_to(margin + bar_pt, foot_y)
        for tick in range(6):
            tx = margin + tick * (bar_pt / 5.0)
            ctx.move_to(tx, foot_y - 3.5)
            ctx.line_to(tx, foot_y + 3.5)
        ctx.stroke()
        ctx.set_font_size(7.0)
        ctx.move_to(margin, foot_y + 11.0)
        ctx.show_text("5 cm scale check (verify print scale)")

        notice = "NOTICE: Hand Embroidery Design Reference Only — NOT a Digitized Machine Stitch File (No DST/PES/EXP)."
        ext = ctx.text_extents(notice)
        ctx.set_source_rgb(0.28, 0.28, 0.32)
        ctx.move_to(page_w - margin - ext.width, foot_y + 4.0)
        ctx.show_text(notice)

        surf.finish()
        written[label] = pdf_path

    return written
