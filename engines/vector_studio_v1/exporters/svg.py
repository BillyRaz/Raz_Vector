"""SVG 1.1 editable master exporter from canonical Scene."""

from __future__ import annotations

import xml.sax.saxutils as saxutils
from pathlib import Path
from typing import Iterable

from core.scene import Group, PathCmd, PathNode, Scene


def _fmt(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def commands_to_svg_d(commands: Iterable[PathCmd]) -> str:
    parts: list[str] = []
    for cmd in commands:
        op = cmd[0]
        if op == "M":
            parts.append(f"M {_fmt(cmd[1])} {_fmt(cmd[2])}")
        elif op == "L":
            parts.append(f"L {_fmt(cmd[1])} {_fmt(cmd[2])}")
        elif op == "Q":
            parts.append(f"Q {_fmt(cmd[1])} {_fmt(cmd[2])} {_fmt(cmd[3])} {_fmt(cmd[4])}")
        elif op == "C":
            parts.append(
                f"C {_fmt(cmd[1])} {_fmt(cmd[2])} {_fmt(cmd[3])} {_fmt(cmd[4])} {_fmt(cmd[5])} {_fmt(cmd[6])}"
            )
        elif op == "Z":
            parts.append("Z")
    return " ".join(parts)


def _attr(name: str, val: str) -> str:
    return f'{name}={saxutils.quoteattr(val)}'


def _render_path(node: PathNode, indent: str) -> str:
    d = commands_to_svg_d(node.commands)
    if not d:
        return ""
    attrs: list[str] = []
    if node.id:
        attrs.append(_attr("id", node.id))
    attrs.append(_attr("d", d))

    st = node.style
    if st.has_fill():
        attrs.append(_attr("fill", st.fill or "none"))
        if st.fill_opacity < 0.9999:
            attrs.append(_attr("fill-opacity", _fmt(st.fill_opacity)))
        if st.fill_rule != "nonzero":
            attrs.append(_attr("fill-rule", st.fill_rule))
    else:
        attrs.append('fill="none"')

    if st.has_stroke():
        attrs.append(_attr("stroke", st.stroke or "none"))
        attrs.append(_attr("stroke-width", _fmt(st.stroke_width)))
        if st.stroke_opacity < 0.9999:
            attrs.append(_attr("stroke-opacity", _fmt(st.stroke_opacity)))
        attrs.append(_attr("stroke-linecap", st.stroke_linecap))
        attrs.append(_attr("stroke-linejoin", st.stroke_linejoin))
        if st.stroke_linejoin == "miter" and abs(st.stroke_miterlimit - 4.0) > 1e-3:
            attrs.append(_attr("stroke-miterlimit", _fmt(st.stroke_miterlimit)))
        if st.stroke_dasharray:
            attrs.append(_attr("stroke-dasharray", " ".join(_fmt(v) for v in st.stroke_dasharray)))
            if abs(st.stroke_dashoffset) > 1e-4:
                attrs.append(_attr("stroke-dashoffset", _fmt(st.stroke_dashoffset)))
    else:
        attrs.append('stroke="none"')

    tf = node.transform.to_svg()
    if tf:
        attrs.append(_attr("transform", tf))
    if node.clip_id:
        attrs.append(_attr("clip-path", f"url(#{node.clip_id})"))

    return f"{indent}<path {' '.join(attrs)} />"


def _render_group(group: Group, indent: str) -> list[str]:
    attrs: list[str] = []
    if group.id:
        attrs.append(_attr("id", group.id))
    if group.name:
        attrs.append(_attr("data-name", group.name))
    tf = group.transform.to_svg()
    if tf:
        attrs.append(_attr("transform", tf))
    if group.clip_id:
        attrs.append(_attr("clip-path", f"url(#{group.clip_id})"))
    if group.opacity < 0.9999:
        attrs.append(_attr("opacity", _fmt(group.opacity)))

    attr_str = (" " + " ".join(attrs)) if attrs else ""
    lines = [f"{indent}<g{attr_str}>"]
    child_indent = indent + "  "
    for child in group.children:
        if isinstance(child, PathNode):
            line = _render_path(child, child_indent)
            if line:
                lines.append(line)
        else:
            lines.extend(_render_group(child, child_indent))
    lines.append(f"{indent}</g>")
    return lines


def scene_to_svg_string(scene: Scene, include_background: bool = True) -> str:
    """Serialize canonical Scene to a clean, VectorCraft- & Illustrator-friendly SVG 1.1 string."""
    lines: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{scene.width}" height="{scene.height}" '
            f'viewBox="0 0 {scene.width} {scene.height}">'
        ),
        f"  <title>{saxutils.escape(scene.title)}</title>",
    ]

    if scene.clips:
        lines.append("  <defs>")
        for clip_id, clip_def in scene.clips.items():
            d = commands_to_svg_d(clip_def.commands)
            tf = clip_def.transform.to_svg()
            tf_attr = f" {_attr('transform', tf)}" if tf else ""
            lines.append(f'    <clipPath {_attr("id", clip_id)}>')
            lines.append(f'      <path {_attr("d", d)}{tf_attr} />')
            lines.append("    </clipPath>")
        lines.append("  </defs>")

    if include_background and scene.background and scene.background.lower() != "none":
        lines.append(
            f'  <g id="layer_background" data-name="Background">'
            f'<rect x="0" y="0" width="{scene.width}" height="{scene.height}" '
            f'{_attr("fill", scene.background)} />'
            f"</g>"
        )

    for layer in scene.layers:
        lines.extend(_render_group(layer, "  "))

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def export_svg(scene: Scene, output_path: str | Path, include_background: bool = True) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(scene_to_svg_string(scene, include_background=include_background), encoding="utf-8")
    return path
