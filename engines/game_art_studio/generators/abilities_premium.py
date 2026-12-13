"""Upgraded V1.1 Action-Oriented Ability Icon Compositions (Profile-Aware).

Moves beyond isolated static elemental symbols into dynamic, directional combat
compositions while preserving razor-sharp focal readability at 32px and 64px.

Upgraded action compositions:
- fire      : Fireball projectile with trailing flames & ember wake
- ice       : Ice lance with fractured crystals & frost trail
- lightning : Lightning strike with branching energy arcs
- physical  : Sword slash with directional motion ribbons & impact sparks
- healing   : Healing magic with ascending light ribbons & luminous particles
- dark      : Dark magic vortex with layered abyssal energy & void shards
- shielding : Shield impact with fractured energy barrier & shockwave
- poison    : Poison projectile with corrosive droplets & caustic plumes
"""

from __future__ import annotations

import math

from engine.rendering_profiles import RenderingProfile
from engine.themes import GameTheme
from engine.v2_bridge import (
    GradientStop,
    Group,
    PathCmd,
    RadialGradientDef,
    Scene,
    Style,
    linear_from_angle,
    mix_hex,
)
from generators.materials_art import (
    draw_crystal_gem_premium,
    draw_localized_edge_highlight,
    outline_style,
)
from generators.motifs import poly_cmds


def _star4(cx: float, cy: float, r: float) -> list[PathCmd]:
    return poly_cmds([
        (cx, cy - r), (cx + r * 0.24, cy - r * 0.24),
        (cx + r, cy), (cx + r * 0.24, cy + r * 0.24),
        (cx, cy + r), (cx - r * 0.24, cy + r * 0.24),
        (cx - r, cy), (cx - r * 0.24, cy - r * 0.24),
    ])


def draw_ability_fire_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Fireball projectile hurtling from bottom-left to top-right with trailing flames & embers."""
    # Controlled warm radiant heat halo behind core
    g_halo = scene.add_gradient(
        RadialGradientDef(
            "pab_fh", 0.62, 0.38, 0.48,
            stops=[GradientStop(0.0, "#FF6A1A", 0.52), GradientStop(0.55, "#B81D13", 0.18), GradientStop(1.0, "#6E0B0E", 0.0)],
        )
    )
    bg_fx.add_circle(306, 206, 178, Style(fill=g_halo))

    g_outer = scene.add_gradient(
        linear_from_angle(
            "pab_fo", 315.0,
            [GradientStop(0.0, "#6E0B14"), GradientStop(0.32, "#C92418"), GradientStop(0.68, "#F56E18"), GradientStop(1.0, "#FFD447")],
        )
    )
    g_mid = scene.add_gradient(
        linear_from_angle(
            "pab_fm", 315.0,
            [GradientStop(0.0, "#D93814"), GradientStop(0.45, "#FF8A1E"), GradientStop(0.82, "#FFE26A"), GradientStop(1.0, "#FFFCE0")],
        )
    )
    g_core = scene.add_gradient(
        RadialGradientDef(
            "pab_fc", 0.58, 0.42, 0.56,
            stops=[GradientStop(0.0, "#FFFFFF"), GradientStop(0.32, "#FFF4B0"), GradientStop(0.68, "#FF9A22"), GradientStop(1.0, "#D93012")],
        )
    )

    # 1. Sweeping outer flame wake & roaring projectile envelope (bottom-left tail -> top-right head)
    wake = [
        PathCmd("M", [66, 434]),
        PathCmd("C", [104, 344, 128, 256, 198, 178]),
        PathCmd("C", [238, 134, 286, 86, 366, 82]),
        PathCmd("C", [428, 82, 446, 146, 418, 208]),
        PathCmd("C", [386, 282, 320, 326, 246, 376]),
        PathCmd("C", [188, 416, 132, 438, 66, 434]),
        PathCmd("Z", []),
    ]
    base.add_path(wake, Style(fill=g_outer, **outline_style(profile, "#8C1814", 5.2, role="outer")))

    # Upper & lower curling flame tongues peeled off by velocity
    tongue_top = [
        PathCmd("M", [122, 266]),
        PathCmd("C", [148, 174, 214, 118, 294, 92]),
        PathCmd("C", [244, 142, 218, 186, 198, 232]),
        PathCmd("C", [164, 240, 142, 252, 122, 266]),
        PathCmd("Z", []),
    ]
    tongue_bot = [
        PathCmd("M", [244, 398]),
        PathCmd("C", [318, 372, 386, 314, 416, 236]),
        PathCmd("C", [368, 274, 326, 304, 278, 330]),
        PathCmd("C", [262, 358, 252, 378, 244, 398]),
        PathCmd("Z", []),
    ]
    base.add_path(tongue_top, Style(fill=g_outer, **outline_style(profile, "#9E1F14", 3.6, role="inner")))
    base.add_path(tongue_bot, Style(fill=g_outer, **outline_style(profile, "#9E1F14", 3.6, role="inner")))

    # 2. Inner high-velocity flame ribbon
    inner_ribbon = [
        PathCmd("M", [118, 392]),
        PathCmd("C", [166, 318, 196, 244, 252, 178]),
        PathCmd("C", [296, 126, 354, 102, 392, 124]),
        PathCmd("C", [420, 144, 412, 198, 372, 248]),
        PathCmd("C", [322, 312, 224, 356, 118, 392]),
        PathCmd("Z", []),
    ]
    detail.add_path(inner_ribbon, Style(fill=g_mid, **outline_style(profile, "#E85D16", 2.4, role="detail")))

    # 3. Blazing meteoric fireball head core
    detail.add_circle(324, 188, 86, Style(fill=g_core))
    hi.add_ellipse(336, 176, 48, 42, Style(fill="#FFFCE6", fill_opacity=0.92))
    hi.add_circle(346, 168, 24, Style(fill="#FFFFFF", fill_opacity=0.95))

    # Sweeping kinetic fire streaks & trailing embers
    hi.add_path(
        [PathCmd("M", [136, 366]), PathCmd("Q", [214, 286, 296, 214])],
        Style(fill=None, stroke="#FFF2A6", stroke_width=6.0, stroke_opacity=0.82, stroke_linecap="round"),
    )
    hi.add_path(
        [PathCmd("M", [168, 304]), PathCmd("Q", [228, 232, 288, 172])],
        Style(fill=None, stroke="#FFE066", stroke_width=4.0, stroke_opacity=0.72, stroke_linecap="round"),
    )
    for ex, ey, er in [(98, 332, 11), (146, 196, 10), (222, 424, 9), (382, 336, 12), (438, 142, 8), (274, 82, 7)]:
        hi.add_circle(ex, ey, er, Style(fill="#FFE570", **outline_style(profile, "#B82A14", 2.6, role="detail")))
        hi.add_circle(ex - er * 0.2, ey - er * 0.2, er * 0.4, Style(fill="#FFFFFF", fill_opacity=0.90))


def draw_ability_ice_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Ice Lance streaking diagonally with orbiting fractured crystals & frost trail."""
    g_halo = scene.add_gradient(
        RadialGradientDef(
            "pab_ih", 0.56, 0.44, 0.52,
            stops=[GradientStop(0.0, "#7AE8FF", 0.45), GradientStop(0.6, "#1E78C8", 0.16), GradientStop(1.0, "#0A2854", 0.0)],
        )
    )
    bg_fx.add_circle(272, 240, 186, Style(fill=g_halo))

    g_lance_l = scene.add_gradient(
        linear_from_angle("pab_il", 315.0, [GradientStop(0.0, "#FFFFFF"), GradientStop(0.35, "#A8F2FF"), GradientStop(1.0, "#2696E8")])
    )
    g_lance_r = scene.add_gradient(
        linear_from_angle("pab_ir", 135.0, [GradientStop(0.0, "#5CD4FF"), GradientStop(0.5, "#1E72C4"), GradientStop(1.0, "#0C3268")])
    )

    # Frost velocity trail sweeping from bottom-left
    trail = [
        PathCmd("M", [66, 444]),
        PathCmd("Q", [158, 338, 252, 236]),
        PathCmd("L", [278, 262]),
        PathCmd("Q", [176, 356, 66, 444]),
        PathCmd("Z", []),
    ]
    bg_fx.add_path(trail, Style(fill="#9CEEFF", fill_opacity=0.45))

    # 1. Primary Glacial Ice Lance (sleek razor crystal spear aimed top-right)
    lance_outer = [
        (118, 394), (218, 244), (344, 118), (446, 66), (394, 168), (268, 294),
    ]
    base.add_path(poly_cmds(lance_outer), Style(fill=g_lance_r, **outline_style(profile, "#165496", 5.2, role="outer")))

    # Upper-left lit crystal facet & internal fracture planes
    detail.add_path(poly_cmds([(118, 394), (218, 244), (344, 118), (446, 66), (242, 270)]), Style(fill=g_lance_l))
    detail.add_path(poly_cmds([(242, 270), (344, 118), (446, 66), (374, 158)]), Style(fill="#E8FCFF", fill_opacity=0.62))
    # Internal crystal fracture ridges
    for p1, p2 in [((218, 244), (274, 272)), ((278, 184), (332, 214)), ((344, 118), (384, 152))]:
        detail.add_line(p1[0], p1[1], p2[0], p2[1], Style(stroke="#FFFFFF", stroke_width=2.2, stroke_opacity=0.72))

    # 2. Orbiting Fractured Ice Crystal Shards peeled off around the lance
    shards = [
        [(134, 212), (216, 130), (244, 144), (176, 224)],
        [(286, 358), (382, 266), (396, 298), (312, 376)],
        [(84, 326), (144, 278), (156, 298), (104, 344)],
        [(236, 98), (294, 72), (282, 108), (248, 118)],
        [(398, 218), (444, 198), (428, 238), (392, 244)],
    ]
    for idx, sh_pts in enumerate(shards):
        base.add_path(poly_cmds(sh_pts), Style(fill=g_lance_l if idx % 2 == 0 else g_lance_r, **outline_style(profile, "#1A5FA8", 3.6, role="inner")))
        # Bright fracture edge
        hi.add_line(sh_pts[0][0], sh_pts[0][1], sh_pts[1][0], sh_pts[1][1], Style(stroke="#FFFFFF", stroke_width=2.4, stroke_opacity=0.85, stroke_linecap="round"))

    # 3. Crisp specular spine & frost star glints
    draw_localized_edge_highlight(hi, [(172, 324), (344, 122), (442, 70)], profile, color="#FFFFFF", width=4.0, opacity=0.95)
    for gx, gy, gr in [(378, 134, 26), (234, 276, 18), (168, 178, 14), (344, 316, 14)]:
        hi.add_path(_star4(gx, gy, gr), Style(fill="#FFFFFF", fill_opacity=0.94))


def draw_ability_lightning_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Lightning Strike with branching electrical energy arcs & ionized glow."""
    g_aura = scene.add_gradient(
        RadialGradientDef(
            "pab_la", 0.5, 0.5, 0.52,
            stops=[GradientStop(0.0, "#7AEBFF", 0.55), GradientStop(0.55, "#3A5CE8", 0.22), GradientStop(1.0, "#1A1248", 0.0)],
        )
    )
    bg_fx.add_circle(256, 256, 192, Style(fill=g_aura))

    g_bolt = scene.add_gradient(
        linear_from_angle("pab_lb", 115.0, [GradientStop(0.0, "#FFFFFF"), GradientStop(0.35, "#96F2FF"), GradientStop(0.75, "#3888FF"), GradientStop(1.0, "#6E44FF")])
    )

    # Primary jagged strike silhouette
    bolt = [(324, 48), (144, 248), (242, 248), (162, 464), (388, 218), (280, 218), (374, 48)]
    base.add_path(poly_cmds(bolt), Style(fill=g_bolt, **outline_style(profile, "#1E429E", 5.0, role="outer")))

    # Intricate branching energy arcs radiating off the main strike
    branches = [
        [(182, 212), (104, 172), (68, 188)],
        [(164, 264), (96, 316), (76, 358)],
        [(334, 204), (414, 152), (446, 166)],
        [(312, 286), (392, 324), (424, 368)],
        [(234, 344), (168, 374), (128, 412)],
    ]
    for br in branches:
        detail.add_path(poly_cmds(br, closed=False), Style(fill=None, stroke="#4AA8FF", stroke_width=9.0, stroke_opacity=0.72, stroke_linecap="round", stroke_linejoin="round"))
        hi.add_path(poly_cmds(br, closed=False), Style(fill=None, stroke="#E6FCFF", stroke_width=3.6, stroke_opacity=0.95, stroke_linecap="round", stroke_linejoin="round"))

    # Incandescent plasma spine + crackle nodes
    hi.add_path(
        poly_cmds([(338, 66), (186, 234), (274, 234), (194, 430)], closed=False),
        Style(fill=None, stroke="#FFFFFF", stroke_width=9.0, stroke_linecap="round", stroke_linejoin="round"),
    )
    for nx, ny, nr in [(254, 234, 28), (176, 446, 18), (344, 68, 16)]:
        hi.add_path(_star4(nx, ny, nr), Style(fill="#FFFFFF", fill_opacity=0.95))


def draw_ability_physical_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, th: GameTheme, profile: RenderingProfile) -> None:
    """Action-oriented Sword Slash with sweeping motion arc, steel cutting edge, and impact sparks."""
    g_arc = scene.add_gradient(
        linear_from_angle("pab_ph", 315.0, [GradientStop(0.0, "#FFFFFF"), GradientStop(0.32, "#DCE6F5"), GradientStop(0.72, "#7C8DA6"), GradientStop(1.0, "#2C3446")])
    )
    g_trail = scene.add_gradient(
        linear_from_angle("pab_pt", 315.0, [GradientStop(0.0, th.accent_glow, 0.85), GradientStop(0.55, th.accent, 0.65), GradientStop(1.0, "#3A0D18", 0.0)])
    )
    # Crimson/accent energy wake behind steel slash
    wake = [
        PathCmd("M", [78, 418]),
        PathCmd("C", [92, 176, 248, 68, 438, 86]),
        PathCmd("C", [336, 148, 252, 256, 218, 424]),
        PathCmd("Z", []),
    ]
    bg_fx.add_path(wake, Style(fill=g_trail))

    # Sweeping crescent steel slash
    slash = [
        PathCmd("M", [88, 396]),
        PathCmd("C", [114, 178, 264, 76, 440, 88]),
        PathCmd("C", [318, 142, 222, 242, 184, 408]),
        PathCmd("Z", []),
    ]
    base.add_path(slash, Style(fill=g_arc, **outline_style(profile, "#3E4A5E", 5.0, role="outer")))

    # Razor white-hot leading edge & motion speed lines
    hi.add_path(
        [PathCmd("M", [104, 376]), PathCmd("C", [138, 198, 268, 102, 426, 94])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=8.5, stroke_linecap="round"),
    )
    for s_cmds, w, col in [
        ([PathCmd("M", [244, 286]), PathCmd("Q", [328, 246, 422, 196])], 6.5, th.accent_glow),
        ([PathCmd("M", [272, 338]), PathCmd("Q", [348, 310, 426, 276])], 4.5, th.accent),
        ([PathCmd("M", [162, 166]), PathCmd("Q", [224, 114, 304, 86])], 3.5, "#FFFFFF"),
    ]:
        detail.add_path(s_cmds, Style(fill=None, stroke=col, stroke_width=w, stroke_opacity=0.85, stroke_linecap="round"))
    for sx, sy, sr in [(412, 106, 24), (366, 224, 16), (296, 316, 14)]:
        hi.add_path(_star4(sx, sy, sr), Style(fill="#FFF6CC", fill_opacity=0.92))


def draw_ability_healing_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Healing Magic with luminous cross/lotus core, ascending light ribbons, and healing particles."""
    g_halo = scene.add_gradient(
        RadialGradientDef(
            "pab_hh", 0.5, 0.5, 0.54,
            stops=[GradientStop(0.0, "#D6FFE6", 0.65), GradientStop(0.5, "#34D399", 0.28), GradientStop(1.0, "#065F46", 0.0)],
        )
    )
    bg_fx.add_circle(256, 256, 196, Style(fill=g_halo))

    g_cross = scene.add_gradient(
        linear_from_angle("pab_hc", 315.0, [GradientStop(0.0, "#FFFCE0"), GradientStop(0.42, "#5CE89A"), GradientStop(1.0, "#108C52")])
    )
    # Sculpted flared sacred cross emblem
    cross = [
        (220, 96), (292, 96), (284, 218), (406, 210), (406, 282), (284, 274),
        (292, 396), (220, 396), (228, 274), (106, 282), (106, 210), (228, 218),
    ]
    base.add_path(poly_cmds(cross), Style(fill=g_cross, **outline_style(profile, "#0E6B40", 4.8, role="outer")))

    # Ascending spiraling light ribbons wrapping around the cross
    rib1 = [PathCmd("M", [106, 378]), PathCmd("C", [132, 286, 368, 266, 404, 146])]
    rib2 = [PathCmd("M", [144, 424]), PathCmd("C", [238, 356, 336, 288, 366, 102])]
    detail.add_path(rib1, Style(fill=None, stroke="#FFE88A", stroke_width=10.0, stroke_opacity=0.80, stroke_linecap="round"))
    detail.add_path(rib2, Style(fill=None, stroke="#88FFBE", stroke_width=7.5, stroke_opacity=0.75, stroke_linecap="round"))
    hi.add_path(rib1, Style(fill=None, stroke="#FFFFFF", stroke_width=3.5, stroke_opacity=0.92, stroke_linecap="round"))

    # Luminous core + ascending healing motes
    hi.add_circle(256, 246, 32, Style(fill="#FFFFFF", fill_opacity=0.88))
    for px, py, pr in [(132, 144, 18), (382, 128, 20), (146, 344, 14), (374, 346, 15), (256, 76, 14)]:
        hi.add_path(_star4(px, py, pr), Style(fill="#FFFCE6", fill_opacity=0.94))


def draw_ability_dark_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Dark Magic Vortex with layered swirling abyssal energy, rune ring, and void shards."""
    g_aura = scene.add_gradient(
        RadialGradientDef(
            "pab_da", 0.5, 0.5, 0.54,
            stops=[GradientStop(0.0, "#12041E", 0.90), GradientStop(0.45, "#7C22CE", 0.55), GradientStop(0.78, "#D946EF", 0.24), GradientStop(1.0, "#2E084C", 0.0)],
        )
    )
    bg_fx.add_circle(256, 256, 198, Style(fill=g_aura))

    g_arm = scene.add_gradient(
        linear_from_angle("pab_dm", 135.0, [GradientStop(0.0, "#F0ABFC"), GradientStop(0.48, "#9333EA"), GradientStop(1.0, "#1E0638")])
    )
    # 4 swirling spiral vortex arms
    for k in range(4):
        ang = math.radians(k * 90.0 - 20.0)
        c1x, c1y = 256 + math.cos(ang) * 204, 256 + math.sin(ang) * 204
        endx, endy = 256 + math.cos(ang + 1.05) * 184, 256 + math.sin(ang + 1.05) * 184
        c2x, c2y = 256 + math.cos(ang + 0.55) * 112, 256 + math.sin(ang + 0.55) * 112
        arm = [PathCmd("M", [256, 256]), PathCmd("Q", [c1x, c1y, endx, endy]), PathCmd("Q", [c2x, c2y, 256, 256]), PathCmd("Z", [])]
        base.add_path(arm, Style(fill=g_arm, **outline_style(profile, "#3B0A68", 4.2, role="outer")))

    # Event-horizon singularity core + luminous magenta-white rim
    base.add_circle(256, 256, 98, Style(fill="#140624", stroke="#C084FC", stroke_width=6.0))
    detail.add_circle(256, 256, 74, Style(fill="#07020D", stroke="#F0ABFC", stroke_width=3.5))
    hi.add_ellipse(256, 256, 18, 52, Style(fill="#FCE7F3", stroke="#E879F9", stroke_width=3.0))
    # Floating void shards
    for ang_d, rad in [(35, 166), (145, 174), (235, 162), (315, 170)]:
        sx = 256 + math.cos(math.radians(ang_d)) * rad
        sy = 256 + math.sin(math.radians(ang_d)) * rad
        hi.add_path(poly_cmds([(sx, sy - 14), (sx + 10, sy), (sx, sy + 14), (sx - 10, sy)]), Style(fill="#F0ABFC", **outline_style(profile, "#4C0A78", 2.4, role="detail")))


def draw_ability_shielding_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, th: GameTheme, profile: RenderingProfile) -> None:
    """Action-oriented Shield Impact with glowing energy aegis, fractured barrier lines, and deflected shockwave."""
    g_sh = scene.add_gradient(
        RadialGradientDef(
            "pab_sh", 0.38, 0.34, 0.64,
            stops=[GradientStop(0.0, "#E0F8FF"), GradientStop(0.4, "#38BDF8"), GradientStop(0.82, "#1D4ED8"), GradientStop(1.0, "#0F1E4A")],
        )
    )
    # Shockwave impact ring
    bg_fx.add_circle(256, 256, 186, Style(fill=None, stroke="#7DD3FC", stroke_width=6.0, stroke_opacity=0.45, stroke_dasharray=[24.0, 14.0]))

    shield = [
        PathCmd("M", [256, 68]),
        PathCmd("Q", [348, 92, 408, 102]),
        PathCmd("C", [412, 242, 372, 368, 256, 444]),
        PathCmd("C", [140, 368, 100, 242, 104, 102]),
        PathCmd("Q", [164, 92, 256, 68]),
        PathCmd("Z", []),
    ]
    base.add_path(shield, Style(fill=g_sh, **outline_style(profile, "#1E40AF", 5.2, role="outer")))

    # Impact fracture network radiating from upper-right strike point (304, 198)
    ix, iy = 304, 198
    fractures = [
        [(ix, iy), (242, 168), (168, 152)],
        [(ix, iy), (262, 248), (196, 304)],
        [(ix, iy), (318, 286), (274, 376)],
        [(ix, iy), (366, 232), (392, 254)],
        [(ix, iy), (336, 136), (376, 112)],
    ]
    for fr in fractures:
        detail.add_path(poly_cmds(fr, closed=False), Style(fill=None, stroke="#BAE6FD", stroke_width=4.5, stroke_opacity=0.88, stroke_linecap="round"))
        hi.add_path(poly_cmds(fr, closed=False), Style(fill=None, stroke="#FFFFFF", stroke_width=2.0, stroke_opacity=0.95, stroke_linecap="round"))
    # Bright kinetic impact flare at strike point
    hi.add_path(_star4(ix, iy, 38), Style(fill="#FFFFFF", fill_opacity=0.96))
    hi.add_circle(ix, iy, 16, Style(fill="#FEF08A", fill_opacity=0.92))


def draw_ability_poison_premium(scene: Scene, bg_fx: Group, base: Group, detail: Group, hi: Group, profile: RenderingProfile) -> None:
    """Action-oriented Poison Projectile surging diagonally with corrosive droplets & caustic plumes."""
    g_halo = scene.add_gradient(
        RadialGradientDef(
            "pab_ph", 0.58, 0.42, 0.52,
            stops=[GradientStop(0.0, "#A3FF4D", 0.52), GradientStop(0.55, "#22A832", 0.22), GradientStop(1.0, "#083010", 0.0)],
        )
    )
    bg_fx.add_circle(292, 220, 184, Style(fill=g_halo))

    g_tox = scene.add_gradient(
        RadialGradientDef(
            "pab_ptx", 0.62, 0.38, 0.64,
            stops=[GradientStop(0.0, "#F4FF94"), GradientStop(0.35, "#78F03C"), GradientStop(0.72, "#1FA82E"), GradientStop(1.0, "#0B4A18")],
        )
    )

    # Surging corrosive projectile body + whipping acid tail
    body = [
        PathCmd("M", [76, 424]),
        PathCmd("C", [122, 336, 148, 248, 212, 174]),
        PathCmd("C", [264, 112, 344, 86, 396, 126]),
        PathCmd("C", [442, 164, 422, 256, 354, 314]),
        PathCmd("C", [286, 372, 184, 398, 76, 424]),
        PathCmd("Z", []),
    ]
    base.add_path(body, Style(fill=g_tox, **outline_style(profile, "#0E4F1A", 5.2, role="outer")))

    # Menacing glowing skull-like acid cavities inside the orb head
    detail.add_ellipse(302, 188, 20, 26, Style(fill="#0A240E", stroke="#CCFF70", stroke_width=2.6))
    detail.add_ellipse(362, 214, 18, 24, Style(fill="#0A240E", stroke="#CCFF70", stroke_width=2.6))
    detail.add_path(poly_cmds([(322, 226), (336, 252), (306, 248)]), Style(fill="#0A240E"))

    # Flying corrosive droplets & caustic bubbles
    for bx, by, br in [(126, 244, 18), (224, 404, 16), (398, 334, 14), (242, 112, 12), (432, 144, 10), (144, 326, 11)]:
        hi.add_circle(bx, by, br, Style(fill="#88FA48", **outline_style(profile, "#125A1C", 2.8, role="detail")))
        hi.add_circle(bx - br * 0.28, by - br * 0.28, br * 0.30, Style(fill="#FFFFFF", fill_opacity=0.88))


UPGRADED_ABILITIES = {
    "fire": draw_ability_fire_premium,
    "ice": draw_ability_ice_premium,
    "lightning": draw_ability_lightning_premium,
    "physical": draw_ability_physical_premium,
    "healing": draw_ability_healing_premium,
    "dark": draw_ability_dark_premium,
    "shielding": draw_ability_shielding_premium,
    "poison": draw_ability_poison_premium,
}
