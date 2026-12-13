"""Procedural Game Item Icon System.

Supports 14+ recurring RPG/action item categories with:
- Recognizable silhouettes readable from 32px to 256px
- Consistent top-left directional lighting (315 deg) & crisp dark game outlines
- Material customization (steel, gold, obsidian, bronze, mythril, ruby, emerald, sapphire)
- Configurable rarity presentation & optional separate background plate
- Foreground object isolation by default (transparent background)
"""

from __future__ import annotations

import math
from typing import Any

from engine.rendering_profiles import RenderingProfile, get_profile
from engine.themes import GameTheme, get_theme
from engine.v2_bridge import GradientStop, PathCmd, RadialGradientDef, Scene, Style, Transform, derive_tone_ramp, mix_hex
from generators.motifs import (
    DARK_INK,
    draw_embossed_coin,
    draw_faceted_gem,
    draw_icon_backdrop_plate,
    draw_potion_flask,
    make_scene,
    poly_cmds,
    register_metal_gradient,
    register_surface_gradient,
)

MATERIAL_SWATCHES: dict[str, str] = {
    "steel": "#B6C2D1",
    "iron": "#78808C",
    "gold": "#E3B64B",
    "bronze": "#C48448",
    "obsidian": "#3B364A",
    "mythril": "#8CD6F2",
    "crimson": "#D43242",
    "emerald": "#34B86A",
    "sapphire": "#327CE6",
    "amethyst": "#9A4EE6",
    "leather": "#8A5432",
    "wood": "#7A4C2A",
    "bone": "#E8DFC8",
}

ITEM_CATEGORIES = [
    "sword", "axe", "dagger", "spear",
    "shield", "bow", "staff",
    "helmet", "armor", "boots", "gloves",
    "ring", "necklace",
    "potion", "scroll", "spellbook",
    "gem", "ore", "wood", "leather", "fabric",
    "food", "key", "chest", "coins",
]


def _mat(name: str | None, fallback: str) -> str:
    if not name:
        return fallback
    if name.startswith("#"):
        return name
    return MATERIAL_SWATCHES.get(name.lower(), fallback)


def _apply_angle(scene: Scene, angle_deg: float) -> None:
    """Apply subtle orientation adjustment if requested (keeps centered at 256, 256)."""
    if abs(angle_deg) < 0.01:
        return
    for lname in ("base", "detail", "highlight"):
        grp = scene.get_layer(lname)
        grp.transform = Transform(rotate=angle_deg, cx=256.0, cy=256.0)


def build_item_icon(
    item_type: str,
    theme: GameTheme | str = "dark_fantasy_gothic",
    *,
    material: str | None = None,
    accent: str | None = None,
    rarity: str = "common",
    include_plate: bool = False,
    angle_offset_deg: float = 0.0,
    variant: int = 0,
    title: str | None = None,
    profile: RenderingProfile | str = "stylized_casual",
    outline_mode: str | None = None,
    outline_scale: float | None = None,
) -> Scene:
    """Build a canonical 512x512 V2 Scene for a game inventory item icon."""
    th = get_theme(theme) if isinstance(theme, str) else theme
    prof = get_profile(profile, outline_mode=outline_mode, outline_scale=outline_scale)
    kind = item_type.strip().lower()
    scene = make_scene(512, 512, title=title or f"Item: {kind}")

    if include_plate:
        draw_icon_backdrop_plate(scene, th, rarity=rarity)

    base = scene.get_layer("base")
    detail = scene.get_layer("detail")
    hi = scene.get_layer("highlight")

    primary_hex = _mat(material, th.secondary_metal if kind in ("sword", "axe", "dagger", "spear", "helmet", "armor") else th.primary_metal)
    trim_hex = th.primary_metal
    acc_hex = _mat(accent, th.rarity_color(rarity) if rarity != "common" else th.accent)

    if prof.is_upgraded():
        from generators.items_premium import (
            draw_helmet_premium,
            draw_potion_premium,
            draw_shield_premium,
            draw_spellbook_premium,
            draw_sword_premium,
        )
        from generators.shop_premium import draw_chest_3q_premium, draw_currency_pile_premium

        if kind == "sword":
            draw_sword_premium(scene, base, detail, hi, primary_hex, trim_hex, acc_hex, prof, variant=variant)
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "shield":
            draw_shield_premium(scene, base, detail, hi, primary_hex, trim_hex, acc_hex, prof)
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "helmet":
            draw_helmet_premium(scene, base, detail, hi, primary_hex, trim_hex, acc_hex, prof)
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "potion":
            liq = _mat(accent, "#D62839" if variant % 2 == 0 else "#2D7FF9")
            draw_potion_premium(scene, base, detail, hi, liq, trim_hex, prof, tag=f"p{variant}")
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "spellbook":
            draw_spellbook_premium(scene, base, detail, hi, _mat(material, "#5E2334"), trim_hex, acc_hex, prof)
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "chest":
            draw_chest_3q_premium(scene, base, detail, hi, _mat(material, "#734224"), trim_hex, acc_hex, prof, overflow=False)
            _apply_angle(scene, angle_offset_deg)
            return scene
        if kind == "coins":
            draw_currency_pile_premium(scene, base, detail, hi, _mat(material, "#E8B84B"), prof)
            _apply_angle(scene, angle_offset_deg)
            return scene

    if kind == "sword":
        _draw_sword(scene, base, detail, hi, primary_hex, trim_hex, acc_hex, variant=variant)
    elif kind == "axe":
        _draw_axe(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "dagger":
        _draw_dagger(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "spear":
        _draw_spear(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "shield":
        _draw_shield(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "bow":
        _draw_bow(scene, base, detail, hi, _mat(material, "#8A542B"), trim_hex, acc_hex)
    elif kind == "staff":
        _draw_staff(scene, base, detail, hi, _mat(material, "#694128"), trim_hex, acc_hex)
    elif kind == "helmet":
        _draw_helmet(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "armor":
        _draw_armor(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "boots":
        _draw_boots(scene, base, detail, hi, _mat(material, "#7A482A"), trim_hex, acc_hex)
    elif kind == "gloves":
        _draw_gloves(scene, base, detail, hi, primary_hex, trim_hex, acc_hex)
    elif kind == "ring":
        _draw_ring(scene, base, detail, hi, _mat(material, th.primary_metal), acc_hex)
    elif kind == "necklace":
        _draw_necklace(scene, base, detail, hi, _mat(material, th.primary_metal), acc_hex)
    elif kind == "potion":
        liq = _mat(accent, "#D62839" if variant % 2 == 0 else "#2D7FF9")
        draw_potion_flask(scene, base, detail, hi, liq, flask_shape="triangular" if variant % 2 == 1 else "round", metal_hex=trim_hex, tag=f"p{variant}")
    elif kind == "scroll":
        _draw_scroll(scene, base, detail, hi, _mat(material, "#E6D6B3"), trim_hex, acc_hex)
    elif kind == "spellbook":
        _draw_spellbook(scene, base, detail, hi, _mat(material, "#5E2334"), trim_hex, acc_hex)
    elif kind == "gem":
        draw_faceted_gem(scene, base, 256, 256, 138, 178, _mat(accent or material, "#D92B4B"), "item_gem", cut="hex" if variant % 2 else "diamond", outline_w=7.5)
    elif kind == "ore":
        _draw_ore(scene, base, detail, hi, _mat(material, "#4B4E5C"), _mat(accent, "#E8B84B"))
    elif kind == "wood":
        _draw_wood(scene, base, detail, hi, _mat(material, "#8A5430"))
    elif kind == "leather":
        _draw_leather(scene, base, detail, hi, _mat(material, "#8E522C"), trim_hex)
    elif kind == "fabric":
        _draw_fabric(scene, base, detail, hi, _mat(material, "#7D2B42"), trim_hex)
    elif kind == "food":
        _draw_food(scene, base, detail, hi, _mat(material, "#C45B33"))
    elif kind == "key":
        _draw_key(scene, base, detail, hi, _mat(material, th.primary_metal), acc_hex)
    elif kind == "chest":
        _draw_chest(scene, base, detail, hi, _mat(material, "#734224"), trim_hex, acc_hex)
    elif kind == "coins":
        _draw_coins(scene, base, detail, hi, _mat(material, "#E8B84B"))
    else:
        raise KeyError(f"Unknown item_type '{item_type}'. Available: {', '.join(ITEM_CATEGORIES)}")

    _apply_angle(scene, angle_offset_deg)
    return scene


# ---------------------------------------------------------------------------
# Detailed Subject-Specific Constructors (45-deg RPG canonical framing)
# ---------------------------------------------------------------------------

def _draw_sword(scene: Scene, base, detail, hi, blade_hex: str, guard_hex: str, gem_hex: str, variant: int = 0) -> None:
    ramp = derive_tone_ramp(blade_hex, warm_light=False)
    g_blade_l = register_metal_gradient(scene, "sw_bl_l", ramp["light"], angle_deg=315.0, warm=False)
    g_blade_r = register_metal_gradient(scene, "sw_bl_r", ramp["shadow"], angle_deg=135.0, warm=False)
    g_guard = register_metal_gradient(scene, "sw_grd", guard_hex, angle_deg=315.0, warm=True)

    # Diagonal broadsword from bottom-left (104, 408) to top-right (430, 82)
    # Full blade outer silhouette
    blade_pts = [(190, 270), (382, 78), (434, 76), (432, 128), (240, 320)]
    base.add_path(poly_cmds(blade_pts), Style(fill=g_blade_r, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Lit upper bevel half
    lit_half = [(190, 270), (382, 78), (434, 76), (215, 295)]
    detail.add_path(poly_cmds(lit_half), Style(fill=g_blade_l))
    # Central recessed fuller groove
    detail.add_line(228, 282, 376, 134, Style(stroke=ramp["deep_shadow"], stroke_width=7.0, stroke_linecap="round"))
    detail.add_line(230, 280, 374, 136, Style(stroke=ramp["highlight"], stroke_width=2.0, stroke_opacity=0.65, stroke_linecap="round"))
    # Razor edge specular glint
    hi.add_line(202, 258, 384, 76, Style(stroke="#FFFFFF", stroke_width=3.5, stroke_opacity=0.85, stroke_linecap="round"))

    # Leather-wrapped grip
    grip_pts = [(110, 372), (176, 306), (204, 334), (138, 400)]
    base.add_path(poly_cmds(grip_pts), Style(fill="#522B1E", stroke=DARK_INK, stroke_width=7.0, stroke_linejoin="round"))
    for t in (0.25, 0.5, 0.75):
        gx = 116 + (176 - 116) * t
        gy = 368 + (308 - 368) * t
        detail.add_line(gx, gy, gx + 28, gy + 28, Style(stroke="#24120C", stroke_width=4.0))
        detail.add_line(gx + 3, gy - 2, gx + 24, gy + 19, Style(stroke="#8F553D", stroke_width=2.2))

    # Ornate winged crossguard
    guard_pts = [
        (132, 224), (164, 240), (222, 298), (272, 348),
        (288, 380), (254, 372), (206, 326), (144, 264),
    ]
    base.add_path(poly_cmds(guard_pts), Style(fill=g_guard, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Crossguard central gem
    draw_faceted_gem(scene, detail, 206, 304, 20, 20, gem_hex, "sw_gem", cut="diamond", outline_w=3.5)

    # Pommel
    base.add_circle(114, 396, 26, Style(fill=g_guard, stroke=DARK_INK, stroke_width=7.0))
    detail.add_circle(114, 396, 12, Style(fill=gem_hex, stroke=DARK_INK, stroke_width=2.8))
    hi.add_circle(106, 388, 6, Style(fill="#FFFFFF", fill_opacity=0.80))


def _draw_axe(scene: Scene, base, detail, hi, blade_hex: str, trim_hex: str, acc_hex: str) -> None:
    ramp = derive_tone_ramp(blade_hex, warm_light=False)
    g_blade = register_metal_gradient(scene, "axe_bl", blade_hex, angle_deg=315.0, warm=False)
    g_trim = register_metal_gradient(scene, "axe_tr", trim_hex, angle_deg=315.0, warm=True)
    g_haft = register_surface_gradient(scene, "axe_hf", "#8C5934", "#3E2312", angle_deg=135.0)

    # Curved battleaxe haft (bottom-left to top-right)
    haft = [(92, 412), (378, 126), (402, 150), (116, 436)]
    base.add_path(poly_cmds(haft), Style(fill=g_haft, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Grip wraps
    for t in (0.14, 0.22, 0.30):
        x0 = 96 + 280 * t
        y0 = 408 - 280 * t
        detail.add_line(x0, y0, x0 + 24, y0 + 24, Style(stroke=DARK_INK, stroke_width=5.0))
        detail.add_line(x0 + 3, y0 - 2, x0 + 22, y0 + 17, Style(stroke=trim_hex, stroke_width=2.5))

    # Double-beveled crescent axe head
    head = [
        PathCmd("M", [270, 152]),
        PathCmd("C", [320, 90, 396, 74, 436, 108]),
        PathCmd("C", [428, 186, 398, 266, 326, 314]),
        PathCmd("C", [318, 256, 294, 224, 246, 208]),
        PathCmd("Z", []),
    ]
    base.add_path(head, Style(fill=g_blade, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))

    # Razor edge bevel band
    edge = [
        PathCmd("M", [416, 98]),
        PathCmd("C", [438, 114, 434, 184, 398, 252]),
        PathCmd("C", [372, 292, 344, 308, 326, 314]),
        PathCmd("C", [358, 272, 388, 212, 404, 122]),
        PathCmd("Z", []),
    ]
    detail.add_path(edge, Style(fill=ramp["highlight"], fill_opacity=0.85))
    hi.add_path(
        [PathCmd("M", [424, 114]), PathCmd("C", [418, 184, 390, 248, 338, 300])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=4.0, stroke_opacity=0.90, stroke_linecap="round"),
    )

    # Ornate collar socket + back spike
    base.add_path(poly_cmds([(242, 178), (296, 124), (326, 154), (272, 208)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    base.add_path(poly_cmds([(258, 162), (204, 108), (276, 144)]), Style(fill=g_blade, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
    detail.add_circle(284, 166, 14, Style(fill=acc_hex, stroke=DARK_INK, stroke_width=3.5))
    # Butt cap
    base.add_circle(104, 424, 20, Style(fill=g_trim, stroke=DARK_INK, stroke_width=6.5))


def _draw_dagger(scene: Scene, base, detail, hi, blade_hex: str, guard_hex: str, gem_hex: str) -> None:
    ramp = derive_tone_ramp(blade_hex, warm_light=False)
    g_blade = register_metal_gradient(scene, "dag_bl", blade_hex, angle_deg=315.0, warm=False)
    g_guard = register_metal_gradient(scene, "dag_gr", guard_hex, angle_deg=315.0, warm=True)

    # Curved wicked stiletto/ritual blade
    blade = [
        PathCmd("M", [210, 266]),
        PathCmd("Q", [318, 134, 424, 90]),
        PathCmd("Q", [380, 198, 250, 304]),
        PathCmd("Z", []),
    ]
    base.add_path(blade, Style(fill=g_blade, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    detail.add_path(
        [PathCmd("M", [216, 264]), PathCmd("Q", [320, 146, 420, 94]), PathCmd("L", [232, 286]), PathCmd("Z", [])],
        Style(fill=ramp["highlight"], fill_opacity=0.78),
    )
    hi.add_path([PathCmd("M", [236, 240]), PathCmd("Q", [324, 144, 412, 98])], Style(fill=None, stroke="#FFFFFF", stroke_width=3.2, stroke_opacity=0.88))

    # Compact S-curve guard & grip
    base.add_path(poly_cmds([(160, 238), (274, 352), (254, 366), (146, 258)]), Style(fill=g_guard, stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    base.add_path(poly_cmds([(114, 366), (186, 294), (216, 324), (144, 396)]), Style(fill="#382230", stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    base.add_circle(122, 390, 22, Style(fill=g_guard, stroke=DARK_INK, stroke_width=6.0))
    draw_faceted_gem(scene, detail, 206, 306, 18, 18, gem_hex, "dag_gem", outline_w=3.0)


def _draw_spear(scene: Scene, base, detail, hi, blade_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_blade = register_metal_gradient(scene, "sp_bl", blade_hex, angle_deg=315.0, warm=False)
    g_trim = register_metal_gradient(scene, "sp_tr", trim_hex, angle_deg=315.0, warm=True)
    # Long polearm shaft
    base.add_path(poly_cmds([(78, 422), (318, 182), (336, 200), (96, 440)]), Style(fill="#6E4427", stroke=DARK_INK, stroke_width=7.0, stroke_linejoin="round"))
    # Leaf-shaped spearhead
    head = [(290, 174), (366, 114), (438, 74), (398, 146), (338, 222), (314, 198)]
    base.add_path(poly_cmds(head), Style(fill=g_blade, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    detail.add_line(314, 198, 428, 84, Style(stroke="#FFFFFF", stroke_width=3.5, stroke_opacity=0.80))
    # Socket + tassel
    base.add_path(poly_cmds([(274, 210), (308, 176), (332, 200), (298, 234)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=6.0))
    tassel = [PathCmd("M", [298, 230]), PathCmd("Q", [318, 276, 294, 314]), PathCmd("Q", [274, 276, 282, 226]), PathCmd("Z", [])]
    detail.add_path(tassel, Style(fill=acc_hex, stroke=DARK_INK, stroke_width=5.0))


def _draw_shield(scene: Scene, base, detail, hi, body_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_trim = register_metal_gradient(scene, "sh_tr", trim_hex, angle_deg=315.0, warm=True)
    g_body = register_surface_gradient(scene, "sh_bd", mix_hex(body_hex, "#FFFFFF", 0.14), mix_hex(body_hex, "#0A0910", 0.45), angle_deg=135.0)
    g_acc = register_surface_gradient(scene, "sh_ac", mix_hex(acc_hex, "#FFFFFF", 0.18), mix_hex(acc_hex, "#0A060E", 0.42), angle_deg=135.0)

    outer = [
        PathCmd("M", [256, 62]),
        PathCmd("Q", [350, 86, 412, 92]),
        PathCmd("C", [418, 238, 378, 372, 256, 450]),
        PathCmd("C", [134, 372, 94, 238, 100, 92]),
        PathCmd("Q", [162, 86, 256, 62]),
        PathCmd("Z", []),
    ]
    inner = [
        PathCmd("M", [256, 92]),
        PathCmd("Q", [336, 112, 384, 118]),
        PathCmd("C", [388, 236, 356, 348, 256, 416]),
        PathCmd("C", [156, 348, 124, 236, 128, 118]),
        PathCmd("Q", [176, 112, 256, 92]),
        PathCmd("Z", []),
    ]
    base.add_path(outer, Style(fill=g_trim, stroke=DARK_INK, stroke_width=8.5, stroke_linejoin="round"))
    base.add_path(inner, Style(fill=g_body, stroke=DARK_INK, stroke_width=4.5))

    # Heraldic vertical split & chevron accent
    detail.add_path(
        [PathCmd("M", [256, 94]), PathCmd("Q", [336, 112, 382, 118]), PathCmd("C", [386, 236, 354, 346, 256, 414]), PathCmd("Z", [])],
        Style(fill=g_acc, fill_opacity=0.82),
    )
    # Central iron cross reinforcement & domed umbo boss
    detail.add_rect(240, 94, 32, 320, Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.0))
    detail.add_rect(128, 206, 256, 32, Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.0))
    detail.add_circle(256, 222, 42, Style(fill=g_trim, stroke=DARK_INK, stroke_width=6.0))
    draw_faceted_gem(scene, hi, 256, 222, 20, 20, acc_hex, "sh_gem", outline_w=3.0)

    # Rivets along rim
    for rx, ry in [(116, 122), (396, 122), (118, 224), (394, 224), (168, 354), (344, 354), (256, 432)]:
        hi.add_circle(rx, ry, 6.5, Style(fill="#FFF2CC", stroke=DARK_INK, stroke_width=2.0))


def _draw_bow(scene: Scene, base, detail, hi, wood_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_wood = register_metal_gradient(scene, "bow_w", wood_hex, angle_deg=315.0, warm=True)
    g_trim = register_metal_gradient(scene, "bow_t", trim_hex, angle_deg=315.0, warm=True)
    # Bowstring
    base.add_line(146, 102, 410, 366, Style(stroke="#E8DFC8", stroke_width=4.5))
    # Recurved limbs
    limb = [
        PathCmd("M", [136, 106]),
        PathCmd("C", [230, 74, 344, 114, 398, 198]),
        PathCmd("C", [434, 254, 434, 322, 404, 376]),
        PathCmd("L", [378, 358]),
        PathCmd("C", [400, 312, 398, 256, 366, 210]),
        PathCmd("C", [320, 144, 228, 110, 152, 132]),
        PathCmd("Z", []),
    ]
    base.add_path(limb, Style(fill=g_wood, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Central riser grip
    detail.add_path(poly_cmds([(324, 140), (376, 192), (350, 218), (298, 166)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=5.5))
    # Nocked glowing arrow
    detail.add_line(110, 402, 396, 116, Style(stroke="#A87846", stroke_width=8.0, stroke_linecap="round"))
    detail.add_path(poly_cmds([(366, 114), (424, 88), (398, 146)]), Style(fill=acc_hex, stroke=DARK_INK, stroke_width=5.0))
    detail.add_path(poly_cmds([(96, 380), (144, 368), (112, 400)]), Style(fill="#F0E6D2", stroke=DARK_INK, stroke_width=3.5))
    detail.add_path(poly_cmds([(132, 416), (144, 368), (112, 400)]), Style(fill="#F0E6D2", stroke=DARK_INK, stroke_width=3.5))


def _draw_staff(scene: Scene, base, detail, hi, wood_hex: str, trim_hex: str, gem_hex: str) -> None:
    g_trim = register_metal_gradient(scene, "st_tr", trim_hex, angle_deg=315.0, warm=True)
    # Gnarled/carved diagonal staff shaft
    base.add_path(poly_cmds([(86, 414), (316, 184), (338, 206), (108, 436)]), Style(fill=wood_hex, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Ornate crescent finial cradle
    cradle = [
        PathCmd("M", [292, 186]),
        PathCmd("C", [274, 118, 336, 62, 416, 78]),
        PathCmd("C", [358, 102, 344, 146, 368, 174]),
        PathCmd("C", [396, 198, 436, 172, 444, 128]),
        PathCmd("C", [454, 198, 394, 246, 324, 218]),
        PathCmd("Z", []),
    ]
    base.add_path(cradle, Style(fill=g_trim, stroke=DARK_INK, stroke_width=7.0, stroke_linejoin="round"))
    # Floating arcane crystal in cradle
    draw_faceted_gem(scene, hi, 376, 134, 44, 56, gem_hex, "st_gem", cut="hex", outline_w=5.5)


def _draw_helmet(scene: Scene, base, detail, hi, metal_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_metal = register_metal_gradient(scene, "hlm_m", metal_hex, angle_deg=315.0, warm=False)
    g_trim = register_metal_gradient(scene, "hlm_t", trim_hex, angle_deg=315.0, warm=True)
    # Flowing crest plume
    plume = [
        PathCmd("M", [244, 96]),
        PathCmd("C", [220, 48, 326, 46, 372, 108]),
        PathCmd("C", [330, 106, 294, 118, 276, 134]),
        PathCmd("Z", []),
    ]
    base.add_path(plume, Style(fill=acc_hex, stroke=DARK_INK, stroke_width=7.0))
    # Greathelm dome + cheek guards
    dome = [
        PathCmd("M", [122, 248]),
        PathCmd("C", [122, 122, 186, 84, 256, 84]),
        PathCmd("C", [326, 84, 390, 122, 390, 248]),
        PathCmd("L", [378, 404]),
        PathCmd("L", [286, 434]),
        PathCmd("L", [272, 306]),
        PathCmd("L", [240, 306]),
        PathCmd("L", [226, 434]),
        PathCmd("L", [134, 404]),
        PathCmd("Z", []),
    ]
    base.add_path(dome, Style(fill=g_metal, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Dark interior visor recess
    detail.add_path(poly_cmds([(160, 232), (352, 232), (338, 282), (274, 292), (274, 412), (238, 412), (238, 292), (174, 282)]), Style(fill="#0E0C14", stroke=DARK_INK, stroke_width=4.0))
    # Gold T-visor trim & brow ridge
    detail.add_path(poly_cmds([(140, 214), (256, 194), (372, 214), (366, 238), (256, 220), (146, 238)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.5))
    detail.add_rect(244, 86, 24, 126, Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.0), rx=6)
    # Specular dome highlight
    hi.add_path([PathCmd("M", [164, 174]), PathCmd("Q", [192, 124, 234, 114])], Style(fill=None, stroke="#FFFFFF", stroke_width=7.5, stroke_opacity=0.72, stroke_linecap="round"))


def _draw_armor(scene: Scene, base, detail, hi, metal_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_metal = register_metal_gradient(scene, "arm_m", metal_hex, angle_deg=315.0, warm=False)
    g_trim = register_metal_gradient(scene, "arm_t", trim_hex, angle_deg=315.0, warm=True)
    # Layered pauldrons
    base.add_ellipse(126, 168, 64, 52, Style(fill=g_metal, stroke=DARK_INK, stroke_width=7.5))
    base.add_ellipse(386, 168, 64, 52, Style(fill=g_metal, stroke=DARK_INK, stroke_width=7.5))
    # Sculpted cuirass breastplate
    chest = [
        PathCmd("M", [158, 118]),
        PathCmd("Q", [256, 152, 354, 118]),
        PathCmd("L", [374, 230]),
        PathCmd("L", [336, 364]),
        PathCmd("L", [256, 424]),
        PathCmd("L", [176, 364]),
        PathCmd("L", [138, 230]),
        PathCmd("Z", []),
    ]
    base.add_path(chest, Style(fill=g_metal, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Trim ribs & waist tasset plates
    detail.add_path(poly_cmds([(168, 336), (256, 364), (344, 336), (336, 368), (256, 398), (176, 368)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.5))
    detail.add_path(poly_cmds([(152, 134), (256, 168), (360, 134), (354, 158), (256, 192), (158, 158)]), Style(fill=g_trim, stroke=DARK_INK, stroke_width=4.0))
    draw_faceted_gem(scene, hi, 256, 238, 26, 34, acc_hex, "arm_gem", outline_w=4.0)
    hi.add_line(184, 206, 224, 296, Style(stroke="#FFFFFF", stroke_width=6.0, stroke_opacity=0.65, stroke_linecap="round"))


def _draw_boots(scene: Scene, base, detail, hi, leather_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_lth = register_surface_gradient(scene, "bt_l", mix_hex(leather_hex, "#FFFFFF", 0.20), mix_hex(leather_hex, "#0A0605", 0.48), angle_deg=135.0)
    g_tr = register_metal_gradient(scene, "bt_t", trim_hex, angle_deg=315.0, warm=True)
    boot = [
        PathCmd("M", [160, 94]),
        PathCmd("L", [304, 94]),
        PathCmd("L", [294, 286]),
        PathCmd("C", [346, 304, 412, 326, 424, 374]),
        PathCmd("L", [420, 414]),
        PathCmd("L", [148, 414]),
        PathCmd("L", [148, 360]),
        PathCmd("L", [168, 296]),
        PathCmd("Z", []),
    ]
    base.add_path(boot, Style(fill=g_lth, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Folded cuff + iron toe cap & sole
    detail.add_rect(146, 86, 170, 56, Style(fill=g_tr, stroke=DARK_INK, stroke_width=6.5), rx=12)
    detail.add_rect(144, 388, 280, 30, Style(fill="#221916", stroke=DARK_INK, stroke_width=5.5), rx=8)
    detail.add_path([PathCmd("M", [344, 314]), PathCmd("Q", [412, 330, 422, 386]), PathCmd("L", [350, 386]), PathCmd("Z", [])], Style(fill=g_tr, stroke=DARK_INK, stroke_width=5.0))
    detail.add_rect(164, 232, 134, 22, Style(fill=g_tr, stroke=DARK_INK, stroke_width=4.0), rx=4)


def _draw_gloves(scene: Scene, base, detail, hi, metal_hex: str, trim_hex: str, acc_hex: str) -> None:
    g_m = register_metal_gradient(scene, "glv_m", metal_hex, angle_deg=315.0, warm=False)
    g_t = register_metal_gradient(scene, "glv_t", trim_hex, angle_deg=315.0, warm=True)
    # Armored gauntlet cuff + articulated fingers
    base.add_path(poly_cmds([(146, 260), (356, 260), (336, 428), (166, 428)]), Style(fill=g_m, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    for fx, fh in [(166, 114), (212, 92), (258, 96), (304, 122)]:
        base.add_rect(fx, fh, 40, 160, Style(fill=g_m, stroke=DARK_INK, stroke_width=7.0), rx=16)
    base.add_rect(112, 198, 56, 98, Style(fill=g_m, stroke=DARK_INK, stroke_width=7.0), rx=18)
    detail.add_rect(152, 246, 200, 32, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=8)
    detail.add_rect(162, 376, 180, 28, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=6)
    draw_faceted_gem(scene, hi, 252, 324, 22, 22, acc_hex, "glv_gem", outline_w=3.5)


def _draw_ring(scene: Scene, base, detail, hi, metal_hex: str, gem_hex: str) -> None:
    g_m = register_metal_gradient(scene, "rng_m", metal_hex, angle_deg=315.0, warm=True)
    # Thick sculpted signet band (outer + inner cutout illusion using stroke)
    base.add_ellipse(256, 294, 134, 122, Style(fill=None, stroke=DARK_INK, stroke_width=52.0))
    detail.add_ellipse(256, 294, 134, 122, Style(fill=None, stroke=g_m, stroke_width=36.0))
    # Prong bezel setting at crown
    detail.add_path(poly_cmds([(194, 152), (318, 152), (296, 212), (216, 212)]), Style(fill=g_m, stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    draw_faceted_gem(scene, hi, 256, 142, 66, 56, gem_hex, "rng_gem", cut="hex", outline_w=6.5)


def _draw_necklace(scene: Scene, base, detail, hi, metal_hex: str, gem_hex: str) -> None:
    g_m = register_metal_gradient(scene, "nck_m", metal_hex, angle_deg=315.0, warm=True)
    # Chain arc with bead links
    chain = [PathCmd("M", [112, 92]), PathCmd("C", [112, 236, 180, 286, 256, 286]), PathCmd("C", [332, 286, 400, 236, 400, 92])]
    base.add_path(chain, Style(fill=None, stroke=DARK_INK, stroke_width=18.0, stroke_linecap="round"))
    detail.add_path(chain, Style(fill=None, stroke=g_m, stroke_width=9.0, stroke_linecap="round"))
    # Ornate pendant bezel
    base.add_ellipse(256, 354, 78, 92, Style(fill=g_m, stroke=DARK_INK, stroke_width=7.5))
    draw_faceted_gem(scene, hi, 256, 354, 52, 66, gem_hex, "nck_gem", cut="diamond", outline_w=5.0)


def _draw_scroll(scene: Scene, base, detail, hi, paper_hex: str, trim_hex: str, seal_hex: str) -> None:
    g_p = register_surface_gradient(scene, "scr_p", mix_hex(paper_hex, "#FFFFFF", 0.22), mix_hex(paper_hex, "#6E5232", 0.35), angle_deg=135.0)
    g_t = register_metal_gradient(scene, "scr_t", trim_hex, angle_deg=0.0, warm=True)
    # Unrolled parchment body
    base.add_rect(114, 114, 284, 284, Style(fill=g_p, stroke=DARK_INK, stroke_width=7.5), rx=12)
    # Top & bottom wooden/gold scroll rollers
    base.add_rect(82, 82, 348, 52, Style(fill=g_p, stroke=DARK_INK, stroke_width=7.5), rx=24)
    base.add_rect(82, 378, 348, 52, Style(fill=g_p, stroke=DARK_INK, stroke_width=7.5), rx=24)
    detail.add_rect(64, 92, 28, 32, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=6)
    detail.add_rect(420, 92, 28, 32, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=6)
    detail.add_rect(64, 388, 28, 32, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=6)
    detail.add_rect(420, 388, 28, 32, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.0), rx=6)
    # Arcane geometric rune glyph (no fake text)
    detail.add_circle(256, 256, 62, Style(fill=None, stroke=seal_hex, stroke_width=6.0))
    detail.add_path(poly_cmds([(256, 196), (308, 286), (204, 286)]), Style(fill=None, stroke=seal_hex, stroke_width=5.0))
    detail.add_path(poly_cmds([(256, 316), (308, 226), (204, 226)]), Style(fill=None, stroke=seal_hex, stroke_width=5.0))
    # Wax seal
    hi.add_circle(344, 348, 30, Style(fill=seal_hex, stroke=DARK_INK, stroke_width=5.5))
    hi.add_circle(344, 348, 17, Style(fill=mix_hex(seal_hex, "#FFFFFF", 0.25), stroke=DARK_INK, stroke_width=2.5))


def _draw_spellbook(scene: Scene, base, detail, hi, cover_hex: str, trim_hex: str, gem_hex: str) -> None:
    g_cov = register_surface_gradient(scene, "bk_c", mix_hex(cover_hex, "#FFFFFF", 0.16), mix_hex(cover_hex, "#0A050C", 0.45), angle_deg=135.0)
    g_tr = register_metal_gradient(scene, "bk_t", trim_hex, angle_deg=315.0, warm=True)
    # Thick page block visible on right/bottom
    base.add_rect(126, 98, 294, 342, Style(fill="#E8DCBE", stroke=DARK_INK, stroke_width=7.5), rx=14)
    # Front leather cover
    base.add_rect(96, 76, 296, 344, Style(fill=g_cov, stroke=DARK_INK, stroke_width=8.0), rx=16)
    # Spine ridge & gold bands
    detail.add_rect(96, 76, 48, 344, Style(fill=mix_hex(cover_hex, "#000000", 0.32), stroke=DARK_INK, stroke_width=5.5), rx=12)
    for by in (124, 232, 340):
        detail.add_rect(96, by, 52, 24, Style(fill=g_tr, stroke=DARK_INK, stroke_width=4.0), rx=4)
    # Metal corner clasps
    for cx, cy in [(342, 76), (342, 370)]:
        detail.add_rect(cx, cy, 50, 50, Style(fill=g_tr, stroke=DARK_INK, stroke_width=5.0), rx=8)
    # Central medallion & gem
    detail.add_circle(266, 248, 62, Style(fill=g_tr, stroke=DARK_INK, stroke_width=6.0))
    draw_faceted_gem(scene, hi, 266, 248, 36, 46, gem_hex, "bk_gem", cut="hex", outline_w=4.5)


def _draw_ore(scene: Scene, base, detail, hi, rock_hex: str, vein_hex: str) -> None:
    g_rock = register_surface_gradient(scene, "ore_r", mix_hex(rock_hex, "#FFFFFF", 0.18), mix_hex(rock_hex, "#08090E", 0.55), angle_deg=135.0)
    g_vein = register_metal_gradient(scene, "ore_v", vein_hex, angle_deg=315.0, warm=True)
    chunk = [(118, 372), (96, 246), (172, 128), (308, 102), (416, 188), (402, 342), (288, 418)]
    base.add_path(poly_cmds(chunk), Style(fill=g_rock, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Rock facet planes
    detail.add_path(poly_cmds([(172, 128), (308, 102), (264, 240), (144, 232)]), Style(fill=mix_hex(rock_hex, "#FFFFFF", 0.25), fill_opacity=0.45))
    detail.add_path(poly_cmds([(264, 240), (416, 188), (402, 342), (288, 418)]), Style(fill="#0A0B10", fill_opacity=0.35))
    # Protruding metallic ore nuggets
    for pts in [
        [(188, 198), (242, 170), (254, 224), (196, 242)],
        [(294, 256), (366, 226), (374, 294), (304, 316)],
        [(162, 306), (226, 292), (234, 348), (170, 358)],
    ]:
        hi.add_path(poly_cmds(pts), Style(fill=g_vein, stroke=DARK_INK, stroke_width=5.0, stroke_linejoin="round"))


def _draw_wood(scene: Scene, base, detail, hi, wood_hex: str) -> None:
    g_bark = register_surface_gradient(scene, "wd_b", mix_hex(wood_hex, "#FFFFFF", 0.16), mix_hex(wood_hex, "#140A05", 0.50), angle_deg=90.0)
    # 3 stacked timber logs with cut end-grain rings
    for lx, ly in [(170, 292), (314, 292), (242, 192)]:
        base.add_path(poly_cmds([(lx - 96, ly - 44), (lx + 42, ly - 78), (lx + 96, ly + 22), (lx - 42, ly + 56)]), Style(fill=g_bark, stroke=DARK_INK, stroke_width=7.0, stroke_linejoin="round"))
        detail.add_ellipse(lx - 66, ly + 6, 46, 54, Style(fill="#D6B07E", stroke=DARK_INK, stroke_width=6.5))
        detail.add_ellipse(lx - 66, ly + 6, 28, 34, Style(fill=None, stroke="#9E7246", stroke_width=3.5))
        detail.add_ellipse(lx - 66, ly + 6, 12, 15, Style(fill=None, stroke="#825A34", stroke_width=3.0))


def _draw_leather(scene: Scene, base, detail, hi, leather_hex: str, trim_hex: str) -> None:
    g_l = register_surface_gradient(scene, "lth_g", mix_hex(leather_hex, "#FFFFFF", 0.20), mix_hex(leather_hex, "#140905", 0.45), angle_deg=135.0)
    hide = [
        PathCmd("M", [134, 102]), PathCmd("Q", [256, 134, 378, 102]),
        PathCmd("Q", [354, 246, 396, 398]), PathCmd("Q", [256, 372, 116, 398]),
        PathCmd("Q", [158, 246, 134, 102]), PathCmd("Z", []),
    ]
    base.add_path(hide, Style(fill=g_l, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Tied strap band
    detail.add_rect(128, 232, 256, 46, Style(fill=trim_hex, stroke=DARK_INK, stroke_width=5.5), rx=10)
    hi.add_rect(236, 224, 40, 62, Style(fill="#E8C066", stroke=DARK_INK, stroke_width=4.5), rx=6)


def _draw_fabric(scene: Scene, base, detail, hi, cloth_hex: str, trim_hex: str) -> None:
    g_c = register_surface_gradient(scene, "fab_c", mix_hex(cloth_hex, "#FFFFFF", 0.24), mix_hex(cloth_hex, "#0A040A", 0.45), angle_deg=135.0)
    # Rolled bolt of royal fabric
    base.add_rect(112, 152, 288, 210, Style(fill=g_c, stroke=DARK_INK, stroke_width=8.0), rx=32)
    detail.add_ellipse(144, 257, 46, 105, Style(fill=mix_hex(cloth_hex, "#000000", 0.35), stroke=DARK_INK, stroke_width=6.5))
    detail.add_ellipse(144, 257, 24, 58, Style(fill=trim_hex, stroke=DARK_INK, stroke_width=4.0))
    # Gold hem trim
    hi.add_rect(210, 152, 34, 210, Style(fill=trim_hex, stroke=DARK_INK, stroke_width=4.0))


def _draw_food(scene: Scene, base, detail, hi, meat_hex: str) -> None:
    g_m = register_surface_gradient(scene, "fd_m", mix_hex(meat_hex, "#FFE2A8", 0.25), mix_hex(meat_hex, "#240B06", 0.48), angle_deg=315.0)
    # Bone sticking out bottom-left
    base.add_line(112, 396, 244, 264, Style(stroke=DARK_INK, stroke_width=44.0, stroke_linecap="round"))
    base.add_line(112, 396, 244, 264, Style(stroke="#EDE4CE", stroke_width=30.0, stroke_linecap="round"))
    base.add_circle(98, 384, 22, Style(fill="#EDE4CE", stroke=DARK_INK, stroke_width=6.5))
    base.add_circle(126, 412, 22, Style(fill="#EDE4CE", stroke=DARK_INK, stroke_width=6.5))
    # Roasted meat haunch
    haunch = [
        PathCmd("M", [198, 218]),
        PathCmd("C", [234, 114, 356, 86, 404, 134]),
        PathCmd("C", [448, 182, 418, 304, 314, 336]),
        PathCmd("C", [244, 356, 174, 288, 198, 218]),
        PathCmd("Z", []),
    ]
    base.add_path(haunch, Style(fill=g_m, stroke=DARK_INK, stroke_width=8.0))
    # Glaze highlights & sear marks
    hi.add_ellipse(294, 172, 44, 22, Style(fill="#FFE8C2", fill_opacity=0.65))
    detail.add_line(266, 228, 338, 198, Style(stroke="#4A1A0C", stroke_width=6.0, stroke_linecap="round"))
    detail.add_line(288, 266, 362, 236, Style(stroke="#4A1A0C", stroke_width=6.0, stroke_linecap="round"))


def _draw_key(scene: Scene, base, detail, hi, metal_hex: str, gem_hex: str) -> None:
    g_m = register_metal_gradient(scene, "key_m", metal_hex, angle_deg=315.0, warm=True)
    # Ornate gothic bow (handle) at top-right, bit at bottom-left
    base.add_circle(344, 168, 86, Style(fill=g_m, stroke=DARK_INK, stroke_width=8.0))
    detail.add_circle(344, 168, 46, Style(fill="#14111A", stroke=DARK_INK, stroke_width=6.0))
    # Shaft
    base.add_path(poly_cmds([(100, 392), (274, 218), (298, 242), (124, 416)]), Style(fill=g_m, stroke=DARK_INK, stroke_width=7.5, stroke_linejoin="round"))
    # Key teeth/bit
    teeth = [(118, 374), (168, 424), (190, 402), (170, 382), (186, 366), (206, 386), (226, 366), (176, 316)]
    base.add_path(poly_cmds(teeth), Style(fill=g_m, stroke=DARK_INK, stroke_width=7.0, stroke_linejoin="round"))
    draw_faceted_gem(scene, hi, 344, 168, 26, 26, gem_hex, "key_gem", outline_w=4.0)


def _draw_chest(scene: Scene, base, detail, hi, wood_hex: str, trim_hex: str, gem_hex: str) -> None:
    g_w = register_surface_gradient(scene, "ch_w", mix_hex(wood_hex, "#FFFFFF", 0.16), mix_hex(wood_hex, "#140A05", 0.50), angle_deg=90.0)
    g_t = register_metal_gradient(scene, "ch_t", trim_hex, angle_deg=315.0, warm=True)
    # Domed lid
    lid = [PathCmd("M", [84, 224]), PathCmd("C", [98, 114, 414, 114, 428, 224]), PathCmd("Z", [])]
    base.add_path(lid, Style(fill=g_w, stroke=DARK_INK, stroke_width=8.0, stroke_linejoin="round"))
    # Lower chest box
    base.add_rect(84, 222, 344, 184, Style(fill=g_w, stroke=DARK_INK, stroke_width=8.0), rx=12)
    # Iron/gold reinforcement bands
    for bx in (124, 348):
        detail.add_rect(bx, 138, 40, 268, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.5), rx=6)
    detail.add_rect(84, 210, 344, 30, Style(fill=g_t, stroke=DARK_INK, stroke_width=5.5), rx=6)
    # Ornate center lock plate
    detail.add_path(poly_cmds([(214, 198), (298, 198), (290, 294), (256, 316), (222, 294)]), Style(fill=g_t, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
    draw_faceted_gem(scene, hi, 256, 248, 20, 24, gem_hex, "ch_gem", outline_w=3.5)


def _draw_coins(scene: Scene, base, detail, hi, metal_hex: str) -> None:
    # Layered 3-coin composition for unmistakable inventory currency silhouette
    draw_embossed_coin(scene, base, 196, 296, 108, 92, metal_hex, "c1", thickness=24, emblem="star")
    draw_embossed_coin(scene, detail, 316, 264, 104, 88, metal_hex, "c2", thickness=22, emblem="crown")
    draw_embossed_coin(scene, hi, 244, 196, 106, 90, metal_hex, "c3", thickness=22, emblem="diamond")
