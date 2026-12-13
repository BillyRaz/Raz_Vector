"""Upgraded V1.1 Premium Item Icon Construction (Profile-Aware).

Implements high-craft subject-specific geometry and multi-layer material shading
for RPG items when rendered with any upgraded RenderingProfile
(premium_painted, gothic_premium, tactical_precision, anime_fantasy).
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
    draw_leather_stitching,
    draw_localized_edge_highlight,
    draw_painterly_glaze,
    draw_rivet,
    draw_surface_wear_scratches,
    make_clipped_group,
    outline_style,
    register_rich_metal_gradient,
    register_rich_surface_gradient,
)
from generators.motifs import poly_cmds


def draw_sword_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    blade_hex: str,
    guard_hex: str,
    gem_hex: str,
    profile: RenderingProfile,
    variant: int = 0,
) -> None:
    """High-craft Greatsword: dual-bevel tapered blade, engraved fuller, winged crossguard, wrapped leather grip, faceted pommel."""
    sh = scene.get_layer("shadow")
    ramp = derive_tone_ramp(blade_hex, warm_light=False)
    g_ramp = derive_tone_ramp(guard_hex, warm_light=True)

    g_bl_lit = register_rich_metal_gradient(scene, "psw_bl_l", ramp["light"], profile, angle_deg=315.0, warm=False)
    g_bl_shd = register_rich_metal_gradient(scene, "psw_bl_r", ramp["shadow"], profile, angle_deg=135.0, warm=False)
    g_guard = register_rich_metal_gradient(scene, "psw_grd", guard_hex, profile, angle_deg=315.0, warm=True)
    g_guard_dk = register_rich_metal_gradient(scene, "psw_grdd", g_ramp["shadow"], profile, angle_deg=135.0, warm=True)
    g_grip = register_rich_surface_gradient(scene, "psw_grp", "#5A2E20", profile, angle_deg=135.0, warm=True)

    # 1. Distinct tapered greatsword blade silhouette with flared ricasso & needle tip
    blade_pts = [
        (194, 266),  # ricasso upper
        (216, 234),  # flared blade shoulder upper
        (376, 78),   # taper near tip
        (444, 66),   # razor tip
        (432, 134),  # lower tip taper
        (274, 294),  # flared blade shoulder lower
        (244, 316),  # ricasso lower
    ]
    blade_cmds = poly_cmds(blade_pts)
    draw_ambient_occlusion(sh, blade_cmds, profile, width=10.0)

    # Base blade (shaded lower facet fills entire silhouette, then clipped interior layers)
    base.add_path(blade_cmds, Style(fill=g_bl_shd, **outline_style(profile, blade_hex, 6.5, role="outer")))

    bl_clip = make_clipped_group(scene, detail, "clip_psw_blade", blade_cmds)
    # Lit upper bevel facet (crisp diagonal spine ridge from ricasso to tip)
    lit_facet = poly_cmds([(194, 266), (216, 234), (376, 78), (444, 66), (222, 288)])
    bl_clip.add_path(lit_facet, Style(fill=g_bl_lit))

    # Secondary razor bevel strips along both cutting edges
    upper_edge_bevel = poly_cmds([(214, 236), (376, 78), (444, 66), (382, 92), (226, 246)])
    lower_edge_bevel = poly_cmds([(274, 294), (432, 134), (444, 66), (418, 128), (264, 282)])
    bl_clip.add_path(upper_edge_bevel, Style(fill=mix_hex(ramp["highlight"], "#FFFFFF", 0.50), fill_opacity=0.65))
    bl_clip.add_path(lower_edge_bevel, Style(fill=ramp["light"], fill_opacity=0.35))

    # Painterly glaze modulation on blade
    draw_painterly_glaze(scene, bl_clip, 320, 190, 140, 110, "#E8F4FF", "#0E101C", profile, "psw_bl")

    # Recessed fuller groove (dark interior trough + bright lower-right catch lip)
    fuller_pts = [(222, 288), (232, 272), (356, 148), (372, 138), (362, 154), (238, 278)]
    bl_clip.add_path(poly_cmds(fuller_pts), Style(fill=mix_hex(ramp["deep_shadow"], "#05060C", 0.55), fill_opacity=0.88))
    bl_clip.add_line(234, 276, 366, 144, Style(stroke=ramp["highlight"], stroke_width=2.0, stroke_opacity=0.72, stroke_linecap="round"))

    # Engraved runic / gothic scrollwork along the fuller & ricasso
    if profile.engraving_density > 0.1:
        for t in (0.18, 0.34, 0.50, 0.66):
            rx = 236 + (358 - 236) * t
            ry = 274 + (152 - 274) * t
            rune = poly_cmds([(rx - 8, ry - 4), (rx, ry - 10), (rx + 8, ry + 4), (rx, ry + 10)], closed=False)
            draw_engraved_path(bl_clip, rune, blade_hex, profile, width=1.8)
        # Tactical precision adds glowing plasma fuller trace
        if profile.hard_edge_factor > 0.5:
            bl_clip.add_line(240, 270, 356, 154, Style(stroke=gem_hex, stroke_width=3.2, stroke_opacity=0.85, stroke_linecap="round"))
            bl_clip.add_line(240, 270, 356, 154, Style(stroke="#FFFFFF", stroke_width=1.2, stroke_opacity=0.90, stroke_linecap="round"))

    # Subtle battle-wear edge scratches
    draw_surface_wear_scratches(
        bl_clip,
        [(282, 184, 300, 194), (334, 138, 348, 146), (258, 248, 272, 260), (368, 170, 384, 178)],
        blade_hex,
        profile,
    )

    # Crisp spine ridge & razor edge localized highlights
    draw_localized_edge_highlight(hi, [(220, 232), (376, 78), (442, 68)], profile, color="#FFFFFF", width=3.4, opacity=0.92)
    draw_localized_edge_highlight(hi, [(362, 148), (438, 72)], profile, color="#E8F4FF", width=2.0, opacity=0.65)

    # 2. Leather-wrapped grip with diagonal cord bindings
    grip_cmds = poly_cmds([(114, 368), (186, 296), (214, 324), (142, 396)])
    base.add_path(grip_cmds, Style(fill=g_grip, **outline_style(profile, "#5A2E20", 6.0, role="outer")))
    grp_clip = make_clipped_group(scene, detail, "clip_psw_grip", grip_cmds)
    for idx, t in enumerate((0.14, 0.30, 0.46, 0.62, 0.78, 0.92)):
        gx = 114 + (186 - 114) * t
        gy = 368 + (296 - 368) * t
        # Shadow under leather wrap
        grp_clip.add_line(gx - 2, gy + 2, gx + 30, gy + 34, Style(stroke="#1A0B07", stroke_width=5.5))
        # Raised leather cord ridge
        grp_clip.add_line(gx + 1, gy - 1, gx + 28, gy + 26, Style(stroke="#8C4E35", stroke_width=3.2))
        grp_clip.add_line(gx + 3, gy - 3, gx + 16, gy + 10, Style(stroke="#B87454", stroke_width=1.6, stroke_opacity=0.75))
    # Central metallic grip ring
    detail.add_path(
        poly_cmds([(146, 336), (156, 326), (184, 354), (174, 364)]),
        Style(fill=g_guard, **outline_style(profile, guard_hex, 3.0, role="inner")),
    )

    # 3. Sculpted ornamental winged crossguard with stepped bevels & filigree
    guard_outer = [
        (114, 214),  # upper wing finial tip
        (148, 220),
        (178, 250),
        (214, 272),  # central raised collar
        (240, 298),
        (262, 334),
        (292, 364),
        (298, 398),  # lower wing finial tip
        (262, 386),
        (232, 352),
        (198, 328),
        (160, 286),
        (126, 250),
    ]
    guard_cmds = poly_cmds(guard_outer)
    draw_ambient_occlusion(detail, guard_cmds, profile, width=8.0)
    base.add_path(guard_cmds, Style(fill=g_guard, **outline_style(profile, guard_hex, 6.2, role="outer")))

    grd_clip = make_clipped_group(scene, detail, "clip_psw_guard", guard_cmds)
    # Shaded lower bevel plane of crossguard
    grd_clip.add_path(
        poly_cmds([(126, 250), (198, 328), (262, 386), (298, 398), (240, 298), (178, 250)]),
        Style(fill=g_guard_dk, fill_opacity=0.65),
    )
    # Engraved filigree channels on both quillon wings
    draw_engraved_path(grd_clip, poly_cmds([(136, 232), (178, 274), (192, 284)], closed=False), guard_hex, profile, width=2.2)
    draw_engraved_path(grd_clip, poly_cmds([(228, 320), (262, 356), (280, 378)], closed=False), guard_hex, profile, width=2.2)
    # Guard rivets
    draw_rivet(grd_clip, 152, 244, 4.5, guard_hex, profile)
    draw_rivet(grd_clip, 268, 360, 4.5, guard_hex, profile)

    # Central raised diamond bezel housing the faceted jewel
    bezel_pts = [(206, 276), (236, 306), (206, 336), (176, 306)]
    detail.add_path(poly_cmds(bezel_pts), Style(fill=g_guard, **outline_style(profile, guard_hex, 3.8, role="inner")))
    draw_crystal_gem_premium(scene, hi, 206, 306, 17, 21, gem_hex, profile, "psw_gem", cut="hex", base_outline=3.0)
    draw_localized_edge_highlight(hi, [(120, 218), (152, 224), (212, 274)], profile, color="#FFF7D6", width=2.6, opacity=0.85)

    # 4. Faceted architectural pommel
    pom_outer = [
        (82, 428), (90, 386), (118, 370), (144, 396), (128, 424),
    ]
    pom_cmds = poly_cmds(pom_outer)
    base.add_path(pom_cmds, Style(fill=g_guard, **outline_style(profile, guard_hex, 5.8, role="outer")))
    detail.add_path(poly_cmds([(82, 428), (114, 398), (144, 396), (128, 424)]), Style(fill=g_guard_dk, fill_opacity=0.62))
    draw_crystal_gem_premium(scene, hi, 112, 398, 12, 12, gem_hex, profile, "psw_pom_g", cut="diamond", base_outline=2.4)
    draw_localized_edge_highlight(hi, [(92, 388), (118, 374)], profile, color="#FFF7D6", width=2.4, opacity=0.85)


def draw_shield_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    body_hex: str,
    trim_hex: str,
    acc_hex: str,
    profile: RenderingProfile,
) -> None:
    """High-craft Knight Kite Shield: layered steel/brass plates, material thickness, engraved border, rivets, embossed insignia."""
    sh = scene.get_layer("shadow")
    t_ramp = derive_tone_ramp(trim_hex, warm_light=True)
    b_ramp = derive_tone_ramp(body_hex, warm_light=False)

    g_trim = register_rich_metal_gradient(scene, "psh_tr", trim_hex, profile, angle_deg=315.0, warm=True)
    g_trim_dk = register_rich_metal_gradient(scene, "psh_trd", t_ramp["shadow"], profile, angle_deg=135.0, warm=True)
    g_steel = register_rich_metal_gradient(scene, "psh_st", body_hex, profile, angle_deg=315.0, warm=False)
    g_acc = register_rich_surface_gradient(scene, "psh_ac", acc_hex, profile, angle_deg=135.0, warm=True)

    # Material thickness extrusion offset to bottom-right
    thick_outer = [
        PathCmd("M", [264, 66]),
        PathCmd("Q", [358, 92, 424, 98]),
        PathCmd("C", [430, 246, 388, 384, 260, 462]),
        PathCmd("C", [138, 382, 100, 246, 108, 98]),
        PathCmd("Q", [170, 92, 264, 66]),
        PathCmd("Z", []),
    ]
    sh.add_path(thick_outer, Style(fill=g_trim_dk, **outline_style(profile, trim_hex, 5.5, role="outer")))

    # Primary outer rim silhouette
    outer = [
        PathCmd("M", [256, 56]),
        PathCmd("Q", [352, 82, 416, 88]),
        PathCmd("C", [422, 238, 382, 376, 256, 452]),
        PathCmd("C", [130, 376, 90, 238, 96, 88]),
        PathCmd("Q", [160, 82, 256, 56]),
        PathCmd("Z", []),
    ]
    inner_bevel = [
        PathCmd("M", [256, 84]),
        PathCmd("Q", [338, 106, 388, 112]),
        PathCmd("C", [392, 238, 360, 352, 256, 420]),
        PathCmd("C", [152, 352, 120, 238, 124, 112]),
        PathCmd("Q", [174, 106, 256, 84]),
        PathCmd("Z", []),
    ]
    field = [
        PathCmd("M", [256, 96]),
        PathCmd("Q", [332, 116, 376, 122]),
        PathCmd("C", [380, 236, 350, 344, 256, 408]),
        PathCmd("C", [162, 344, 132, 236, 136, 122]),
        PathCmd("Q", [180, 116, 256, 96]),
        PathCmd("Z", []),
    ]

    base.add_path(outer, Style(fill=g_trim, **outline_style(profile, trim_hex, 6.2, role="outer")))
    # Engraved border groove running around metallic rim
    rim_groove = [
        PathCmd("M", [256, 70]),
        PathCmd("Q", [344, 94, 402, 100]),
        PathCmd("C", [406, 238, 370, 364, 256, 436]),
        PathCmd("C", [142, 364, 106, 238, 110, 100]),
        PathCmd("Q", [168, 94, 256, 70]),
        PathCmd("Z", []),
    ]
    draw_engraved_path(detail, rim_groove, trim_hex, profile, width=2.2)

    # Recessed inner chamfer lip + AO shadow
    base.add_path(inner_bevel, Style(fill=g_trim_dk, **outline_style(profile, trim_hex, 3.0, role="inner")))
    base.add_path(field, Style(fill=g_steel, **outline_style(profile, body_hex, 3.0, role="inner")))

    # Clipped interior shield field: layered plates, heraldic quartering, engravings, wear
    fld_clip = make_clipped_group(scene, detail, "clip_psh_field", field)
    # Right & lower heraldic crimson enameled plate
    fld_clip.add_path(
        poly_cmds([(256, 90), (400, 90), (400, 420), (256, 420)]),
        Style(fill=g_acc, fill_opacity=0.92),
    )
    # Upper layered riveted steel cheek plate
    upper_plate = [
        PathCmd("M", [120, 104]), PathCmd("L", [392, 104]),
        PathCmd("L", [392, 174]), PathCmd("Q", [256, 210, 120, 174]), PathCmd("Z", []),
    ]
    draw_ambient_occlusion(fld_clip, upper_plate, profile, width=9.0)
    fld_clip.add_path(upper_plate, Style(fill=g_steel, **outline_style(profile, body_hex, 3.0, role="inner")))
    draw_engraved_path(
        fld_clip,
        [PathCmd("M", [138, 162]), PathCmd("Q", [256, 194, 374, 162])],
        body_hex, profile, width=2.0,
    )

    # Painterly shading & surface wear on shield face
    draw_painterly_glaze(scene, fld_clip, 256, 240, 140, 170, "#FFEEC8", "#0A0710", profile, "psh_fld")
    draw_surface_wear_scratches(
        fld_clip,
        [(168, 256, 212, 272), (176, 270, 206, 282), (304, 294, 344, 274), (202, 134, 232, 148)],
        body_hex, profile,
    )
    # Recessed inner AO under rim
    draw_ambient_occlusion(fld_clip, field, profile, width=14.0)

    # Central vertical & chevron forged reinforcement straps
    v_strap = poly_cmds([(242, 94), (270, 94), (266, 408), (246, 408)])
    h_strap = poly_cmds([(132, 208), (380, 208), (376, 238), (136, 238)])
    draw_ambient_occlusion(detail, v_strap, profile, width=6.0)
    draw_ambient_occlusion(detail, h_strap, profile, width=6.0)
    detail.add_path(v_strap, Style(fill=g_trim, **outline_style(profile, trim_hex, 3.2, role="inner")))
    detail.add_path(h_strap, Style(fill=g_trim, **outline_style(profile, trim_hex, 3.2, role="inner")))

    # Decorative winged / fleur-de-lis insignia around central boss
    for sgn in (-1, 1):
        wing = poly_cmds([
            (256 + sgn * 36, 222),
            (256 + sgn * 84, 194),
            (256 + sgn * 104, 218),
            (256 + sgn * 76, 248),
            (256 + sgn * 36, 236),
        ])
        detail.add_path(wing, Style(fill=g_trim, **outline_style(profile, trim_hex, 2.6, role="detail")))
        draw_engraved_path(detail, poly_cmds([(256 + sgn * 48, 222), (256 + sgn * 86, 214)], closed=False), trim_hex, profile, width=1.8)

    # Heavy forged domed umbo boss + faceted centerpiece gem
    detail.add_circle(258, 226, 48, Style(fill="#06040A", fill_opacity=0.45 * max(0.3, profile.ao_strength)))
    detail.add_circle(256, 222, 46, Style(fill=g_trim, **outline_style(profile, trim_hex, 4.5, role="inner")))
    detail.add_circle(256, 222, 34, Style(fill=g_trim_dk, **outline_style(profile, trim_hex, 2.4, role="detail")))
    draw_crystal_gem_premium(scene, hi, 256, 222, 22, 24, acc_hex, profile, "psh_gem", cut="oct", base_outline=3.0)

    # Perimeter domed rivets
    for rx, ry in [(112, 108), (400, 108), (110, 218), (402, 218), (146, 336), (366, 336), (256, 434), (186, 86), (326, 86)]:
        draw_rivet(hi, rx, ry, 6.2, trim_hex, profile)

    # Directional upper-left grazing rim highlight
    draw_localized_edge_highlight(hi, [(102, 194), (102, 92), (176, 80), (256, 60)], profile, color="#FFF7DB", width=3.4, opacity=0.88)


def draw_helmet_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    metal_hex: str,
    trim_hex: str,
    acc_hex: str,
    profile: RenderingProfile,
) -> None:
    """High-craft Knight Greathelm: multi-plate sculpted dome, cranial comb, flowing plume, recessed visor, breathing slits, rivets."""
    sh = scene.get_layer("shadow")
    m_ramp = derive_tone_ramp(metal_hex, warm_light=False)
    t_ramp = derive_tone_ramp(trim_hex, warm_light=True)

    g_metal = register_rich_metal_gradient(scene, "phlm_m", metal_hex, profile, angle_deg=305.0, warm=False)
    g_metal_dk = register_rich_metal_gradient(scene, "phlm_md", m_ramp["shadow"], profile, angle_deg=135.0, warm=False)
    g_trim = register_rich_metal_gradient(scene, "phlm_t", trim_hex, profile, angle_deg=315.0, warm=True)
    g_plume = register_rich_surface_gradient(scene, "phlm_pl", acc_hex, profile, angle_deg=120.0, warm=True)

    # 1. Flowing multi-strand crest plume behind crown
    plume_outer = [
        PathCmd("M", [240, 102]),
        PathCmd("C", [218, 44, 318, 36, 386, 84]),
        PathCmd("C", [404, 100, 412, 128, 398, 150]),
        PathCmd("C", [366, 126, 326, 122, 286, 134]),
        PathCmd("Z", []),
    ]
    base.add_path(plume_outer, Style(fill=g_plume, **outline_style(profile, acc_hex, 5.5, role="outer")))
    pl_clip = make_clipped_group(scene, detail, "clip_phlm_plume", plume_outer)
    for dy, op in [(0, 0.55), (14, 0.42), (28, 0.35)]:
        pl_clip.add_path(
            [PathCmd("M", [244, 72 + dy]), PathCmd("C", [296, 52 + dy, 352, 66 + dy, 394, 108 + dy])],
            Style(fill=None, stroke=mix_hex(acc_hex, "#FFF2C8", 0.55), stroke_width=3.5, stroke_opacity=op, stroke_linecap="round"),
        )
        pl_clip.add_path(
            [PathCmd("M", [250, 82 + dy]), PathCmd("C", [304, 66 + dy, 356, 80 + dy, 396, 122 + dy])],
            Style(fill=None, stroke=mix_hex(acc_hex, "#14040A", 0.65), stroke_width=3.0, stroke_opacity=0.45, stroke_linecap="round"),
        )

    # 2. Articulated gorget / neck guard beneath cheek plates
    gorget = [
        PathCmd("M", [134, 388]),
        PathCmd("Q", [256, 466, 378, 388]),
        PathCmd("L", [364, 424]),
        PathCmd("Q", [256, 474, 148, 424]),
        PathCmd("Z", []),
    ]
    base.add_path(gorget, Style(fill=g_metal_dk, **outline_style(profile, metal_hex, 5.0, role="outer")))

    # 3. Sculpted helm dome + angled cheek plates
    dome = [
        PathCmd("M", [122, 244]),
        PathCmd("C", [122, 118, 184, 78, 256, 78]),
        PathCmd("C", [328, 78, 390, 118, 390, 244]),
        PathCmd("L", [382, 394]),
        PathCmd("L", [302, 434]),
        PathCmd("L", [276, 422]),
        PathCmd("L", [272, 304]),
        PathCmd("L", [240, 304]),
        PathCmd("L", [236, 422]),
        PathCmd("L", [210, 434]),
        PathCmd("L", [130, 394]),
        PathCmd("Z", []),
    ]
    draw_ambient_occlusion(sh, dome, profile, width=10.0)
    base.add_path(dome, Style(fill=g_metal, **outline_style(profile, metal_hex, 6.2, role="outer")))

    hlm_clip = make_clipped_group(scene, detail, "clip_phlm_dome", dome)
    # Right-side sculptural shadow plane (cylindrical form turn)
    hlm_clip.add_path(
        poly_cmds([(256, 74), (398, 74), (398, 444), (256, 444)]),
        Style(fill=g_metal_dk, fill_opacity=0.44),
    )
    # Painterly value glaze
    draw_painterly_glaze(scene, hlm_clip, 224, 210, 140, 165, "#F2F8FF", "#0A0C14", profile, "phlm_dm")
    # Battle-wear scratches on dome and cheek
    draw_surface_wear_scratches(
        hlm_clip,
        [(164, 152, 198, 168), (314, 164, 344, 148), (156, 326, 184, 338), (332, 334, 358, 322)],
        metal_hex, profile,
    )

    # 4. Deep recessed dark visor cavity + inner AO
    visor = poly_cmds([
        (156, 234), (242, 226), (270, 226), (356, 234),
        (344, 276), (274, 286), (274, 418), (238, 418), (238, 286), (168, 276),
    ])
    detail.add_path(visor, Style(fill="#09080E", **outline_style(profile, metal_hex, 3.2, role="inner")))
    # Subtle glowing eye embers / dark interior depth rim
    detail.add_ellipse(202, 256, 18, 5, Style(fill=acc_hex, fill_opacity=0.35))
    detail.add_ellipse(310, 256, 18, 5, Style(fill=acc_hex, fill_opacity=0.35))

    # 5. Engraved forged brass brow band, cranial comb & T-visor framing
    brow = poly_cmds([(128, 214), (256, 190), (384, 214), (378, 240), (256, 218), (134, 240)])
    draw_ambient_occlusion(detail, brow, profile, width=6.0)
    detail.add_path(brow, Style(fill=g_trim, **outline_style(profile, trim_hex, 3.8, role="inner")))
    draw_engraved_path(detail, poly_cmds([(146, 224), (256, 204), (366, 224)], closed=False), trim_hex, profile, width=2.0)

    # Raised central cranial comb ridge
    comb = poly_cmds([(242, 74), (256, 66), (270, 74), (268, 208), (256, 222), (244, 208)])
    detail.add_path(comb, Style(fill=g_trim, **outline_style(profile, trim_hex, 3.6, role="inner")))
    # Cheek plate gold trim edges
    for sgn in (-1, 1):
        cheek_trim = poly_cmds([
            (256 + sgn * 18, 286), (256 + sgn * 32, 286),
            (256 + sgn * 34, 424), (256 + sgn * 20, 418),
        ])
        detail.add_path(cheek_trim, Style(fill=g_trim, **outline_style(profile, trim_hex, 2.8, role="detail")))

    # Breathing perforations on left & right cheek plates
    for sgn in (-1, 1):
        for row_idx, py in enumerate((318, 344, 370)):
            for col_idx in range(3):
                px = 256 + sgn * (58 + col_idx * 18)
                detail.add_circle(px, py + col_idx * 3, 4.8, Style(fill="#0B0A10", stroke=m_ramp["highlight"], stroke_width=1.0, stroke_opacity=0.55))

    # Rivets along brow & temples
    for rx, ry in [(144, 226), (184, 218), (328, 218), (368, 226), (144, 384), (368, 384)]:
        draw_rivet(hi, rx, ry, 5.2, trim_hex, profile)

    # Bold directional metallic specular sweep across left dome
    hi.add_path(
        [PathCmd("M", [156, 186]), PathCmd("C", [166, 132, 198, 102, 232, 96])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=9.0, stroke_opacity=0.72 * profile.specular_strength, stroke_linecap="round"),
    )
    hi.add_path(
        [PathCmd("M", [176, 186]), PathCmd("C", [186, 148, 208, 122, 230, 114])],
        Style(fill=None, stroke="#E6F4FF", stroke_width=4.0, stroke_opacity=0.50 * profile.specular_strength, stroke_linecap="round"),
    )
    draw_localized_edge_highlight(hi, [(136, 216), (256, 194), (376, 216)], profile, color="#FFF7DB", width=2.4, opacity=0.80)


def draw_potion_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    liquid_hex: str,
    metal_hex: str,
    profile: RenderingProfile,
    tag: str = "ppot",
) -> None:
    """High-craft Alchemical Potion: fluted ornate glass silhouette, glass wall thickness, glowing liquid meniscus, cork & brass closure."""
    sh = scene.get_layer("shadow")
    liq_hi = mix_hex(liquid_hex, "#FFF2C8", 0.58)
    liq_bright = mix_hex(liquid_hex, "#FFFFFF", 0.25)
    liq_deep = mix_hex(liquid_hex, "#0A0308", 0.62)

    g_metal = register_rich_metal_gradient(scene, f"pm_{tag}", metal_hex, profile, angle_deg=315.0, warm=True)
    g_cork = register_rich_surface_gradient(scene, f"pck_{tag}", "#B67D4A", profile, angle_deg=110.0, warm=True)
    g_glass = scene.add_gradient(
        linear_from_angle(
            f"pgl_{tag}", 315.0,
            [
                GradientStop(0.0, "#EDF8FF", 0.62),
                GradientStop(0.35, "#9BC4E6", 0.28),
                GradientStop(0.75, "#4E6D8C", 0.34),
                GradientStop(1.0, "#D2EEFF", 0.52),
            ],
        )
    )
    g_liq = scene.add_gradient(
        RadialGradientDef(
            f"plq_{tag}", 0.42, 0.58, 0.58, fx=0.38, fy=0.52,
            stops=[
                GradientStop(0.00, liq_hi),
                GradientStop(0.32, liq_bright),
                GradientStop(0.68, liquid_hex),
                GradientStop(1.00, liq_deep),
            ],
        )
    )

    # 1. Textured cork stopper + brass cap wire
    cork_cmds = poly_cmds([(226, 66), (286, 66), (278, 122), (234, 122)])
    base.add_path(cork_cmds, Style(fill=g_cork, **outline_style(profile, "#7A4B28", 5.2, role="outer")))
    ck_clip = make_clipped_group(scene, detail, f"clip_ck_{tag}", cork_cmds)
    for cx, cy, r in [(242, 82, 3.2), (264, 90, 2.6), (248, 102, 2.8), (270, 78, 2.2), (256, 94, 2.0)]:
        ck_clip.add_circle(cx, cy, r, Style(fill="#4A2B14", fill_opacity=0.45))
    ck_clip.add_line(232, 74, 280, 74, Style(stroke="#FFE8C2", stroke_width=2.6, stroke_opacity=0.55))

    # 2. Ornate flared bottle neck & thickened glass lip
    neck_cmds = poly_cmds([(224, 118), (288, 118), (284, 174), (228, 174)])
    base.add_path(neck_cmds, Style(fill=g_glass, **outline_style(profile, "#6889A8", 5.0, role="outer")))
    base.add_rect(210, 108, 92, 20, Style(fill=g_glass, **outline_style(profile, "#6889A8", 5.0, role="outer")), rx=9)

    # 3. Sculpted alchemical decanter body (flared shoulders, tapered belly, heavy glass foot)
    body = [
        PathCmd("M", [228, 172]),
        PathCmd("L", [284, 172]),
        PathCmd("C", [318, 194, 374, 224, 392, 286]),
        PathCmd("C", [408, 342, 382, 404, 330, 434]),
        PathCmd("L", [312, 448]),
        PathCmd("L", [200, 448]),
        PathCmd("L", [182, 434]),
        PathCmd("C", [130, 404, 104, 342, 120, 286]),
        PathCmd("C", [138, 224, 194, 194, 228, 172]),
        PathCmd("Z", []),
    ]
    # Inner glass cavity (shows real glass wall thickness!)
    inner_cavity = [
        PathCmd("M", [236, 184]),
        PathCmd("L", [276, 184]),
        PathCmd("C", [308, 204, 358, 232, 374, 288]),
        PathCmd("C", [388, 338, 366, 392, 320, 418]),
        PathCmd("L", [192, 418]),
        PathCmd("C", [146, 392, 124, 338, 138, 288]),
        PathCmd("C", [154, 232, 204, 204, 236, 184]),
        PathCmd("Z", []),
    ]
    draw_ambient_occlusion(sh, body, profile, width=10.0)
    base.add_path(body, Style(fill=g_glass, **outline_style(profile, "#4A6682", 5.8, role="outer")))
    # Glass wall Fresnel thickness rim
    base.add_path(inner_cavity, Style(fill="#141C28", fill_opacity=0.32, stroke="#D8F0FF", stroke_width=2.5, stroke_opacity=0.45))

    # 4. Rich crimson liquid clipped cleanly to inner cavity
    liq_clip = make_clipped_group(scene, detail, f"clip_liq_{tag}", inner_cavity)
    liq_fill = [
        PathCmd("M", [118, 274]),
        PathCmd("Q", [256, 294, 394, 274]),
        PathCmd("L", [394, 432]),
        PathCmd("L", [118, 432]),
        PathCmd("Z", []),
    ]
    liq_clip.add_path(liq_fill, Style(fill=g_liq))
    # Subsurface luminous glow at bottom center of liquid
    liq_clip.add_ellipse(256, 394, 72, 26, Style(fill=liq_hi, fill_opacity=0.42))
    # Internal vertical fluted glass refraction ribs
    for rx in (176, 214, 298, 336):
        liq_clip.add_line(rx, 278, rx + (256 - rx) * 0.14, 418, Style(stroke="#FFFFFF", stroke_width=3.5, stroke_opacity=0.14))
    # Curved 3D elliptical liquid meniscus
    liq_clip.add_ellipse(256, 276, 124, 20, Style(fill=liq_hi, fill_opacity=0.88, stroke=liq_deep, stroke_width=2.2))
    liq_clip.add_ellipse(256, 274, 108, 12, Style(fill="#FFFFFF", fill_opacity=0.35))
    # Rising effervescent micro-bubbles
    for bx, by, br in [(208, 356, 11), (274, 326, 8), (238, 386, 6), (306, 364, 7), (222, 314, 5)]:
        liq_clip.add_circle(bx, by, br, Style(fill="#FFFFFF", fill_opacity=0.38, stroke=liq_hi, stroke_width=1.6))
        liq_clip.add_circle(bx - br * 0.3, by - br * 0.3, br * 0.28, Style(fill="#FFFFFF", fill_opacity=0.85))

    # Heavy glass base pedestal refraction
    detail.add_path(
        poly_cmds([(194, 424), (318, 424), (308, 444), (204, 444)]),
        Style(fill="#BCE4FF", fill_opacity=0.38, stroke="#FFFFFF", stroke_width=1.6, stroke_opacity=0.45),
    )

    # 5. Engraved metallic shoulder collar + hanging alchemical medallion
    collar = poly_cmds([(214, 158), (298, 158), (306, 184), (206, 184)])
    draw_ambient_occlusion(detail, collar, profile, width=6.0)
    detail.add_path(collar, Style(fill=g_metal, **outline_style(profile, metal_hex, 3.8, role="inner")))
    draw_engraved_path(detail, poly_cmds([(218, 171), (294, 171)], closed=False), metal_hex, profile, width=2.0)
    # Shoulder filigree prongs hugging the glass neck
    for sgn in (-1, 1):
        prong = poly_cmds([
            (256 + sgn * 36, 184), (256 + sgn * 54, 198),
            (256 + sgn * 48, 214), (256 + sgn * 28, 190),
        ])
        detail.add_path(prong, Style(fill=g_metal, **outline_style(profile, metal_hex, 2.4, role="detail")))
    # Medallion housing a tiny crimson drop gem
    detail.add_circle(256, 192, 16, Style(fill=g_metal, **outline_style(profile, metal_hex, 3.0, role="detail")))
    draw_crystal_gem_premium(scene, hi, 256, 192, 9, 10, liquid_hex, profile, f"pmg_{tag}", cut="diamond", base_outline=2.0)

    # 6. Studio-quality curved glass reflections
    hi.add_path(
        [PathCmd("M", [156, 252]), PathCmd("C", [134, 298, 138, 358, 170, 398])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=10.0, stroke_opacity=0.78 * profile.specular_strength, stroke_linecap="round"),
    )
    hi.add_path(
        [PathCmd("M", [180, 224]), PathCmd("Q", [198, 202, 220, 192])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=6.0, stroke_opacity=0.68 * profile.specular_strength, stroke_linecap="round"),
    )
    hi.add_path(
        [PathCmd("M", [356, 266]), PathCmd("C", [372, 314, 364, 364, 336, 400])],
        Style(fill=None, stroke="#D4F0FF", stroke_width=5.0, stroke_opacity=0.58 * profile.rim_light_strength, stroke_linecap="round"),
    )
    # Neck glass specular
    hi.add_line(236, 126, 236, 152, Style(stroke="#FFFFFF", stroke_width=4.5, stroke_opacity=0.75, stroke_linecap="round"))


def draw_spellbook_premium(
    scene: Scene,
    base: Group,
    detail: Group,
    hi: Group,
    cover_hex: str,
    trim_hex: str,
    gem_hex: str,
    profile: RenderingProfile,
) -> None:
    """High-craft Grimoire Spellbook: 3/4 gilded page block, tooled stitched leather, raised spine ribs, brass corner hardware, arcane crystal."""
    sh = scene.get_layer("shadow")
    g_cov = register_rich_surface_gradient(scene, "pbk_c", cover_hex, profile, angle_deg=135.0, warm=True)
    g_spn = register_rich_surface_gradient(scene, "pbk_sp", mix_hex(cover_hex, "#0A0408", 0.38), profile, angle_deg=0.0, warm=True)
    g_tr = register_rich_metal_gradient(scene, "pbk_t", trim_hex, profile, angle_deg=315.0, warm=True)
    g_pg = register_rich_surface_gradient(scene, "pbk_pg", "#E8D9B5", profile, angle_deg=90.0, warm=True)

    # 1. Hanging crimson silk bookmark ribbon below book
    ribbon = poly_cmds([(242, 412), (274, 412), (278, 476), (258, 458), (238, 476)])
    base.add_path(ribbon, Style(fill="#A81E2E", **outline_style(profile, "#6E101C", 4.0, role="outer")))
    detail.add_line(252, 422, 250, 456, Style(stroke="#E86678", stroke_width=2.5, stroke_opacity=0.65))

    # 2. Back cover overhang + thick gilded page block (3/4 depth)
    back_cov = poly_cmds([(126, 98), (424, 98), (424, 444), (126, 444)])
    draw_ambient_occlusion(sh, back_cov, profile, width=10.0)
    base.add_path(back_cov, Style(fill=mix_hex(cover_hex, "#09040A", 0.55), **outline_style(profile, cover_hex, 5.5, role="outer")))

    pages = poly_cmds([(124, 94), (414, 94), (414, 434), (124, 434)])
    base.add_path(pages, Style(fill=g_pg, **outline_style(profile, "#8C7650", 4.0, role="inner")))
    # Individual page strata lines along right & bottom edge
    for ox in range(388, 412, 5):
        detail.add_line(ox, 102, ox, 426, Style(stroke="#9C8458", stroke_width=1.4, stroke_opacity=0.65))
    for oy in range(412, 432, 5):
        detail.add_line(134, oy, 408, oy, Style(stroke="#9C8458", stroke_width=1.4, stroke_opacity=0.65))

    # 3. Front tooled leather cover
    cover_cmds = poly_cmds([(92, 68), (392, 68), (392, 414), (92, 414)])
    draw_ambient_occlusion(detail, cover_cmds, profile, width=8.0)
    base.add_path(cover_cmds, Style(fill=g_cov, **outline_style(profile, cover_hex, 6.0, role="outer")))

    cov_clip = make_clipped_group(scene, detail, "clip_pbk_cov", cover_cmds)
    draw_painterly_glaze(scene, cov_clip, 240, 240, 150, 175, "#D4889E", "#0A0408", profile, "pbk_cv")
    # Recessed blind-tooled leather border + saddle stitching
    stitch_rect = poly_cmds([(160, 92), (368, 92), (368, 390), (160, 390)])
    draw_leather_stitching(cov_clip, stitch_rect, cover_hex, profile, thread_hex="#D4B276")
    # Inner ornamental engraved frame
    inner_frame = poly_cmds([(174, 108), (354, 108), (354, 374), (174, 374)])
    draw_engraved_path(cov_clip, inner_frame, trim_hex, profile, width=1.8, opacity_scale=0.85)

    # 4. Sculpted raised spine with 4 leather ribs & gold bands
    spine_cmds = poly_cmds([(92, 68), (146, 68), (146, 414), (92, 414)])
    detail.add_path(spine_cmds, Style(fill=g_spn, **outline_style(profile, cover_hex, 4.0, role="inner")))
    detail.add_line(146, 72, 146, 410, Style(stroke="#08040A", stroke_width=5.0, stroke_opacity=0.65))
    detail.add_line(150, 74, 150, 408, Style(stroke=mix_hex(cover_hex, "#FFE2C8", 0.35), stroke_width=2.0, stroke_opacity=0.50))
    for by in (106, 186, 278, 358):
        rib = poly_cmds([(90, by), (150, by), (150, by + 22), (90, by + 22)])
        draw_ambient_occlusion(detail, rib, profile, width=5.0)
        detail.add_path(rib, Style(fill=g_tr, **outline_style(profile, trim_hex, 3.0, role="detail")))
        draw_engraved_path(detail, poly_cmds([(96, by + 11), (144, by + 11)], closed=False), trim_hex, profile, width=1.5)

    # 5. Architectural ornate brass corner hardware + side lock clasp
    top_corner = poly_cmds([(322, 66), (394, 66), (394, 138), (366, 138), (366, 94), (322, 94)])
    bot_corner = poly_cmds([(322, 416), (394, 416), (394, 344), (366, 344), (366, 388), (322, 388)])
    for c_pts in (top_corner, bot_corner):
        draw_ambient_occlusion(detail, c_pts, profile, width=5.0)
        detail.add_path(c_pts, Style(fill=g_tr, **outline_style(profile, trim_hex, 3.4, role="inner")))
    draw_rivet(hi, 380, 80, 4.5, trim_hex, profile)
    draw_rivet(hi, 340, 80, 3.8, trim_hex, profile)
    draw_rivet(hi, 380, 120, 3.8, trim_hex, profile)
    draw_rivet(hi, 380, 402, 4.5, trim_hex, profile)
    draw_rivet(hi, 340, 402, 3.8, trim_hex, profile)
    draw_rivet(hi, 380, 362, 3.8, trim_hex, profile)

    # Side metal latch clasp
    clasp = poly_cmds([(364, 224), (420, 224), (426, 242), (420, 260), (364, 260), (354, 242)])
    detail.add_path(clasp, Style(fill=g_tr, **outline_style(profile, trim_hex, 3.4, role="inner")))
    draw_rivet(hi, 376, 242, 4.2, trim_hex, profile)

    # 6. Central recessed arcane medallion & refracting amethyst crystal
    cx, cy = 264, 241
    oct_pts = [
        (cx + math.cos(math.radians(i * 45 + 22.5)) * 74, cy + math.sin(math.radians(i * 45 + 22.5)) * 74)
        for i in range(8)
    ]
    draw_ambient_occlusion(detail, poly_cmds(oct_pts), profile, width=8.0)
    detail.add_path(poly_cmds(oct_pts), Style(fill=g_tr, **outline_style(profile, trim_hex, 4.0, role="inner")))
    # Inner dark arcane ring
    detail.add_circle(cx, cy, 56, Style(fill="#190E26", **outline_style(profile, trim_hex, 2.8, role="detail")))
    # Engraved arcane star inside bezel
    star_ring = [
        (cx + math.cos(math.radians(i * 60 - 90)) * 50, cy + math.sin(math.radians(i * 60 - 90)) * 50)
        for i in range(6)
    ]
    detail.add_path(poly_cmds([star_ring[0], star_ring[2], star_ring[4]]), Style(fill=None, stroke=trim_hex, stroke_width=2.2, stroke_opacity=0.80))
    detail.add_path(poly_cmds([star_ring[1], star_ring[3], star_ring[5]]), Style(fill=None, stroke=trim_hex, stroke_width=2.2, stroke_opacity=0.80))

    draw_crystal_gem_premium(scene, hi, cx, cy, 34, 44, gem_hex, profile, "pbk_gem", cut="hex", base_outline=3.5)
    # Subtle localized top-left highlight on book cover edge
    draw_localized_edge_highlight(hi, [(96, 72), (388, 72)], profile, color="#FFF2D6", width=2.4, opacity=0.70)
