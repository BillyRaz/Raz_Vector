"""Upgraded V1.1 Premium UI Component Construction (Profile-Aware).

Eliminates generic rounded rectangles by constructing:
- Distinct architectural silhouettes (gothic stepped crests, forged winged buttons,
  machined tactical plates, ornate filigree panels)
- Multi-tier layered metallic trim & recessed inner surfaces
- Engraved ornamental borders & carved material-specific surface shading
- Decorative corner hardware with domed rivets & recessed gems
- Clear visual interaction states (normal, hover, pressed, selected, disabled, focused)
- Strict 9-slice border preservation & ZERO baked text
"""

from __future__ import annotations

from engine.rendering_profiles import RenderingProfile
from engine.themes import GameTheme
from engine.v2_bridge import (
    GradientStop,
    Group,
    PathCmd,
    RadialGradientDef,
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
    draw_painterly_glaze,
    draw_rivet,
    make_clipped_group,
    outline_style,
    register_rich_metal_gradient,
    register_rich_surface_gradient,
)
from generators.motifs import poly_cmds


def _architectural_button_poly(x: float, y: float, w: float, h: float, prof: RenderingProfile, inset: float = 0.0) -> list[PathCmd]:
    """Distinct sculpted architectural button silhouette (NOT a plain rounded rectangle)."""
    x0, y0 = x + inset, y + inset
    x1, y1 = x + w - inset, y + h - inset
    pw, ph = max(16.0, x1 - x0), max(16.0, y1 - y0)
    cy = (y0 + y1) * 0.5

    if prof.hard_edge_factor > 0.5:
        # Tactical precision: sharp asymmetric armored chamfer
        c = min(22.0, ph * 0.30, pw * 0.10)
        return poly_cmds([
            (x0 + c, y0), (x1 - c * 0.5, y0),
            (x1, y0 + c * 0.5), (x1, y1 - c),
            (x1 - c, y1), (x0 + c * 0.5, y1),
            (x0, y1 - c * 0.5), (x0, y0 + c),
        ])

    # Gothic / Premium Painted / Anime Fantasy: pointed winged architectural plaque
    pt = min(24.0, ph * 0.24, pw * 0.08)
    step = pt * 0.55
    return poly_cmds([
        (x0 + pt + step, y0),
        (x1 - pt - step, y0),
        (x1 - pt, y0 + step * 0.6),
        (x1 - step * 0.5, y0 + pt * 0.8),
        (x1, cy),
        (x1 - step * 0.5, y1 - pt * 0.8),
        (x1 - pt, y1 - step * 0.6),
        (x1 - pt - step, y1),
        (x0 + pt + step, y1),
        (x0 + pt, y1 - step * 0.6),
        (x0 + step * 0.5, y1 - pt * 0.8),
        (x0, cy),
        (x0 + step * 0.5, y0 + pt * 0.8),
        (x0 + pt, y0 + step * 0.6),
    ])


def _architectural_panel_poly(x: float, y: float, w: float, h: float, prof: RenderingProfile, inset: float = 0.0) -> list[PathCmd]:
    """Sculpted stepped gothic/tactical panel silhouette keeping center strictly 9-slice clean."""
    x0, y0 = x + inset, y + inset
    x1, y1 = x + w - inset, y + h - inset
    c1 = min(28.0, (x1 - x0) * 0.10, (y1 - y0) * 0.10)
    c2 = c1 * 0.45
    if prof.hard_edge_factor > 0.5:
        return poly_cmds([
            (x0 + c1, y0), (x1 - c1, y0),
            (x1, y0 + c1), (x1, y1 - c1),
            (x1 - c1, y1), (x0 + c1, y1),
            (x0, y1 - c1), (x0, y0 + c1),
        ])
    # Double-stepped gothic architectural bevel corners
    return poly_cmds([
        (x0 + c1, y0), (x1 - c1, y0),
        (x1 - c1, y0 + c2), (x1 - c2, y0 + c2), (x1 - c2, y0 + c1), (x1, y0 + c1),
        (x1, y1 - c1), (x1 - c2, y1 - c1), (x1 - c2, y1 - c2), (x1 - c1, y1 - c2),
        (x1 - c1, y1), (x0 + c1, y1),
        (x0 + c1, y1 - c2), (x0 + c2, y1 - c2), (x0 + c2, y1 - c1), (x0, y1 - c1),
        (x0, y0 + c1), (x0 + c2, y0 + c1), (x0 + c2, y0 + c2), (x0 + c1, y0 + c2),
    ])


def draw_button_premium(
    sc: Scene,
    W: int,
    H: int,
    th: GameTheme,
    st_cols: dict[str, str],
    prof: RenderingProfile,
    *,
    kind: str,
    state: str,
    variant_accent: str | None,
) -> None:
    """Premium architectural game button with multi-tier trim, engraved border, recessed face & side hardware."""
    sh = sc.get_layer("shadow")
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")

    pad = 14.0
    is_primary = kind in ("primary_button", "menu_button")
    accent_base = variant_accent or th.accent
    if is_primary and state != "disabled":
        top_c = mix_hex(accent_base, "#FFE6C8", 0.16)
        bot_c = mix_hex(accent_base, "#08040B", 0.56)
    else:
        top_c = st_cols["surface_top"]
        bot_c = st_cols["surface_bot"]

    if state == "hover":
        top_c = mix_hex(top_c, "#FFFFFF", 0.22)
        bot_c = mix_hex(bot_c, accent_base, 0.18)
    elif state == "pressed":
        top_c = mix_hex(bot_c, "#050308", 0.35)
        bot_c = mix_hex(top_c, "#1A1218", 0.20)
    elif state == "selected":
        top_c = mix_hex(top_c, th.accent_glow, 0.20)

    bdr_hex = st_cols["border"]
    b_ramp = derive_tone_ramp(bdr_hex, warm_light=(th.primary_material in ("gold", "copper")))
    g_outer_m = register_rich_metal_gradient(sc, "pbtn_om", bdr_hex, prof, angle_deg=315.0, warm=(th.primary_material in ("gold", "copper")))
    g_inner_m = register_rich_metal_gradient(sc, "pbtn_im", b_ramp["shadow"], prof, angle_deg=135.0, warm=(th.primary_material in ("gold", "copper")))
    g_surf = sc.add_gradient(
        linear_from_angle(
            "pbtn_sf", 90.0,
            [
                GradientStop(0.0, top_c),
                GradientStop(0.48, mix_hex(top_c, bot_c, 0.45)),
                GradientStop(1.0, bot_c),
            ],
        )
    )

    outer = _architectural_button_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=0.0)
    mid_bevel = _architectural_button_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=8.0)
    inner = _architectural_button_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=14.0)

    # 1. Outer forged metallic frame + contact AO
    draw_ambient_occlusion(sh, outer, prof, width=10.0)
    base.add_path(outer, Style(fill=g_outer_m, **outline_style(prof, bdr_hex, 4.8, role="outer")))
    # Mid beveled bronze/iron step
    base.add_path(mid_bevel, Style(fill=g_inner_m, **outline_style(prof, bdr_hex, 2.4, role="inner")))
    # Recessed inner button surface
    base.add_path(inner, Style(fill=g_surf, **outline_style(prof, bdr_hex, 2.2, role="inner")))

    # 2. Clipped interior surface shading (material sheen, recessed AO, painterly glaze, engraved hairline)
    sf_clip = make_clipped_group(sc, detail, "clip_pbtn_sf", inner)
    draw_painterly_glaze(sc, sf_clip, W * 0.5, H * 0.46, W * 0.42, H * 0.42, "#FFF2D6", "#08040B", prof, "pbtn_gl")
    # Pressed vs raised top/bottom bevel shadow
    if state == "pressed":
        sf_clip.add_rect(pad, pad + 12, W - pad * 2, 16, Style(fill="#040208", fill_opacity=0.68))
    else:
        sf_clip.add_rect(pad, pad + 12, W - pad * 2, 10, Style(fill="#FFFFFF", fill_opacity=0.14 * float(st_cols["rim_opacity"])))
        sf_clip.add_rect(pad, H - pad - 24, W - pad * 2, 12, Style(fill="#040208", fill_opacity=0.45))

    # Engraved inner border line inside button face (cleanly clear of center text zone)
    engr_inner = _architectural_button_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=21.0)
    draw_engraved_path(sf_clip, engr_inner, bdr_hex, prof, width=1.8, opacity_scale=0.90)

    # 3. Architectural Side End Hardware (strictly inside left/right 9-slice margins so center scales cleanly!)
    if W >= 300:
        cy = H * 0.5
        for side_x, sgn in [(pad + 26, 1.0), (W - pad - 26, -1.0)]:
            # Forged clasp wing bracket
            bracket = poly_cmds([
                (side_x - sgn * 18, cy),
                (side_x - sgn * 2, cy - 26),
                (side_x + sgn * 14, cy - 16),
                (side_x + sgn * 6, cy),
                (side_x + sgn * 14, cy + 16),
                (side_x - sgn * 2, cy + 26),
            ])
            detail.add_path(bracket, Style(fill=g_outer_m, **outline_style(prof, bdr_hex, 2.6, role="detail")))
            if state != "disabled":
                gem_c = th.accent_glow if state in ("hover", "selected", "focused") else (variant_accent or th.accent)
                draw_crystal_gem_premium(sc, hi, side_x - sgn * 2, cy, 9, 11, gem_c, prof, f"btng_{int(side_x)}", cut="diamond", base_outline=2.0)
            else:
                draw_rivet(hi, side_x - sgn * 2, cy, 5.5, bdr_hex, prof)
        # Top/bottom subtle center crest ticks (for menu_button)
        if kind == "menu_button":
            for ty_pos, sgn_y in [(pad + 4, 1.0), (H - pad - 4, -1.0)]:
                crest = poly_cmds([(W * 0.5 - 24, ty_pos), (W * 0.5, ty_pos - sgn_y * 8), (W * 0.5 + 24, ty_pos), (W * 0.5, ty_pos + sgn_y * 6)])
                hi.add_path(crest, Style(fill=g_outer_m, **outline_style(prof, bdr_hex, 2.2, role="detail")))

    # 4. Top-edge directional catch-light & state-specific rim glow
    rim_op = float(st_cols["rim_opacity"])
    draw_localized_edge_highlight(hi, [(pad + 38, pad + 3), (W - pad - 38, pad + 3)], prof, color="#FFF7DB", width=2.6, opacity=0.82 * rim_op)
    if state in ("hover", "selected", "focused"):
        glow_c = th.accent_glow if state != "hover" else mix_hex(bdr_hex, "#FFFFFF", 0.55)
        hi.add_path(
            _architectural_button_poly(pad - 4, pad - 4, W - (pad - 4) * 2, H - (pad - 4) * 2, prof, inset=0.0),
            Style(fill=None, stroke=glow_c, stroke_width=3.2, stroke_opacity=0.85),
        )


def draw_panel_premium(
    sc: Scene,
    W: int,
    H: int,
    th: GameTheme,
    prof: RenderingProfile,
    *,
    kind: str,
) -> None:
    """Premium architectural Inventory / Dialog Panel with layered metallic trim, engraved border, recessed carved surface & corner hardware."""
    sh = sc.get_layer("shadow")
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")

    pad = 18.0
    m_ramp = derive_tone_ramp(th.primary_metal, warm_light=(th.primary_material in ("gold", "copper")))
    g_m = register_rich_metal_gradient(sc, "ppnl_m", th.primary_metal, prof, angle_deg=315.0, warm=(th.primary_material in ("gold", "copper")))
    g_md = register_rich_metal_gradient(sc, "ppnl_md", m_ramp["shadow"], prof, angle_deg=135.0, warm=(th.primary_material in ("gold", "copper")))
    g_iron = register_rich_metal_gradient(sc, "ppnl_ir", th.secondary_metal, prof, angle_deg=315.0, warm=False)
    g_surf = register_rich_surface_gradient(sc, "ppnl_sf", th.surface_mid, prof, angle_deg=135.0, warm=False)

    outer = _architectural_panel_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=0.0)
    bevel_step = _architectural_panel_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=10.0)
    inner = _architectural_panel_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=18.0)
    engr_border = _architectural_panel_poly(pad, pad, W - pad * 2, H - pad * 2, prof, inset=28.0)

    # 1. Outer forged metallic frame + AO
    draw_ambient_occlusion(sh, outer, prof, width=12.0)
    base.add_path(outer, Style(fill=g_m, **outline_style(prof, th.primary_metal, 5.2, role="outer")))
    # Inner stepped forged bronze/iron lip
    base.add_path(bevel_step, Style(fill=g_md, **outline_style(prof, th.primary_metal, 2.6, role="inner")))
    # Recessed interior panel surface
    if kind == "menu_frame":
        base.add_path(inner, Style(fill=th.bg_deep, fill_opacity=0.88, **outline_style(prof, th.primary_metal, 2.8, role="inner")))
    else:
        base.add_path(inner, Style(fill=g_surf, **outline_style(prof, th.surface_dark, 2.8, role="inner")))

    # 2. Clipped interior recessed surface: carved stone / subtle vignette / inner AO / engraved double-line border
    sf_clip = make_clipped_group(sc, detail, "clip_ppnl_sf", inner)
    # Subtle radial center focal lift so inventory slots pop cleanly on top
    g_vig = sc.add_gradient(
        RadialGradientDef(
            "ppnl_vg", 0.5, 0.45, 0.62,
            stops=[
                GradientStop(0.0, th.surface_light, 0.35),
                GradientStop(0.7, th.surface_mid, 0.08),
                GradientStop(1.0, th.bg_deep, 0.55),
            ],
        )
    )
    sf_clip.add_rect(pad, pad, W - pad * 2, H - pad * 2, Style(fill=g_vig))
    # Subtle architectural carved panel grooves (strictly clean, low contrast so foreground content stays legible)
    if prof.micro_texture > 0.2:
        for gy in range(int(pad + 64), int(H - pad - 48), 56):
            sf_clip.add_line(pad + 36, gy, W - pad - 36, gy, Style(stroke=th.bg_deep, stroke_width=1.4, stroke_opacity=0.22))
            sf_clip.add_line(pad + 36, gy + 1.8, W - pad - 36, gy + 1.8, Style(stroke=th.surface_light, stroke_width=1.0, stroke_opacity=0.14))
    # Deep ambient occlusion under the metallic frame lip
    draw_ambient_occlusion(sf_clip, inner, prof, width=18.0)
    # Engraved ornamental inner hairline border
    draw_engraved_path(sf_clip, engr_border, th.primary_metal, prof, width=2.0, opacity_scale=0.95)

    # 3. Engraved outer rail filigree along all 4 straight edges (9-slice safe!)
    draw_engraved_path(detail, poly_cmds([(pad + 62, pad + 5), (W - pad - 62, pad + 5)], closed=False), th.primary_metal, prof, width=1.6)
    draw_engraved_path(detail, poly_cmds([(pad + 62, H - pad - 5), (W - pad - 62, H - pad - 5)], closed=False), th.primary_metal, prof, width=1.6)
    draw_engraved_path(detail, poly_cmds([(pad + 5, pad + 62), (pad + 5, H - pad - 62)], closed=False), th.primary_metal, prof, width=1.6)
    draw_engraved_path(detail, poly_cmds([(W - pad - 5, pad + 62), (W - pad - 5, H - pad - 62)], closed=False), th.primary_metal, prof, width=1.6)

    # 4. Sculpted Architectural Corner Hardware (strictly inside 72px 9-slice corner zones!)
    corners = [
        (pad + 2, pad + 2, 1.0, 1.0),
        (W - pad - 2, pad + 2, -1.0, 1.0),
        (pad + 2, H - pad - 2, 1.0, -1.0),
        (W - pad - 2, H - pad - 2, -1.0, -1.0),
    ]
    sz = 46.0
    for idx, (cx, cy, sx, sy) in enumerate(corners):
        # Layered forged corner bracket
        bracket = poly_cmds([
            (cx + sx * 2, cy + sy * 2),
            (cx + sx * (sz + 6), cy + sy * 2),
            (cx + sx * (sz - 4), cy + sy * 16),
            (cx + sx * 24, cy + sy * 16),
            (cx + sx * 16, cy + sy * 24),
            (cx + sx * 16, cy + sy * (sz - 4)),
            (cx + sx * 2, cy + sy * (sz + 6)),
        ])
        draw_ambient_occlusion(detail, bracket, prof, width=6.0)
        detail.add_path(bracket, Style(fill=g_m, **outline_style(prof, th.primary_metal, 3.0, role="inner")))
        # Secondary forged iron inlay triangle
        inlay = poly_cmds([
            (cx + sx * 8, cy + sy * 8),
            (cx + sx * 30, cy + sy * 8),
            (cx + sx * 8, cy + sy * 30),
        ])
        detail.add_path(inlay, Style(fill=g_iron, **outline_style(prof, th.secondary_metal, 2.0, role="detail")))
        # Corner rivets + miniature faceted corner gem
        draw_rivet(hi, cx + sx * (sz - 8), cy + sy * 9, 3.6, th.primary_metal, prof)
        draw_rivet(hi, cx + sx * 9, cy + sy * (sz - 8), 3.6, th.primary_metal, prof)
        draw_crystal_gem_premium(sc, hi, cx + sx * 16, cy + sy * 16, 7.5, 7.5, th.accent, prof, f"pnlg_{idx}", cut="diamond", base_outline=1.8)

    # Top-left directional grazing specular on panel outer frame
    draw_localized_edge_highlight(hi, [(pad + 48, pad + 2), (W - pad - 48, pad + 2)], prof, color="#FFF7DB", width=2.6, opacity=0.86)
    draw_localized_edge_highlight(hi, [(pad + 2, pad + 48), (pad + 2, H - pad - 48)], prof, color="#FFF7DB", width=2.2, opacity=0.68)


def draw_decorative_corner_premium(sc: Scene, W: int, H: int, th: GameTheme, prof: RenderingProfile) -> None:
    """Separate reusable architectural corner ornament sprite."""
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")
    g_m = register_rich_metal_gradient(sc, "pdc_m", th.primary_metal, prof, angle_deg=315.0, warm=True)
    g_ir = register_rich_metal_gradient(sc, "pdc_ir", th.secondary_metal, prof, angle_deg=135.0, warm=False)
    pts = [(16, 16), (176, 16), (154, 48), (74, 48), (48, 74), (48, 154), (16, 176)]
    base.add_path(poly_cmds(pts), Style(fill=g_m, **outline_style(prof, th.primary_metal, 4.4, role="outer")))
    detail.add_path(poly_cmds([(28, 28), (118, 28), (28, 118)]), Style(fill=g_ir, **outline_style(prof, th.secondary_metal, 2.6, role="inner")))
    draw_engraved_path(detail, poly_cmds([(38, 38), (144, 32)], closed=False), th.primary_metal, prof, width=2.0)
    draw_engraved_path(detail, poly_cmds([(38, 38), (32, 144)], closed=False), th.primary_metal, prof, width=2.0)
    draw_crystal_gem_premium(sc, hi, 48, 48, 18, 18, th.accent, prof, "pdc_g", cut="oct", base_outline=2.6)
    draw_rivet(hi, 146, 32, 6.0, th.primary_metal, prof)
    draw_rivet(hi, 32, 146, 6.0, th.primary_metal, prof)
