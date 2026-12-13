"""Commercial Stock Illustration Composer for RAZ Game Art Studio (Section 6).

Composes high-resolution (5000x4000 = 20 MP) editable pure-vector commercial
illustrations and curated icon collections directly from Game Art Studio vector
scenes — NEVER upscaling 256px sprites and NEVER dumping bare icons onto empty
rectangles.

Key capabilities:
- Lossless pure-vector sub-scene embedding (`embed_scene_vector`) with
  automatic gradient/clip ID prefixing so every SVG and EPS stays 100% editable.
- Editorial studio backdrops with architectural framing, pedestal shading,
  directional light pools, and curated layout grids.
- High-value commercial stock collections:
  * Fantasy Armory & Equipment Collections
  * Alchemist & Arcane Artifact Showcases
  * Royal Treasury & Economy Tier Displays
  * Elemental Magic Compendiums
  * Complete Theme-Coordinated Game UI Kit Sheets
"""

from __future__ import annotations

import copy
import math
import re
from typing import Sequence

from engine.themes import GameTheme, get_theme
from engine.v2_bridge import (
    GradientStop,
    Group,
    LinearGradientDef,
    PathCmd,
    PathNode,
    RadialGradientDef,
    Scene,
    Style,
    Transform,
    linear_from_angle,
    mix_hex,
)
from generators.abilities import build_ability_icon
from generators.bars import build_modular_bar
from generators.items import build_item_icon
from generators.motifs import DARK_INK, poly_cmds, register_metal_gradient, register_surface_gradient
from generators.shop import build_shop_icon
from generators.ui_components import build_ui_component


def _rewrite_paint(paint: str | None, prefix: str) -> str | None:
    if not paint:
        return paint
    m = re.match(r"^url\(#([^)]+)\)$", paint.strip())
    if m:
        return f"url(#{prefix}{m.group(1)})"
    return paint


def _clone_node_with_prefix(node: Group | PathNode, prefix: str) -> Group | PathNode:
    if isinstance(node, Group):
        g = Group(
            id=f"{prefix}{node.id}" if node.id else None,
            name=node.name,
            is_layer=False,
            transform=copy.deepcopy(node.transform),
            clip_id=f"{prefix}{node.clip_id}" if node.clip_id else None,
            opacity=node.opacity,
        )
        for ch in node.children:
            g.children.append(_clone_node_with_prefix(ch, prefix))
        return g
    st = copy.deepcopy(node.style)
    st.fill = _rewrite_paint(st.fill, prefix)
    st.stroke = _rewrite_paint(st.stroke, prefix)
    return PathNode(
        commands=copy.deepcopy(node.commands),
        style=st,
        transform=copy.deepcopy(node.transform),
        clip_id=f"{prefix}{node.clip_id}" if node.clip_id else None,
        id=f"{prefix}{node.id}" if node.id else None,
        kind=node.kind,
    )


def embed_scene_vector(
    target_scene: Scene,
    target_layer: Group,
    sub_scene: Scene,
    *,
    x: float,
    y: float,
    width: float,
    height: float,
    prefix: str,
    add_contact_shadow: bool = True,
) -> Group:
    """Embed a canonical V2/Game-Art sub-scene cleanly as pure vector geometry with unique IDs."""
    # Copy gradients & clips with prefix
    for gid, gdef in sub_scene.gradients.items():
        cloned = copy.deepcopy(gdef)
        cloned.id = f"{prefix}{gid}"
        target_scene.add_gradient(cloned)
    for cid, cdef in sub_scene.clips.items():
        cloned_c = copy.deepcopy(cdef)
        cloned_c.id = f"{prefix}{cid}"
        target_scene.clips[cloned_c.id] = cloned_c

    if add_contact_shadow:
        target_layer.add_ellipse(
            x + width * 0.5,
            y + height * 0.91,
            width * 0.34,
            height * 0.065,
            Style(fill="#05040A", fill_opacity=0.42),
        )

    sx = width / max(1.0, float(sub_scene.width))
    sy = height / max(1.0, float(sub_scene.height))
    tf = Transform.translate(x, y).compose(Transform.scale(sx, sy))
    wrapper = Group(id=f"{prefix}root", name=prefix.rstrip("_"), transform=tf)
    for layer in sub_scene.layers:
        wrapper.children.append(_clone_node_with_prefix(layer, prefix))
    target_layer.children.append(wrapper)
    return wrapper


def _setup_commercial_canvas(
    title: str,
    bg_top: str,
    bg_bot: str,
    glow_hex: str,
    accent_hex: str,
    W: int = 5000,
    H: int = 4000,
) -> Scene:
    """Create a rich 20 MP (5000x4000) editorial studio canvas with subtle architectural framing."""
    sc = Scene(width=W, height=H, background=bg_bot, title=title)
    bg = sc.add_layer("background")
    mid = sc.add_layer("midground")
    fg = sc.add_layer("foreground")
    hi = sc.add_layer("highlights")

    g_bg = sc.add_gradient(linear_from_angle("studio_bg", 135.0, [GradientStop(0.0, bg_top), GradientStop(1.0, bg_bot)]))
    bg.add_rect(0, 0, W, H, Style(fill=g_bg))

    # Subtle radial key light behind focal stage
    g_rad = sc.add_gradient(
        RadialGradientDef(
            "studio_key", 0.5, 0.44, 0.52,
            stops=[GradientStop(0.0, glow_hex, 0.32), GradientStop(0.6, mix_hex(glow_hex, bg_bot, 0.65), 0.12), GradientStop(1.0, bg_bot, 0.0)],
        )
    )
    bg.add_rect(0, 0, W, H, Style(fill=g_rad))

    # Fine editorial double border & corner architectural ticks (clean, refined)
    m = 130
    mid.add_rect(m, m, W - 2 * m, H - 2 * m, Style(fill=None, stroke=accent_hex, stroke_width=4.0, stroke_opacity=0.38), rx=24)
    mid.add_rect(m + 22, m + 22, W - 2 * (m + 22), H - 2 * (m + 22), Style(fill=None, stroke=accent_hex, stroke_width=1.6, stroke_opacity=0.22), rx=16)

    # Corner diamond finials
    for cx, cy in [(m, m), (W - m, m), (m, H - m), (W - m, H - m)]:
        hi.add_path(poly_cmds([(cx, cy - 18), (cx + 18, cy), (cx, cy + 18), (cx - 18, cy)]), Style(fill=accent_hex, stroke=DARK_INK, stroke_width=3.0))

    return sc


def _draw_showcase_plaque(
    sc: Scene,
    layer: Group,
    x: float,
    y: float,
    w: float,
    h: float,
    surface_top: str,
    surface_bot: str,
    border_hex: str,
    plaque_id: str,
) -> None:
    """Draw a recessed editorial display card/pedestal for curated commercial collections."""
    g_p = sc.add_gradient(linear_from_angle(f"plq_{plaque_id}", 135.0, [GradientStop(0.0, surface_top), GradientStop(1.0, surface_bot)]))
    layer.add_rect(x + 12, y + 18, w, h, Style(fill="#05040A", fill_opacity=0.38), rx=34)
    layer.add_rect(x, y, w, h, Style(fill=g_p, stroke=border_hex, stroke_width=5.0), rx=32)
    layer.add_rect(x + 16, y + 16, w - 32, h - 32, Style(fill=None, stroke=border_hex, stroke_width=1.8, stroke_opacity=0.35), rx=22)


def build_fantasy_armory_collection(theme_id: str = "dark_fantasy_gothic") -> Scene:
    """Curated 8-piece Hero Fantasy Armory Showcase (weapons + shield + helm + cuirass) at 5000x4000."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(
        "Fantasy Knight Armory Collection",
        "#1E1929", "#0D0B14", th.primary_metal, th.primary_metal,
    )
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    items = [
        ("sword", "steel", "crimson", "epic"),
        ("axe", "iron", "gold", "rare"),
        ("dagger", "obsidian", "amethyst", "epic"),
        ("spear", "steel", "crimson", "rare"),
        ("shield", "iron", "crimson", "legendary"),
        ("helmet", "steel", "crimson", "rare"),
        ("armor", "steel", "gold", "epic"),
        ("gloves", "steel", "gold", "rare"),
    ]
    cols, rows = 4, 2
    card_w, card_h = 1010, 1520
    gap_x, gap_y = 110, 130
    start_x = (5000 - (cols * card_w + (cols - 1) * gap_x)) / 2
    start_y = (4000 - (rows * card_h + (rows - 1) * gap_y)) / 2

    for idx, (kind, mat, acc, rar) in enumerate(items):
        r, c = divmod(idx, cols)
        px = start_x + c * (card_w + gap_x)
        py = start_y + r * (card_h + gap_y)
        _draw_showcase_plaque(sc, mid, px, py, card_w, card_h, "#292338", "#161220", th.rarity_color(rar), f"arm_{idx}")
        sub = build_item_icon(kind, th, material=mat, accent=acc, rarity=rar)
        embed_scene_vector(sc, fg, sub, x=px + 85, y=py + 290, width=840, height=840, prefix=f"arm_{idx}_")
    return sc


def build_alchemist_apothecary_collection(theme_id: str = "high_fantasy_gold") -> Scene:
    """Curated 6-piece Alchemist & Arcane Artifacts Collection at 5000x4000."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(
        "Alchemist & Arcane Artifacts Collection",
        "#1B263B", "#0C1220", "#4CC9F0", th.primary_metal,
    )
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    items = [
        ("potion", None, "crimson", "rare", 0),
        ("potion", None, "sapphire", "epic", 1),
        ("spellbook", "#4B1E36", "amethyst", "legendary", 0),
        ("scroll", "#E6D4B0", "crimson", "rare", 0),
        ("staff", "wood", "sapphire", "legendary", 0),
        ("gem", "emerald", "emerald", "epic", 1),
    ]
    cols, rows = 3, 2
    card_w, card_h = 1340, 1520
    gap_x, gap_y = 120, 130
    start_x = (5000 - (cols * card_w + (cols - 1) * gap_x)) / 2
    start_y = (4000 - (rows * card_h + (rows - 1) * gap_y)) / 2

    for idx, (kind, mat, acc, rar, var) in enumerate(items):
        r, c = divmod(idx, cols)
        px = start_x + c * (card_w + gap_x)
        py = start_y + r * (card_h + gap_y)
        _draw_showcase_plaque(sc, mid, px, py, card_w, card_h, "#223352", "#131D33", th.primary_metal, f"alc_{idx}")
        sub = build_item_icon(kind, th, material=mat, accent=acc, rarity=rar, variant=var)
        embed_scene_vector(sc, fg, sub, x=px + 220, y=py + 270, width=900, height=900, prefix=f"alc_{idx}_")
    return sc


def build_royal_treasury_economy_sheet(theme_id: str = "high_fantasy_gold") -> Scene:
    """Tiered RPG Economy & Royal Treasury Progression Showcase (8 tiered shop assets) at 5000x4000."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(
        "Royal Treasury & Tiered Game Economy Collection",
        "#261A14", "#120C09", "#F0BE42", "#E3B64B",
    )
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    shop_items = [
        "coin_single", "coin_stack", "currency_pile", "premium_currency",
        "gem_bundle_small", "gem_bundle_large", "treasure_chest_wood", "treasure_chest_ornate",
    ]
    cols, rows = 4, 2
    card_w, card_h = 1010, 1520
    gap_x, gap_y = 110, 130
    start_x = (5000 - (cols * card_w + (cols - 1) * gap_x)) / 2
    start_y = (4000 - (rows * card_h + (rows - 1) * gap_y)) / 2

    for idx, kind in enumerate(shop_items):
        r, c = divmod(idx, cols)
        px = start_x + c * (card_w + gap_x)
        py = start_y + r * (card_h + gap_y)
        _draw_showcase_plaque(sc, mid, px, py, card_w, card_h, "#35241B", "#1A110C", "#D9A84E", f"trs_{idx}")
        sub = build_shop_icon(kind, th)
        embed_scene_vector(sc, fg, sub, x=px + 85, y=py + 290, width=840, height=840, prefix=f"trs_{idx}_")
    return sc


def build_elemental_magic_compendium(theme_id: str = "dark_fantasy_gothic") -> Scene:
    """8-Element Arcane Magic & Combat Ability Compendium at 5000x4000."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(
        "Elemental Magic & Combat Ability Compendium",
        "#15182B", "#090A14", "#7C3AED", "#C79B4B",
    )
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    abilities = ["fire", "ice", "lightning", "poison", "earth", "water", "holy", "dark"]
    cols, rows = 4, 2
    card_w, card_h = 1010, 1520
    gap_x, gap_y = 110, 130
    start_x = (5000 - (cols * card_w + (cols - 1) * gap_x)) / 2
    start_y = (4000 - (rows * card_h + (rows - 1) * gap_y)) / 2

    for idx, kind in enumerate(abilities):
        r, c = divmod(idx, cols)
        px = start_x + c * (card_w + gap_x)
        py = start_y + r * (card_h + gap_y)
        _draw_showcase_plaque(sc, mid, px, py, card_w, card_h, "#1E223A", "#0F111F", "#9E844A", f"elm_{idx}")
        sub = build_ability_icon(kind, th)
        embed_scene_vector(sc, fg, sub, x=px + 85, y=py + 290, width=840, height=840, prefix=f"elm_{idx}_")
    return sc


def build_rpg_ui_design_system_sheet(theme_id: str = "dark_fantasy_gothic") -> Scene:
    """Professional Modular Game UI Component Sheet (organized HUD + buttons + panels + slots) at 5000x4000."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(
        f"Modular RPG UI Design System — {th.name}",
        th.surface_mid, th.bg_deep, th.primary_metal, th.primary_metal,
    )
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    # Left column: Dialog Panel + Equipment Slots + Ability Hotbar
    _draw_showcase_plaque(sc, mid, 260, 280, 2120, 3440, th.surface_light, th.surface_dark, th.primary_metal, "ui_left")
    pnl = build_ui_component("dialog_panel", th)
    embed_scene_vector(sc, fg, pnl.scene, x=410, y=420, width=1820, height=1820, prefix="ui_pnl_", add_contact_shadow=False)

    # 4 Equipment / Rarity slots cleanly aligned below panel
    slot_specs = [
        ("equipment_slot", "rare", "weapon"),
        ("equipment_slot", "epic", "shield"),
        ("equipment_slot", "uncommon", "helmet"),
        ("inventory_slot", "legendary", None),
    ]
    for i, (sk, rar, sil) in enumerate(slot_specs):
        sl = build_ui_component(sk, th, rarity=rar, slot_silhouette=sil)
        embed_scene_vector(sc, fg, sl.scene, x=410 + i * 465, y=2360, width=420, height=420, prefix=f"ui_sl{i}_", add_contact_shadow=False)

    # Bottom decorative divider + circular orb + nav controls
    div = build_ui_component("divider", th)
    embed_scene_vector(sc, fg, div.scene, x=410, y=2880, width=1820, height=220, prefix="ui_div_", add_contact_shadow=False)
    for i, nav_k in enumerate(["nav_arrow", "settings_icon", "info_icon", "close_icon"]):
        nv = build_ui_component(nav_k, th)
        embed_scene_vector(sc, fg, nv.scene, x=470 + i * 440, y=3180, width=320, height=320, prefix=f"ui_nv{i}_", add_contact_shadow=False)

    # Right column: Modular Resource Bars + Interactive Button States
    _draw_showcase_plaque(sc, mid, 2560, 280, 2180, 3440, th.surface_light, th.surface_dark, th.primary_metal, "ui_right")
    for i, btype in enumerate(["boss_health", "health", "mana", "stamina", "experience"]):
        b = build_modular_bar(btype, th, orientation="horizontal")
        comp = b.layers["composite_preview"]
        embed_scene_vector(sc, fg, comp, x=2720, y=430 + i * 330, width=1860, height=280, prefix=f"ui_bar{i}_", add_contact_shadow=False)

    # Button state showcase (Primary Normal / Hover / Pressed + Secondary Normal / Disabled)
    btn_specs = [
        ("primary_button", "normal", "#B82834"),
        ("primary_button", "hover", "#B82834"),
        ("primary_button", "pressed", "#B82834"),
        ("primary_button", "normal", "#2E8A52"),
        ("secondary_button", "normal", None),
        ("secondary_button", "disabled", None),
    ]
    for idx, (bk, st, acc) in enumerate(btn_specs):
        r, c = divmod(idx, 2)
        bt = build_ui_component(bk, th, state=st, variant_accent=acc)
        embed_scene_vector(sc, fg, bt.scene, x=2720 + c * 960, y=2180 + r * 360, width=900, height=260, prefix=f"ui_bt{idx}_", add_contact_shadow=False)

    # Circular mana bar + toggle + checkbox along bottom right
    circ = build_modular_bar("mana", th, orientation="circular")
    embed_scene_vector(sc, fg, circ.layers["composite_preview"], x=2780, y=3240, width=380, height=380, prefix="ui_circ_", add_contact_shadow=False)
    tog = build_ui_component("toggle", th, state="selected")
    embed_scene_vector(sc, fg, tog.scene, x=3320, y=3320, width=440, height=220, prefix="ui_tog_", add_contact_shadow=False)
    chk = build_ui_component("checkbox", th, state="selected")
    embed_scene_vector(sc, fg, chk.scene, x=3920, y=3310, width=240, height=240, prefix="ui_chk_", add_contact_shadow=False)
    rad = build_ui_component("radio_button", th, state="selected")
    embed_scene_vector(sc, fg, rad.scene, x=4260, y=3310, width=240, height=240, prefix="ui_rad_", add_contact_shadow=False)
    return sc


def build_hero_legendary_weapon_plate(
    weapon_kind: str = "sword",
    material: str = "steel",
    accent: str = "crimson",
    theme_id: str = "dark_fantasy_gothic",
    title: str = "Legendary Runeblade Hero Illustration",
) -> Scene:
    """Single-hero dramatic studio commercial illustration (5000x4000) with arcane halo & pedestal framing."""
    th = get_theme(theme_id)
    sc = _setup_commercial_canvas(title, "#211830", "#0C0914", th.accent_glow, th.primary_metal)
    mid = sc.get_layer("midground")
    fg = sc.get_layer("foreground")

    # Ornate sacred geometric compass / rune halo behind hero weapon
    cx, cy = 2500.0, 1980.0
    for r, sw, op in [(1420, 6.0, 0.35), (1260, 2.5, 0.25), (960, 4.0, 0.28)]:
        mid.add_circle(cx, cy, r, Style(fill=None, stroke=th.primary_metal, stroke_width=sw, stroke_opacity=op))
    for i in range(16):
        ang = math.radians(i * 22.5)
        r0 = 1260 if i % 2 == 0 else 1340
        r1 = 1480 if i % 2 == 0 else 1420
        mid.add_line(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * r1, cy + math.sin(ang) * r1, Style(stroke=th.primary_metal, stroke_width=4.0, stroke_opacity=0.45))

    # Octagonal dark marble backing medallion
    oct_pts = [(cx + math.cos(math.radians(i * 45 + 22.5)) * 1160, cy + math.sin(math.radians(i * 45 + 22.5)) * 1160) for i in range(8)]
    g_med = sc.add_gradient(RadialGradientDef("hero_med", 0.45, 0.40, 0.65, stops=[GradientStop(0.0, "#33284A"), GradientStop(1.0, "#120E1D")]))
    mid.add_path(poly_cmds(oct_pts), Style(fill=g_med, stroke=th.primary_metal, stroke_width=10.0))

    # Hero vector asset rendered at full 2700x2700 native vector scale!
    sub = build_item_icon(weapon_kind, th, material=material, accent=accent, rarity="legendary")
    embed_scene_vector(sc, fg, sub, x=1150, y=640, width=2700, height=2700, prefix="hero_wpn_")
    return sc
