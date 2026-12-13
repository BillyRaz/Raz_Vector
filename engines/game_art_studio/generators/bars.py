"""Advanced Modular Game HUD & Resource Bar System.

Supports 10 distinct bar types:
  health, mana, stamina, experience, shield, energy, boss_health, casting, progress, cooldown
In 3 orientations:
  horizontal, vertical, circular

Exports cleanly separated layers so Unity can dynamically animate `fillAmount`
and delayed damage drain WITHOUT stretching decorative end caps or frames:
- track (recessed background trough)
- fill (main liquid/energy bar fill)
- mask (pure white alpha silhouette for Unity Mask/RectMask2D)
- left_cap / right_cap (non-stretching decorative end finials)
- frame (beveled metallic bezel)
- delayed_damage (optional warm white/amber trailing hit bar)
- segments (optional tick dividers)
- ornament (optional central/crest emblem)
- glow (optional subtle edge sheen overlay)
- composite_preview (assembled visual QA reference)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from engine.rendering_profiles import RenderingProfile, get_profile
from engine.themes import GameTheme, get_theme
from engine.v2_bridge import GradientStop, PathCmd, RadialGradientDef, Scene, Style, linear_from_angle, mix_hex
from generators.motifs import (
    DARK_INK,
    draw_faceted_gem,
    make_scene,
    poly_cmds,
    register_metal_gradient,
    register_surface_gradient,
)

BAR_TYPES: dict[str, dict[str, Any]] = {
    "health": {"color_top": "#F04858", "color_bot": "#8A1220", "damage": "#F5C451", "segments": 5, "ornament": "heart_gem"},
    "mana": {"color_top": "#4CA8FF", "color_bot": "#17429E", "damage": "#A8E6FF", "segments": 4, "ornament": "drop_gem"},
    "stamina": {"color_top": "#56E078", "color_bot": "#1B7A38", "damage": "#D4F57A", "segments": 4, "ornament": "chevron"},
    "experience": {"color_top": "#B866FF", "color_bot": "#521A94", "damage": "#E6B8FF", "segments": 10, "ornament": "star"},
    "shield": {"color_top": "#82E6F5", "color_bot": "#267494", "damage": "#FFFFFF", "segments": 3, "ornament": "aegis"},
    "energy": {"color_top": "#FFD24C", "color_bot": "#B85C12", "damage": "#FFF5B8", "segments": 5, "ornament": "bolt"},
    "boss_health": {"color_top": "#E8263C", "color_bot": "#5E0914", "damage": "#FF9838", "segments": 8, "ornament": "skull_crown"},
    "casting": {"color_top": "#FF9C38", "color_bot": "#A83A10", "damage": "#FFE29C", "segments": 0, "ornament": "diamond"},
    "progress": {"color_top": "#48C79A", "color_bot": "#166E54", "damage": "#B8FFE6", "segments": 4, "ornament": "diamond"},
    "cooldown": {"color_top": "#6EB5FF", "color_bot": "#224C8C", "damage": "#D6ECFF", "segments": 0, "ornament": "diamond"},
}


@dataclass
class ModularBarBundle:
    bar_type: str
    orientation: str
    width: int
    height: int
    nine_slice_border: tuple[int, int, int, int]
    layers: dict[str, Scene]  # layer_name -> Scene


def build_modular_bar(
    bar_type: str = "health",
    theme: GameTheme | str = "dark_fantasy_gothic",
    *,
    orientation: str = "horizontal",
    include_delayed_damage: bool = True,
    include_segments: bool = True,
    include_ornament: bool = True,
    include_glow: bool = True,
    preview_fill: float = 0.78,
    profile: RenderingProfile | str = "stylized_casual",
    outline_mode: str | None = None,
    outline_scale: float | None = None,
) -> ModularBarBundle:
    """Build all separated modular layers + composite preview for a HUD resource bar."""
    th = get_theme(theme) if isinstance(theme, str) else theme
    prof = get_profile(profile, outline_mode=outline_mode, outline_scale=outline_scale)
    kind = bar_type.strip().lower()
    if kind not in BAR_TYPES:
        raise KeyError(f"Unknown bar_type '{bar_type}'. Available: {', '.join(BAR_TYPES.keys())}")
    spec = BAR_TYPES[kind]
    ori = orientation.strip().lower()

    if ori == "circular":
        return _build_circular_bar(kind, spec, th, preview_fill=preview_fill, include_ornament=include_ornament)
    if ori == "vertical":
        return _build_vertical_bar(kind, spec, th, preview_fill=preview_fill, include_delayed=include_delayed_damage, include_segments=include_segments)
    if prof.is_upgraded():
        from generators.bars_premium import build_horizontal_bar_premium

        return build_horizontal_bar_premium(
            kind, spec, th, prof,
            preview_fill=preview_fill,
            include_delayed=include_delayed_damage,
            include_segments=include_segments,
            include_ornament=include_ornament,
            include_glow=include_glow,
        )
    return _build_horizontal_bar(
        kind, spec, th,
        preview_fill=preview_fill,
        include_delayed=include_delayed_damage,
        include_segments=include_segments,
        include_ornament=include_ornament,
        include_glow=include_glow,
    )


def _bar_inner_poly(x: float, y: float, w: float, h: float, bevel: float) -> list[PathCmd]:
    return poly_cmds([
        (x + bevel, y), (x + w - bevel, y), (x + w, y + h * 0.5),
        (x + w - bevel, y + h), (x + bevel, y + h), (x, y + h * 0.5),
    ])


def _build_horizontal_bar(
    kind: str,
    spec: dict[str, Any],
    th: GameTheme,
    *,
    preview_fill: float,
    include_delayed: bool,
    include_segments: bool,
    include_ornament: bool,
    include_glow: bool,
) -> ModularBarBundle:
    is_boss = (kind == "boss_health")
    W, H = (1024, 160) if is_boss else (768, 128)
    tx, ty = (92.0, 44.0) if is_boss else (76.0, 34.0)
    tw, th_h = W - tx * 2, H - ty * 2
    bev = 14.0 if th.corner_treatment in ("gothic_bevel", "chamfer_tech", "cyber_cut") else 10.0

    layers: dict[str, Scene] = {}

    # 1. Track (recessed dark stone/iron trough)
    sc_track = make_scene(W, H, f"{kind}_track")
    g_trk = register_surface_gradient(sc_track, "trk", th.bg_deep, th.surface_dark, angle_deg=90.0)
    sc_track.get_layer("base").add_path(_bar_inner_poly(tx, ty, tw, th_h, bev), Style(fill=g_trk, stroke=DARK_INK, stroke_width=5.0))
    sc_track.get_layer("detail").add_line(tx + bev, ty + 5, tx + tw - bev, ty + 5, Style(stroke="#000000", stroke_width=6.0, stroke_opacity=0.65))
    layers["track"] = sc_track

    # 2. Main fill (100% full width for Unity Image.Type.Filled)
    sc_fill = make_scene(W, H, f"{kind}_fill")
    g_fill = sc_fill.add_gradient(
        linear_from_angle(
            "fl", 90.0,
            [
                GradientStop(0.0, mix_hex(spec["color_top"], "#FFFFFF", 0.35)),
                GradientStop(0.26, spec["color_top"]),
                GradientStop(0.74, spec["color_bot"]),
                GradientStop(1.0, mix_hex(spec["color_bot"], "#08060C", 0.45)),
            ],
        )
    )
    sc_fill.get_layer("base").add_path(_bar_inner_poly(tx + 4, ty + 4, tw - 8, th_h - 8, bev * 0.8), Style(fill=g_fill))
    # Controlled crisp top specular bevel line
    sc_fill.get_layer("highlight").add_line(tx + bev + 6, ty + 11, tx + tw - bev - 6, ty + 11, Style(stroke="#FFFFFF", stroke_width=4.0, stroke_opacity=0.55, stroke_linecap="round"))
    layers["fill"] = sc_fill

    # 3. Mask (pure white silhouette for Unity Mask)
    sc_mask = make_scene(W, H, f"{kind}_mask")
    sc_mask.get_layer("base").add_path(_bar_inner_poly(tx + 4, ty + 4, tw - 8, th_h - 8, bev * 0.8), Style(fill="#FFFFFF"))
    layers["mask"] = sc_mask

    # 4. Delayed damage fill
    if include_delayed:
        sc_dmg = make_scene(W, H, f"{kind}_delayed_damage")
        g_dmg = register_surface_gradient(sc_dmg, "dmg", "#FFF4CC", spec["damage"], angle_deg=90.0)
        sc_dmg.get_layer("base").add_path(_bar_inner_poly(tx + 4, ty + 4, tw - 8, th_h - 8, bev * 0.8), Style(fill=g_dmg))
        layers["delayed_damage"] = sc_dmg

    # 5. Left & Right decorative end caps (exported on their own square canvases so they NEVER stretch!)
    cap_sz = H
    for side in ("left_cap", "right_cap"):
        sc_cap = make_scene(cap_sz, cap_sz, f"{kind}_{side}")
        g_m = register_metal_gradient(sc_cap, f"cap_{side}", th.primary_metal, angle_deg=315.0, warm=True)
        cx = cap_sz * 0.5
        cy = cap_sz * 0.5
        sgn = 1.0 if side == "left_cap" else -1.0
        # Sculpted gothic/tactical armored finial cap
        pts = [
            (cx - sgn * 44, cy),
            (cx - sgn * 18, cy - 36),
            (cx + sgn * 28, cy - 42),
            (cx + sgn * 42, cy - 22),
            (cx + sgn * 42, cy + 22),
            (cx + sgn * 28, cy + 42),
            (cx - sgn * 18, cy + 36),
        ]
        sc_cap.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
        draw_faceted_gem(sc_cap, sc_cap.get_layer("highlight"), cx + sgn * 4, cy, 16, 16, spec["color_top"], f"{kind}_{side}_g", outline_w=3.0)
        layers[side] = sc_cap

    # 6. Decorative metallic frame (hollow outer bezel with 9-slice safe center)
    sc_frm = make_scene(W, H, f"{kind}_frame")
    g_fm = register_metal_gradient(sc_frm, "fm", th.primary_metal, angle_deg=315.0, warm=True)
    # Top and bottom sculpted rails
    sc_frm.get_layer("base").add_path(
        poly_cmds([(tx + 8, ty - 12), (tx + tw - 8, ty - 12), (tx + tw + 6, ty + 4), (tx - 6, ty + 4)]),
        Style(fill=g_fm, stroke=DARK_INK, stroke_width=4.5, stroke_linejoin="round"),
    )
    sc_frm.get_layer("base").add_path(
        poly_cmds([(tx - 6, ty + th_h - 4), (tx + tw + 6, ty + th_h - 4), (tx + tw - 8, ty + th_h + 12), (tx + 8, ty + th_h + 12)]),
        Style(fill=g_fm, stroke=DARK_INK, stroke_width=4.5, stroke_linejoin="round"),
    )
    # Top edge metallic highlight
    sc_frm.get_layer("highlight").add_line(tx + 18, ty - 8, tx + tw - 18, ty - 8, Style(stroke="#FFF4D2", stroke_width=2.5, stroke_opacity=0.80))
    layers["frame"] = sc_frm

    # 7. Optional segmentation ticks
    if include_segments and spec["segments"] > 1:
        sc_seg = make_scene(W, H, f"{kind}_segments")
        n = spec["segments"]
        for i in range(1, n):
            sx = tx + (tw * i / n)
            sc_seg.get_layer("detail").add_line(sx, ty + 6, sx, ty + th_h - 6, Style(stroke=DARK_INK, stroke_width=4.0, stroke_opacity=0.80))
            sc_seg.get_layer("highlight").add_line(sx + 2.5, ty + 8, sx + 2.5, ty + th_h - 8, Style(stroke=th.primary_metal, stroke_width=1.8, stroke_opacity=0.65))
        layers["segments"] = sc_seg

    # 8. Optional central status ornament (especially boss crown/crest)
    if include_ornament:
        sc_orn = make_scene(128, 128, f"{kind}_ornament")
        g_om = register_metal_gradient(sc_orn, "om", th.primary_metal, angle_deg=315.0, warm=True)
        pts = [(64, 14), (108, 48), (92, 108), (64, 118), (36, 108), (20, 48)]
        sc_orn.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_om, stroke=DARK_INK, stroke_width=5.5, stroke_linejoin="round"))
        draw_faceted_gem(sc_orn, sc_orn.get_layer("highlight"), 64, 64, 24, 28, spec["color_top"], f"{kind}_orn_g", outline_w=3.5)
        layers["ornament"] = sc_orn

    # 9. Optional subtle specular glow overlay
    if include_glow:
        sc_gl = make_scene(W, H, f"{kind}_glow")
        g_gl = sc_gl.add_gradient(linear_from_angle("gl", 90.0, [GradientStop(0.0, "#FFFFFF", 0.35), GradientStop(0.45, "#FFFFFF", 0.0), GradientStop(1.0, "#000000", 0.25)]))
        sc_gl.get_layer("base").add_path(_bar_inner_poly(tx + 4, ty + 4, tw - 8, th_h - 8, bev * 0.8), Style(fill=g_gl))
        layers["glow"] = sc_gl

    # 10. Composite preview (for visual QA contact sheets; shows 78% fill + delayed bar + caps + frame + ornament)
    sc_comp = make_scene(W, H, f"{kind}_composite_preview")
    g_trk_c = register_surface_gradient(sc_comp, "c_trk", th.bg_deep, th.surface_dark, angle_deg=90.0)
    g_fl_c = sc_comp.add_gradient(
        linear_from_angle(
            "c_fl", 90.0,
            [
                GradientStop(0.0, mix_hex(spec["color_top"], "#FFFFFF", 0.35)),
                GradientStop(0.28, spec["color_top"]),
                GradientStop(0.75, spec["color_bot"]),
                GradientStop(1.0, mix_hex(spec["color_bot"], "#08060C", 0.45)),
            ],
        )
    )
    g_fm_c = register_metal_gradient(sc_comp, "c_fm", th.primary_metal, angle_deg=315.0, warm=True)
    # Track
    sc_comp.get_layer("base").add_path(_bar_inner_poly(tx, ty, tw, th_h, bev), Style(fill=g_trk_c, stroke=DARK_INK, stroke_width=5.5))
    # Delayed damage sliver
    if include_delayed:
        dmg_w = (tw - 8) * min(0.95, preview_fill + 0.11)
        sc_comp.get_layer("base").add_rect(tx + 6, ty + 6, dmg_w, th_h - 12, Style(fill=spec["damage"], fill_opacity=0.85), rx=6)
    # Active fill
    fill_w = (tw - 8) * preview_fill
    sc_comp.get_layer("detail").add_rect(tx + 6, ty + 6, fill_w, th_h - 12, Style(fill=g_fl_c), rx=6)
    sc_comp.get_layer("detail").add_line(tx + 14, ty + 13, tx + fill_w - 4, ty + 13, Style(stroke="#FFFFFF", stroke_width=4.0, stroke_opacity=0.58, stroke_linecap="round"))
    # Segments
    if include_segments and spec["segments"] > 1:
        for i in range(1, spec["segments"]):
            sx = tx + (tw * i / spec["segments"])
            sc_comp.get_layer("detail").add_line(sx, ty + 6, sx, ty + th_h - 6, Style(stroke=DARK_INK, stroke_width=3.5, stroke_opacity=0.72))
    # Frame rails
    sc_comp.get_layer("detail").add_path(poly_cmds([(tx + 8, ty - 12), (tx + tw - 8, ty - 12), (tx + tw + 6, ty + 4), (tx - 6, ty + 4)]), Style(fill=g_fm_c, stroke=DARK_INK, stroke_width=4.5))
    sc_comp.get_layer("detail").add_path(poly_cmds([(tx - 6, ty + th_h - 4), (tx + tw + 6, ty + th_h - 4), (tx + tw - 8, ty + th_h + 12), (tx + 8, ty + th_h + 12)]), Style(fill=g_fm_c, stroke=DARK_INK, stroke_width=4.5))
    # End caps on left & right
    for cx_cap, sgn in [(tx - 12, 1.0), (tx + tw + 12, -1.0)]:
        cy = H * 0.5
        pts = [
            (cx_cap - sgn * 44, cy), (cx_cap - sgn * 16, cy - 34), (cx_cap + sgn * 24, cy - 38),
            (cx_cap + sgn * 36, cy - 18), (cx_cap + sgn * 36, cy + 18), (cx_cap + sgn * 24, cy + 38),
            (cx_cap - sgn * 16, cy + 34),
        ]
        sc_comp.get_layer("highlight").add_path(poly_cmds(pts), Style(fill=g_fm_c, stroke=DARK_INK, stroke_width=5.5, stroke_linejoin="round"))
        draw_faceted_gem(sc_comp, sc_comp.get_layer("highlight"), cx_cap + sgn * 2, cy, 14, 14, spec["color_top"], f"cc_{int(cx_cap)}", outline_w=2.8)
    # Boss crest ornament in center-top
    if is_boss and include_ornament:
        sc_comp.get_layer("highlight").add_path(poly_cmds([(W * 0.5, 10), (W * 0.5 + 34, 34), (W * 0.5 + 22, 54), (W * 0.5 - 22, 54), (W * 0.5 - 34, 34)]), Style(fill=g_fm_c, stroke=DARK_INK, stroke_width=4.5))
        draw_faceted_gem(sc_comp, sc_comp.get_layer("highlight"), W * 0.5, 36, 12, 12, spec["color_top"], "boss_cr", outline_w=2.2)

    layers["composite_preview"] = sc_comp
    return ModularBarBundle(
        bar_type=kind,
        orientation="horizontal",
        width=W,
        height=H,
        nine_slice_border=(96, 24, 96, 24),
        layers=layers,
    )


def _build_vertical_bar(kind: str, spec: dict[str, Any], th: GameTheme, *, preview_fill: float, include_delayed: bool, include_segments: bool) -> ModularBarBundle:
    W, H = 128, 512
    tx, ty, tw, th_h = 34.0, 64.0, 60.0, 384.0
    layers: dict[str, Scene] = {}

    sc_trk = make_scene(W, H, f"{kind}_v_track")
    sc_trk.get_layer("base").add_rect(tx, ty, tw, th_h, Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=5.5), rx=12)
    layers["track"] = sc_trk

    sc_fill = make_scene(W, H, f"{kind}_v_fill")
    g_fl = sc_fill.add_gradient(linear_from_angle("vfl", 0.0, [GradientStop(0.0, mix_hex(spec["color_top"], "#FFFFFF", 0.35)), GradientStop(0.4, spec["color_top"]), GradientStop(1.0, spec["color_bot"])]))
    sc_fill.get_layer("base").add_rect(tx + 5, ty + 5, tw - 10, th_h - 10, Style(fill=g_fl), rx=8)
    layers["fill"] = sc_fill

    sc_comp = make_scene(W, H, f"{kind}_v_composite_preview")
    g_m = register_metal_gradient(sc_comp, "vfm", th.primary_metal, angle_deg=315.0, warm=True)
    g_fl2 = sc_comp.add_gradient(linear_from_angle("vfl2", 0.0, [GradientStop(0.0, mix_hex(spec["color_top"], "#FFFFFF", 0.35)), GradientStop(0.4, spec["color_top"]), GradientStop(1.0, spec["color_bot"])]))
    sc_comp.get_layer("base").add_rect(tx - 8, ty - 28, tw + 16, th_h + 56, Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0), rx=18)
    sc_comp.get_layer("base").add_rect(tx, ty, tw, th_h, Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=4.5), rx=10)
    fh = (th_h - 10) * preview_fill
    sc_comp.get_layer("detail").add_rect(tx + 5, ty + th_h - 5 - fh, tw - 10, fh, Style(fill=g_fl2), rx=8)
    sc_comp.get_layer("highlight").add_line(tx + 14, ty + th_h - fh + 4, tx + 14, ty + th_h - 14, Style(stroke="#FFFFFF", stroke_width=4.0, stroke_opacity=0.55, stroke_linecap="round"))
    layers["composite_preview"] = sc_comp
    return ModularBarBundle(bar_type=kind, orientation="vertical", width=W, height=H, nine_slice_border=(24, 68, 24, 68), layers=layers)


def _build_circular_bar(kind: str, spec: dict[str, Any], th: GameTheme, *, preview_fill: float, include_ornament: bool) -> ModularBarBundle:
    W, H = 256, 256
    layers: dict[str, Scene] = {}

    sc_trk = make_scene(W, H, f"{kind}_c_track")
    sc_trk.get_layer("base").add_circle(128, 128, 92, Style(fill=None, stroke=th.bg_deep, stroke_width=28.0))
    layers["track"] = sc_trk

    sc_fill = make_scene(W, H, f"{kind}_c_fill")
    g_fl = sc_fill.add_gradient(RadialGradientDef("cfl", 0.4, 0.35, 0.65, stops=[GradientStop(0.0, mix_hex(spec["color_top"], "#FFFFFF", 0.35)), GradientStop(0.6, spec["color_top"]), GradientStop(1.0, spec["color_bot"])]))
    sc_fill.get_layer("base").add_circle(128, 128, 92, Style(fill=None, stroke=g_fl, stroke_width=22.0))
    layers["fill"] = sc_fill

    sc_frm = make_scene(W, H, f"{kind}_c_frame")
    g_m = register_metal_gradient(sc_frm, "cfm", th.primary_metal, angle_deg=315.0, warm=True)
    sc_frm.get_layer("base").add_circle(128, 128, 108, Style(fill=None, stroke=DARK_INK, stroke_width=14.0))
    sc_frm.get_layer("detail").add_circle(128, 128, 108, Style(fill=None, stroke=g_m, stroke_width=8.0))
    sc_frm.get_layer("detail").add_circle(128, 128, 76, Style(fill=None, stroke=g_m, stroke_width=6.0))
    layers["frame"] = sc_frm

    sc_comp = make_scene(W, H, f"{kind}_c_composite_preview")
    g_m2 = register_metal_gradient(sc_comp, "cfm2", th.primary_metal, angle_deg=315.0, warm=True)
    sc_comp.get_layer("base").add_circle(128, 128, 108, Style(fill=th.surface_dark, stroke=DARK_INK, stroke_width=10.0))
    sc_comp.get_layer("base").add_circle(128, 128, 92, Style(fill=None, stroke=th.bg_deep, stroke_width=26.0))
    # Arc fill representing preview_fill
    steps = 40
    arc_cmds = []
    for i in range(steps + 1):
        ang = math.radians(-90.0 + 360.0 * preview_fill * (i / steps))
        px, py = 128 + math.cos(ang) * 92, 128 + math.sin(ang) * 92
        arc_cmds.append(PathCmd("M" if i == 0 else "L", [px, py]))
    sc_comp.get_layer("detail").add_path(arc_cmds, Style(fill=None, stroke=spec["color_top"], stroke_width=20.0, stroke_linecap="round"))
    sc_comp.get_layer("highlight").add_circle(128, 128, 108, Style(fill=None, stroke=g_m2, stroke_width=7.5))
    sc_comp.get_layer("highlight").add_circle(128, 128, 74, Style(fill=th.surface_mid, stroke=g_m2, stroke_width=5.5))
    draw_faceted_gem(sc_comp, sc_comp.get_layer("highlight"), 128, 128, 22, 26, spec["color_top"], "circ_g", outline_w=3.0)
    layers["composite_preview"] = sc_comp
    return ModularBarBundle(bar_type=kind, orientation="circular", width=W, height=H, nine_slice_border=(0, 0, 0, 0), layers=layers)
