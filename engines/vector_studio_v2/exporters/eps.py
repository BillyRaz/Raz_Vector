"""Pure-vector EPSF-3.0 (PostScript LanguageLevel 2) exporter from canonical Scene.

Design guarantees:
- Pure vector geometry only (zero embedded raster images, zero silent rasterization).
- Matches SVG top-left coordinate space identically via `0 H translate 1 -1 scale`.
- Converts all quadratic Béziers to exact cubic `curveto` segments.
- Handles unsupported EPS Level 2 effects (such as partial opacity < 1.0) explicitly:
  records structured warnings and deterministically flattens colors against the canvas
  backdrop as opaque vector RGB instead of silently dropping or rasterizing artwork.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from core.color import Color, parse_color
from core.gradients import LinearGradientDef, RadialGradientDef, sample_gradient
from core.scene import Group, PathCmd, PathNode, Scene

_LINECAP_MAP = {"butt": 0, "round": 1, "square": 2}
_LINEJOIN_MAP = {"miter": 0, "round": 1, "bevel": 2}


@dataclass
class EPSExportResult:
    path: Path
    path_count: int = 0
    artboard_width: int = 0
    artboard_height: int = 0
    file_size_bytes: int = 0
    unsupported_effects: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _fmt(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _emit_commands(commands: Iterable[PathCmd], lines: list[str]) -> bool:
    has_ops = False
    for cmd in commands:
        op = cmd[0]
        if op == "M":
            lines.append(f"{_fmt(cmd[1])} {_fmt(cmd[2])} moveto")
            has_ops = True
        elif op == "L":
            lines.append(f"{_fmt(cmd[1])} {_fmt(cmd[2])} lineto")
            has_ops = True
        elif op == "C":
            lines.append(
                f"{_fmt(cmd[1])} {_fmt(cmd[2])} {_fmt(cmd[3])} {_fmt(cmd[4])} "
                f"{_fmt(cmd[5])} {_fmt(cmd[6])} curveto"
            )
            has_ops = True
        elif op == "Z":
            lines.append("closepath")
    return has_ops


def _set_rgb(color: Color, lines: list[str]) -> None:
    r, g, b = color.to_rgb_tuple()
    lines.append(f"{r:.5f} {g:.5f} {b:.5f} setrgbcolor")


def _path_bounds(commands: Iterable[PathCmd]) -> tuple[float, float, float, float]:
    xs: list[float] = []
    ys: list[float] = []
    for cmd in commands:
        op = cmd[0]
        if op in ("M", "L"):
            xs.append(float(cmd[1])); ys.append(float(cmd[2]))
        elif op == "C":
            xs.extend([float(cmd[1]), float(cmd[3]), float(cmd[5])])
            ys.extend([float(cmd[2]), float(cmd[4]), float(cmd[6])])
    if not xs:
        return (0.0, 0.0, 1.0, 1.0)
    return (min(xs), min(ys), max(xs), max(ys))


def _emit_eps_gradient_fill(
    scene: Scene,
    grad_id: str,
    cubic_cmds: list[PathCmd],
    fill_rule: str,
    alpha_mul: float,
    backdrop: Color,
    lines: list[str],
    result: EPSExportResult,
    bands: int = 64,
) -> bool:
    """Deterministic pure-vector clipped band approximation for EPS Level 2 gradients."""
    grad = scene.gradients.get(grad_id)
    if grad is None:
        result.warnings.append(f"Missing gradient definition referenced: url(#{grad_id})")
        return False

    msg = f"EPS Level 2 vector-band gradient approximation ({bands} bands) applied for url(#{grad_id})"
    if msg not in result.unsupported_effects:
        result.unsupported_effects.append(msg)

    min_x, min_y, max_x, max_y = _path_bounds(cubic_cmds)
    bw = max(1.0, max_x - min_x)
    bh = max(1.0, max_y - min_y)

    lines.append("gsave")
    lines.append("newpath")
    if not _emit_commands(cubic_cmds, lines):
        lines.append("grestore")
        return False
    lines.append("eoclip newpath" if fill_rule == "evenodd" else "clip newpath")

    if isinstance(grad, RadialGradientDef):
        # Paint outer stop as base across shape bounds, then concentric ellipses matching SVG
        c_out_hex, op_out = sample_gradient(grad, 1.0)
        c_out = Color.from_hex(c_out_hex).flatten_over(backdrop, op_out * alpha_mul)
        _set_rgb(c_out, lines)
        lines.append(
            f"newpath {_fmt(min_x)} {_fmt(min_y)} moveto {_fmt(max_x)} {_fmt(min_y)} lineto "
            f"{_fmt(max_x)} {_fmt(max_y)} lineto {_fmt(min_x)} {_fmt(max_y)} lineto closepath fill"
        )
        if grad.units == "objectBoundingBox":
            cx = min_x + grad.cx * bw
            cy = min_y + grad.cy * bh
            lines.append(f"{_fmt(cx)} {_fmt(cy)} translate {_fmt(bw)} {_fmt(bh)} scale")
            for i in range(bands, 0, -1):
                t = i / bands
                r_cur = max(0.002, grad.r * t)
                c_hex, op = sample_gradient(grad, t)
                col = Color.from_hex(c_hex).flatten_over(backdrop, op * alpha_mul)
                _set_rgb(col, lines)
                lines.append(f"newpath 0 0 {_fmt(r_cur)} 0 360 arc closepath fill")
        else:
            cx, cy, rad = grad.cx, grad.cy, max(1.0, grad.r)
            for i in range(bands, 0, -1):
                t = i / bands
                r_cur = max(0.5, rad * t)
                c_hex, op = sample_gradient(grad, t)
                col = Color.from_hex(c_hex).flatten_over(backdrop, op * alpha_mul)
                _set_rgb(col, lines)
                lines.append(f"newpath {_fmt(cx)} {_fmt(cy)} {_fmt(r_cur)} 0 360 arc closepath fill")
    else:
        x1 = (min_x + grad.x1 * bw) if grad.units == "objectBoundingBox" else grad.x1
        y1 = (min_y + grad.y1 * bh) if grad.units == "objectBoundingBox" else grad.y1
        x2 = (min_x + grad.x2 * bw) if grad.units == "objectBoundingBox" else grad.x2
        y2 = (min_y + grad.y2 * bh) if grad.units == "objectBoundingBox" else grad.y2
        dx, dy = x2 - x1, y2 - y1
        dist = max(1.0, math.hypot(dx, dy))
        ang = math.degrees(math.atan2(dy, dx))
        diag = math.hypot(bw, bh) + 24.0
        lines.append(f"{_fmt(x1)} {_fmt(y1)} translate {_fmt(ang)} rotate")
        # Pad before stop 0.0 (matches SVG spreadMethod="pad" so angled gradients never leave blank corners)
        c0_hex, op0 = sample_gradient(grad, 0.0)
        _set_rgb(Color.from_hex(c0_hex).flatten_over(backdrop, op0 * alpha_mul), lines)
        lines.append(
            f"newpath {_fmt(-diag)} {_fmt(-diag)} moveto 0.5 {_fmt(-diag)} lineto "
            f"0.5 {_fmt(diag)} lineto {_fmt(-diag)} {_fmt(diag)} lineto closepath fill"
        )
        step = dist / bands
        for i in range(bands):
            t = (i + 0.5) / bands
            c_hex, op = sample_gradient(grad, t)
            col = Color.from_hex(c_hex).flatten_over(backdrop, op * alpha_mul)
            _set_rgb(col, lines)
            bx0 = i * step - 0.5
            bx1 = (i + 1) * step + 0.5
            lines.append(
                f"newpath {_fmt(bx0)} {_fmt(-diag)} moveto {_fmt(bx1)} {_fmt(-diag)} lineto "
                f"{_fmt(bx1)} {_fmt(diag)} lineto {_fmt(bx0)} {_fmt(diag)} lineto closepath fill"
            )
        # Pad after stop 1.0
        c1_hex, op1 = sample_gradient(grad, 1.0)
        _set_rgb(Color.from_hex(c1_hex).flatten_over(backdrop, op1 * alpha_mul), lines)
        lines.append(
            f"newpath {_fmt(dist - 0.5)} {_fmt(-diag)} moveto {_fmt(dist + diag)} {_fmt(-diag)} lineto "
            f"{_fmt(dist + diag)} {_fmt(diag)} lineto {_fmt(dist - 0.5)} {_fmt(diag)} lineto closepath fill"
        )

    lines.append("grestore")
    return True


def _emit_clip(scene: Scene, clip_id: str, lines: list[str], warnings: list[str]) -> None:
    clip_def = scene.clips.get(clip_id)
    if clip_def is None:
        warnings.append(f"Missing clipPath definition referenced: {clip_id}")
        return
    if not clip_def.transform.is_identity():
        lines.append(clip_def.transform.to_eps())
    lines.append("newpath")
    # Convert clip commands to cubic if needed
    temp = PathNode(commands=clip_def.commands)
    _emit_commands(temp.to_cubic_commands(), lines)
    lines.append("clip newpath")


def export_eps(
    scene: Scene,
    output_path: str | Path,
    *,
    target_width: int | None = None,
    target_height: int | None = None,
) -> EPSExportResult:
    """Export canonical Scene to clean, pure-vector EPSF-3.0 (LanguageLevel 2).

    Optional `target_width` / `target_height` cleanly scale PostScript user space
    to exact marketplace artboard dimensions (e.g., 5000x4000 = 20 MP) without
    rasterization or coordinate distortion.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    out_w = int(target_width) if target_width else int(scene.width)
    out_h = int(target_height) if target_height else int(scene.height)
    sx = float(out_w) / max(1.0, float(scene.width))
    sy = float(out_h) / max(1.0, float(scene.height))

    result = EPSExportResult(path=path, artboard_width=out_w, artboard_height=out_h)
    backdrop = parse_color(scene.background) or Color(1.0, 1.0, 1.0, 1.0)

    lines: list[str] = [
        "%!PS-Adobe-3.0 EPSF-3.0",
        f"%%Title: {scene.title}",
        "%%Creator: RAZ Vector Studio V2 (Pure-Vector EPS Level 2 Exporter)",
        f"%%BoundingBox: 0 0 {out_w} {out_h}",
        f"%%HiResBoundingBox: 0.000 0.000 {out_w:.3f} {out_h:.3f}",
        "%%LanguageLevel: 2",
        "%%Pages: 1",
        "%%DocumentData: Clean7Bit",
        "%%EndComments",
        "%%BeginProlog",
        "%%EndProlog",
        "%%Page: 1 1",
        "gsave",
        "false setstrokeadjust",
        # Align PostScript coordinate system to canonical top-left origin (+Y downward)
        # and scale cleanly to declared marketplace artboard dimensions
        f"0 {out_h} translate",
        f"{_fmt(sx)} {_fmt(-sy)} scale",
        # Clip cleanly to artboard bounds
        f"newpath 0 0 moveto {scene.width} 0 lineto {scene.width} {scene.height} lineto 0 {scene.height} lineto closepath clip newpath",
    ]

    # Background rectangle
    if scene.background and scene.background.lower() != "none":
        bg = parse_color(scene.background)
        if bg:
            lines.append("% Layer: Background")
            _set_rgb(bg, lines)
            lines.append(
                f"newpath 0 0 moveto {scene.width} 0 lineto {scene.width} {scene.height} lineto 0 {scene.height} lineto closepath fill"
            )

    def walk_group(group: Group, inherited_opacity: float) -> None:
        eff_opacity = inherited_opacity * group.opacity
        if group.opacity < 0.9999:
            msg = f"Group '{group.name or group.id or 'unnamed'}' opacity={group.opacity:.3f} flattened to opaque RGB for EPS Level 2"
            if msg not in result.unsupported_effects:
                result.unsupported_effects.append(msg)

        needs_gsave = (not group.transform.is_identity()) or bool(group.clip_id)
        if group.name:
            lines.append(f"% Group: {group.name}")
        if needs_gsave:
            lines.append("gsave")
            if not group.transform.is_identity():
                lines.append(group.transform.to_eps())
            if group.clip_id:
                _emit_clip(scene, group.clip_id, lines, result.warnings)

        for child in group.children:
            if isinstance(child, Group):
                walk_group(child, eff_opacity)
            else:
                emit_path_node(child, eff_opacity)

        if needs_gsave:
            lines.append("grestore")

    def emit_path_node(node: PathNode, inherited_opacity: float) -> None:
        cubic_cmds = node.to_cubic_commands()
        if not cubic_cmds:
            return
        st = node.style
        if not st.has_fill() and not st.has_stroke():
            return

        result.path_count += 1
        needs_gsave = (not node.transform.is_identity()) or bool(node.clip_id)
        if needs_gsave:
            lines.append("gsave")
            if not node.transform.is_identity():
                lines.append(node.transform.to_eps())
            if node.clip_id:
                _emit_clip(scene, node.clip_id, lines, result.warnings)

        # Fill pass
        if st.has_fill():
            m_grad = re.match(r"^url\(#([^)]+)\)$", (st.fill or "").strip())
            if m_grad:
                _emit_eps_gradient_fill(
                    scene, m_grad.group(1), cubic_cmds, st.fill_rule,
                    st.fill_opacity * inherited_opacity, backdrop, lines, result,
                )
            else:
                col = parse_color(st.fill)
                if col is not None:
                    total_alpha = col.a * st.fill_opacity * inherited_opacity
                    if total_alpha < 0.9999:
                        result.unsupported_effects.append(
                            f"Fill opacity {total_alpha:.3f} on '{node.id or node.kind}' flattened over backdrop for EPS Level 2"
                        )
                        col = col.flatten_over(backdrop, total_alpha)
                    _set_rgb(col, lines)
                    lines.append("newpath")
                    if _emit_commands(cubic_cmds, lines):
                        lines.append("eofill" if st.fill_rule == "evenodd" else "fill")

        # Stroke pass
        if st.has_stroke():
            m_sgrad = re.match(r"^url\(#([^)]+)\)$", (st.stroke or "").strip())
            if m_sgrad:
                gdef = scene.gradients.get(m_sgrad.group(1))
                c_mid, op_mid = sample_gradient(gdef, 0.5) if gdef else ("#C8A24A", 1.0)
                msg = f"EPS Level 2 stroke gradient url(#{m_sgrad.group(1)}) approximated with midpoint RGB {c_mid}"
                if msg not in result.unsupported_effects:
                    result.unsupported_effects.append(msg)
                col = Color.from_hex(c_mid)
                total_alpha = op_mid * st.stroke_opacity * inherited_opacity
            else:
                col = parse_color(st.stroke)
                total_alpha = (col.a if col else 1.0) * st.stroke_opacity * inherited_opacity
            if col is not None:
                if total_alpha < 0.9999:
                    result.unsupported_effects.append(
                        f"Stroke opacity {total_alpha:.3f} on '{node.id or node.kind}' flattened over backdrop for EPS Level 2"
                    )
                    col = col.flatten_over(backdrop, total_alpha)
                _set_rgb(col, lines)
                lines.append(f"{_fmt(st.stroke_width)} setlinewidth")
                lines.append(f"{_LINECAP_MAP.get(st.stroke_linecap, 1)} setlinecap")
                lines.append(f"{_LINEJOIN_MAP.get(st.stroke_linejoin, 1)} setlinejoin")
                if st.stroke_linejoin == "miter":
                    lines.append(f"{_fmt(st.stroke_miterlimit)} setmiterlimit")
                if st.stroke_dasharray:
                    arr = " ".join(_fmt(v) for v in st.stroke_dasharray)
                    lines.append(f"[{arr}] {_fmt(st.stroke_dashoffset)} setdash")
                else:
                    lines.append("[] 0 setdash")
                lines.append("newpath")
                if _emit_commands(cubic_cmds, lines):
                    lines.append("stroke")

        if needs_gsave:
            lines.append("grestore")

    for layer in scene.layers:
        walk_group(layer, 1.0)

    lines.extend([
        "grestore",
        "showpage",
        "%%Trailer",
        "%%EOF",
    ])

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result.file_size_bytes = path.stat().st_size
    return result
