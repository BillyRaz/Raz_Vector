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

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from core.color import Color, parse_color
from core.scene import Group, PathCmd, PathNode, Scene

_LINECAP_MAP = {"butt": 0, "round": 1, "square": 2}
_LINEJOIN_MAP = {"miter": 0, "round": 1, "bevel": 2}


@dataclass
class EPSExportResult:
    path: Path
    path_count: int = 0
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


def export_eps(scene: Scene, output_path: str | Path) -> EPSExportResult:
    """Export canonical Scene to clean, pure-vector EPSF-3.0 (LanguageLevel 2)."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    result = EPSExportResult(path=path)
    backdrop = parse_color(scene.background) or Color(1.0, 1.0, 1.0, 1.0)

    lines: list[str] = [
        "%!PS-Adobe-3.0 EPSF-3.0",
        f"%%Title: {scene.title}",
        "%%Creator: RAZ Vector Studio 1.0 (Pure-Vector EPS Level 2 Exporter)",
        f"%%BoundingBox: 0 0 {scene.width} {scene.height}",
        f"%%HiResBoundingBox: 0.000 0.000 {scene.width:.3f} {scene.height:.3f}",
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
        f"0 {scene.height} translate",
        "1 -1 scale",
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
            col = parse_color(st.stroke)
            if col is not None:
                total_alpha = col.a * st.stroke_opacity * inherited_opacity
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
    return result
