"""Shop, Currency & Reward Art Generator System.

Enforces consistent isometric-front RPG perspective and material language
across an entire game economy. Reward tiers differ through meaningful
composition and object quantity (single -> stack -> pile -> overflowing chest),
NOT merely recoloring the same silhouette.
"""

from __future__ import annotations

import math

from engine.rendering_profiles import RenderingProfile, get_profile
from engine.themes import GameTheme, get_theme
from engine.v2_bridge import GradientStop, PathCmd, RadialGradientDef, Scene, Style, linear_from_angle, mix_hex
from generators.motifs import (
    DARK_INK,
    draw_embossed_coin,
    draw_faceted_gem,
    make_scene,
    poly_cmds,
    register_metal_gradient,
    register_surface_gradient,
)

SHOP_TYPES = [
    "coin_single",
    "coin_stack",
    "currency_pile",
    "gem_bundle_small",
    "gem_bundle_large",
    "treasure_chest_wood",
    "treasure_chest_ornate",
    "loot_bag",
    "reward_box",
    "premium_currency",
    "energy_resource",
    "upgrade_material",
    "resource_bundle",
    "shop_category",
    "sale_badge",
]


def build_shop_icon(
    shop_type: str,
    theme: GameTheme | str = "dark_fantasy_gothic",
    *,
    tier: int = 1,
    title: str | None = None,
    profile: RenderingProfile | str = "stylized_casual",
    outline_mode: str | None = None,
    outline_scale: float | None = None,
) -> Scene:
    th = get_theme(theme) if isinstance(theme, str) else theme
    prof = get_profile(profile, outline_mode=outline_mode, outline_scale=outline_scale)
    kind = shop_type.strip().lower()
    scene = make_scene(512, 512, title=title or f"Shop: {kind}")

    base = scene.get_layer("base")
    detail = scene.get_layer("detail")
    hi = scene.get_layer("highlight")

    gold = "#F0BE42"
    ruby = "#E6324B"
    sapphire = "#2E92FA"
    emerald = "#32C76E"
    amethyst = "#A84DF0"

    if prof.is_upgraded():
        from generators.shop_premium import draw_chest_3q_premium, draw_currency_pile_premium, draw_embossed_coin_premium

        if kind == "currency_pile":
            draw_currency_pile_premium(scene, base, detail, hi, gold, prof)
            return scene
        if kind == "coin_single":
            draw_embossed_coin_premium(scene, base, 256, 248, 152, 134, gold, prof, "sh_c1", thickness=30, emblem="crown")
            return scene
        if kind == "treasure_chest_wood":
            draw_chest_3q_premium(scene, base, detail, hi, "#7A4726", "#9EA6B2", gold, prof, overflow=False)
            return scene
        if kind == "treasure_chest_ornate":
            draw_chest_3q_premium(scene, base, detail, hi, "#6B3820", gold, "#38BDF8", prof, overflow=True)
            return scene

    if kind == "coin_single":
        draw_embossed_coin(scene, base, 256, 248, 152, 134, gold, "sh_c1", thickness=30, emblem="crown")

    elif kind == "coin_stack":
        # 5 stacked coins + 1 leaning foreground coin
        for idx, cy in enumerate([356, 314, 272, 230, 188]):
            draw_embossed_coin(scene, base if idx < 3 else detail, 236, cy, 118, 56, gold, f"stk_{idx}", thickness=26, emblem="star")
        draw_embossed_coin(scene, hi, 344, 344, 86, 78, gold, "stk_fg", thickness=20, emblem="crown")

    elif kind == "currency_pile":
        # Rich multi-stack treasure mound + overflowing front coins
        for idx, cy in enumerate([348, 308, 268, 228]):
            draw_embossed_coin(scene, base, 168, cy, 94, 46, gold, f"pl_l{idx}", thickness=24, emblem="star")
        for idx, cy in enumerate([328, 286, 244, 202, 160]):
            draw_embossed_coin(scene, base, 286, cy, 98, 48, gold, f"pl_c{idx}", thickness=24, emblem="crown")
        for idx, cy in enumerate([364, 324, 284]):
            draw_embossed_coin(scene, detail, 368, cy, 86, 42, gold, f"pl_r{idx}", thickness=22, emblem="diamond")
        draw_embossed_coin(scene, hi, 212, 376, 82, 42, gold, "pl_fg1", thickness=20, emblem="crown")
        draw_embossed_coin(scene, hi, 314, 392, 78, 40, gold, "pl_fg2", thickness=18, emblem="star")

    elif kind == "gem_bundle_small":
        draw_faceted_gem(scene, base, 178, 284, 72, 98, sapphire, "gbs1", cut="hex", outline_w=6.5)
        draw_faceted_gem(scene, detail, 332, 292, 68, 92, ruby, "gbs2", cut="diamond", outline_w=6.5)
        draw_faceted_gem(scene, hi, 256, 232, 86, 124, amethyst, "gbs3", cut="hex", outline_w=7.0)

    elif kind == "gem_bundle_large":
        # Grand radial cluster of 5 tiered gems + sparkles
        draw_faceted_gem(scene, base, 132, 298, 66, 92, emerald, "gbl1", cut="hex", outline_w=6.0)
        draw_faceted_gem(scene, base, 380, 298, 66, 92, sapphire, "gbl2", cut="hex", outline_w=6.0)
        draw_faceted_gem(scene, detail, 198, 236, 76, 108, ruby, "gbl3", cut="diamond", outline_w=6.5)
        draw_faceted_gem(scene, detail, 318, 236, 76, 108, amethyst, "gbl4", cut="diamond", outline_w=6.5)
        draw_faceted_gem(scene, hi, 256, 276, 92, 134, "#FF3B6B", "gbl5", cut="hex", outline_w=7.5)
        for sx, sy in [(112, 144), (398, 136), (256, 86)]:
            hi.add_path(poly_cmds([(sx, sy - 20), (sx + 6, sy - 6), (sx + 20, sy), (sx + 6, sy + 6), (sx, sy + 20), (sx - 6, sy + 6), (sx - 20, sy), (sx - 6, sy - 6)]), Style(fill="#FFFFFF"))

    elif kind == "treasure_chest_wood":
        _draw_open_chest(scene, base, detail, hi, "#7A4726", "#9EA6B2", gold, overflow=False)

    elif kind == "treasure_chest_ornate":
        _draw_open_chest(scene, base, detail, hi, "#5E1E2E", gold, "#38BDF8", overflow=True)

    elif kind == "loot_bag":
        g_bag = register_surface_gradient(scene, "lb_bg", "#B88450", "#54341C", angle_deg=135.0)
        g_rope = register_metal_gradient(scene, "lb_rp", gold, angle_deg=0.0, warm=True)
        # Plump cinched leather loot pouch
        pouch = [
            PathCmd("M", [204, 152]),
            PathCmd("C", [104, 212, 86, 336, 134, 404]),
            PathCmd("C", [176, 444, 336, 444, 378, 404]),
            PathCmd("C", [426, 336, 408, 212, 308, 152]),
            PathCmd("Z", []),
        ]
        neck = poly_cmds([(176, 86), (222, 114), (256, 76), (290, 114), (336, 86), (312, 156), (200, 156)])
        base.add_path(neck, Style(fill=g_bag, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
        base.add_path(pouch, Style(fill=g_bag, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
        detail.add_rect(182, 144, 148, 28, Style(fill=g_rope, stroke=DARK_INK, stroke_width=5.5), rx=10)
        # Coins spilling out beside bag
        draw_embossed_coin(scene, hi, 356, 386, 62, 34, gold, "lb_c1", thickness=14, emblem="star")
        draw_embossed_coin(scene, hi, 266, 302, 54, 48, gold, "lb_em", thickness=8, emblem="crown")

    elif kind == "reward_box":
        g_box = register_surface_gradient(scene, "rb_bx", "#8B2240", "#3B0D1D", angle_deg=135.0)
        g_rib = register_metal_gradient(scene, "rb_rb", gold, angle_deg=315.0, warm=True)
        base.add_rect(98, 198, 316, 232, Style(fill=g_box, stroke=DARK_INK, stroke_width=8.0), rx=16)
        base.add_rect(82, 142, 348, 72, Style(fill=g_box, stroke=DARK_INK, stroke_width=8.0), rx=14)
        detail.add_rect(226, 142, 60, 288, Style(fill=g_rib, stroke=DARK_INK, stroke_width=5.5))
        detail.add_rect(98, 286, 316, 46, Style(fill=g_rib, stroke=DARK_INK, stroke_width=5.0))
        # Ribbon bow loops on top
        hi.add_ellipse(196, 112, 54, 34, Style(fill=g_rib, stroke=DARK_INK, stroke_width=6.0))
        hi.add_ellipse(316, 112, 54, 34, Style(fill=g_rib, stroke=DARK_INK, stroke_width=6.0))
        hi.add_circle(256, 134, 24, Style(fill=g_rib, stroke=DARK_INK, stroke_width=5.5))

    elif kind == "premium_currency":
        # Royal sovereign crown-medallion with inlaid sapphire core
        g_gold = register_metal_gradient(scene, "pc_g", gold, angle_deg=315.0, warm=True)
        pts = [(256 + math.cos(math.radians(i * 45 - 90)) * 184, 256 + math.sin(math.radians(i * 45 - 90)) * 184) for i in range(8)]
        base.add_path(poly_cmds(pts), Style(fill=g_gold, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
        detail.add_circle(256, 256, 132, Style(fill="#241B30", stroke=DARK_INK, stroke_width=6.0))
        draw_faceted_gem(scene, hi, 256, 256, 74, 98, "#E84CF5", "pc_gem", cut="hex", outline_w=6.0)

    elif kind == "energy_resource":
        # Glowing crystal battery / lightning vial
        g_en = scene.add_gradient(linear_from_angle("en_g", 135.0, [GradientStop(0.0, "#FEF08A"), GradientStop(0.5, "#F59E0B"), GradientStop(1.0, "#EA580C")]))
        bolt = [(298, 62), (144, 266), (242, 266), (194, 448), (376, 224), (274, 224)]
        base.add_circle(256, 256, 178, Style(fill="#261B12", stroke=th.primary_metal, stroke_width=10.0))
        detail.add_path(poly_cmds(bolt), Style(fill=g_en, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
        hi.add_path(poly_cmds([(288, 92), (176, 250), (264, 250), (222, 404)], closed=False), Style(fill=None, stroke="#FFFFFF", stroke_width=6.0, stroke_linecap="round"))

    elif kind == "upgrade_material":
        # Forged blacksmith anvil + glowing rune ingot
        g_ir = register_metal_gradient(scene, "up_ir", "#8E99AB", angle_deg=315.0, warm=False)
        anvil = [
            (84, 232), (384, 232), (434, 266), (344, 304), (344, 372),
            (394, 412), (132, 412), (182, 372), (182, 304), (112, 276),
        ]
        base.add_path(poly_cmds(anvil), Style(fill=g_ir, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
        # Glowing runestone crystal floating above anvil
        draw_faceted_gem(scene, hi, 262, 146, 56, 74, "#F59E0B", "up_g", cut="hex", outline_w=5.5)

    elif kind == "resource_bundle":
        # Combined RPG supply crate: coin + gem + scroll
        draw_faceted_gem(scene, base, 178, 224, 72, 96, sapphire, "rb_g", cut="hex", outline_w=6.5)
        draw_embossed_coin(scene, detail, 316, 294, 96, 84, gold, "rb_c", thickness=22, emblem="crown")
        draw_faceted_gem(scene, hi, 198, 344, 58, 72, ruby, "rb_g2", cut="diamond", outline_w=5.5)

    elif kind == "shop_category":
        # Market stall awning + gold medallion
        g_aw = register_surface_gradient(scene, "sc_aw", "#D43242", "#7A1622", angle_deg=90.0)
        base.add_rect(108, 212, 296, 212, Style(fill="#382A24", stroke=DARK_INK, stroke_width=8.0), rx=12)
        for i in range(4):
            col = g_aw if i % 2 == 0 else "#F5E9D3"
            detail.add_rect(86 + i * 85, 108, 85, 114, Style(fill=col, stroke=DARK_INK, stroke_width=6.5), rx=14)
        draw_embossed_coin(scene, hi, 256, 326, 68, 62, gold, "sc_cn", thickness=14, emblem="star")

    elif kind == "sale_badge":
        # Wax-stamped serrated royal ribbon medallion (no baked text, localization-safe!)
        g_bd = scene.add_gradient(RadialGradientDef("sb_g", 0.4, 0.35, 0.65, stops=[GradientStop(0.0, "#FF6B6B"), GradientStop(0.5, "#D92638"), GradientStop(1.0, "#7A0E1B")]))
        g_gd = register_metal_gradient(scene, "sb_gd", gold, angle_deg=315.0, warm=True)
        # Hanging tails
        base.add_path(poly_cmds([(164, 326), (132, 448), (198, 412), (242, 452), (242, 326)]), Style(fill=g_gd, stroke=DARK_INK, stroke_width=7.0))
        base.add_path(poly_cmds([(348, 326), (380, 448), (314, 412), (270, 452), (270, 326)]), Style(fill=g_gd, stroke=DARK_INK, stroke_width=7.0))
        pts = [(256 + math.cos(math.radians(i * 15)) * (166 if i % 2 == 0 else 142),
                224 + math.sin(math.radians(i * 15)) * (166 if i % 2 == 0 else 142)) for i in range(24)]
        base.add_path(poly_cmds(pts), Style(fill=g_gd, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
        detail.add_circle(256, 224, 122, Style(fill=g_bd, stroke=DARK_INK, stroke_width=5.5))
        # Crisp star emblem (localization-ready, text goes on top in Unity)
        s_pts = [(256 + math.cos(math.radians(i * 36 - 90)) * (68 if i % 2 == 0 else 30),
                  224 + math.sin(math.radians(i * 36 - 90)) * (68 if i % 2 == 0 else 30)) for i in range(10)]
        hi.add_path(poly_cmds(s_pts), Style(fill="#FFF3B8", stroke=DARK_INK, stroke_width=4.5))
    else:
        raise KeyError(f"Unknown shop_type '{shop_type}'. Available: {', '.join(SHOP_TYPES)}")

    return scene


def _draw_open_chest(scene: Scene, base, detail, hi, wood_hex: str, trim_hex: str, gem_hex: str, overflow: bool) -> None:
    g_w = register_surface_gradient(scene, f"och_w_{int(overflow)}", mix_hex(wood_hex, "#FFFFFF", 0.16), mix_hex(wood_hex, "#0E0704", 0.50), angle_deg=90.0)
    g_t = register_metal_gradient(scene, f"och_t_{int(overflow)}", trim_hex, angle_deg=315.0, warm=True)
    # Open angled lid behind treasure
    base.add_path(poly_cmds([(102, 186), (132, 92), (380, 92), (410, 186)]), Style(fill=g_w, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    detail.add_path(poly_cmds([(118, 186), (144, 108), (368, 108), (394, 186)]), Style(fill="#24140E", stroke=DARK_INK, stroke_width=4.0))
    # Treasure heap inside
    if overflow:
        for cx, cy in [(178, 212), (256, 198), (334, 212), (218, 226), (296, 226)]:
            draw_embossed_coin(scene, detail, cx, cy, 48, 26, "#F0BE42", f"oc_{cx}_{cy}", thickness=10, emblem="star")
        draw_faceted_gem(scene, detail, 256, 168, 44, 56, gem_hex, "oc_gem", cut="hex", outline_w=4.5)
    else:
        for cx, cy in [(204, 222), (256, 212), (308, 222)]:
            draw_embossed_coin(scene, detail, cx, cy, 44, 24, "#F0BE42", f"oc2_{cx}", thickness=10, emblem="star")
    # Chest front box
    base.add_rect(88, 228, 336, 192, Style(fill=g_w, stroke=DARK_INK, stroke_width=8.0), rx=12)
    for bx in (122, 352):
        hi.add_rect(bx, 228, 38, 192, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=5)
    hi.add_rect(88, 224, 336, 26, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=5)
    hi.add_path(poly_cmds([(222, 220), (290, 220), (284, 304), (256, 324), (228, 304)]), Style(fill=g_t, stroke=DARK_INK, stroke_width=5.5))
    hi.add_circle(256, 268, 16, Style(fill=gem_hex if overflow else "#18141E", stroke=DARK_INK, stroke_width=3.5))
