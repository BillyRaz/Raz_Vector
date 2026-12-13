"""Reusable Artistic Game Object Construction Primitives.

Built on RAZ Vector Studio V2's Scene, Gradient, and Lighting APIs.
Every helper produces crisp, silhouette-readable, directionally lit game art
with localized highlights, beveled edges, dark contact outlines, and zero
muddy glow or flat primitive placeholders.
"""

from __future__ import annotations

import math
from typing import Sequence, Tuple

from engine.themes import GameTheme
from engine.v2_bridge import (
    GradientStop,
    Group,
    LinearGradientDef,
    PathCmd,
    RadialGradientDef,
    Scene,
    Style,
    derive_tone_ramp,
    linear_from_angle,
    mix_hex,
)

# Standard crisp dark outline color for game readability against light, dark & colored backdrops
DARK_INK = "#0B0910"


def make_scene(width: int = 512, height: int = 512, title: str = "Game Sprite") -> Scene:
    """Create a transparent canonical V2 Scene with clean game-art layer hierarchy."""
    scene = Scene(width=width, height=height, background=None, title=title)
    scene.add_layer("shadow")
    scene.add_layer("base")
    scene.add_layer("detail")
    scene.add_layer("highlight")
    return scene


def register_metal_gradient(scene: Scene, grad_id: str, base_hex: str, angle_deg: float = 315.0, warm: bool = True) -> str:
    """Register a rich 5-stop metallic bevel gradient with specular band."""
    ramp = derive_tone_ramp(base_hex, warm_light=warm)
    g = linear_from_angle(
        grad_id,
        angle_deg,
        [
            GradientStop(0.0, ramp["highlight"]),
            GradientStop(0.24, ramp["light"]),
            GradientStop(0.52, ramp["midtone"]),
            GradientStop(0.78, ramp["shadow"]),
            GradientStop(1.0, ramp["deep_shadow"]),
        ],
    )
    return scene.add_gradient(g)


def register_surface_gradient(scene: Scene, grad_id: str, top_hex: str, bot_hex: str, angle_deg: float = 90.0) -> str:
    """Register a controlled 3-stop shaded game surface gradient."""
    mid = mix_hex(top_hex, bot_hex, 0.52)
    g = linear_from_angle(
        grad_id,
        angle_deg,
        [
            GradientStop(0.0, top_hex),
            GradientStop(0.55, mid),
            GradientStop(1.0, bot_hex),
        ],
    )
    return scene.add_gradient(g)


def register_gem_gradient(scene: Scene, grad_id: str, core_hex: str) -> str:
    """Register a luminous radial gemstone gradient with bright internal caustic."""
    hi = mix_hex(core_hex, "#FFFFFF", 0.72)
    mid = core_hex
    deep = mix_hex(core_hex, "#090612", 0.62)
    g = RadialGradientDef(
        id=grad_id,
        cx=0.35,
        cy=0.30,
        r=0.72,
        fx=0.30,
        fy=0.25,
        stops=[
            GradientStop(0.0, hi),
            GradientStop(0.35, mid),
            GradientStop(0.78, mix_hex(mid, deep, 0.55)),
            GradientStop(1.0, deep),
        ],
    )
    return scene.add_gradient(g)


def poly_cmds(points: Sequence[Tuple[float, float]], closed: bool = True) -> list[PathCmd]:
    cmds: list[PathCmd] = [PathCmd("M", [points[0][0], points[0][1]])]
    for x, y in points[1:]:
        cmds.append(PathCmd("L", [x, y]))
    if closed:
        cmds.append(PathCmd("Z", []))
    return cmds


def themed_panel_polygon(x: float, y: float, w: float, h: float, theme: GameTheme, inset: float = 0.0) -> list[PathCmd]:
    """Generate a theme-specific panel/button silhouette path (NOT just a plain rectangle)."""
    x0, y0 = x + inset, y + inset
    x1, y1 = x + w - inset, y + h - inset
    pw, ph = max(8.0, x1 - x0), max(8.0, y1 - y0)
    ch = min(theme.chamfer_size, pw * 0.22, ph * 0.35)
    ct = theme.corner_treatment

    if ct == "gothic_bevel":
        # Double-notched gothic bevel corners
        c1 = max(8.0, ch * 0.85)
        c2 = max(4.0, ch * 0.38)
        pts = [
            (x0 + c1, y0), (x1 - c1, y0),
            (x1 - c2, y0 + c2), (x1, y0 + c1),
            (x1, y1 - c1), (x1 - c2, y1 - c2),
            (x1 - c1, y1), (x0 + c1, y1),
            (x0 + c2, y1 - c2), (x0, y1 - c1),
            (x0, y0 + c1), (x0 + c2, y0 + c2),
        ]
        return poly_cmds(pts)

    if ct == "chamfer_tech":
        c = max(8.0, ch)
        pts = [
            (x0 + c, y0), (x1 - c, y0),
            (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1),
            (x0, y1 - c), (x0, y0 + c),
        ]
        return poly_cmds(pts)

    if ct == "cyber_cut":
        # Asymmetric cyber-notched silhouette (deep top-right & bottom-left cuts)
        c_big = max(12.0, ch * 1.15)
        c_sm = max(5.0, ch * 0.35)
        pts = [
            (x0 + c_sm, y0), (x1 - c_big, y0),
            (x1, y0 + c_big), (x1, y1 - c_sm),
            (x1 - c_sm, y1), (x0 + c_big, y1),
            (x0, y1 - c_big), (x0, y0 + c_sm),
        ]
        return poly_cmds(pts)

    if ct == "riveted_iron":
        c = max(6.0, ch * 0.65)
        pts = [
            (x0 + c, y0), (x1 - c, y0),
            (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1),
            (x0, y1 - c), (x0, y0 + c),
        ]
        return poly_cmds(pts)

    if ct == "ornate_filigree":
        # Smooth scalloped/beveled royal corners using cubic curves
        r = min(16.0, pw * 0.16, ph * 0.28)
        return [
            PathCmd("M", [x0 + r, y0]),
            PathCmd("L", [x1 - r, y0]),
            PathCmd("Q", [x1 - r * 0.3, y0 + r * 0.3, x1, y0 + r]),
            PathCmd("L", [x1, y1 - r]),
            PathCmd("Q", [x1 - r * 0.3, y1 - r * 0.3, x1 - r, y1]),
            PathCmd("L", [x0 + r, y1]),
            PathCmd("Q", [x0 + r * 0.3, y1 - r * 0.3, x0, y1 - r]),
            PathCmd("L", [x0, y0 + r]),
            PathCmd("Q", [x0 + r * 0.3, y0 + r * 0.3, x0 + r, y0]),
            PathCmd("Z", []),
        ]

    # Rounded chunky or clean radius
    r = min(theme.corner_radius, pw * 0.24, ph * 0.42)
    k = r * 0.552
    return [
        PathCmd("M", [x0 + r, y0]),
        PathCmd("L", [x1 - r, y0]),
        PathCmd("C", [x1 - r + k, y0, x1, y0 + r - k, x1, y0 + r]),
        PathCmd("L", [x1, y1 - r]),
        PathCmd("C", [x1, y1 - r + k, x1 - r + k, y1, x1 - r, y1]),
        PathCmd("L", [x0 + r, y1]),
        PathCmd("C", [x0 + r - k, y1, x0, y1 - r + k, x0, y1 - r]),
        PathCmd("L", [x0, y0 + r]),
        PathCmd("C", [x0, y0 + r - k, x0 + r - k, y0, x0 + r, y0]),
        PathCmd("Z", []),
    ]


def draw_themed_corner_ornaments(
    group: Group,
    x: float,
    y: float,
    w: float,
    h: float,
    theme: GameTheme,
    metal_fill: str,
    highlight_hex: str,
    size: float = 20.0,
) -> None:
    """Add theme-specific corner hardware (gothic finials, iron rivets, tactical ticks, gem studs)."""
    motif = theme.motif_language
    corners = [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]

    if motif == "gothic_spires":
        for cx, cy, sx, sy in corners:
            pts = [
                (cx + sx * 4, cy + sy * 4),
                (cx + sx * (size + 4), cy + sy * 4),
                (cx + sx * (size * 0.65), cy + sy * (size * 0.35)),
                (cx + sx * (size * 0.35), cy + sy * (size * 0.65)),
                (cx + sx * 4, cy + sy * (size + 4)),
            ]
            group.add_path(poly_cmds(pts), Style(fill=metal_fill, stroke=DARK_INK, stroke_width=2.0))
            group.add_circle(cx + sx * (size * 0.42), cy + sy * (size * 0.42), max(2.8, size * 0.14), Style(fill=highlight_hex, stroke=DARK_INK, stroke_width=1.4))
    elif motif in ("iron_rivets", "gem_studs"):
        r = max(3.5, size * 0.20)
        for cx, cy, sx, sy in corners:
            rx, ry = cx + sx * (size * 0.55), cy + sy * (size * 0.55)
            group.add_circle(rx, ry, r, Style(fill=metal_fill, stroke=DARK_INK, stroke_width=1.8))
            group.add_circle(rx - r * 0.3, ry - r * 0.3, r * 0.35, Style(fill=highlight_hex))
    elif motif in ("tactical_ticks", "neon_circuits"):
        for cx, cy, sx, sy in corners:
            pts = [
                (cx + sx * 6, cy + sy * (size * 0.9)),
                (cx + sx * 6, cy + sy * 6),
                (cx + sx * (size * 0.9), cy + sy * 6),
            ]
            group.add_path(poly_cmds(pts, closed=False), Style(fill=None, stroke=highlight_hex, stroke_width=3.0, stroke_linecap="square"))
    else:
        for cx, cy, sx, sy in corners:
            group.add_circle(cx + sx * (size * 0.5), cy + sy * (size * 0.5), max(2.5, size * 0.14), Style(fill=highlight_hex))


def draw_faceted_gem(
    scene: Scene,
    layer: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_hex: str,
    gem_id: str,
    cut: str = "diamond",
    outline_w: float = 4.0,
) -> None:
    """Draw a multi-faceted game gemstone with internal refraction planes & specular sparkle."""
    g_gem = register_gem_gradient(scene, f"gem_{gem_id}", color_hex)
    hi = mix_hex(color_hex, "#FFFFFF", 0.78)
    light = mix_hex(color_hex, "#FFFFFF", 0.38)
    deep = mix_hex(color_hex, "#06040D", 0.58)

    if cut == "hex":
        outer = [
            (cx, cy - ry),
            (cx + rx * 0.88, cy - ry * 0.48),
            (cx + rx * 0.88, cy + ry * 0.48),
            (cx, cy + ry),
            (cx - rx * 0.88, cy + ry * 0.48),
            (cx - rx * 0.88, cy - ry * 0.48),
        ]
        table = [
            (cx, cy - ry * 0.52),
            (cx + rx * 0.46, cy - ry * 0.24),
            (cx + rx * 0.46, cy + ry * 0.24),
            (cx, cy + ry * 0.52),
            (cx - rx * 0.46, cy + ry * 0.24),
            (cx - rx * 0.46, cy - ry * 0.24),
        ]
    else:
        outer = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
        table = [(cx, cy - ry * 0.48), (cx + rx * 0.48, cy), (cx, cy + ry * 0.48), (cx - rx * 0.48, cy)]

    # Outer silhouette
    layer.add_path(poly_cmds(outer), Style(fill=g_gem, stroke=DARK_INK, stroke_width=outline_w, stroke_linejoin="round"))

    # Facet planes (bright top-left, shaded bottom-right)
    n = len(outer)
    for i in range(n):
        ni = (i + 1) % n
        quad = [outer[i], outer[ni], table[ni], table[i]]
        # Light comes from top-left: facets in upper-left get highlight, lower-right get deep shadow
        mx = (outer[i][0] + outer[ni][0]) * 0.5 - cx
        my = (outer[i][1] + outer[ni][1]) * 0.5 - cy
        dot = -(mx * 0.707 + my * 0.707)
        if dot > 0:
            col, op = light, 0.42
        else:
            col, op = deep, 0.48
        layer.add_path(poly_cmds(quad), Style(fill=col, fill_opacity=op, stroke=mix_hex(color_hex, "#FFFFFF", 0.45), stroke_width=1.2, stroke_opacity=0.55))

    # Central table facet
    layer.add_path(poly_cmds(table), Style(fill=hi, fill_opacity=0.35, stroke=hi, stroke_width=1.4, stroke_opacity=0.75))
    # Crisp specular glint
    layer.add_ellipse(cx - rx * 0.22, cy - ry * 0.26, rx * 0.16, ry * 0.09, Style(fill="#FFFFFF", fill_opacity=0.90))
    layer.add_circle(cx + rx * 0.18, cy + ry * 0.22, max(2.0, rx * 0.06), Style(fill=hi, fill_opacity=0.70))


def draw_embossed_coin(
    scene: Scene,
    layer: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    metal_hex: str,
    coin_id: str,
    thickness: float = 12.0,
    emblem: str = "star",
) -> None:
    """Draw a 3D-tilted embossed game coin with milled edge, recessed inner ring, and crisp emblem."""
    ramp = derive_tone_ramp(metal_hex, warm_light=True)
    g_face = register_metal_gradient(scene, f"coin_face_{coin_id}", metal_hex, angle_deg=315.0, warm=True)
    g_rim = register_metal_gradient(scene, f"coin_rim_{coin_id}", ramp["shadow"], angle_deg=0.0, warm=True)

    # Coin side thickness (extrusion)
    if thickness > 0:
        side_cmds = [
            PathCmd("M", [cx - rx, cy]),
            PathCmd("L", [cx - rx, cy + thickness]),
            PathCmd("C", [cx - rx, cy + thickness + ry * 1.15, cx + rx, cy + thickness + ry * 1.15, cx + rx, cy + thickness]),
            PathCmd("L", [cx + rx, cy]),
            PathCmd("Z", []),
        ]
        layer.add_path(side_cmds, Style(fill=g_rim, stroke=DARK_INK, stroke_width=4.0, stroke_linejoin="round"))
        # Milled edge ridges
        for k in range(-3, 4):
            kx = cx + rx * (k / 4.2)
            ky_off = math.sqrt(max(0.0, 1.0 - (k / 4.2) ** 2)) * ry * 0.86
            layer.add_line(kx, cy + ky_off, kx, cy + ky_off + thickness * 0.85, Style(stroke=ramp["deep_shadow"], stroke_width=2.0, stroke_opacity=0.65))

    # Top face
    layer.add_ellipse(cx, cy, rx, ry, Style(fill=g_face, stroke=DARK_INK, stroke_width=4.2))
    # Recessed inner bevel ring
    layer.add_ellipse(cx, cy, rx * 0.78, ry * 0.78, Style(fill=ramp["shadow"], fill_opacity=0.35, stroke=ramp["deep_shadow"], stroke_width=2.6))
    layer.add_ellipse(cx, cy, rx * 0.74, ry * 0.74, Style(fill=g_face, stroke=ramp["highlight"], stroke_width=1.8, stroke_opacity=0.75))

    # Relief emblem
    erx, ery = rx * 0.42, ry * 0.42
    if emblem == "crown":
        pts = [
            (cx - erx, cy + ery * 0.55),
            (cx - erx * 0.85, cy - ery * 0.45),
            (cx - erx * 0.30, cy + ery * 0.05),
            (cx, cy - ery * 0.70),
            (cx + erx * 0.30, cy + ery * 0.05),
            (cx + erx * 0.85, cy - ery * 0.45),
            (cx + erx, cy + ery * 0.55),
        ]
        layer.add_path(poly_cmds(pts), Style(fill=ramp["highlight"], stroke=ramp["deep_shadow"], stroke_width=2.2))
    elif emblem == "diamond":
        pts = [(cx, cy - ery * 0.9), (cx + erx * 0.75, cy), (cx, cy + ery * 0.9), (cx - erx * 0.75, cy)]
        layer.add_path(poly_cmds(pts), Style(fill=ramp["highlight"], stroke=ramp["deep_shadow"], stroke_width=2.2))
    else:
        pts = []
        for i in range(8):
            ang = math.radians(i * 45.0 - 90.0)
            rad = 1.0 if i % 2 == 0 else 0.42
            pts.append((cx + math.cos(ang) * erx * rad, cy + math.sin(ang) * ery * rad))
        layer.add_path(poly_cmds(pts), Style(fill=ramp["highlight"], stroke=ramp["deep_shadow"], stroke_width=2.0))

    # Crisp specular highlight arc on upper-left rim
    layer.add_path(
        [
            PathCmd("M", [cx - rx * 0.72, cy - ry * 0.35]),
            PathCmd("Q", [cx - rx * 0.35, cy - ry * 0.85, cx + rx * 0.20, cy - ry * 0.82]),
        ],
        Style(fill=None, stroke="#FFFFFF", stroke_width=3.2, stroke_opacity=0.80, stroke_linecap="round"),
    )


def draw_potion_flask(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    liquid_hex: str,
    flask_shape: str = "round",
    cork_hex: str = "#A87444",
    metal_hex: str = "#C79B4B",
    tag: str = "pot",
) -> None:
    """Reusable glass potion bottle constructor with meniscus, bubbles, cork, neck collar, and glass specular."""
    g_liq = register_gem_gradient(scene, f"liq_{tag}", liquid_hex)
    g_glass = register_surface_gradient(scene, f"glass_{tag}", "#DCEEFF", "#6A829E", angle_deg=315.0)
    g_metal = register_metal_gradient(scene, f"collar_{tag}", metal_hex, angle_deg=0.0)
    liq_hi = mix_hex(liquid_hex, "#FFFFFF", 0.55)
    liq_deep = mix_hex(liquid_hex, "#080510", 0.52)

    # Cork stopper
    base.add_path(
        poly_cmds([(228, 76), (284, 76), (278, 122), (234, 122)]),
        Style(fill=cork_hex, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"),
    )
    detail.add_line(240, 86, 272, 86, Style(stroke=mix_hex(cork_hex, "#FFFFFF", 0.35), stroke_width=3.0))
    detail.add_line(242, 102, 268, 102, Style(stroke=mix_hex(cork_hex, "#000000", 0.30), stroke_width=2.5))

    # Bottle neck
    base.add_rect(226, 118, 60, 56, Style(fill=g_glass, fill_opacity=0.55, stroke=DARK_INK, stroke_width=6.0), rx=8)
    # Bottle rim lip
    base.add_rect(214, 112, 84, 22, Style(fill=g_glass, fill_opacity=0.85, stroke=DARK_INK, stroke_width=6.0), rx=9)

    if flask_shape == "triangular":
        body = [
            PathCmd("M", [228, 174]),
            PathCmd("L", [284, 174]),
            PathCmd("L", [396, 398]),
            PathCmd("Q", [404, 428, 372, 434]),
            PathCmd("L", [140, 434]),
            PathCmd("Q", [108, 428, 116, 398]),
            PathCmd("Z", []),
        ]
        liq = [
            PathCmd("M", [180, 276]),
            PathCmd("L", [332, 276]),
            PathCmd("L", [382, 396]),
            PathCmd("Q", [386, 416, 364, 420]),
            PathCmd("L", [148, 420]),
            PathCmd("Q", [126, 416, 130, 396]),
            PathCmd("Z", []),
        ]
        meniscus_y, meniscus_rx = 276, 76
    else:
        body = [
            PathCmd("M", [226, 172]),
            PathCmd("L", [286, 172]),
            PathCmd("C", [366, 204, 404, 274, 394, 344]),
            PathCmd("C", [384, 414, 326, 444, 256, 444]),
            PathCmd("C", [186, 444, 128, 414, 118, 344]),
            PathCmd("C", [108, 274, 146, 204, 226, 172]),
            PathCmd("Z", []),
        ]
        liq = [
            PathCmd("M", [136, 286]),
            PathCmd("Q", [256, 304, 376, 286]),
            PathCmd("C", [388, 364, 332, 430, 256, 430]),
            PathCmd("C", [180, 430, 124, 364, 136, 286]),
            PathCmd("Z", []),
        ]
        meniscus_y, meniscus_rx = 286, 120

    # Outer glass shell
    base.add_path(body, Style(fill=g_glass, fill_opacity=0.38, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Liquid fill
    detail.add_path(liq, Style(fill=g_liq, stroke=liq_deep, stroke_width=3.5))
    # Liquid top meniscus
    detail.add_ellipse(256, meniscus_y, meniscus_rx * 0.96, 16, Style(fill=liq_hi, fill_opacity=0.85, stroke=liq_deep, stroke_width=2.0))
    # Rising bubbles
    detail.add_circle(216, 362, 12, Style(fill="#FFFFFF", fill_opacity=0.45, stroke=liq_hi, stroke_width=2.0))
    detail.add_circle(278, 336, 8, Style(fill="#FFFFFF", fill_opacity=0.50))
    detail.add_circle(244, 392, 6, Style(fill="#FFFFFF", fill_opacity=0.40))

    # Decorative metal neck collar + medallion
    detail.add_rect(218, 162, 76, 20, Style(fill=g_metal, stroke=DARK_INK, stroke_width=4.5), rx=6)
    detail.add_circle(256, 172, 12, Style(fill=liq_hi, stroke=DARK_INK, stroke_width=3.0))

    # Crisp glass reflection curves
    hi.add_path(
        [
            PathCmd("M", [162, 260]),
            PathCmd("C", [144, 304, 148, 356, 174, 392]),
        ],
        Style(fill=None, stroke="#FFFFFF", stroke_width=9.0, stroke_opacity=0.72, stroke_linecap="round"),
    )
    hi.add_path(
        [
            PathCmd("M", [184, 232]),
            PathCmd("Q", [198, 210, 216, 198]),
        ],
        Style(fill=None, stroke="#FFFFFF", stroke_width=6.0, stroke_opacity=0.60, stroke_linecap="round"),
    )
    hi.add_path(
        [
            PathCmd("M", [348, 272]),
            PathCmd("C", [362, 314, 356, 360, 334, 392]),
        ],
        Style(fill=None, stroke="#C8E6FF", stroke_width=4.5, stroke_opacity=0.48, stroke_linecap="round"),
    )


def draw_icon_backdrop_plate(scene: Scene, theme: GameTheme, rarity: str = "common") -> None:
    """Optional separate background plate for icons (only added when include_plate=True)."""
    bg = scene.get_layer("shadow")
    rc = theme.rarity_color(rarity)
    g_plate = register_surface_gradient(scene, f"plate_{rarity}", theme.surface_light, theme.surface_dark, angle_deg=135.0)
    g_rim = register_metal_gradient(scene, f"plate_rim_{rarity}", rc if rarity != "common" else theme.primary_metal, angle_deg=315.0)
    outer = themed_panel_polygon(34, 34, 444, 444, theme)
    inner = themed_panel_polygon(52, 52, 408, 408, theme)
    bg.add_path(outer, Style(fill=g_rim, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
    bg.add_path(inner, Style(fill=g_plate, stroke=DARK_INK, stroke_width=3.0))
    # Subtle radial focal vignette
    g_vig = scene.add_gradient(
        RadialGradientDef(
            id=f"plate_vig_{rarity}",
            cx=0.5,
            cy=0.42,
            r=0.55,
            stops=[GradientStop(0.0, rc, 0.28), GradientStop(1.0, theme.bg_deep, 0.0)],
        )
    )
    bg.add_path(inner, Style(fill=g_vig))
