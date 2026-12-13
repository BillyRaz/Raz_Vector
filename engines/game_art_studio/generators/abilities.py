"""Procedural Ability Icon System (18 Distinct Combat & Magic Archetypes).

Design principles:
- Dynamic layered compositions with directional energy & strong focal silhouettes
- Readable at 32px, 48px, 64px, 128px, 256px
- Foreground ability artwork is cleanly isolated from frames/backgrounds by default
- Supports optional separate cooldown overlay and locked-state sprites
"""

from __future__ import annotations

import math

from engine.rendering_profiles import RenderingProfile, get_profile
from engine.themes import GameTheme, get_theme
from engine.v2_bridge import GradientStop, PathCmd, RadialGradientDef, Scene, Style, linear_from_angle, mix_hex
from generators.motifs import (
    DARK_INK,
    draw_faceted_gem,
    draw_icon_backdrop_plate,
    make_scene,
    poly_cmds,
    register_gem_gradient,
    register_metal_gradient,
    register_surface_gradient,
)

ABILITY_TYPES = [
    "fire", "ice", "lightning", "poison", "earth", "water", "wind",
    "holy", "dark", "physical", "critical", "healing", "shielding",
    "buff", "debuff", "movement", "crowd_control", "summoning",
]


def build_ability_icon(
    ability_type: str,
    theme: GameTheme | str = "dark_fantasy_gothic",
    *,
    include_plate: bool = False,
    rarity: str = "rare",
    title: str | None = None,
    profile: RenderingProfile | str = "stylized_casual",
    outline_mode: str | None = None,
    outline_scale: float | None = None,
) -> Scene:
    th = get_theme(theme) if isinstance(theme, str) else theme
    prof = get_profile(profile, outline_mode=outline_mode, outline_scale=outline_scale)
    kind = ability_type.strip().lower()
    scene = make_scene(512, 512, title=title or f"Ability: {kind}")

    if include_plate:
        draw_icon_backdrop_plate(scene, th, rarity=rarity)

    bg_fx = scene.get_layer("shadow")
    base = scene.get_layer("base")
    detail = scene.get_layer("detail")
    hi = scene.get_layer("highlight")

    if prof.is_upgraded():
        from generators.abilities_premium import UPGRADED_ABILITIES

        if kind in UPGRADED_ABILITIES:
            fn = UPGRADED_ABILITIES[kind]
            if kind in ("physical", "shielding"):
                fn(scene, bg_fx, base, detail, hi, th, prof)
            else:
                fn(scene, bg_fx, base, detail, hi, prof)
            return scene

    if kind == "fire":
        _ab_fire(scene, bg_fx, base, detail, hi)
    elif kind == "ice":
        _ab_ice(scene, bg_fx, base, detail, hi)
    elif kind == "lightning":
        _ab_lightning(scene, bg_fx, base, detail, hi)
    elif kind == "poison":
        _ab_poison(scene, bg_fx, base, detail, hi)
    elif kind == "earth":
        _ab_earth(scene, bg_fx, base, detail, hi)
    elif kind == "water":
        _ab_water(scene, bg_fx, base, detail, hi)
    elif kind == "wind":
        _ab_wind(scene, bg_fx, base, detail, hi)
    elif kind == "holy":
        _ab_holy(scene, bg_fx, base, detail, hi)
    elif kind == "dark":
        _ab_dark(scene, bg_fx, base, detail, hi)
    elif kind == "physical":
        _ab_physical(scene, bg_fx, base, detail, hi, th)
    elif kind == "critical":
        _ab_critical(scene, bg_fx, base, detail, hi)
    elif kind == "healing":
        _ab_healing(scene, bg_fx, base, detail, hi)
    elif kind == "shielding":
        _ab_shielding(scene, bg_fx, base, detail, hi, th)
    elif kind == "buff":
        _ab_buff(scene, bg_fx, base, detail, hi)
    elif kind == "debuff":
        _ab_debuff(scene, bg_fx, base, detail, hi)
    elif kind == "movement":
        _ab_movement(scene, bg_fx, base, detail, hi)
    elif kind == "crowd_control":
        _ab_crowd_control(scene, bg_fx, base, detail, hi)
    elif kind == "summoning":
        _ab_summoning(scene, bg_fx, base, detail, hi)
    else:
        raise KeyError(f"Unknown ability_type '{ability_type}'. Available: {', '.join(ABILITY_TYPES)}")

    return scene


def build_cooldown_overlay(progress: float = 0.65) -> Scene:
    """Separate translucent radial cooldown sweep sprite for Unity ability hotbars."""
    scene = make_scene(512, 512, title="Ability Cooldown Overlay")
    base = scene.get_layer("base")
    hi = scene.get_layer("highlight")
    # Translucent dark sweep wedge
    p = max(0.05, min(0.99, progress))
    steps = 36
    pts = [(256.0, 256.0)]
    for i in range(steps + 1):
        ang = math.radians(-90.0 + 360.0 * p * (i / steps))
        pts.append((256.0 + math.cos(ang) * 236.0, 256.0 + math.sin(ang) * 236.0))
    base.add_path(poly_cmds(pts), Style(fill="#080A12", fill_opacity=0.68))
    end_ang = math.radians(-90.0 + 360.0 * p)
    hi.add_line(256, 256, 256 + math.cos(end_ang) * 236, 256 + math.sin(end_ang) * 236, Style(stroke="#9AD4FF", stroke_width=5.0, stroke_opacity=0.85))
    return scene


def build_locked_overlay(theme: GameTheme | str = "dark_fantasy_gothic") -> Scene:
    """Separate padlock + chain locked-state overlay sprite."""
    th = get_theme(theme) if isinstance(theme, str) else theme
    scene = make_scene(512, 512, title="Ability Locked Overlay")
    base = scene.get_layer("base")
    detail = scene.get_layer("detail")
    hi = scene.get_layer("highlight")
    g_m = register_metal_gradient(scene, "lk_m", th.secondary_metal, angle_deg=315.0, warm=False)
    # Diagonal chains
    base.add_line(64, 64, 448, 448, Style(stroke=DARK_INK, stroke_width=24.0, stroke_linecap="round"))
    base.add_line(448, 64, 64, 448, Style(stroke=DARK_INK, stroke_width=24.0, stroke_linecap="round"))
    detail.add_line(64, 64, 448, 448, Style(stroke=g_m, stroke_width=12.0, stroke_dasharray=[20.0, 12.0], stroke_linecap="round"))
    detail.add_line(448, 64, 64, 448, Style(stroke=g_m, stroke_width=12.0, stroke_dasharray=[20.0, 12.0], stroke_linecap="round"))
    # Central iron padlock
    base.add_path([PathCmd("M", [198, 240]), PathCmd("C", [198, 146, 314, 146, 314, 240])], Style(fill=None, stroke=DARK_INK, stroke_width=34.0, stroke_linecap="round"))
    detail.add_path([PathCmd("M", [198, 240]), PathCmd("C", [198, 146, 314, 146, 314, 240])], Style(fill=None, stroke=g_m, stroke_width=18.0, stroke_linecap="round"))
    base.add_rect(164, 232, 184, 152, Style(fill=g_m, stroke=DARK_INK, stroke_width=8.0), rx=22)
    hi.add_circle(256, 294, 18, Style(fill=DARK_INK))
    hi.add_path(poly_cmds([(246, 304), (266, 304), (272, 344), (240, 344)]), Style(fill=DARK_INK))
    return scene


# ---------------------------------------------------------------------------
# 18 Ability Art Builders
# ---------------------------------------------------------------------------

def _ab_fire(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_outer = scene.add_gradient(linear_from_angle("ab_f1", 270.0, [GradientStop(0.0, "#8C1216"), GradientStop(0.45, "#E8451E"), GradientStop(1.0, "#FFB830")]))
    g_core = scene.add_gradient(RadialGradientDef("ab_f2", 0.5, 0.65, 0.55, stops=[GradientStop(0.0, "#FFF9D2"), GradientStop(0.45, "#FFD24C"), GradientStop(1.0, "#F05818")]))
    # Sweeping roaring fireball / vortex flame
    outer = [
        PathCmd("M", [254, 444]),
        PathCmd("C", [122, 434, 88, 304, 142, 206]),
        PathCmd("C", [164, 166, 152, 118, 182, 92]),
        PathCmd("C", [196, 134, 224, 150, 248, 126]),
        PathCmd("C", [268, 92, 294, 58, 342, 68]),
        PathCmd("C", [320, 122, 356, 148, 376, 188]),
        PathCmd("C", [428, 286, 388, 434, 254, 444]),
        PathCmd("Z", []),
    ]
    base.add_path(outer, Style(fill=g_outer, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Inner scorching core tongue
    inner = [
        PathCmd("M", [256, 412]),
        PathCmd("C", [176, 396, 166, 294, 214, 232]),
        PathCmd("C", [238, 200, 266, 164, 298, 148]),
        PathCmd("C", [296, 198, 336, 238, 344, 296]),
        PathCmd("C", [352, 366, 316, 408, 256, 412]),
        PathCmd("Z", []),
    ]
    detail.add_path(inner, Style(fill=g_core, stroke="#FF9B26", stroke_width=3.0))
    # Incandescent white-gold ember heart + sparks
    hi.add_ellipse(258, 338, 42, 54, Style(fill="#FFFCE6", fill_opacity=0.88))
    for ex, ey, er in [(116, 142, 12), (392, 116, 14), (416, 218, 9), (102, 266, 8)]:
        hi.add_circle(ex, ey, er, Style(fill="#FFE066", stroke=DARK_INK, stroke_width=3.5))


def _ab_ice(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_ice = register_gem_gradient(scene, "ab_ice", "#42C4FA")
    g_deep = register_surface_gradient(scene, "ab_icd", "#8CEBFF", "#1C5C96", angle_deg=135.0)
    # Dramatic diagonal glacial spike cluster
    spikes = [
        [(256, 56), (326, 224), (256, 452), (186, 224)],
        [(136, 128), (222, 238), (196, 408), (94, 296)],
        [(376, 128), (418, 296), (316, 408), (290, 238)],
    ]
    for idx, sp in enumerate(spikes):
        base.add_path(poly_cmds(sp), Style(fill=g_ice if idx == 0 else g_deep, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Crisp crystal facet highlights
    detail.add_path(poly_cmds([(256, 68), (256, 438), (194, 224)]), Style(fill="#E8FAFF", fill_opacity=0.55))
    detail.add_path(poly_cmds([(256, 68), (318, 224), (256, 438)]), Style(fill="#134273", fill_opacity=0.40))
    # Frost star glints
    for gx, gy, gr in [(256, 186, 26), (146, 204, 16), (366, 212, 16)]:
        pts = [(gx, gy - gr), (gx + gr * 0.25, gy - gr * 0.25), (gx + gr, gy), (gx + gr * 0.25, gy + gr * 0.25),
               (gx, gy + gr), (gx - gr * 0.25, gy + gr * 0.25), (gx - gr, gy), (gx - gr * 0.25, gy - gr * 0.25)]
        hi.add_path(poly_cmds(pts), Style(fill="#FFFFFF", fill_opacity=0.92))


def _ab_lightning(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_bolt = scene.add_gradient(linear_from_angle("ab_lt", 120.0, [GradientStop(0.0, "#FFFFFF"), GradientStop(0.35, "#7CE8FF"), GradientStop(1.0, "#2B6CF0")]))
    # Jagged high-voltage forked strike
    bolt = [
        (312, 54), (138, 256), (242, 256), (176, 458),
        (384, 226), (274, 226), (356, 54),
    ]
    base.add_path(poly_cmds(bolt), Style(fill=g_bolt, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
    # Secondary arc forks
    detail.add_path(poly_cmds([(168, 256), (92, 312), (118, 326), (186, 276)]), Style(fill="#9CEBFF", stroke=DARK_INK, stroke_width=5.0))
    detail.add_path(poly_cmds([(342, 226), (424, 174), (404, 152), (324, 206)]), Style(fill="#9CEBFF", stroke=DARK_INK, stroke_width=5.0))
    # Electric core spine
    hi.add_path(poly_cmds([(320, 74), (174, 240), (266, 240), (206, 422)], closed=False), Style(fill=None, stroke="#FFFFFF", stroke_width=8.0, stroke_linecap="round", stroke_linejoin="round"))


def _ab_poison(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_tox = register_gem_gradient(scene, "ab_ps", "#48D93B")
    # Dripping venom skull/droplet silhouette
    drop = [
        PathCmd("M", [256, 66]),
        PathCmd("C", [336, 172, 404, 248, 394, 336]),
        PathCmd("C", [386, 412, 326, 446, 256, 446]),
        PathCmd("C", [186, 446, 126, 412, 118, 336]),
        PathCmd("C", [108, 248, 176, 172, 256, 66]),
        PathCmd("Z", []),
    ]
    base.add_path(drop, Style(fill=g_tox, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
    # Toxic skull eyes & nose inside venom drop
    detail.add_ellipse(208, 312, 28, 34, Style(fill="#0B1F0A", stroke="#A6FF70", stroke_width=3.0))
    detail.add_ellipse(304, 312, 28, 34, Style(fill="#0B1F0A", stroke="#A6FF70", stroke_width=3.0))
    detail.add_path(poly_cmds([(256, 344), (274, 382), (238, 382)]), Style(fill="#0B1F0A"))
    # Rising caustic bubbles
    for bx, by, br in [(142, 168, 22), (382, 184, 18), (112, 242, 12)]:
        hi.add_circle(bx, by, br, Style(fill="#80F556", stroke=DARK_INK, stroke_width=4.5))
        hi.add_circle(bx - br * 0.3, by - br * 0.3, br * 0.28, Style(fill="#FFFFFF", fill_opacity=0.85))


def _ab_earth(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_rk = register_surface_gradient(scene, "ab_er", "#C49A64", "#4A3420", angle_deg=135.0)
    # Erupting tectonic stone fist / crag monoliths
    crags = [
        [(182, 434), (154, 198), (256, 72), (358, 198), (330, 434)],
        [(74, 434), (86, 272), (164, 194), (194, 434)],
        [(318, 434), (348, 194), (426, 272), (438, 434)],
    ]
    for cr in crags:
        base.add_path(poly_cmds(cr), Style(fill=g_rk, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Glowing amber fault cracks
    detail.add_path(poly_cmds([(256, 84), (242, 212), (274, 286), (252, 418)], closed=False), Style(fill=None, stroke="#FFB83B", stroke_width=8.0, stroke_linecap="round"))
    hi.add_path(poly_cmds([(256, 84), (242, 212), (274, 286), (252, 418)], closed=False), Style(fill=None, stroke="#FFF2B8", stroke_width=3.0, stroke_linecap="round"))


def _ab_water(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_w = scene.add_gradient(linear_from_angle("ab_wt", 135.0, [GradientStop(0.0, "#8CEBFF"), GradientStop(0.45, "#2490E8"), GradientStop(1.0, "#0F3D82")]))
    wave = [
        PathCmd("M", [84, 384]),
        PathCmd("C", [92, 186, 236, 72, 368, 96]),
        PathCmd("C", [432, 108, 444, 192, 384, 216]),
        PathCmd("C", [340, 232, 304, 196, 326, 166]),
        PathCmd("C", [264, 162, 216, 224, 236, 294]),
        PathCmd("C", [256, 364, 344, 368, 424, 342]),
        PathCmd("C", [386, 434, 176, 456, 84, 384]),
        PathCmd("Z", []),
    ]
    base.add_path(wave, Style(fill=g_w, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    hi.add_path([PathCmd("M", [144, 324]), PathCmd("C", [156, 198, 256, 126, 354, 124])], Style(fill=None, stroke="#E6FAFF", stroke_width=9.0, stroke_opacity=0.85, stroke_linecap="round"))
    for dx, dy, dr in [(394, 256, 14), (424, 296, 10), (144, 142, 12)]:
        hi.add_circle(dx, dy, dr, Style(fill="#B8F4FF", stroke=DARK_INK, stroke_width=4.0))


def _ab_wind(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_wn = scene.add_gradient(linear_from_angle("ab_wn", 0.0, [GradientStop(0.0, "#38B89A"), GradientStop(0.55, "#A8F5E0"), GradientStop(1.0, "#FFFFFF")]))
    swirls = [
        [PathCmd("M", [78, 216]), PathCmd("C", [176, 186, 298, 204, 366, 152]), PathCmd("C", [414, 114, 378, 66, 328, 94])],
        [PathCmd("M", [68, 286]), PathCmd("C", [198, 266, 344, 288, 418, 236]), PathCmd("C", [454, 208, 428, 162, 382, 186])],
        [PathCmd("M", [112, 358]), PathCmd("C", [216, 346, 304, 376, 356, 416]), PathCmd("C", [394, 444, 434, 398, 396, 356])],
    ]
    for sw in swirls:
        base.add_path(sw, Style(fill=None, stroke=DARK_INK, stroke_width=34.0, stroke_linecap="round"))
        detail.add_path(sw, Style(fill=None, stroke=g_wn, stroke_width=20.0, stroke_linecap="round"))
        hi.add_path(sw, Style(fill=None, stroke="#FFFFFF", stroke_width=5.0, stroke_opacity=0.80, stroke_linecap="round"))


def _ab_holy(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_hl = scene.add_gradient(RadialGradientDef("ab_hl", 0.5, 0.5, 0.52, stops=[GradientStop(0.0, "#FFFFFF"), GradientStop(0.42, "#FFE88A"), GradientStop(1.0, "#D99226")]))
    # Radiant 8-point celestial sunburst + sacred cross core
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5 - 90.0)
        r = 198 if i % 4 == 0 else (142 if i % 2 == 0 else 72)
        pts.append((256 + math.cos(ang) * r, 256 + math.sin(ang) * r))
    base.add_path(poly_cmds(pts), Style(fill=g_hl, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    detail.add_circle(256, 256, 76, Style(fill="#FFF6CC", stroke=DARK_INK, stroke_width=5.0))
    hi.add_circle(256, 256, 42, Style(fill="#FFFFFF"))


def _ab_dark(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_dk = scene.add_gradient(RadialGradientDef("ab_dk", 0.5, 0.5, 0.52, stops=[GradientStop(0.0, "#12081F"), GradientStop(0.52, "#6E22B8"), GradientStop(1.0, "#D946EF")]))
    # Void eclipse vortex with shadow tendrils
    for k in range(3):
        ang = math.radians(k * 120.0 - 30.0)
        x1, y1 = 256 + math.cos(ang) * 188, 256 + math.sin(ang) * 188
        x2, y2 = 256 + math.cos(ang + 0.9) * 176, 256 + math.sin(ang + 0.9) * 176
        tend = [PathCmd("M", [256, 256]), PathCmd("Q", [x1, y1, x2, y2]), PathCmd("Q", [256 + math.cos(ang + 0.4) * 104, 256 + math.sin(ang + 0.4) * 104, 256, 256]), PathCmd("Z", [])]
        base.add_path(tend, Style(fill=g_dk, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    base.add_circle(256, 256, 114, Style(fill=g_dk, stroke=DARK_INK, stroke_width=8.0))
    detail.add_circle(256, 256, 74, Style(fill="#0B0514", stroke="#E879F9", stroke_width=6.0))
    hi.add_ellipse(256, 256, 18, 48, Style(fill="#F0ABFC", stroke="#FFFFFF", stroke_width=2.5))


def _ab_physical(scene: Scene, bg_fx, base, detail, hi, th: GameTheme) -> None:
    g_sl = scene.add_gradient(linear_from_angle("ab_ph", 315.0, [GradientStop(0.0, "#FFFFFF"), GradientStop(0.45, "#CBD6E6"), GradientStop(1.0, "#5E6B7D")]))
    # Sweeping crescent cleave slash arc + impact sparks
    slash = [
        PathCmd("M", [88, 396]),
        PathCmd("C", [112, 184, 264, 78, 434, 92]),
        PathCmd("C", [324, 146, 224, 246, 192, 412]),
        PathCmd("Z", []),
    ]
    base.add_path(slash, Style(fill=g_sl, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    hi.add_path([PathCmd("M", [112, 366]), PathCmd("C", [148, 206, 274, 112, 416, 102])], Style(fill=None, stroke="#FFFFFF", stroke_width=8.0, stroke_linecap="round"))
    # Secondary speed streaks
    detail.add_line(276, 294, 418, 232, Style(stroke=th.accent, stroke_width=10.0, stroke_linecap="round"))
    detail.add_line(304, 344, 424, 312, Style(stroke=th.accent_glow, stroke_width=7.0, stroke_linecap="round"))


def _ab_critical(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_cr = scene.add_gradient(RadialGradientDef("ab_cr", 0.5, 0.5, 0.55, stops=[GradientStop(0.0, "#FFF6B8"), GradientStop(0.4, "#FF5E2B"), GradientStop(1.0, "#A81428")]))
    # Explosive impact burst star + piercing crimson blade tip
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5)
        r = 210 if i % 2 == 0 else 86
        pts.append((256 + math.cos(ang) * r, 256 + math.sin(ang) * r))
    base.add_path(poly_cmds(pts), Style(fill=g_cr, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    detail.add_path(poly_cmds([(132, 380), (298, 174), (376, 136), (338, 214), (172, 420)]), Style(fill="#EEF4FA", stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    hi.add_circle(256, 256, 36, Style(fill="#FFFFFF"))


def _ab_healing(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_h = scene.add_gradient(linear_from_angle("ab_he", 135.0, [GradientStop(0.0, "#A8FFBC"), GradientStop(0.5, "#34D16A"), GradientStop(1.0, "#147A42")]))
    # Sculpted botanical-emblem healing cross with warm golden halo
    base.add_circle(256, 256, 176, Style(fill="#145232", fill_opacity=0.45, stroke="#7DF5A6", stroke_width=6.0))
    cross = [
        (206, 84), (306, 84), (306, 206), (428, 206), (428, 306), (306, 306),
        (306, 428), (206, 428), (206, 306), (84, 306), (84, 206), (206, 206),
    ]
    base.add_path(poly_cmds(cross), Style(fill=g_h, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    hi.add_path(poly_cmds([(224, 108), (288, 108), (288, 224), (404, 224), (404, 248), (224, 248)]), Style(fill="#FFFFFF", fill_opacity=0.35))
    for sx, sy in [(126, 126), (386, 126), (386, 386), (126, 386)]:
        hi.add_circle(sx, sy, 12, Style(fill="#FFF29C", stroke=DARK_INK, stroke_width=3.5))


def _ab_shielding(scene: Scene, bg_fx, base, detail, hi, th: GameTheme) -> None:
    g_sh = scene.add_gradient(RadialGradientDef("ab_sh", 0.45, 0.35, 0.65, stops=[GradientStop(0.0, "#D6F4FF"), GradientStop(0.45, "#3FA7F5"), GradientStop(1.0, "#19489E")]))
    # Arcane hexagonal aegis ward
    pts = [(256 + math.cos(math.radians(i * 60 - 90)) * 188, 256 + math.sin(math.radians(i * 60 - 90)) * 188) for i in range(6)]
    base.add_path(poly_cmds(pts), Style(fill=g_sh, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
    inner = [(256 + math.cos(math.radians(i * 60 - 90)) * 138, 256 + math.sin(math.radians(i * 60 - 90)) * 138) for i in range(6)]
    detail.add_path(poly_cmds(inner), Style(fill=None, stroke="#E6FAFF", stroke_width=6.0))
    # Central kite shield emblem
    detail.add_path(poly_cmds([(256, 152), (324, 178), (312, 286), (256, 352), (200, 286), (188, 178)]), Style(fill=th.primary_metal, stroke=DARK_INK, stroke_width=6.0))
    hi.add_line(256, 164, 256, 336, Style(stroke="#FFFFFF", stroke_width=4.0, stroke_opacity=0.75))


def _ab_buff(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_bf = scene.add_gradient(linear_from_angle("ab_bf", 270.0, [GradientStop(0.0, "#D97706"), GradientStop(0.5, "#FBBF24"), GradientStop(1.0, "#FEF08A")]))
    # Triple ascending power chevrons
    for y_off, sc in [(112, 1.0), (222, 0.88), (322, 0.74)]:
        w = 156 * sc
        pts = [(256, y_off - 54 * sc), (256 + w, y_off + 44 * sc), (256 + w * 0.65, y_off + 72 * sc), (256, y_off + 6 * sc), (256 - w * 0.65, y_off + 72 * sc), (256 - w, y_off + 44 * sc)]
        base.add_path(poly_cmds(pts), Style(fill=g_bf, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    hi.add_circle(256, 94, 16, Style(fill="#FFFFFF", fill_opacity=0.90))


def _ab_debuff(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_db = scene.add_gradient(linear_from_angle("ab_db", 90.0, [GradientStop(0.0, "#E11D48"), GradientStop(0.55, "#7E22CE"), GradientStop(1.0, "#2E1065")]))
    # Shattered downward hex/curse arrow
    pts = [(198, 72), (314, 72), (314, 242), (402, 242), (256, 434), (110, 242), (198, 242)]
    base.add_path(poly_cmds(pts), Style(fill=g_db, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
    # Fracture crack across arrow
    detail.add_path(poly_cmds([(196, 174), (254, 206), (236, 256), (314, 286)], closed=False), Style(fill=None, stroke="#09040F", stroke_width=8.0))
    hi.add_path(poly_cmds([(196, 174), (254, 206), (236, 256), (314, 286)], closed=False), Style(fill=None, stroke="#FDA4AF", stroke_width=3.0))


def _ab_movement(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_mv = scene.add_gradient(linear_from_angle("ab_mv", 0.0, [GradientStop(0.0, "#0EA5E9"), GradientStop(0.5, "#38BDF8"), GradientStop(1.0, "#E0F2FE")]))
    # Winged dash silhouette with speed trails
    wing = [
        PathCmd("M", [96, 368]),
        PathCmd("C", [134, 232, 266, 118, 436, 98]),
        PathCmd("C", [396, 164, 344, 202, 294, 224]),
        PathCmd("C", [356, 226, 396, 208, 424, 188]),
        PathCmd("C", [386, 264, 318, 296, 254, 304]),
        PathCmd("C", [312, 312, 356, 304, 384, 294]),
        PathCmd("C", [326, 366, 212, 396, 96, 368]),
        PathCmd("Z", []),
    ]
    base.add_path(wing, Style(fill=g_mv, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    for y in (152, 248, 344):
        hi.add_line(64, y, 168, y, Style(stroke="#BAE6FD", stroke_width=8.0, stroke_linecap="round"))


def _ab_crowd_control(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_cc = register_metal_gradient(scene, "ab_cc", "#C48A3B", angle_deg=315.0, warm=True)
    # Interlocking stun/snare iron chains + dizzy shock star
    for cx, cy in [(184, 312), (256, 256), (328, 200)]:
        base.add_ellipse(cx, cy, 78, 44, Style(fill=None, stroke=DARK_INK, stroke_width=32.0))
        detail.add_ellipse(cx, cy, 78, 44, Style(fill=None, stroke=g_cc, stroke_width=18.0))
    # Shock burst stars at top-left & bottom-right
    for sx, sy, sr in [(146, 138, 46), (366, 368, 38)]:
        pts = [(sx + math.cos(math.radians(i * 45)) * (sr if i % 2 == 0 else sr * 0.42),
                sy + math.sin(math.radians(i * 45)) * (sr if i % 2 == 0 else sr * 0.42)) for i in range(8)]
        hi.add_path(poly_cmds(pts), Style(fill="#FDE047", stroke=DARK_INK, stroke_width=5.0))


def _ab_summoning(scene: Scene, bg_fx, base, detail, hi) -> None:
    g_sm = scene.add_gradient(RadialGradientDef("ab_sm", 0.5, 0.5, 0.52, stops=[GradientStop(0.0, "#F5D0FE"), GradientStop(0.45, "#A855F7"), GradientStop(1.0, "#3B0764")]))
    # Arcane summoning portal ring + rising horned spirit silhouette
    base.add_circle(256, 256, 186, Style(fill=g_sm, stroke=DARK_INK, stroke_width=8.5))
    detail.add_circle(256, 256, 152, Style(fill=None, stroke="#F0ABFC", stroke_width=6.0, stroke_dasharray=[24.0, 14.0]))
    # Pentagram / ritual star
    star_pts = [(256 + math.cos(math.radians(i * 144 - 90)) * 142, 256 + math.sin(math.radians(i * 144 - 90)) * 142) for i in range(5)]
    detail.add_path(poly_cmds(star_pts), Style(fill=None, stroke="#FAE8FF", stroke_width=5.0))
    # Glowing summoned eye/core
    draw_faceted_gem(scene, hi, 256, 256, 48, 64, "#E879F9", "ab_sm_g", cut="diamond", outline_w=5.0)
