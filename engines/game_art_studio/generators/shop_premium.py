"""Upgraded V1.1 Premium Shop, Currency & Treasure Chest Construction.

Features:
- Embossed multi-layer coins with milled edges, cast AO between stacks, warm bounce, and controlled glints.
- True three-quarter perspective treasure chests with wood plank construction, grain,
  hammered metal reinforcement straps, rivets, visible hinges, lock escutcheon mechanism,
  and overflowing faceted gems & gold coins.
"""

from __future__ import annotations

import math

from engine.rendering_profiles import RenderingProfile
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
    draw_wood_planks,
    make_clipped_group,
    outline_style,
    register_rich_metal_gradient,
    register_rich_surface_gradient,
)
from generators.motifs import poly_cmds


def draw_embossed_coin_premium(
    scene: Scene,
    layer: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    metal_hex: str,
    profile: RenderingProfile,
    coin_id: str,
    thickness: float = 16.0,
    emblem: str = "crown",
) -> None:
    """High-craft 3D-tilted embossed coin with AO cast shadow, milled edge, beveled rim, and warm specular."""
    ramp = derive_tone_ramp(metal_hex, warm_light=True)
    g_face = register_rich_metal_gradient(scene, f"pcn_f_{coin_id}", metal_hex, profile, angle_deg=315.0, warm=True)
    g_rim = register_rich_metal_gradient(scene, f"pcn_r_{coin_id}", ramp["shadow"], profile, angle_deg=0.0, warm=True)
    ost = outline_style(profile, metal_hex, 3.8, role="outer")

    # Contact AO shadow beneath coin
    if profile.ao_strength > 0.05:
        layer.add_ellipse(
            cx + 2, cy + thickness + ry * 0.22, rx * 1.02, ry * 0.96,
            Style(fill="#090502", fill_opacity=0.38 * profile.ao_strength),
        )

    # Milled coin edge thickness
    if thickness > 0:
        side_cmds = [
            PathCmd("M", [cx - rx, cy]),
            PathCmd("L", [cx - rx, cy + thickness]),
            PathCmd("C", [cx - rx, cy + thickness + ry * 1.18, cx + rx, cy + thickness + ry * 1.18, cx + rx, cy + thickness]),
            PathCmd("L", [cx + rx, cy]),
            PathCmd("Z", []),
        ]
        layer.add_path(side_cmds, Style(fill=g_rim, **ost))
        # Milled edge ridges with bright catch-light on left side
        for k in range(-4, 5):
            frac = k / 5.0
            kx = cx + rx * frac
            ky_off = math.sqrt(max(0.0, 1.0 - frac * frac)) * ry * 0.88
            col = ramp["highlight"] if k < -1 else ramp["deep_shadow"]
            op = 0.52 if k < -1 else 0.65
            layer.add_line(kx, cy + ky_off, kx, cy + ky_off + thickness * 0.84, Style(stroke=col, stroke_width=1.8, stroke_opacity=op))

    # Top face + stepped recessed inner bevel ring
    layer.add_ellipse(cx, cy, rx, ry, Style(fill=g_face, **ost))
    layer.add_ellipse(cx, cy, rx * 0.82, ry * 0.82, Style(fill=ramp["shadow"], fill_opacity=0.34, stroke=ramp["deep_shadow"], stroke_width=2.0, stroke_opacity=0.75))
    layer.add_ellipse(cx, cy, rx * 0.76, ry * 0.76, Style(fill=g_face, stroke=ramp["highlight"], stroke_width=1.4, stroke_opacity=0.72))

    # Embossed relief emblem (double-pass dark drop + bright top relief)
    erx, ery = rx * 0.44, ry * 0.44
    if emblem == "crown":
        pts = [
            (cx - erx, cy + ery * 0.55), (cx - erx * 0.85, cy - ery * 0.45),
            (cx - erx * 0.30, cy + ery * 0.05), (cx, cy - ery * 0.72),
            (cx + erx * 0.30, cy + ery * 0.05), (cx + erx * 0.85, cy - ery * 0.45),
            (cx + erx, cy + ery * 0.55),
        ]
    elif emblem == "diamond":
        pts = [(cx, cy - ery * 0.88), (cx + erx * 0.72, cy), (cx, cy + ery * 0.88), (cx - erx * 0.72, cy)]
    else:
        pts = [
            (cx + math.cos(math.radians(i * 45.0 - 90.0)) * erx * (1.0 if i % 2 == 0 else 0.42),
             cy + math.sin(math.radians(i * 45.0 - 90.0)) * ery * (1.0 if i % 2 == 0 else 0.42))
            for i in range(8)
        ]
    # Emboss shadow
    layer.add_path(poly_cmds([(px + 1.5, py + 2.0) for px, py in pts]), Style(fill=ramp["deep_shadow"], fill_opacity=0.60))
    layer.add_path(poly_cmds(pts), Style(fill=ramp["highlight"], stroke=ramp["shadow"], stroke_width=1.5, stroke_opacity=0.75))

    # Crisp upper-left rim specular arc
    layer.add_path(
        [PathCmd("M", [cx - rx * 0.72, cy - ry * 0.32]), PathCmd("Q", [cx - rx * 0.32, cy - ry * 0.86, cx + rx * 0.24, cy - ry * 0.80])],
        Style(fill=None, stroke="#FFFCE8", stroke_width=3.0, stroke_opacity=0.85 * profile.specular_strength, stroke_linecap="round"),
    )


def draw_currency_pile_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    gold_hex: str,
    profile: RenderingProfile,
) -> None:
    """High-craft Gold Currency Pile: layered hoard, varied stacks, leaning foreground coins, warm glow & sparkles."""
    sh = scene.get_layer("shadow")
    # Warm ambient ground shadow & gold bounce
    g_sh = scene.add_gradient(
        RadialGradientDef(
            "pcp_sh", 0.5, 0.5, 0.52,
            stops=[GradientStop(0.0, "#1A0D02", 0.65), GradientStop(0.7, "#140A02", 0.28), GradientStop(1.0, "#0A0501", 0.0)],
        )
    )
    sh.add_ellipse(256, 408, 198, 52, Style(fill=g_sh))

    # Back-left stack (5 coins, slightly darker warm gold for depth)
    back_gold = mix_hex(gold_hex, "#A86E18", 0.22)
    for idx, cy in enumerate([340, 304, 268, 232, 196]):
        draw_embossed_coin_premium(scene, base, 148 + (idx % 2) * 3, cy, 86, 40, back_gold, profile, f"pl_bl_{idx}", thickness=20, emblem="star")

    # Tall hero center-back stack (7 coins, rich royal gold)
    for idx, cy in enumerate([332, 296, 260, 224, 188, 152, 118]):
        draw_embossed_coin_premium(scene, base, 268 - (idx % 2) * 3, cy, 94, 44, gold_hex, profile, f"pl_c_{idx}", thickness=21, emblem="crown")

    # Right stack (4 coins)
    for idx, cy in enumerate([358, 322, 286, 250]):
        draw_embossed_coin_premium(scene, detail, 372 + (idx % 2) * 2, cy, 84, 39, gold_hex, profile, f"pl_r_{idx}", thickness=20, emblem="diamond")

    # Foreground mid-left & scattered coins (brighter catch-light)
    fg_gold = mix_hex(gold_hex, "#FFF0A8", 0.14)
    for idx, cy in enumerate([382, 348]):
        draw_embossed_coin_premium(scene, detail, 196, cy, 84, 40, fg_gold, profile, f"pl_ml_{idx}", thickness=19, emblem="crown")
    draw_embossed_coin_premium(scene, hi, 312, 392, 82, 38, fg_gold, profile, "pl_fg1", thickness=18, emblem="star")
    # Leaning upright coin in front-left for dynamic silhouette!
    draw_embossed_coin_premium(scene, hi, 118, 372, 54, 62, fg_gold, profile, "pl_lean", thickness=14, emblem="crown")

    # Controlled 4-point specular star sparkles (readable, not noisy)
    for sx, sy, sr in [(240, 102, 20), (398, 224, 14), (104, 336, 13), (326, 368, 12)]:
        star = [
            (sx, sy - sr), (sx + sr * 0.22, sy - sr * 0.22),
            (sx + sr, sy), (sx + sr * 0.22, sy + sr * 0.22),
            (sx, sy + sr), (sx - sr * 0.22, sy + sr * 0.22),
            (sx - sr, sy), (sx - sr * 0.22, sy - sr * 0.22),
        ]
        hi.add_path(poly_cmds(star), Style(fill="#FFFCE6", fill_opacity=0.92 * profile.specular_strength))


def draw_chest_3q_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    wood_hex: str,
    trim_hex: str,
    gem_hex: str,
    profile: RenderingProfile,
    *,
    overflow: bool = True,
) -> None:
    """High-craft Three-Quarter Perspective Treasure Chest.

    Includes:
    - True 3/4 isometric-front perspective (front panel + angled right side + barrel-vaulted open lid)
    - Wood plank construction with curved grain fibers & seam bevels
    - Heavy forged metal reinforcement bands with rivets & engravings
    - Visible side hinges connecting the lid to the chest wall
    - Sculpted escutcheon lock mechanism with keyhole/gem
    - Deep interior cavity & overflowing treasure casting warm golden bounce light
    """
    sh = scene.get_layer("shadow")
    w_ramp = derive_tone_ramp(wood_hex, warm_light=True)
    t_ramp = derive_tone_ramp(trim_hex, warm_light=True)

    g_metal = register_rich_metal_gradient(scene, "pch_m", trim_hex, profile, angle_deg=315.0, warm=True)
    g_metal_sd = register_rich_metal_gradient(scene, "pch_ms", t_ramp["shadow"], profile, angle_deg=135.0, warm=True)
    g_wood_side = register_rich_surface_gradient(scene, "pch_ws", w_ramp["shadow"], profile, angle_deg=120.0, warm=True)
    g_lid_in = scene.add_gradient(
        RadialGradientDef(
            "pch_lin", 0.5, 0.85, 0.72,
            stops=[GradientStop(0.0, "#704214"), GradientStop(0.55, "#2C160C"), GradientStop(1.0, "#120806")],
        )
    )

    # Ground contact shadow in 3/4 perspective
    sh.add_path(
        poly_cmds([(78, 404), (326, 446), (452, 376), (434, 344), (104, 368)]),
        Style(fill="#08050A", fill_opacity=0.48 * max(0.4, profile.ao_strength)),
    )

    # 1. Open Barrel-Vaulted Lid in 3/4 Perspective (angled back)
    lid_back = [
        PathCmd("M", [84, 214]),
        PathCmd("C", [92, 120, 146, 76, 224, 68]),
        PathCmd("L", [396, 94]),
        PathCmd("C", [432, 108, 448, 148, 434, 198]),
        PathCmd("L", [318, 250]),
        PathCmd("L", [84, 214]),
        PathCmd("Z", []),
    ]
    base.add_path(lid_back, Style(fill=w_ramp["midtone"], **outline_style(profile, wood_hex, 5.8, role="outer")))
    # Lid interior velvet/wood vault (warm golden bounce from treasure below!)
    lid_cavity = [
        PathCmd("M", [104, 210]),
        PathCmd("C", [114, 134, 162, 98, 232, 92]),
        PathCmd("L", [386, 114]),
        PathCmd("C", [412, 128, 424, 162, 412, 198]),
        PathCmd("L", [312, 240]),
        PathCmd("Z", []),
    ]
    base.add_path(lid_cavity, Style(fill=g_lid_in, **outline_style(profile, wood_hex, 3.0, role="inner")))
    # Lid outer metallic arch rim & reinforcement bands
    lid_arch = [
        PathCmd("M", [84, 214]),
        PathCmd("C", [92, 120, 146, 76, 224, 68]),
        PathCmd("L", [396, 94]),
        PathCmd("C", [432, 108, 448, 148, 434, 198]),
    ]
    detail.add_path(lid_arch, Style(fill=None, stroke=g_metal, stroke_width=14.0, stroke_linecap="round"))
    detail.add_path(lid_arch, Style(fill=None, **outline_style(profile, trim_hex, 3.2, role="inner")))

    # 2. Chest Interior Rim & Overflowing Treasure Heap
    interior_rim = poly_cmds([(86, 218), (222, 168), (430, 198), (316, 256)])
    base.add_path(interior_rim, Style(fill="#1C0E0A", **outline_style(profile, wood_hex, 3.5, role="inner")))

    # Warm golden treasure glow inside chest
    g_glow = scene.add_gradient(
        RadialGradientDef(
            "pch_glw", 0.5, 0.5, 0.55,
            stops=[GradientStop(0.0, "#FFE88A", 0.72), GradientStop(0.55, "#F59E0B", 0.25), GradientStop(1.0, "#F59E0B", 0.0)],
        )
    )
    detail.add_ellipse(258, 196, 118, 46, Style(fill=g_glow))

    if overflow:
        # Layered coins & refracting gems spilling over the chest rim
        for cx, cy, rx, ry in [(168, 210, 42, 20), (236, 194, 46, 22), (312, 206, 44, 20), (206, 224, 44, 21), (282, 228, 44, 21), (348, 222, 38, 18)]:
            draw_embossed_coin_premium(scene, detail, cx, cy, rx, ry, "#F2C044", profile, f"chc_{cx}_{cy}", thickness=10, emblem="star")
        draw_crystal_gem_premium(scene, detail, 266, 174, 34, 44, gem_hex, profile, "pch_g1", cut="hex", base_outline=3.5)
        draw_crystal_gem_premium(scene, detail, 198, 188, 24, 30, "#E6324B", profile, "pch_g2", cut="diamond", base_outline=3.0)
        draw_crystal_gem_premium(scene, detail, 330, 194, 22, 28, "#32C76E", profile, "pch_g3", cut="diamond", base_outline=3.0)
    else:
        for cx, cy in [(198, 216), (258, 206), (314, 216)]:
            draw_embossed_coin_premium(scene, detail, cx, cy, 40, 19, "#F2C044", profile, f"chcw_{cx}", thickness=10, emblem="star")

    # 3. Chest Lower Body — Front Face (3/4 perspective trapezoid) with Wood Plank Construction
    front_pts = [(82, 224), (318, 260), (312, 434), (96, 392)]
    front_cmds = poly_cmds(front_pts)
    base.add_path(front_cmds, Style(fill=wood_hex, **outline_style(profile, wood_hex, 5.8, role="outer")))
    fr_clip = make_clipped_group(scene, detail, "clip_pch_front", front_cmds)
    draw_wood_planks(scene, fr_clip, 76, 220, 248, 220, wood_hex, profile, "pch_fr", planks=4, horizontal=True)
    draw_painterly_glaze(scene, fr_clip, 198, 330, 130, 105, "#FFDFB0", "#0C0503", profile, "pch_fg")
    draw_ambient_occlusion(fr_clip, front_cmds, profile, width=10.0)

    # 4. Chest Lower Body — Angled Right Side Panel (darker for 3D volume!)
    side_pts = [(318, 260), (434, 204), (422, 366), (312, 434)]
    side_cmds = poly_cmds(side_pts)
    base.add_path(side_cmds, Style(fill=g_wood_side, **outline_style(profile, wood_hex, 5.8, role="outer")))
    sd_clip = make_clipped_group(scene, detail, "clip_pch_side", side_cmds)
    draw_wood_planks(scene, sd_clip, 310, 200, 130, 240, w_ramp["shadow"], profile, "pch_sd", planks=4, horizontal=True)
    draw_ambient_occlusion(sd_clip, side_cmds, profile, width=10.0)

    # 5. Heavy Forged Metal Reinforcement Straps (Front + Corner + Side)
    # Top lip rim along front & side
    front_lip = poly_cmds([(78, 214), (322, 250), (320, 276), (80, 238)])
    side_lip = poly_cmds([(322, 250), (438, 194), (436, 218), (320, 276)])
    draw_ambient_occlusion(detail, front_lip, profile, width=6.0)
    detail.add_path(front_lip, Style(fill=g_metal, **outline_style(profile, trim_hex, 3.8, role="inner")))
    detail.add_path(side_lip, Style(fill=g_metal_sd, **outline_style(profile, trim_hex, 3.8, role="inner")))

    # Vertical corner & reinforcement bands on front face
    band_left = poly_cmds([(92, 224), (128, 230), (134, 400), (102, 394)])
    band_right = poly_cmds([(280, 254), (318, 260), (312, 434), (276, 426)])
    band_corner_side = poly_cmds([(318, 260), (344, 248), (336, 420), (312, 434)])
    band_far_side = poly_cmds([(408, 216), (434, 204), (422, 366), (398, 382)])
    # Bottom metallic base trim
    bot_front = poly_cmds([(96, 376), (312, 418), (312, 436), (96, 394)])
    bot_side = poly_cmds([(312, 418), (422, 350), (422, 368), (312, 436)])

    for b_cmds, fill_g in [
        (band_left, g_metal), (band_right, g_metal), (bot_front, g_metal),
        (band_corner_side, g_metal_sd), (band_far_side, g_metal_sd), (bot_side, g_metal_sd),
    ]:
        detail.add_path(b_cmds, Style(fill=fill_g, **outline_style(profile, trim_hex, 3.2, role="inner")))

    # Engraved scrollwork on front reinforcement bands
    draw_engraved_path(detail, poly_cmds([(110, 248), (114, 374)], closed=False), trim_hex, profile, width=1.8)
    draw_engraved_path(detail, poly_cmds([(298, 276), (294, 408)], closed=False), trim_hex, profile, width=1.8)

    # 6. Visible Side Hinges & Carry Ring on Right Side Panel
    for hx, hy in [(362, 232), (404, 212)]:
        hinge = poly_cmds([(hx - 8, hy - 14), (hx + 10, hy - 22), (hx + 10, hy + 18), (hx - 8, hy + 26)])
        detail.add_path(hinge, Style(fill=g_metal_sd, **outline_style(profile, trim_hex, 2.8, role="detail")))
        draw_rivet(hi, hx + 1, hy + 2, 3.8, trim_hex, profile)
    # Forged side carry ring
    detail.add_ellipse(374, 326, 20, 26, Style(fill=None, stroke=t_ramp["deep_shadow"], stroke_width=8.5))
    detail.add_ellipse(374, 326, 20, 26, Style(fill=None, stroke=g_metal_sd, stroke_width=4.8))
    draw_rivet(hi, 374, 300, 6.0, trim_hex, profile)

    # 7. Ornate Escutcheon Lock Mechanism on Front Center
    lock_plate = poly_cmds([
        (170, 234), (242, 246), (240, 314), (206, 338), (172, 304),
    ])
    draw_ambient_occlusion(detail, lock_plate, profile, width=7.0)
    detail.add_path(lock_plate, Style(fill=g_metal, **outline_style(profile, trim_hex, 4.0, role="inner")))
    draw_engraved_path(detail, poly_cmds([(180, 246), (232, 254), (230, 304), (206, 324), (182, 298)]), trim_hex, profile, width=1.8)
    if overflow:
        draw_crystal_gem_premium(scene, hi, 206, 282, 16, 20, gem_hex, profile, "pch_lock_g", cut="oct", base_outline=2.6)
    else:
        # Classic dark iron keyhole
        hi.add_circle(206, 276, 9, Style(fill="#120E18", stroke=t_ramp["highlight"], stroke_width=1.4))
        hi.add_path(poly_cmds([(201, 282), (211, 282), (215, 308), (197, 308)]), Style(fill="#120E18"))

    # Rivets across metal straps
    for rx, ry in [(110, 254), (114, 314), (118, 374), (298, 284), (296, 344), (294, 404), (150, 234), (260, 252)]:
        draw_rivet(hi, rx, ry, 4.8, trim_hex, profile)

    # Localized edge catch-lights along front-top rim and left corner
    draw_localized_edge_highlight(hi, [(82, 218), (318, 254)], profile, color="#FFF7DB", width=2.8, opacity=0.85)
    draw_localized_edge_highlight(hi, [(106, 152), (146, 94), (224, 72)], profile, color="#FFF7DB", width=2.6, opacity=0.78)
