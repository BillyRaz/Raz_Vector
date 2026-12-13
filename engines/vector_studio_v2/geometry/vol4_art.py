"""Reusable Volume 04 Artistic & Isometric Illustration Geometry Library (V2).

Provides high-craft pure-vector Bézier and isometric builders for:
- Isometric 3D architectural/tech/business primitives (blocks, server racks, skyscrapers,
  processor chips, cargo containers, shipping vessels, coins, vaults, wind turbines, solar panels)
- Organic botanical flora with leaf veins & layered shading (monstera leaves, hibiscus,
  chrysanthemum, Art Nouveau iris, Mediterranean lemons, magnolia, autumn maple, olive fruit)
- Metallic heraldic & luxury symbols (feathered wings, faceted gemstones, crowns, compass roses,
  Seigaiha Japanese waves, Baroque scrollwork, Art Nouveau whiplash curves, Gothic trefoil arches)
"""

from __future__ import annotations

import math
from typing import Tuple

from core.color import mix_hex
from core.scene import Group, PathCmd
from core.style import Style
from geometry.curves import catmull_rom_to_cubic
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points, star_polygon_points

Point = Tuple[float, float]

ISO_X = 0.8660254  # cos(30 deg)
ISO_Y = 0.5        # sin(30 deg)


def iso_pt(ox: float, oy: float, ix: float, iy: float, iz: float = 0.0) -> Point:
    """Project 3D isometric coordinates (ix, iy, iz) to 2D canvas coordinates."""
    return (ox + (ix - iy) * ISO_X, oy + (ix + iy) * ISO_Y - iz)


def draw_iso_box(
    g: Group,
    ox: float,
    oy: float,
    dx: float,
    dy: float,
    dz: float,
    top_col: str,
    left_col: str,
    right_col: str,
    stroke_col: str | None = None,
    stroke_w: float = 3.0,
) -> None:
    """Draw a clean 3-face shaded isometric prism anchored at bottom-front origin (ox, oy)."""
    p000 = iso_pt(ox, oy, 0, 0, 0)
    p100 = iso_pt(ox, oy, dx, 0, 0)
    p010 = iso_pt(ox, oy, 0, dy, 0)
    p110 = iso_pt(ox, oy, dx, dy, 0)
    p001 = iso_pt(ox, oy, 0, 0, dz)
    p101 = iso_pt(ox, oy, dx, 0, dz)
    p011 = iso_pt(ox, oy, 0, dy, dz)
    p111 = iso_pt(ox, oy, dx, dy, dz)

    st_t = Style(fill=top_col, stroke=stroke_col, stroke_width=stroke_w if stroke_col else 0)
    st_l = Style(fill=left_col, stroke=stroke_col, stroke_width=stroke_w if stroke_col else 0)
    st_r = Style(fill=right_col, stroke=stroke_col, stroke_width=stroke_w if stroke_col else 0)

    # Left face (y=dy)
    g.add_polygon([p010, p110, p111, p011], st_l)
    # Right face (x=dx)
    g.add_polygon([p100, p110, p111, p101], st_r)
    # Top face (z=dz)
    g.add_polygon([p001, p101, p111, p011], st_t)


def draw_iso_cylinder(
    g: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    height: float,
    top_col: str,
    side_col: str,
    rim_col: str,
) -> None:
    """Shaded isometric coin / storage cylinder / battery tank."""
    g.add_path([
        ("M", cx - rx, cy - height),
        ("L", cx - rx, cy),
        ("C", cx - rx, cy + ry * 1.33, cx + rx, cy + ry * 1.33, cx + rx, cy),
        ("L", cx + rx, cy - height),
        ("Z",),
    ], Style(fill=side_col, stroke=rim_col, stroke_width=3.5))
    g.add_ellipse(cx, cy - height, rx, ry, Style(fill=top_col, stroke=rim_col, stroke_width=4.0))


def draw_server_rack(g: Group, ox: float, oy: float, scale: float, body: str, accent: str, led: str) -> None:
    """Isometric data-center server rack with lit blade slots & status LEDs."""
    dx, dy, dz = 150 * scale, 120 * scale, 340 * scale
    draw_iso_box(g, ox, oy, dx, dy, dz, mix_hex(body, "#FFFFFF", 0.14), mix_hex(body, "#000000", 0.25), body, stroke_col=accent, stroke_w=3.0)
    for row in range(6):
        z = (45 + row * 46) * scale
        a = iso_pt(ox, oy, dx, dy * 0.16, z)
        b = iso_pt(ox, oy, dx, dy * 0.84, z)
        g.add_line(a[0], a[1], b[0], b[1], Style(stroke=accent, stroke_width=max(4.0, 8 * scale)))
        led_p = iso_pt(ox, oy, dx, dy * 0.22, z + 14 * scale)
        g.add_circle(led_p[0], led_p[1], max(4.0, 6 * scale), Style(fill=led))


def draw_wind_turbine(g: Group, bx: float, by: float, height: float, tower_col: str, blade_col: str, accent: str) -> None:
    """Clean editorial wind turbine with tapered mast & 3 aerodynamic blades."""
    top_y = by - height
    g.add_polygon([(bx - height * 0.025, by), (bx + height * 0.025, by), (bx + height * 0.008, top_y), (bx - height * 0.008, top_y)], Style(fill=tower_col))
    blen = height * 0.42
    for i in range(3):
        ang = i * 120.0 - 75.0
        g.add_path(petal_commands(bx, top_y, blen, blen * 0.14, ang), Style(fill=blade_col, stroke=accent, stroke_width=3.0))
    g.add_circle(bx, top_y, height * 0.028, Style(fill=accent, stroke=tower_col, stroke_width=3.0))


def draw_monstera_leaf(
    g: Group,
    cx: float,
    cy: float,
    size: float,
    angle_deg: float,
    fill_col: str,
    vein_col: str,
    cut_col: str,
) -> None:
    """Organic tropical Monstera leaf with fenestration slits and curved midrib veins."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def p(u: float, v: float) -> Point:
        return (cx + (u * ca + v * nx) * size, cy + (u * sa + v * ny) * size)

    leaf_cmds: list[PathCmd] = [
        ("M", *p(-0.42, 0.0)),
        ("C", *p(-0.55, -0.42), *p(-0.12, -0.68), *p(0.32, -0.52)),
        ("C", *p(0.68, -0.38), *p(0.92, -0.14), *p(1.0, 0.0)),
        ("C", *p(0.92, 0.14), *p(0.68, 0.38), *p(0.32, 0.52)),
        ("C", *p(-0.12, 0.68), *p(-0.55, 0.42), *p(-0.42, 0.0)),
        ("Z",),
    ]
    g.add_path(leaf_cmds, Style(fill=fill_col, stroke=vein_col, stroke_width=max(3.0, size * 0.012)))
    # Midrib + side veins
    g.add_line(*p(-0.58, 0.0), *p(0.88, 0.0), Style(stroke=vein_col, stroke_width=max(3.5, size * 0.016)))
    for u in (-0.10, 0.18, 0.46):
        for side in (-1.0, 1.0):
            g.add_path([("M", *p(u, 0.0)), ("Q", *p(u + 0.12, side * 0.24), *p(u + 0.22, side * 0.40))], Style(stroke=vein_col, stroke_width=max(2.5, size * 0.010)))
            # Fenestration notch
            g.add_path([
                ("M", *p(u + 0.06, side * 0.56)),
                ("Q", *p(u + 0.02, side * 0.26), *p(u + 0.12, side * 0.24)),
                ("Q", *p(u + 0.16, side * 0.36), *p(u + 0.18, side * 0.54)),
                ("Z",),
            ], Style(fill=cut_col))


def draw_chrysanthemum(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    outer_col: str,
    mid_col: str,
    inner_col: str,
    stroke_col: str,
) -> None:
    """Multi-tiered Japanese chrysanthemum with 24/18/12 slender curved petals."""
    for count, r_mul, col, off in ((24, 1.0, outer_col, 0.0), (18, 0.76, mid_col, 10.0), (12, 0.50, inner_col, 15.0)):
        step = 360.0 / count
        for i in range(count):
            g.add_path(petal_commands(cx, cy, radius * r_mul, radius * r_mul * 0.18, i * step + off), Style(fill=col, stroke=stroke_col, stroke_width=2.5))
    g.add_circle(cx, cy, radius * 0.18, Style(fill=inner_col, stroke=stroke_col, stroke_width=4.0))


def draw_lemon_fruit(
    g: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    fill_col: str,
    hi_col: str,
    stroke_col: str,
) -> None:
    """Mediterranean lemon with pointed ends and glossy specular highlight."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def p(u: float, v: float) -> Point:
        return (cx + u * rx * ca + v * ry * nx, cy + u * rx * sa + v * ry * ny)

    cmds: list[PathCmd] = [
        ("M", *p(-1.08, 0.0)),
        ("C", *p(-0.82, -0.95), *p(0.82, -0.95), *p(1.08, 0.0)),
        ("C", *p(0.82, 0.95), *p(-0.82, 0.95), *p(-1.08, 0.0)),
        ("Z",),
    ]
    g.add_path(cmds, Style(fill=fill_col, stroke=stroke_col, stroke_width=4.0))
    # Glossy crescent highlight
    g.add_path([("M", *p(-0.55, -0.42)), ("Q", *p(0.0, -0.66), *p(0.55, -0.38))], Style(stroke=hi_col, stroke_width=max(6.0, ry * 0.12), stroke_opacity=0.65))


def draw_winged_feather(g: Group, cx: float, cy: float, span: float, side: float, fill_col: str, stroke_col: str) -> None:
    """Layered heraldic wing (5 overlapping primary feathers) for metallic emblems."""
    for idx in range(5):
        ang = (-32.0 + idx * 16.0) if side > 0 else (212.0 - idx * 16.0)
        flen = span * (1.0 - idx * 0.13)
        fw = span * (0.22 - idx * 0.015)
        ox = cx + side * span * 0.06
        oy = cy + idx * span * 0.08
        g.add_path(petal_commands(ox, oy, flen, fw, ang), Style(fill=fill_col, stroke=stroke_col, stroke_width=5.0))


def draw_faceted_gemstone(
    g: Group,
    cx: float,
    cy: float,
    radius: float,
    facets: list[str],
    stroke_col: str,
) -> None:
    """Multi-faceted octagonal cut emerald/sapphire/ruby gemstone."""
    outer = regular_polygon_points(cx, cy, radius, 8, rotation_deg=22.5)
    inner = regular_polygon_points(cx, cy, radius * 0.56, 8, rotation_deg=22.5)
    for i in range(8):
        j = (i + 1) % 8
        col = facets[i % len(facets)]
        g.add_polygon([outer[i], outer[j], inner[j], inner[i]], Style(fill=col, stroke=stroke_col, stroke_width=3.5))
    g.add_polygon(inner, Style(fill=facets[0], stroke=stroke_col, stroke_width=4.0))


def draw_seigaiha_fan(g: Group, cx: float, cy: float, radius: float, cols: list[str], stroke_col: str) -> None:
    """Traditional Japanese Seigaiha concentric wave fan unit."""
    for idx, frac in enumerate((1.0, 0.78, 0.56, 0.34)):
        g.add_circle(cx, cy, radius * frac, Style(fill=cols[idx % len(cols)], stroke=stroke_col, stroke_width=4.0))
