"""Upgraded V1.1 Premium Modular HUD Resource Bar Construction.

Preserves full modular layer separation (track, fill, mask, left_cap, right_cap,
frame, delayed_damage, segments, ornament, glow, composite_preview) and
nine-slice border compatibility while upgrading bars with:
- Architectural multi-tier sculpted end caps (forged finials, rivets, recessed gem housings)
- Layered beveled metallic rails with engraved filigree trim
- Deep recessed carved trough track with ambient occlusion
- Luminous multi-layer liquid/energy fill with subsurface glow & glass sheen
"""

from __future__ import annotations

from typing import Any

from engine.rendering_profiles import RenderingProfile
from engine.themes import GameTheme
from engine.v2_bridge import (
    GradientStop,
    Group,
    PathCmd,
    Scene,
    Style,
    derive_tone_ramp,
    linear_from_angle,
    mix_hex,
)
from generators.materials_art import (
    draw_ambient_occlusion,
    draw_crystal_gem_premium,
    draw_engraved_path,
    draw_localized_edge_highlight,
    draw_rivet,
    make_clipped_group,
    outline_style,
    register_rich_metal_gradient,
    register_rich_surface_gradient,
)
from generators.motifs import make_scene, poly_cmds


def _bar_trough_poly(x: float, y: float, w: float, h: float, bevel: float) -> list[PathCmd]:
    return poly_cmds([
        (x + bevel, y), (x + w - bevel, y), (x + w, y + h * 0.5),
        (x + w - bevel, y + h), (x + bevel, y + h), (x, y + h * 0.5),
    ])


def _draw_architectural_cap(
    sc: Scene,
    cx: float,
    cy: float,
    sgn: float,
    th: GameTheme,
    spec: dict[str, Any],
    prof: RenderingProfile,
    tag: str,
) -> None:
    """Draw a sculpted multi-layered architectural end cap finial (non-stretching)."""
    sh = sc.get_layer("shadow")
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")

    t_ramp = derive_tone_ramp(th.primary_metal, warm_light=True)
    g_m = register_rich_metal_gradient(sc, f"cap_m_{tag}", th.primary_metal, prof, angle_deg=315.0, warm=True)
    g_md = register_rich_metal_gradient(sc, f"cap_md_{tag}", t_ramp["shadow"], prof, angle_deg=135.0, warm=True)
    g_iron = register_rich_metal_gradient(sc, f"cap_ir_{tag}", th.secondary_metal, prof, angle_deg=315.0, warm=False)

    # Outer forged winged silhouette (gothic spear-tip vs tactical chamfer)
    if prof.hard_edge_factor > 0.5:
        outer = [
            (cx - sgn * 50, cy),
            (cx - sgn * 32, cy - 34),
            (cx + sgn * 36, cy - 44),
            (cx + sgn * 48, cy - 26),
            (cx + sgn * 48, cy + 26),
            (cx + sgn * 36, cy + 44),
            (cx - sgn * 32, cy + 34),
        ]
    else:
        outer = [
            (cx - sgn * 54, cy),
            (cx - sgn * 28, cy - 22),
            (cx - sgn * 16, cy - 42),
            (cx + sgn * 28, cy - 48),
            (cx + sgn * 46, cy - 30),
            (cx + sgn * 40, cy - 18),
            (cx + sgn * 46, cy),
            (cx + sgn * 40, cy + 18),
            (cx + sgn * 46, cy + 30),
            (cx + sgn * 28, cy + 48),
            (cx - sgn * 16, cy + 42),
            (cx - sgn * 28, cy + 22),
        ]
    inner_plate = [
        (cx - sgn * 36, cy),
        (cx - sgn * 12, cy - 28),
        (cx + sgn * 24, cy - 32),
        (cx + sgn * 34, cy - 16),
        (cx + sgn * 34, cy + 16),
        (cx + sgn * 24, cy + 32),
        (cx - sgn * 12, cy + 28),
    ]

    draw_ambient_occlusion(sh, poly_cmds(outer), prof, width=8.0)
    base.add_path(poly_cmds(outer), Style(fill=g_m, **outline_style(prof, th.primary_metal, 4.8, role="outer")))
    # Inner dark forged iron recessed socket plate
    detail.add_path(poly_cmds(inner_plate), Style(fill=g_iron, **outline_style(prof, th.secondary_metal, 3.0, role="inner")))
    draw_engraved_path(detail, poly_cmds(inner_plate), th.primary_metal, prof, width=1.6)

    # Secondary raised metallic bezel cradling the crystal
    bezel = [
        (cx - sgn * 18, cy),
        (cx + sgn * 4, cy - 22),
        (cx + sgn * 24, cy),
        (cx + sgn * 4, cy + 22),
    ]
    detail.add_path(poly_cmds(bezel), Style(fill=g_md, **outline_style(prof, th.primary_metal, 2.4, role="detail")))
    draw_crystal_gem_premium(sc, hi, cx + sgn * 4, cy, 15, 16, spec["color_top"], prof, f"capg_{tag}", cut="diamond", base_outline=2.4)

    # Architectural rivets on upper & lower cap wings
    draw_rivet(hi, cx + sgn * 22, cy - 36, 4.0, th.primary_metal, prof)
    draw_rivet(hi, cx + sgn * 22, cy + 36, 4.0, th.primary_metal, prof)
    draw_localized_edge_highlight(hi, [(cx - sgn * 46, cy - 2), (cx - sgn * 14, cy - 38), (cx + sgn * 26, cy - 44)], prof, color="#FFF7DB", width=2.4, opacity=0.82)


def build_horizontal_bar_premium(
    kind: str,
    spec: dict[str, Any],
    th: GameTheme,
    prof: RenderingProfile,
    *,
    preview_fill: float,
    include_delayed: bool,
    include_segments: bool,
    include_ornament: bool,
    include_glow: bool,
):
    from generators.bars import ModularBarBundle

    is_boss = (kind == "boss_health")
    W, H = (1024, 160) if is_boss else (768, 128)
    tx, ty = (92.0, 44.0) if is_boss else (76.0, 34.0)
    tw, th_h = W - tx * 2, H - ty * 2
    bev = 14.0

    layers: dict[str, Scene] = {}
    t_ramp = derive_tone_ramp(th.primary_metal, warm_light=True)

    # 1. Track (deep recessed carved obsidian/iron trough)
    sc_track = make_scene(W, H, f"{kind}_track")
    g_trk = register_rich_surface_gradient(sc_track, "ptrk", th.bg_deep, prof, angle_deg=90.0)
    trough_cmds = _bar_trough_poly(tx, ty, tw, th_h, bev)
    sc_track.get_layer("base").add_path(trough_cmds, Style(fill=g_trk, **outline_style(prof, th.surface_dark, 4.2, role="outer")))
    trk_clip = make_clipped_group(sc_track, sc_track.get_layer("detail"), "clip_ptrk", trough_cmds)
    # Recessed top AO cast by upper metallic rail
    trk_clip.add_rect(tx, ty, tw, 12, Style(fill="#030206", fill_opacity=0.72))
    trk_clip.add_line(tx + bev, ty + th_h - 3, tx + tw - bev, ty + th_h - 3, Style(stroke=th.surface_light, stroke_width=2.0, stroke_opacity=0.45))
    layers["track"] = sc_track

    # 2. Main Fill (multi-layer luminous subsurface liquid/energy fill)
    sc_fill = make_scene(W, H, f"{kind}_fill")
    g_fill = sc_fill.add_gradient(
        linear_from_angle(
            "pfl", 90.0,
            [
                GradientStop(0.00, mix_hex(spec["color_top"], "#FFF4DC", 0.48)),
                GradientStop(0.18, spec["color_top"]),
                GradientStop(0.55, mix_hex(spec["color_top"], spec["color_bot"], 0.42)),
                GradientStop(0.84, spec["color_bot"]),
                GradientStop(1.00, mix_hex(spec["color_bot"], "#09040A", 0.55)),
            ],
        )
    )
    fill_cmds = _bar_trough_poly(tx + 4, ty + 4, tw - 8, th_h - 8, bev * 0.8)
    sc_fill.get_layer("base").add_path(fill_cmds, Style(fill=g_fill))
    fl_clip = make_clipped_group(sc_fill, sc_fill.get_layer("detail"), "clip_pfl", fill_cmds)
    # Internal diagonal energy/liquid shimmer bands
    for sx in range(int(tx + 24), int(tx + tw), 72):
        fl_clip.add_path(
            poly_cmds([(sx, ty), (sx + 28, ty), (sx + 10, ty + th_h), (sx - 18, ty + th_h)]),
            Style(fill="#FFFFFF", fill_opacity=0.07),
        )
    # Glass-tube top specular ribbon & lower rim bounce
    sc_fill.get_layer("highlight").add_line(tx + bev + 8, ty + 11, tx + tw - bev - 8, ty + 11, Style(stroke="#FFFFFF", stroke_width=3.6, stroke_opacity=0.68, stroke_linecap="round"))
    sc_fill.get_layer("highlight").add_line(tx + bev + 12, ty + th_h - 9, tx + tw - bev - 12, ty + th_h - 9, Style(stroke=mix_hex(spec["color_top"], "#FFF2CC", 0.45), stroke_width=2.0, stroke_opacity=0.45, stroke_linecap="round"))
    layers["fill"] = sc_fill

    # 3. Mask (pure white alpha silhouette)
    sc_mask = make_scene(W, H, f"{kind}_mask")
    sc_mask.get_layer("base").add_path(fill_cmds, Style(fill="#FFFFFF"))
    layers["mask"] = sc_mask

    # 4. Delayed Damage Fill
    if include_delayed:
        sc_dmg = make_scene(W, H, f"{kind}_delayed_damage")
        g_dmg = register_rich_surface_gradient(sc_dmg, "pdmg", spec["damage"], prof, angle_deg=90.0, warm=True)
        sc_dmg.get_layer("base").add_path(fill_cmds, Style(fill=g_dmg))
        layers["delayed_damage"] = sc_dmg

    # 5. Architectural Left & Right End Caps (separate non-stretching canvases)
    cap_sz = H
    for side in ("left_cap", "right_cap"):
        sc_cap = make_scene(cap_sz, cap_sz, f"{kind}_{side}")
        sgn = 1.0 if side == "left_cap" else -1.0
        _draw_architectural_cap(sc_cap, cap_sz * 0.5, cap_sz * 0.5, sgn, th, spec, prof, side)
        layers[side] = sc_cap

    # 6. Layered Beveled Metallic Frame Rails with Engraved Filigree
    sc_frm = make_scene(W, H, f"{kind}_frame")
    g_fm = register_rich_metal_gradient(sc_frm, "pfm", th.primary_metal, prof, angle_deg=315.0, warm=True)
    g_fmd = register_rich_metal_gradient(sc_frm, "pfmd", t_ramp["shadow"], prof, angle_deg=135.0, warm=True)

    top_rail = poly_cmds([(tx + 6, ty - 16), (tx + tw - 6, ty - 16), (tx + tw + 10, ty + 4), (tx - 10, ty + 4)])
    bot_rail = poly_cmds([(tx - 10, ty + th_h - 4), (tx + tw + 10, ty + th_h - 4), (tx + tw - 6, ty + th_h + 16), (tx + 6, ty + th_h + 16)])
    sc_frm.get_layer("base").add_path(top_rail, Style(fill=g_fm, **outline_style(prof, th.primary_metal, 3.8, role="outer")))
    sc_frm.get_layer("base").add_path(bot_rail, Style(fill=g_fmd, **outline_style(prof, th.primary_metal, 3.8, role="outer")))
    # Inner dark iron trim strip + engraved filigree groove along rails
    sc_frm.get_layer("detail").add_rect(tx + 12, ty - 4, tw - 24, 6, Style(fill=th.bg_deep, fill_opacity=0.65))
    sc_frm.get_layer("detail").add_rect(tx + 12, ty + th_h - 2, tw - 24, 6, Style(fill=th.bg_deep, fill_opacity=0.65))
    draw_engraved_path(sc_frm.get_layer("detail"), poly_cmds([(tx + 24, ty - 10), (tx + tw - 24, ty - 10)], closed=False), th.primary_metal, prof, width=1.8)
    draw_engraved_path(sc_frm.get_layer("detail"), poly_cmds([(tx + 24, ty + th_h + 10), (tx + tw - 24, ty + th_h + 10)], closed=False), th.primary_metal, prof, width=1.8)
    # Center top/bottom bracket clasps
    for mx in (W * 0.25, W * 0.5, W * 0.75):
        sc_frm.get_layer("highlight").add_path(poly_cmds([(mx - 12, ty - 18), (mx + 12, ty - 18), (mx + 8, ty + 6), (mx - 8, ty + 6)]), Style(fill=g_fm, **outline_style(prof, th.primary_metal, 2.4, role="detail")))
        draw_rivet(sc_frm.get_layer("highlight"), mx, ty - 8, 3.0, th.primary_metal, prof)
    draw_localized_edge_highlight(sc_frm.get_layer("highlight"), [(tx + 12, ty - 14), (tx + tw - 12, ty - 14)], prof, color="#FFF7DB", width=2.4, opacity=0.88)
    layers["frame"] = sc_frm

    # 7. Segments
    if include_segments and spec["segments"] > 1:
        sc_seg = make_scene(W, H, f"{kind}_segments")
        n = spec["segments"]
        for i in range(1, n):
            sx = tx + (tw * i / n)
            sc_seg.get_layer("detail").add_line(sx, ty + 5, sx, ty + th_h - 5, Style(stroke="#08050C", stroke_width=3.6, stroke_opacity=0.78))
            sc_seg.get_layer("highlight").add_line(sx + 2.2, ty + 7, sx + 2.2, ty + th_h - 7, Style(stroke=t_ramp["highlight"], stroke_width=1.6, stroke_opacity=0.68))
        layers["segments"] = sc_seg

    # 8. Separate Architectural Crest Ornament
    if include_ornament:
        sc_orn = make_scene(128, 128, f"{kind}_ornament")
        g_om = register_rich_metal_gradient(sc_orn, "pom", th.primary_metal, prof, angle_deg=315.0, warm=True)
        crest = [(64, 10), (96, 32), (114, 56), (94, 106), (64, 120), (34, 106), (14, 56), (32, 32)]
        sc_orn.get_layer("base").add_path(poly_cmds(crest), Style(fill=g_om, **outline_style(prof, th.primary_metal, 4.2, role="outer")))
        draw_engraved_path(sc_orn.get_layer("detail"), poly_cmds([(64, 22), (98, 56), (64, 106), (30, 56)]), th.primary_metal, prof, width=1.8)
        draw_crystal_gem_premium(sc_orn, sc_orn.get_layer("highlight"), 64, 62, 22, 26, spec["color_top"], prof, f"{kind}_orn_g", cut="hex", base_outline=2.8)
        layers["ornament"] = sc_orn

    # 9. Specular Glow Overlay
    if include_glow:
        sc_gl = make_scene(W, H, f"{kind}_glow")
        g_gl = sc_gl.add_gradient(linear_from_angle("pgl", 90.0, [GradientStop(0.0, "#FFFFFF", 0.32), GradientStop(0.42, "#FFFFFF", 0.0), GradientStop(1.0, "#000000", 0.28)]))
        sc_gl.get_layer("base").add_path(fill_cmds, Style(fill=g_gl))
        layers["glow"] = sc_gl

    # 10. Assembled Composite Preview (for visual QA)
    sc_comp = make_scene(W, H, f"{kind}_composite_preview")
    g_trk_c = register_rich_surface_gradient(sc_comp, "pc_trk", th.bg_deep, prof, angle_deg=90.0)
    g_fl_c = sc_comp.add_gradient(
        linear_from_angle(
            "pc_fl", 90.0,
            [
                GradientStop(0.00, mix_hex(spec["color_top"], "#FFF4DC", 0.48)),
                GradientStop(0.20, spec["color_top"]),
                GradientStop(0.58, mix_hex(spec["color_top"], spec["color_bot"], 0.45)),
                GradientStop(0.86, spec["color_bot"]),
                GradientStop(1.00, mix_hex(spec["color_bot"], "#09040A", 0.55)),
            ],
        )
    )
    g_fm_c = register_rich_metal_gradient(sc_comp, "pc_fm", th.primary_metal, prof, angle_deg=315.0, warm=True)
    g_fmd_c = register_rich_metal_gradient(sc_comp, "pc_fmd", t_ramp["shadow"], prof, angle_deg=135.0, warm=True)

    # Track
    draw_ambient_occlusion(sc_comp.get_layer("shadow"), trough_cmds, prof, width=10.0)
    sc_comp.get_layer("base").add_path(trough_cmds, Style(fill=g_trk_c, **outline_style(prof, th.surface_dark, 4.4, role="outer")))
    # Delayed damage bar
    if include_delayed:
        dmg_w = (tw - 8) * min(0.95, preview_fill + 0.11)
        sc_comp.get_layer("base").add_rect(tx + 6, ty + 6, dmg_w, th_h - 12, Style(fill=spec["damage"], fill_opacity=0.88), rx=6)
    # Active fill + glowing meniscus edge
    fill_w = (tw - 8) * preview_fill
    sc_comp.get_layer("detail").add_rect(tx + 6, ty + 6, fill_w, th_h - 12, Style(fill=g_fl_c), rx=6)
    sc_comp.get_layer("detail").add_line(tx + 14, ty + 13, tx + fill_w - 2, ty + 13, Style(stroke="#FFFFFF", stroke_width=3.6, stroke_opacity=0.68, stroke_linecap="round"))
    sc_comp.get_layer("detail").add_line(tx + 6 + fill_w, ty + 7, tx + 6 + fill_w, ty + th_h - 7, Style(stroke="#FFF6E0", stroke_width=3.5, stroke_opacity=0.90))
    # Segments
    if include_segments and spec["segments"] > 1:
        for i in range(1, spec["segments"]):
            sx = tx + (tw * i / spec["segments"])
            sc_comp.get_layer("detail").add_line(sx, ty + 6, sx, ty + th_h - 6, Style(stroke="#08050C", stroke_width=3.2, stroke_opacity=0.72))
            sc_comp.get_layer("detail").add_line(sx + 2.0, ty + 8, sx + 2.0, ty + th_h - 8, Style(stroke=t_ramp["highlight"], stroke_width=1.4, stroke_opacity=0.55))
    # Layered metallic frame rails + center clasps
    sc_comp.get_layer("detail").add_path(top_rail, Style(fill=g_fm_c, **outline_style(prof, th.primary_metal, 3.8, role="outer")))
    sc_comp.get_layer("detail").add_path(bot_rail, Style(fill=g_fmd_c, **outline_style(prof, th.primary_metal, 3.8, role="outer")))
    draw_engraved_path(sc_comp.get_layer("detail"), poly_cmds([(tx + 24, ty - 10), (tx + tw - 24, ty - 10)], closed=False), th.primary_metal, prof, width=1.8)
    draw_engraved_path(sc_comp.get_layer("detail"), poly_cmds([(tx + 24, ty + th_h + 10), (tx + tw - 24, ty + th_h + 10)], closed=False), th.primary_metal, prof, width=1.8)
    for mx in (W * 0.25, W * 0.5, W * 0.75):
        sc_comp.get_layer("highlight").add_path(poly_cmds([(mx - 12, ty - 18), (mx + 12, ty - 18), (mx + 8, ty + 6), (mx - 8, ty + 6)]), Style(fill=g_fm_c, **outline_style(prof, th.primary_metal, 2.4, role="detail")))
        draw_rivet(sc_comp.get_layer("highlight"), mx, ty - 8, 3.0, th.primary_metal, prof)
    draw_localized_edge_highlight(sc_comp.get_layer("highlight"), [(tx + 12, ty - 14), (tx + tw - 12, ty - 14)], prof, color="#FFF7DB", width=2.4, opacity=0.88)

    # Architectural end caps mounted cleanly at both ends
    _draw_architectural_cap(sc_comp, tx - 10, H * 0.5, 1.0, th, spec, prof, "cl")
    _draw_architectural_cap(sc_comp, tx + tw + 10, H * 0.5, -1.0, th, spec, prof, "cr")

    layers["composite_preview"] = sc_comp
    return ModularBarBundle(
        bar_type=kind,
        orientation="horizontal",
        width=W,
        height=H,
        nine_slice_border=(96, 24, 96, 24),
        layers=layers,
    )
