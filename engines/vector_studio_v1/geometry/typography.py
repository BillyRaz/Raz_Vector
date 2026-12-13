"""Pure-vector typography converter adapted from RAZ-DA-001/Tools/vector_engine.py.

Converts text labels into pure vector PathCmd lists using Cairo's RecordingSurface
so exported SVG and EPS contain ZERO <text> elements and require zero external fonts
in Adobe Illustrator, VectorCraft, or Ghostscript.
"""

from __future__ import annotations

from core.scene import PathCmd

try:
    import cairo
except ImportError:  # pragma: no cover
    cairo = None


def text_to_path_commands(
    label: str,
    cx: float,
    cy: float,
    size: float = 120.0,
    font_family: str = "DejaVu Sans",
    bold: bool = True,
    align: str = "center",  # center | left | right
) -> list[PathCmd]:
    """Convert text string into canonical pure-vector PathCmd tuples."""
    if cairo is None:
        raise RuntimeError("pycairo is required for text_to_path_commands")

    surface = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
    ctx = cairo.Context(surface)
    weight = cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL
    ctx.select_font_face(font_family, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(float(size))

    ext = ctx.text_extents(label)
    if align == "left":
        x = cx - ext.x_bearing
    elif align == "right":
        x = cx - ext.width - ext.x_bearing
    else:
        x = cx - ext.width / 2.0 - ext.x_bearing
    y = cy - ext.height / 2.0 - ext.y_bearing

    ctx.move_to(x, y)
    ctx.text_path(label)

    commands: list[PathCmd] = []
    for kind, points in ctx.copy_path():
        if kind == cairo.PATH_MOVE_TO:
            commands.append(("M", float(points[0]), float(points[1])))
        elif kind == cairo.PATH_LINE_TO:
            commands.append(("L", float(points[0]), float(points[1])))
        elif kind == cairo.PATH_CURVE_TO:
            commands.append((
                "C",
                float(points[0]),
                float(points[1]),
                float(points[2]),
                float(points[3]),
                float(points[4]),
                float(points[5]),
            ))
        elif kind == cairo.PATH_CLOSE_PATH:
            commands.append(("Z",))
    return commands
