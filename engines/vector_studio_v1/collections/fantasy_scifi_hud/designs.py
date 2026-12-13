"""Collection E — Fantasy & Sci-Fi HUD Elements (50 modular game-ready assets).

Includes:
- 10 distinct arcane circles (arcane_circle .. arcane_circle_10)
- 10 distinct targeting reticles (reticle_01 .. reticle_10)
- 10 distinct radial HUD elements (radial_hud_01 .. radial_hud_10)
- 10 isolated original runic symbols (rune_symbol_01 .. rune_symbol_10)
- 10 decorative interface elements (ui_frame_01 .. ui_frame_10)

All geometry is 100% original with modular separated layers for animation and
transparent game-sprite export (256, 512, 1024, 2048 px).
"""

from __future__ import annotations

import math
from typing import Callable

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from core.transform import Transform
from geometry.math_curves import guilloche_epitrochoid
from geometry.primitives import (
    annular_sector_commands,
    chamfered_rect_points,
    diamond_points,
    petal_commands,
    regular_polygon_points,
    star_polygon_points,
)
from geometry.symmetry import radial_repeat
from palettes import get_palette


def _make_hud_scene(controls: DesignControls, preset: str, design_id: str, title: str, subtype: str) -> tuple[Scene, object, str]:
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    scene = Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="fantasy_scifi_hud",
        preset=preset,
        seamless=False,
        metadata={"category": "Fantasy & Sci-Fi HUD", "subtype": subtype, "game_hud_ready": True, "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="fantasy_scifi_hud",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    return scene, pal, bg


def _draw_original_glyph(g: Group, cx: float, cy: float, r: float, variant: int, style: Style) -> None:
    """10 distinct original abstract geometric runic glyphs."""
    k = variant % 10
    if k == 0:  # Spire
        g.add_line(cx, cy - r, cx, cy + r, style)
        g.add_polyline([(cx - r * 0.65, cy - r * 0.25), (cx, cy - r), (cx + r * 0.65, cy - r * 0.25)], style)
        g.add_line(cx - r * 0.5, cy + r * 0.35, cx + r * 0.5, cy + r * 0.35, style)
    elif k == 1:  # Lozenge Axis
        g.add_polygon(diamond_points(cx, cy, r * 0.65, r * 0.9), style)
        g.add_line(cx, cy - r, cx, cy + r, style)
    elif k == 2:  # Solar Staff
        g.add_circle(cx, cy - r * 0.38, r * 0.42, style)
        g.add_line(cx, cy + r * 0.06, cx, cy + r, style)
        g.add_line(cx - r * 0.55, cy + r * 0.52, cx + r * 0.55, cy + r * 0.52, style)
    elif k == 3:  # Zigzag Sigil
        g.add_polyline([(cx - r * 0.6, cy - r * 0.85), (cx + r * 0.6, cy - r * 0.85), (cx - r * 0.6, cy + r * 0.85), (cx + r * 0.6, cy + r * 0.85)], style)
    elif k == 4:  # Triad Eye
        g.add_polygon([(cx, cy - r * 0.95), (cx + r * 0.78, cy + r * 0.68), (cx - r * 0.78, cy + r * 0.68)], style)
        g.add_circle(cx, cy + r * 0.16, r * 0.24, style)
    elif k == 5:  # Twin Pillar
        g.add_line(cx - r * 0.55, cy - r * 0.88, cx - r * 0.55, cy + r * 0.88, style)
        g.add_line(cx + r * 0.55, cy - r * 0.88, cx + r * 0.55, cy + r * 0.88, style)
        g.add_line(cx - r * 0.55, cy, cx + r * 0.55, cy, style)
        g.add_circle(cx, cy - r * 0.52, r * 0.22, style)
    elif k == 6:  # Hourglass Crown
        g.add_polygon([(cx - r * 0.65, cy - r * 0.85), (cx + r * 0.65, cy - r * 0.85), (cx - r * 0.65, cy + r * 0.85), (cx + r * 0.65, cy + r * 0.85)], style)
        g.add_circle(cx, cy, r * 0.20, style)
    elif k == 7:  # Crescent Anchor
        g.add_path(annular_sector_commands(cx, cy - r * 0.15, r * 0.68, r * 0.52, 20, 160), style)
        g.add_line(cx, cy - r * 0.92, cx, cy + r * 0.92, style)
        g.add_line(cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy - r * 0.45, style)
    elif k == 8:  # Split Chevron
        g.add_polyline([(cx - r * 0.7, cy + r * 0.3), (cx, cy - r * 0.88), (cx + r * 0.7, cy + r * 0.3)], style)
        g.add_polyline([(cx - r * 0.48, cy + r * 0.85), (cx, cy - r * 0.1), (cx + r * 0.48, cy + r * 0.85)], style)
    else:  # Orbital Compass
        g.add_circle(cx, cy, r * 0.62, style)
        g.add_line(cx - r * 0.9, cy, cx + r * 0.9, cy, style)
        g.add_line(cx, cy - r * 0.9, cx, cy + r * 0.9, style)


# =====================================================================
# FAMILY 1: 10 DISTINCT ARCANE CIRCLES
# =====================================================================
_ARCANE_CONFIGS = [
    ("arcane_circle", "Celestial Astrolabe & Arcane Circle", 4, 3, 12, 24, 8, "dark_fantasy"),
    ("arcane_circle_02", "Solar Eclipse Ritual Circle", 6, 4, 8, 18, 6, "luxury_black_gold"),
    ("arcane_circle_03", "Chronomancer Astrolabe Dial", 5, 5, 10, 20, 10, "dark_fantasy"),
    ("arcane_circle_04", "Alchemical Transmutation Ring", 3, 6, 6, 12, 6, "emerald_cream"),
    ("arcane_circle_05", "Astral Observatory Seal", 8, 4, 16, 24, 8, "cyberpunk_neon"),
    ("arcane_circle_06", "Runic Summoning Array", 7, 3, 14, 21, 7, "warm_sunset"),
    ("arcane_circle_07", "Void Gate Geometry Circle", 4, 8, 8, 16, 8, "dark_fantasy"),
    ("arcane_circle_08", "Elemental Harmony Mandala", 6, 6, 12, 24, 6, "ocean_blue"),
    ("arcane_circle_09", "Sovereign Star Ward", 5, 4, 10, 20, 5, "luxury_black_gold"),
    ("arcane_circle_10", "Aether Conduit Resonance Seal", 9, 3, 18, 27, 9, "cyberpunk_neon"),
]


def _make_arcane_builder(cfg: tuple) -> Callable[[DesignControls], Scene]:
    preset, title, poly_a, poly_b, core_pts, rune_count, petals, _def_pal = cfg

    def builder(controls: DesignControls) -> Scene:
        scene, pal, bg = _make_hud_scene(controls, preset, f"fs_{preset}", title, "arcane_circle")
        w, h = scene.width, scene.height
        cx, cy = w / 2.0, h / 2.0
        R = min(w, h) * 0.42 * controls.shape_scale
        sw = max(4.5, controls.stroke_width * 0.65)
        gold, gold_hi, violet, ethereal = pal.primary, pal.highlight, pal.secondary, pal.accent
        gold_dim = mix_hex(bg, gold, 0.35)

        outer = scene.add_layer("Outer Astrolabe Ring")
        outer.add_circle(cx, cy, R * 1.00, Style(stroke=gold, stroke_width=sw * 1.35))
        outer.add_circle(cx, cy, R * 0.96, Style(stroke=gold_dim, stroke_width=sw * 0.5))
        outer.add_circle(cx, cy, R * 0.82, Style(stroke=gold, stroke_width=sw * 1.0))
        outer.add_circle(cx, cy, R * 0.785, Style(stroke=violet, stroke_width=sw * 0.5))
        ticks = max(36, rune_count * 3)
        for i in range(ticks):
            ang = math.radians(360.0 * i / ticks)
            maj = (i % 3 == 0)
            r0 = R * (0.935 if maj else 0.95)
            outer.add_line(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + R * 0.992 * math.cos(ang), cy + R * 0.992 * math.sin(ang), Style(stroke=gold_hi if maj else gold_dim, stroke_width=sw * (0.7 if maj else 0.35), stroke_linecap="round"))

        runes_layer = scene.add_layer("Runic Band")
        rune_st = Style(stroke=gold_hi, stroke_width=sw * 0.52, stroke_linecap="round", stroke_linejoin="round")
        skip_mod = max(4, rune_count // max(3, min(6, poly_a)))
        for i in range(rune_count):
            if i % skip_mod == 0:
                continue
            ang = 360.0 * i / rune_count
            rad = math.radians(ang - 90.0)
            gx, gy = cx + R * 0.89 * math.cos(rad), cy + R * 0.89 * math.sin(rad)
            g_r = runes_layer.add_group(name=f"glyph_{i}", transform=Transform.rotate(ang, gx, gy))
            _draw_original_glyph(g_r, gx, gy, R * 0.035, i + poly_a, rune_st)

        sacred = scene.add_layer("Sacred Geometry")
        sacred.add_path(guilloche_epitrochoid(cx, cy, R * 0.62, R * (0.62 / petals), R * 0.06, samples=260, rotations=1), Style(stroke=ethereal, stroke_width=sw * 0.45))
        sacred.add_polygon(regular_polygon_points(cx, cy, R * 0.78, poly_a, -90), Style(stroke=gold, stroke_width=sw * 0.95))
        sacred.add_polygon(regular_polygon_points(cx, cy, R * 0.78, poly_a, -90 + 180.0 / poly_a), Style(stroke=gold, stroke_width=sw * 0.95))
        sacred.add_polygon(regular_polygon_points(cx, cy, R * 0.61, poly_b, -90), Style(stroke=violet, stroke_width=sw * 0.8))
        sacred.add_polygon(regular_polygon_points(cx, cy, R * 0.61, poly_b, 90), Style(stroke=violet, stroke_width=sw * 0.8))
        for k in range(4):
            a0 = k * 90 + 15
            sacred.add_path(annular_sector_commands(cx, cy, R * 0.56, R * 0.53, a0, a0 + 60), Style(fill=ethereal))

        meds = scene.add_layer("Cardinal Medallions")
        med_n = max(3, min(6, poly_a))

        def _med(g: Group, idx: int, _a: float) -> None:
            my = cy - R * 0.89
            g.add_circle(cx, my, R * 0.105, Style(fill=pal.surface, stroke=gold_hi, stroke_width=sw * 0.85))
            g.add_polygon(star_polygon_points(cx, my, R * 0.064, R * 0.025, 4), Style(fill=gold_hi if idx % 2 == 0 else ethereal))
            g.add_polygon([(cx, cy - R * 1.09), (cx + R * 0.028, cy - R * 1.01), (cx - R * 0.028, cy - R * 1.01)], Style(fill=gold))

        radial_repeat(meds, cx, cy, med_n, _med, start_deg=0.0)

        core = scene.add_layer("Arcane Core")
        core.add_circle(cx, cy, R * 0.34, Style(fill=pal.surface, stroke=gold, stroke_width=sw * 1.15))
        core.add_circle(cx, cy, R * 0.295, Style(stroke=ethereal, stroke_width=sw * 0.5, stroke_dasharray=[16, 12]))
        core.add_polygon(star_polygon_points(cx, cy, R * 0.275, R * 0.11, core_pts), Style(fill=mix_hex(pal.surface, violet, 0.55), stroke=gold_hi, stroke_width=sw * 0.55))
        core.add_polygon(star_polygon_points(cx, cy, R * 0.16, R * 0.07, max(5, core_pts // 2), -67.5), Style(fill=gold))
        core.add_circle(cx, cy, R * 0.068, Style(fill=pal.surface, stroke=ethereal, stroke_width=sw * 0.7))
        core.add_circle(cx, cy, R * 0.032, Style(fill=ethereal))
        return scene

    return builder


# =====================================================================
# FAMILY 2: 10 DISTINCT TARGETING RETICLES
# =====================================================================
_RETICLE_TITLES = [
    ("reticle_01", "Tactical Sniper Crosshair Reticle", "cyberpunk_neon"),
    ("reticle_02", "Hexagonal Lock-On Targeting Reticle", "cyberpunk_neon"),
    ("reticle_03", "Orbital Bracket Acquisition Reticle", "ocean_blue"),
    ("reticle_04", "Chevron Combat Sight Reticle", "warm_sunset"),
    ("reticle_05", "Dual-Ring Telemetry Reticle", "cyberpunk_neon"),
    ("reticle_06", "Diamond Prism Targeting Sight", "dark_fantasy"),
    ("reticle_07", "Mil-Dot Rangefinder Reticle", "emerald_cream"),
    ("reticle_08", "Pulse Aperture Sci-Fi Reticle", "cyberpunk_neon"),
    ("reticle_09", "Radar Lock Interceptor Reticle", "ocean_blue"),
    ("reticle_10", "Tri-Wing Heavy Ordnance Reticle", "warm_sunset"),
]


def _make_reticle_builder(idx: int, preset: str, title: str) -> Callable[[DesignControls], Scene]:
    def builder(controls: DesignControls) -> Scene:
        scene, pal, bg = _make_hud_scene(controls, preset, f"fs_{preset}", title, "targeting_reticle")
        w, h = scene.width, scene.height
        cx, cy = w / 2.0, h / 2.0
        R = min(w, h) * 0.40
        sw = max(6.0, controls.stroke_width * 0.85)
        st_p = Style(stroke=pal.primary, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round")
        st_a = Style(stroke=pal.accent, stroke_width=sw * 0.85, stroke_linecap="round", stroke_linejoin="round")
        st_dim = Style(stroke=mix_hex(bg, pal.primary, 0.35), stroke_width=sw * 0.45)

        outer = scene.add_layer("Outer Housing")
        inner = scene.add_layer("Reticle Crosshairs")
        core = scene.add_layer("Center Lock")

        if idx == 0:  # Sniper Mil-Dot
            outer.add_circle(cx, cy, R, st_p)
            outer.add_circle(cx, cy, R * 0.72, st_dim)
            for s in (-1, 1):
                inner.add_line(cx + s * R * 0.14, cy, cx + s * R * 1.08, cy, st_p)
                inner.add_line(cx, cy + s * R * 0.14, cx, cy + s * R * 1.08, st_p)
                for m in (0.3, 0.48, 0.66, 0.84):
                    inner.add_line(cx + s * R * m, cy - 26, cx + s * R * m, cy + 26, st_a)
                    inner.add_line(cx - 26, cy + s * R * m, cx + 26, cy + s * R * m, st_a)
            core.add_circle(cx, cy, 22, Style(fill=pal.accent))
        elif idx == 1:  # Hex Lock-On
            outer.add_polygon(regular_polygon_points(cx, cy, R, 6, -90), Style(stroke=pal.primary, stroke_width=sw * 1.2))
            outer.add_polygon(regular_polygon_points(cx, cy, R * 0.76, 6, -60), st_dim)
            for a in range(0, 360, 60):
                outer.add_path(annular_sector_commands(cx, cy, R * 0.62, R * 0.56, a - 18, a + 18), Style(fill=pal.accent))
            core.add_polygon(regular_polygon_points(cx, cy, R * 0.18, 6), Style(stroke=pal.highlight, stroke_width=sw * 0.8))
            core.add_circle(cx, cy, 18, Style(fill=pal.accent))
        elif idx == 2:  # Orbital Brackets
            for a0, a1 in ((-40, 40), (140, 220)):
                outer.add_path(annular_sector_commands(cx, cy, R, R * 0.92, a0, a1), Style(fill=pal.primary))
                outer.add_path(annular_sector_commands(cx, cy, R * 0.72, R * 0.67, a0 + 12, a1 - 12), Style(fill=pal.accent))
            for s in (-1, 1):
                inner.add_polyline([(cx + s * R * 0.52, cy - R * 0.25), (cx + s * R * 0.60, cy - R * 0.25), (cx + s * R * 0.60, cy + R * 0.25), (cx + s * R * 0.52, cy + R * 0.25)], st_p)
            core.add_circle(cx, cy, R * 0.14, st_a)
            core.add_circle(cx, cy, 18, Style(fill=pal.highlight))
        elif idx == 3:  # Chevron Combat Sight
            outer.add_circle(cx, cy, R * 0.95, Style(stroke=pal.primary, stroke_width=sw, stroke_dasharray=[60, 36]))
            for k in range(4):
                ang = k * 90 + 45
                g = inner.add_group(transform=Transform.rotate(ang, cx, cy))
                g.add_polyline([(cx - 90, cy - R * 0.55), (cx, cy - R * 0.78), (cx + 90, cy - R * 0.55)], st_a)
            core.add_polyline([(cx - 140, cy + 75), (cx, cy - 35), (cx + 140, cy + 75)], Style(stroke=pal.highlight, stroke_width=sw * 1.4, stroke_linecap="round", stroke_linejoin="round"))
        elif idx == 4:  # Dual-Ring Telemetry
            outer.add_circle(cx, cy, R, st_p)
            outer.add_circle(cx, cy, R * 0.68, st_a)
            for i in range(36):
                ang = math.radians(i * 10)
                r0 = R * (0.78 if i % 3 == 0 else 0.84)
                inner.add_line(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + R * 0.94 * math.cos(ang), cy + R * 0.94 * math.sin(ang), st_p if i % 3 == 0 else st_dim)
            core.add_line(cx - R * 0.3, cy, cx + R * 0.3, cy, st_a)
            core.add_line(cx, cy - R * 0.3, cx, cy + R * 0.3, st_a)
        elif idx == 5:  # Diamond Prism
            outer.add_polygon(diamond_points(cx, cy, R, R), st_p)
            outer.add_polygon(diamond_points(cx, cy, R * 0.66, R * 0.66), st_a)
            inner.add_rect(cx - R * 0.52, cy - R * 0.52, R * 1.04, R * 1.04, st_dim)
            core.add_polygon(diamond_points(cx, cy, R * 0.20, R * 0.20), Style(fill=pal.accent))
        elif idx == 6:  # Rangefinder
            for s in (-1, 1):
                outer.add_polyline([(cx + s * R * 0.85, cy - R * 0.65), (cx + s * R, cy - R * 0.65), (cx + s * R, cy + R * 0.65), (cx + s * R * 0.85, cy + R * 0.65)], st_p)
            for k in range(1, 6):
                yy = cy + k * 95
                inner.add_line(cx - (260 - k * 34), yy, cx + (260 - k * 34), yy, st_a if k == 1 else st_p)
            inner.add_line(cx - R * 0.72, cy, cx + R * 0.72, cy, st_p)
            inner.add_line(cx, cy - R * 0.55, cx, cy + R * 0.65, st_dim)
            core.add_circle(cx, cy, 26, Style(fill=pal.accent))
        elif idx == 7:  # Pulse Aperture
            for k in range(8):
                a0 = k * 45 + 6
                outer.add_path(annular_sector_commands(cx, cy, R, R * 0.82, a0, a0 + 30), Style(fill=pal.primary if k % 2 == 0 else pal.secondary))
            for k in range(4):
                a0 = k * 90 + 18
                inner.add_path(annular_sector_commands(cx, cy, R * 0.56, R * 0.44, a0, a0 + 54), Style(fill=pal.accent))
            core.add_circle(cx, cy, R * 0.16, Style(stroke=pal.highlight, stroke_width=sw))
        elif idx == 8:  # Radar Interceptor
            for rr in (R, R * 0.68, R * 0.36):
                outer.add_circle(cx, cy, rr, st_p if rr == R else st_dim)
            inner.add_path(annular_sector_commands(cx, cy, R, 0, -65, -10), Style(fill=mix_hex(bg, pal.primary, 0.35)))
            inner.add_line(cx, cy, cx + R * math.cos(math.radians(-65)), cy + R * math.sin(math.radians(-65)), Style(stroke=pal.highlight, stroke_width=sw * 1.1))
            core.add_circle(cx + R * 0.45, cy - R * 0.28, 28, Style(fill=pal.accent))
            core.add_circle(cx, cy, 20, Style(fill=pal.highlight))
        else:  # Tri-Wing Heavy Ordnance
            for k in range(3):
                ang = k * 120 - 90
                g = outer.add_group(transform=Transform.rotate(ang, cx, cy))
                g.add_polygon([(cx - 56, cy - R * 0.98), (cx + 56, cy - R * 0.98), (cx + 28, cy - R * 0.42), (cx - 28, cy - R * 0.42)], Style(fill=pal.primary))
                g.add_path(annular_sector_commands(cx, cy, R * 0.78, R * 0.70, -30, 30), Style(fill=pal.accent))
            core.add_polygon(regular_polygon_points(cx, cy, R * 0.24, 3, -90), Style(stroke=pal.highlight, stroke_width=sw))
            core.add_circle(cx, cy, 18, Style(fill=pal.accent))
        return scene

    return builder


# =====================================================================
# FAMILY 3: 10 DISTINCT RADIAL HUD ELEMENTS
# =====================================================================
_RADIAL_SPECS = [
    ("radial_hud_01", "Reactor Energy Core Gauge", 0.78, 12, "cyberpunk_neon"),
    ("radial_hud_02", "Shield Integrity Radial Meter", 0.86, 8, "ocean_blue"),
    ("radial_hud_03", "Tactical Compass Azimuth Dial", 0.65, 24, "emerald_cream"),
    ("radial_hud_04", "Warp Drive Charge Ring", 0.92, 16, "cyberpunk_neon"),
    ("radial_hud_05", "Arcane Mana Reservoir Wheel", 0.70, 10, "dark_fantasy"),
    ("radial_hud_06", "Thruster Telemetry Tachometer", 0.58, 18, "warm_sunset"),
    ("radial_hud_07", "Bioscan Vitality Ring", 0.88, 14, "emerald_cream"),
    ("radial_hud_08", "Ordnance Ammo Drum HUD", 0.75, 6, "warm_sunset"),
    ("radial_hud_09", "Stealth Cloak Field Meter", 0.48, 20, "cyberpunk_neon"),
    ("radial_hud_10", "Sonar Depth Acoustic Ring", 0.82, 32, "ocean_blue"),
]


def _make_radial_hud_builder(idx: int, spec: tuple) -> Callable[[DesignControls], Scene]:
    preset, title, fill_pct, segs, _def_pal = spec

    def builder(controls: DesignControls) -> Scene:
        scene, pal, bg = _make_hud_scene(controls, preset, f"fs_{preset}", title, "radial_hud")
        w, h = scene.width, scene.height
        cx, cy = w / 2.0, h / 2.0
        R = min(w, h) * 0.42
        sw = max(6.0, controls.stroke_width * 0.8)
        dim = mix_hex(bg, pal.primary, 0.22)

        outer = scene.add_layer("Outer Bezel")
        meter = scene.add_layer("Segmented Progress Ring")
        core = scene.add_layer("Inner Core")

        outer.add_circle(cx, cy, R, Style(stroke=pal.primary, stroke_width=sw))
        outer.add_circle(cx, cy, R * 0.94, Style(stroke=dim, stroke_width=sw * 0.45, stroke_dasharray=[24, 14]))

        # Segmented progress blocks
        gap_deg = 4.0
        step_deg = 360.0 / segs
        active_segs = int(round(segs * fill_pct))
        for i in range(segs):
            a0 = -90.0 + i * step_deg + gap_deg / 2.0
            a1 = -90.0 + (i + 1) * step_deg - gap_deg / 2.0
            col = pal.primary if i < active_segs - 1 else (pal.accent if i < active_segs else dim)
            meter.add_path(annular_sector_commands(cx, cy, R * 0.88, R * 0.68, a0, a1), Style(fill=col))

        # Secondary counter-ring
        meter.add_path(annular_sector_commands(cx, cy, R * 0.60, R * 0.54, -90, -90 + 360 * fill_pct), Style(fill=pal.highlight))
        meter.add_circle(cx, cy, R * 0.46, Style(stroke=pal.secondary, stroke_width=sw * 0.7))

        # Distinct geometric core per variant
        sides = 3 + (idx % 6)
        core.add_polygon(regular_polygon_points(cx, cy, R * 0.34, sides, -90), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.8))
        core.add_circle(cx, cy, R * 0.14, Style(fill=pal.accent))
        return scene

    return builder


# =====================================================================
# FAMILY 4: 10 ISOLATED ORIGINAL RUNIC SYMBOLS
# =====================================================================
_RUNE_NAMES = [
    ("rune_symbol_01", "Original Sigil 01 — Aether Spire", "dark_fantasy"),
    ("rune_symbol_02", "Original Sigil 02 — Astral Lozenge", "luxury_black_gold"),
    ("rune_symbol_03", "Original Sigil 03 — Solar Scepter", "warm_sunset"),
    ("rune_symbol_04", "Original Sigil 04 — Bolt Conduit", "cyberpunk_neon"),
    ("rune_symbol_05", "Original Sigil 05 — Triad Focus", "emerald_cream"),
    ("rune_symbol_06", "Original Sigil 06 — Twin Gate", "dark_fantasy"),
    ("rune_symbol_07", "Original Sigil 07 — Chrono Prism", "ocean_blue"),
    ("rune_symbol_08", "Original Sigil 08 — Lunar Anchor", "dark_fantasy"),
    ("rune_symbol_09", "Original Sigil 09 — Ascending Ward", "luxury_black_gold"),
    ("rune_symbol_10", "Original Sigil 10 — Compass Seal", "cyberpunk_neon"),
]


def _make_rune_builder(idx: int, preset: str, title: str) -> Callable[[DesignControls], Scene]:
    def builder(controls: DesignControls) -> Scene:
        scene, pal, bg = _make_hud_scene(controls, preset, f"fs_{preset}", title, "runic_symbol")
        w, h = scene.width, scene.height
        cx, cy = w / 2.0, h / 2.0
        R = min(w, h) * 0.36
        sw = max(14.0, controls.stroke_width * 2.2)

        halo = scene.add_layer("Sigil Frame")
        halo.add_circle(cx, cy, R * 1.06, Style(stroke=mix_hex(bg, pal.primary, 0.35), stroke_width=sw * 0.35, stroke_dasharray=[28, 22]))
        halo.add_polygon(regular_polygon_points(cx, cy, R * 0.96, 6 + (idx % 3) * 2), Style(stroke=pal.secondary, stroke_width=sw * 0.45))

        glyph = scene.add_layer("Runic Glyph")
        _draw_original_glyph(glyph, cx, cy, R * 0.74, idx, Style(stroke=pal.primary, stroke_width=sw, stroke_linecap="round", stroke_linejoin="round"))
        _draw_original_glyph(glyph, cx, cy, R * 0.74, idx, Style(stroke=pal.highlight, stroke_width=sw * 0.35, stroke_linecap="round", stroke_linejoin="round"))
        glyph.add_circle(cx, cy - R * 0.96, 26, Style(fill=pal.accent))
        glyph.add_circle(cx, cy + R * 0.96, 26, Style(fill=pal.accent))
        return scene

    return builder


# =====================================================================
# FAMILY 5: 10 DECORATIVE INTERFACE & HUD FRAMES
# =====================================================================
_UI_FRAME_SPECS = [
    ("ui_frame_01", "Sci-Fi Tactical Dialog Panel Frame", "cyberpunk_neon"),
    ("ui_frame_02", "Fantasy Ornate Title Banner Frame", "dark_fantasy"),
    ("ui_frame_03", "Tactical Viewport Corner Brackets", "cyberpunk_neon"),
    ("ui_frame_04", "Energy & Vitality Bar HUD Component", "cyberpunk_neon"),
    ("ui_frame_05", "Hexagonal Minimap Bezel Frame", "ocean_blue"),
    ("ui_frame_06", "Arcane Quest Scroll Header Plate", "luxury_black_gold"),
    ("ui_frame_07", "Modular Inventory Grid Slot Frame", "dark_fantasy"),
    ("ui_frame_08", "Boss Encounter Health Bar Frame", "warm_sunset"),
    ("ui_frame_09", "Holographic Data Card Frame", "cyberpunk_neon"),
    ("ui_frame_10", "Royal Crest Notification Badge", "emerald_cream"),
]


def _make_ui_frame_builder(idx: int, preset: str, title: str) -> Callable[[DesignControls], Scene]:
    def builder(controls: DesignControls) -> Scene:
        scene, pal, bg = _make_hud_scene(controls, preset, f"fs_{preset}", title, "decorative_ui_frame")
        w, h = scene.width, scene.height
        cx, cy = w / 2.0, h / 2.0
        sw = max(8.0, controls.stroke_width * 0.95)
        frame = scene.add_layer("Frame Body")
        accents = scene.add_layer("Frame Ornaments")

        if idx in (0, 8):  # Sci-fi Dialog / Holo Card
            bw, bh = (3200, 1800) if idx == 0 else (2400, 2200)
            frame.add_polygon(chamfered_rect_points(cx - bw / 2, cy - bh / 2, bw, bh, 110), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.2))
            frame.add_polygon(chamfered_rect_points(cx - bw / 2 + 44, cy - bh / 2 + 44, bw - 88, bh - 88, 84), Style(stroke=pal.secondary, stroke_width=sw * 0.5))
            accents.add_rect(cx - bw * 0.32, cy - bh / 2 - 22, bw * 0.64, 44, Style(fill=pal.accent), rx=16)
            accents.add_rect(cx - bw * 0.18, cy + bh / 2 - 18, bw * 0.36, 36, Style(fill=pal.primary), rx=12)
        elif idx in (1, 5, 9):  # Fantasy Banner / Crest Plate
            bw, bh = 3100, 760
            frame.add_polygon(chamfered_rect_points(cx - bw / 2, cy - bh / 2, bw, bh, 90), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.25))
            frame.add_polygon(chamfered_rect_points(cx - bw / 2 + 48, cy - bh / 2 + 48, bw - 96, bh - 96, 60), Style(stroke=pal.highlight, stroke_width=sw * 0.45))
            for sx in (-1, 1):
                accents.add_polygon(diamond_points(cx + sx * (bw / 2 + 40), cy, 110, 110), Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.6))
                accents.add_polygon(diamond_points(cx + sx * (bw / 2 + 40), cy, 48, 48), Style(fill=pal.accent))
            accents.add_polygon(star_polygon_points(cx, cy - bh / 2, 130, 52, 8), Style(fill=pal.highlight, stroke=pal.primary, stroke_width=sw * 0.5))
        elif idx == 2:  # Tactical Viewport Corner Brackets
            bw, bh = 3200, 2200
            for sx in (-1, 1):
                for sy in (-1, 1):
                    bx, by = cx + sx * bw / 2, cy + sy * bh / 2
                    frame.add_polyline([(bx - sx * 420, by), (bx, by), (bx, by - sy * 420)], Style(stroke=pal.primary, stroke_width=sw * 1.8, stroke_linecap="round", stroke_linejoin="round"))
                    accents.add_polyline([(bx - sx * 240, by - sy * 54), (bx - sx * 54, by - sy * 54), (bx - sx * 54, by - sy * 240)], Style(stroke=pal.accent, stroke_width=sw * 0.7))
        elif idx in (3, 7):  # Energy Bar / Boss Health Bar
            bw, bh = 3300, 420
            frame.add_polygon(chamfered_rect_points(cx - bw / 2, cy - bh / 2, bw, bh, 80), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.3))
            fill_pct = 0.76 if idx == 3 else 0.62
            accents.add_polygon(chamfered_rect_points(cx - bw / 2 + 48, cy - bh / 2 + 48, (bw - 96) * fill_pct, bh - 96, 50), Style(fill=pal.accent if idx == 3 else pal.primary))
            for k in range(1, 10):
                tx = cx - bw / 2 + bw * k / 10.0
                accents.add_line(tx, cy - bh / 2 + 30, tx, cy + bh / 2 - 30, Style(stroke=bg, stroke_width=8.0))
        elif idx == 4:  # Hex Minimap Bezel
            frame.add_polygon(regular_polygon_points(cx, cy, 1120, 6, -90), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.4))
            frame.add_polygon(regular_polygon_points(cx, cy, 980, 6, -90), Style(fill=bg, stroke=pal.secondary, stroke_width=sw * 0.7))
            accents.add_polygon([(cx, cy - 1220), (cx + 72, cy - 1090), (cx - 72, cy - 1090)], Style(fill=pal.accent))
            accents.add_circle(cx, cy, 42, Style(fill=pal.highlight))
        else:  # Modular Inventory Grid (3x2)
            for rr in range(2):
                for cc in range(3):
                    sx = cx - 1280 + cc * 920
                    sy = cy - 860 + rr * 920
                    frame.add_polygon(chamfered_rect_points(sx, sy, 740, 740, 64), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1))
                    accents.add_polygon(chamfered_rect_points(sx + 44, sy + 44, 652, 652, 42), Style(stroke=pal.secondary, stroke_width=sw * 0.45))
        return scene

    return builder


# Build complete 50-preset registry for Collection E
PRESETS: dict[str, dict] = {}
for cfg in _ARCANE_CONFIGS:
    PRESETS[cfg[0]] = {
        "builder": _make_arcane_builder(cfg),
        "title": cfg[1],
        "default_palette": cfg[7],
        "default_width": 4000,
        "default_height": 3000,
        "description": f"Modular arcane circle ({cfg[1]}).",
    }
for i, (pid, title, pal_name) in enumerate(_RETICLE_TITLES):
    PRESETS[pid] = {
        "builder": _make_reticle_builder(i, pid, title),
        "title": title,
        "default_palette": pal_name,
        "default_width": 3000,
        "default_height": 3000,
        "description": f"Modular sci-fi targeting reticle ({title}).",
    }
for i, spec in enumerate(_RADIAL_SPECS):
    PRESETS[spec[0]] = {
        "builder": _make_radial_hud_builder(i, spec),
        "title": spec[1],
        "default_palette": spec[4],
        "default_width": 3000,
        "default_height": 3000,
        "description": f"Modular radial HUD gauge ({spec[1]}).",
    }
for i, (pid, title, pal_name) in enumerate(_RUNE_NAMES):
    PRESETS[pid] = {
        "builder": _make_rune_builder(i, pid, title),
        "title": title,
        "default_palette": pal_name,
        "default_width": 2400,
        "default_height": 2400,
        "description": f"Isolated original runic symbol ({title}).",
    }
for i, (pid, title, pal_name) in enumerate(_UI_FRAME_SPECS):
    PRESETS[pid] = {
        "builder": _make_ui_frame_builder(i, pid, title),
        "title": title,
        "default_palette": pal_name,
        "default_width": 4000,
        "default_height": 3000,
        "description": f"Modular decorative HUD interface frame ({title}).",
    }
