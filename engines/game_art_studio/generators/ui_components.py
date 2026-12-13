"""Dedicated Game UI Component Sprite Construction System.

Produces theme-driven, 9-slice-ready, localization-safe (ZERO baked text!)
UI sprites across all 6 interaction states:
  normal, hover, pressed, selected, disabled, focused

Supported components:
- Buttons: primary_button, secondary_button, small_icon_button, circular_button, menu_button, tab
- Controls: checkbox, radio_button, toggle, slider, scrollbar, dropdown
- Containers: dialog_panel, tooltip, notification_badge, menu_frame, decorative_corner, divider
- Slots: inventory_slot, equipment_slot, ability_slot
- Navigation & Feedback: nav_arrow, loading_indicator, close_icon, settings_icon, info_icon, check_icon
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
    draw_themed_corner_ornaments,
    make_scene,
    poly_cmds,
    register_metal_gradient,
    register_surface_gradient,
    themed_panel_polygon,
)

INTERACTION_STATES = ("normal", "hover", "pressed", "selected", "disabled", "focused")

UI_COMPONENT_SPECS: dict[str, dict[str, Any]] = {
    "primary_button": {"w": 512, "h": 144, "slice": (48, 36, 48, 36), "stateful": True},
    "secondary_button": {"w": 512, "h": 144, "slice": (48, 36, 48, 36), "stateful": True},
    "menu_button": {"w": 576, "h": 144, "slice": (56, 36, 56, 36), "stateful": True},
    "small_icon_button": {"w": 160, "h": 160, "slice": (32, 32, 32, 32), "stateful": True},
    "circular_button": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
    "tab": {"w": 320, "h": 112, "slice": (36, 20, 36, 32), "stateful": True},
    "checkbox": {"w": 128, "h": 128, "slice": (24, 24, 24, 24), "stateful": True},
    "radio_button": {"w": 128, "h": 128, "slice": (0, 0, 0, 0), "stateful": True},
    "toggle": {"w": 224, "h": 112, "slice": (44, 24, 44, 24), "stateful": True},
    "slider": {"w": 512, "h": 96, "slice": (32, 24, 32, 24), "stateful": False},
    "scrollbar": {"w": 64, "h": 320, "slice": (16, 28, 16, 28), "stateful": False},
    "dropdown": {"w": 448, "h": 112, "slice": (36, 24, 64, 24), "stateful": True},
    "dialog_panel": {"w": 512, "h": 512, "slice": (72, 72, 72, 72), "stateful": False},
    "tooltip": {"w": 384, "h": 256, "slice": (48, 48, 48, 48), "stateful": False},
    "notification_badge": {"w": 128, "h": 128, "slice": (0, 0, 0, 0), "stateful": False},
    "inventory_slot": {"w": 192, "h": 192, "slice": (32, 32, 32, 32), "stateful": True},
    "equipment_slot": {"w": 192, "h": 192, "slice": (32, 32, 32, 32), "stateful": True},
    "ability_slot": {"w": 192, "h": 192, "slice": (32, 32, 32, 32), "stateful": True},
    "menu_frame": {"w": 512, "h": 512, "slice": (84, 84, 84, 84), "stateful": False},
    "decorative_corner": {"w": 192, "h": 192, "slice": (0, 0, 0, 0), "stateful": False},
    "divider": {"w": 512, "h": 64, "slice": (64, 12, 64, 12), "stateful": False},
    "nav_arrow": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
    "loading_indicator": {"w": 192, "h": 192, "slice": (0, 0, 0, 0), "stateful": False},
    "close_icon": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
    "settings_icon": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
    "info_icon": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
    "check_icon": {"w": 160, "h": 160, "slice": (0, 0, 0, 0), "stateful": True},
}


@dataclass
class UIComponentResult:
    component_type: str
    state: str
    width: int
    height: int
    nine_slice_border: tuple[int, int, int, int]
    scene: Scene


def build_ui_component(
    component_type: str,
    theme: GameTheme | str = "dark_fantasy_gothic",
    *,
    state: str = "normal",
    rarity: str = "common",
    slot_silhouette: str | None = None,  # "weapon" | "shield" | "helmet" | "ring" | None
    variant_accent: str | None = None,
    direction: str = "right",  # for nav_arrow: left | right | up | down
    profile: RenderingProfile | str = "stylized_casual",
    outline_mode: str | None = None,
    outline_scale: float | None = None,
) -> UIComponentResult:
    th = get_theme(theme) if isinstance(theme, str) else theme
    prof = get_profile(profile, outline_mode=outline_mode, outline_scale=outline_scale)
    kind = component_type.strip().lower()
    if kind not in UI_COMPONENT_SPECS:
        raise KeyError(f"Unknown component_type '{component_type}'. Available: {', '.join(UI_COMPONENT_SPECS.keys())}")
    spec = UI_COMPONENT_SPECS[kind]
    W, H = spec["w"], spec["h"]
    sc = make_scene(W, H, f"UI: {kind} ({state})")
    st_cols = th.state_colors(state)

    if prof.is_upgraded():
        from generators.ui_premium import (
            draw_button_premium,
            draw_decorative_corner_premium,
            draw_panel_premium,
        )

        if kind in ("primary_button", "secondary_button", "menu_button", "small_icon_button", "dropdown"):
            draw_button_premium(sc, W, H, th, st_cols, prof, kind=kind, state=state, variant_accent=variant_accent)
            return UIComponentResult(kind, state, W, H, spec["slice"], sc)
        if kind in ("dialog_panel", "tooltip", "menu_frame"):
            draw_panel_premium(sc, W, H, th, prof, kind=kind)
            return UIComponentResult(kind, state, W, H, spec["slice"], sc)
        if kind == "decorative_corner":
            draw_decorative_corner_premium(sc, W, H, th, prof)
            return UIComponentResult(kind, state, W, H, spec["slice"], sc)

    if kind in ("primary_button", "secondary_button", "menu_button", "small_icon_button", "dropdown"):
        _draw_button(sc, W, H, th, st_cols, kind=kind, state=state, variant_accent=variant_accent)
    elif kind == "circular_button":
        _draw_circular_button(sc, W, H, th, st_cols, state=state, variant_accent=variant_accent)
    elif kind == "tab":
        _draw_tab(sc, W, H, th, st_cols, state=state)
    elif kind == "checkbox":
        _draw_checkbox(sc, W, H, th, st_cols, checked=(state == "selected"))
    elif kind == "radio_button":
        _draw_radio(sc, W, H, th, st_cols, checked=(state == "selected"))
    elif kind == "toggle":
        _draw_toggle(sc, W, H, th, st_cols, on=(state == "selected"))
    elif kind == "slider":
        _draw_slider(sc, W, H, th)
    elif kind == "scrollbar":
        _draw_scrollbar(sc, W, H, th)
    elif kind in ("dialog_panel", "tooltip", "menu_frame"):
        _draw_panel(sc, W, H, th, kind=kind)
    elif kind == "notification_badge":
        _draw_badge(sc, W, H, th, variant_accent or th.danger)
    elif kind in ("inventory_slot", "equipment_slot", "ability_slot"):
        _draw_slot(sc, W, H, th, st_cols, kind=kind, rarity=rarity, slot_silhouette=slot_silhouette)
    elif kind == "decorative_corner":
        _draw_decorative_corner(sc, W, H, th)
    elif kind == "divider":
        _draw_divider(sc, W, H, th)
    elif kind == "nav_arrow":
        _draw_nav_arrow(sc, W, H, th, st_cols, direction=direction)
    elif kind == "loading_indicator":
        _draw_loading_ring(sc, W, H, th)
    elif kind in ("close_icon", "settings_icon", "info_icon", "check_icon"):
        _draw_ui_glyph(sc, W, H, th, st_cols, kind=kind)

    return UIComponentResult(
        component_type=kind,
        state=state,
        width=W,
        height=H,
        nine_slice_border=spec["slice"],
        scene=sc,
    )


def _draw_button(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, kind: str, state: str, variant_accent: str | None) -> None:
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")

    pad = 14.0
    is_primary = (kind in ("primary_button", "menu_button"))
    top_c = mix_hex(variant_accent or th.accent, "#FFFFFF", 0.16) if (is_primary and state != "disabled") else st_cols["surface_top"]
    bot_c = mix_hex(variant_accent or th.accent, "#0A0710", 0.48) if (is_primary and state != "disabled") else st_cols["surface_bot"]
    if state == "hover" and is_primary:
        top_c = mix_hex(top_c, "#FFFFFF", 0.18)
    elif state == "pressed" and is_primary:
        top_c = mix_hex(top_c, "#000000", 0.25)

    g_metal = register_metal_gradient(sc, "btn_m", st_cols["border"], angle_deg=315.0, warm=(th.primary_material in ("gold", "copper")))
    g_surf = register_surface_gradient(sc, "btn_s", top_c, bot_c, angle_deg=90.0)

    # Outer forged bezel
    outer = themed_panel_polygon(pad, pad, W - pad * 2, H - pad * 2, th)
    inner = themed_panel_polygon(pad + 10, pad + 10, W - (pad + 10) * 2, H - (pad + 10) * 2, th)
    base.add_path(outer, Style(fill=g_metal, stroke=DARK_INK, stroke_width=5.5, stroke_linejoin="round"))
    base.add_path(inner, Style(fill=g_surf, stroke=DARK_INK, stroke_width=3.0))

    # Top bevel sheen & bottom inset shadow
    rim_op = float(st_cols["rim_opacity"])
    detail.add_line(pad + 28, pad + 16, W - pad - 28, pad + 16, Style(stroke="#FFFFFF", stroke_width=3.0, stroke_opacity=0.45 * rim_op, stroke_linecap="round"))
    detail.add_line(pad + 28, H - pad - 15, W - pad - 28, H - pad - 15, Style(stroke="#000000", stroke_width=4.0, stroke_opacity=float(st_cols["inset_shadow"])))

    # Theme corner hardware (keeps center completely clean for localized text!)
    if W >= 300:
        draw_themed_corner_ornaments(hi, pad + 2, pad + 2, W - pad * 2 - 4, H - pad * 2 - 4, th, g_metal, st_cols["accent"], size=18.0)

    # Focused outer crisp ring
    if state == "focused":
        hi.add_path(themed_panel_polygon(pad - 6, pad - 6, W - (pad - 6) * 2, H - (pad - 6) * 2, th), Style(fill=None, stroke=th.accent_glow, stroke_width=3.5))

    # Dropdown chevron on right
    if kind == "dropdown":
        cx, cy = W - 52, H * 0.5
        hi.add_path(poly_cmds([(cx - 14, cy - 6), (cx + 14, cy - 6), (cx, cy + 12)]), Style(fill=st_cols["border"], stroke=DARK_INK, stroke_width=2.5))


def _draw_circular_button(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, state: str, variant_accent: str | None) -> None:
    cx, cy, r = W * 0.5, H * 0.5, min(W, H) * 0.42
    g_m = register_metal_gradient(sc, "cb_m", st_cols["border"], angle_deg=315.0)
    g_s = register_surface_gradient(sc, "cb_s", variant_accent or st_cols["surface_top"], st_cols["surface_bot"], angle_deg=135.0)
    sc.get_layer("base").add_circle(cx, cy, r, Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0))
    sc.get_layer("detail").add_circle(cx, cy, r - 11, Style(fill=g_s, stroke=DARK_INK, stroke_width=3.0))
    sc.get_layer("highlight").add_path(
        [PathCmd("M", [cx - r * 0.55, cy - r * 0.45]), PathCmd("Q", [cx, cy - r * 0.78, cx + r * 0.55, cy - r * 0.45])],
        Style(fill=None, stroke="#FFFFFF", stroke_width=3.5, stroke_opacity=0.55, stroke_linecap="round"),
    )


def _draw_tab(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, state: str) -> None:
    g_m = register_metal_gradient(sc, "tb_m", st_cols["border"], angle_deg=315.0)
    g_s = register_surface_gradient(sc, "tb_s", st_cols["surface_top"], st_cols["surface_bot"], angle_deg=90.0)
    pts = [(28, 16), (W - 28, 16), (W - 12, 34), (W - 12, H - 10), (12, H - 10), (12, 34)]
    inner = [(34, 26), (W - 34, 26), (W - 22, 38), (W - 22, H - 14), (22, H - 14), (22, 38)]
    sc.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_m, stroke=DARK_INK, stroke_width=5.0, stroke_linejoin="round"))
    sc.get_layer("detail").add_path(poly_cmds(inner), Style(fill=g_s, stroke=DARK_INK, stroke_width=2.5))
    if state == "selected":
        sc.get_layer("highlight").add_rect(48, 22, W - 96, 6, Style(fill=th.accent_glow), rx=3)


def _draw_checkbox(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, checked: bool) -> None:
    g_m = register_metal_gradient(sc, "chk_m", st_cols["border"], angle_deg=315.0)
    sc.get_layer("base").add_path(themed_panel_polygon(16, 16, W - 32, H - 32, th), Style(fill=g_m, stroke=DARK_INK, stroke_width=5.5))
    sc.get_layer("base").add_path(themed_panel_polygon(26, 26, W - 52, H - 52, th), Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=2.5))
    if checked:
        sc.get_layer("highlight").add_path(
            poly_cmds([(38, 66), (56, 86), (92, 42)], closed=False),
            Style(fill=None, stroke=th.accent_glow, stroke_width=12.0, stroke_linecap="round", stroke_linejoin="round"),
        )


def _draw_radio(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, checked: bool) -> None:
    g_m = register_metal_gradient(sc, "rad_m", st_cols["border"], angle_deg=315.0)
    sc.get_layer("base").add_circle(64, 64, 48, Style(fill=g_m, stroke=DARK_INK, stroke_width=5.5))
    sc.get_layer("detail").add_circle(64, 64, 36, Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=3.0))
    if checked:
        draw_faceted_gem(sc, sc.get_layer("highlight"), 64, 64, 22, 22, th.accent_glow, "rad_g", outline_w=3.0)


def _draw_toggle(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, on: bool) -> None:
    g_m = register_metal_gradient(sc, "tog_m", st_cols["border"], angle_deg=315.0)
    sc.get_layer("base").add_rect(14, 22, W - 28, H - 44, Style(fill=g_m, stroke=DARK_INK, stroke_width=5.5), rx=34)
    sc.get_layer("base").add_rect(22, 30, W - 44, H - 60, Style(fill=th.success if on else th.bg_deep, stroke=DARK_INK, stroke_width=3.0), rx=26)
    kx = W - 58 if on else 58
    sc.get_layer("highlight").add_circle(kx, H * 0.5, 34, Style(fill=g_m, stroke=DARK_INK, stroke_width=5.0))
    sc.get_layer("highlight").add_circle(kx, H * 0.5, 16, Style(fill=th.accent_glow if on else th.surface_light))


def _draw_slider(sc: Scene, W: int, H: int, th: GameTheme) -> None:
    g_m = register_metal_gradient(sc, "sld_m", th.primary_metal, angle_deg=315.0)
    sc.get_layer("base").add_rect(24, 34, W - 48, 28, Style(fill=g_m, stroke=DARK_INK, stroke_width=4.5), rx=12)
    sc.get_layer("base").add_rect(30, 40, W - 60, 16, Style(fill=th.bg_deep), rx=8)
    sc.get_layer("detail").add_rect(30, 40, (W - 60) * 0.62, 16, Style(fill=th.accent), rx=8)
    draw_faceted_gem(sc, sc.get_layer("highlight"), 30 + (W - 60) * 0.62, 48, 22, 28, th.primary_metal, "sld_k", outline_w=4.5)


def _draw_scrollbar(sc: Scene, W: int, H: int, th: GameTheme) -> None:
    g_m = register_metal_gradient(sc, "scb_m", th.primary_metal, angle_deg=0.0)
    sc.get_layer("base").add_rect(14, 14, W - 28, H - 28, Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=4.0), rx=14)
    sc.get_layer("detail").add_rect(18, 42, W - 36, 128, Style(fill=g_m, stroke=DARK_INK, stroke_width=3.5), rx=12)


def _draw_panel(sc: Scene, W: int, H: int, th: GameTheme, *, kind: str) -> None:
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")
    pad = 18.0
    g_m = register_metal_gradient(sc, "pnl_m", th.primary_metal, angle_deg=315.0, warm=(th.primary_material in ("gold", "copper")))
    g_s = register_surface_gradient(sc, "pnl_s", th.surface_mid, th.surface_dark, angle_deg=135.0)

    outer = themed_panel_polygon(pad, pad, W - pad * 2, H - pad * 2, th)
    inner = themed_panel_polygon(pad + 14, pad + 14, W - (pad + 14) * 2, H - (pad + 14) * 2, th)
    base.add_path(outer, Style(fill=g_m, stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    if kind != "menu_frame":
        base.add_path(inner, Style(fill=g_s, stroke=DARK_INK, stroke_width=3.5))
    else:
        # Hollow frame with dark inner trim for 9-slice overlay
        base.add_path(inner, Style(fill=th.bg_deep, fill_opacity=0.88, stroke=DARK_INK, stroke_width=3.5))

    # Recessed inner trim line
    trim_inset = themed_panel_polygon(pad + 26, pad + 26, W - (pad + 26) * 2, H - (pad + 26) * 2, th)
    detail.add_path(trim_inset, Style(fill=None, stroke=th.primary_metal, stroke_width=2.0, stroke_opacity=0.45))

    # Theme corner hardware (strictly inside 9-slice corner margins so center scales cleanly!)
    draw_themed_corner_ornaments(hi, pad + 2, pad + 2, W - pad * 2 - 4, H - pad * 2 - 4, th, g_m, th.accent_glow, size=38.0)


def _draw_badge(sc: Scene, W: int, H: int, th: GameTheme, col_hex: str) -> None:
    g_b = sc.add_gradient(RadialGradientDef("nb_g", 0.35, 0.30, 0.65, stops=[GradientStop(0.0, mix_hex(col_hex, "#FFFFFF", 0.45)), GradientStop(0.55, col_hex), GradientStop(1.0, mix_hex(col_hex, "#0A0408", 0.55))]))
    g_m = register_metal_gradient(sc, "nb_m", th.primary_metal, angle_deg=315.0)
    sc.get_layer("base").add_circle(64, 64, 52, Style(fill=g_m, stroke=DARK_INK, stroke_width=5.5))
    sc.get_layer("detail").add_circle(64, 64, 42, Style(fill=g_b, stroke=DARK_INK, stroke_width=3.0))
    sc.get_layer("highlight").add_ellipse(50, 44, 14, 8, Style(fill="#FFFFFF", fill_opacity=0.65))


def _draw_slot(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, kind: str, rarity: str, slot_silhouette: str | None) -> None:
    base = sc.get_layer("base")
    detail = sc.get_layer("detail")
    hi = sc.get_layer("highlight")
    pad = 12.0
    bdr_hex = th.rarity_color(rarity) if rarity != "common" else st_cols["border"]
    g_m = register_metal_gradient(sc, "slt_m", bdr_hex, angle_deg=315.0)
    g_in = register_surface_gradient(sc, "slt_in", th.bg_deep, th.surface_dark, angle_deg=135.0)

    outer = themed_panel_polygon(pad, pad, W - pad * 2, H - pad * 2, th)
    inner = themed_panel_polygon(pad + 12, pad + 12, W - (pad + 12) * 2, H - (pad + 12) * 2, th)
    base.add_path(outer, Style(fill=g_m, stroke=DARK_INK, stroke_width=5.5, stroke_linejoin="round"))
    base.add_path(inner, Style(fill=g_in, stroke=DARK_INK, stroke_width=3.5))

    # Inner recessed shadow bevel + subtle lower-right catch-light
    detail.add_path(themed_panel_polygon(pad + 16, pad + 16, W - (pad + 16) * 2, H - (pad + 16) * 2, th), Style(fill=None, stroke="#000000", stroke_width=4.5, stroke_opacity=0.60))
    detail.add_line(pad + 26, H - pad - 18, W - pad - 26, H - pad - 18, Style(stroke=th.primary_metal, stroke_width=2.0, stroke_opacity=0.35))

    if kind == "ability_slot":
        # Subtle corner diamond accents for hotbar readability
        for cx, cy in [(W * 0.5, pad + 4), (W * 0.5, H - pad - 4), (pad + 4, H * 0.5), (W - pad - 4, H * 0.5)]:
            hi.add_path(poly_cmds([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)]), Style(fill=bdr_hex, stroke=DARK_INK, stroke_width=2.0))
    else:
        draw_themed_corner_ornaments(hi, pad + 2, pad + 2, W - pad * 2 - 4, H - pad * 2 - 4, th, g_m, th.accent_glow, size=18.0)

    # Subtle recessed silhouette glyph for equipment slots (weapon/shield/helmet/ring)
    if slot_silhouette:
        sil_col = mix_hex(th.surface_light, th.text_muted, 0.28)
        if slot_silhouette == "weapon":
            detail.add_path(poly_cmds([(66, 126), (126, 66), (138, 64), (136, 76), (76, 136)]), Style(fill=sil_col, fill_opacity=0.45))
            detail.add_line(60, 108, 84, 132, Style(stroke=sil_col, stroke_width=8.0, stroke_opacity=0.45, stroke_linecap="round"))
        elif slot_silhouette == "shield":
            detail.add_path(poly_cmds([(96, 52), (132, 66), (126, 114), (96, 142), (66, 114), (60, 66)]), Style(fill=sil_col, fill_opacity=0.45))
        elif slot_silhouette == "helmet":
            detail.add_circle(96, 92, 34, Style(fill=sil_col, fill_opacity=0.45))
            detail.add_rect(88, 86, 16, 40, Style(fill=th.bg_deep, fill_opacity=0.85))
        elif slot_silhouette == "ring":
            detail.add_circle(96, 104, 28, Style(fill=None, stroke=sil_col, stroke_width=10.0, stroke_opacity=0.45))
            detail.add_path(poly_cmds([(96, 56), (112, 72), (96, 88), (80, 72)]), Style(fill=sil_col, fill_opacity=0.55))


def _draw_decorative_corner(sc: Scene, W: int, H: int, th: GameTheme) -> None:
    g_m = register_metal_gradient(sc, "dc_m", th.primary_metal, angle_deg=315.0)
    pts = [(18, 18), (170, 18), (146, 48), (74, 48), (48, 74), (48, 146), (18, 170)]
    sc.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
    draw_faceted_gem(sc, sc.get_layer("highlight"), 46, 46, 16, 16, th.accent_glow, "dc_g", outline_w=3.0)


def _draw_divider(sc: Scene, W: int, H: int, th: GameTheme) -> None:
    g_m = register_metal_gradient(sc, "dv_m", th.primary_metal, angle_deg=0.0)
    cy = H * 0.5
    sc.get_layer("base").add_path(poly_cmds([(24, cy), (84, cy - 8), (W - 84, cy - 8), (W - 24, cy), (W - 84, cy + 8), (84, cy + 8)]), Style(fill=g_m, stroke=DARK_INK, stroke_width=4.0))
    draw_faceted_gem(sc, sc.get_layer("highlight"), W * 0.5, cy, 18, 18, th.accent_glow, "dv_g", outline_w=3.0)


def _draw_nav_arrow(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, direction: str) -> None:
    g_m = register_metal_gradient(sc, "na_m", st_cols["border"], angle_deg=315.0)
    cx, cy = W * 0.5, H * 0.5
    ang_map = {"right": 0.0, "down": 90.0, "left": 180.0, "up": 270.0}
    rad = math.radians(ang_map.get(direction.lower(), 0.0))
    raw = [(-44, -48), (52, 0), (-44, 48), (-20, 0)]
    pts = [(cx + x * math.cos(rad) - y * math.sin(rad), cy + x * math.sin(rad) + y * math.cos(rad)) for x, y in raw]
    sc.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_m, stroke=DARK_INK, stroke_width=6.5, stroke_linejoin="round"))
    hi_raw = [(-32, -32), (34, 0), (-14, 0)]
    hi_pts = [(cx + x * math.cos(rad) - y * math.sin(rad), cy + x * math.sin(rad) + y * math.cos(rad)) for x, y in hi_raw]
    sc.get_layer("highlight").add_path(poly_cmds(hi_pts), Style(fill="#FFFFFF", fill_opacity=0.35))


def _draw_loading_ring(sc: Scene, W: int, H: int, th: GameTheme) -> None:
    cx, cy, r = W * 0.5, H * 0.5, 68.0
    sc.get_layer("base").add_circle(cx, cy, r, Style(fill=None, stroke=th.surface_mid, stroke_width=16.0))
    # 270-degree tapered glowing arc
    pts = []
    for i in range(36):
        ang = math.radians(-90.0 + 260.0 * (i / 35.0))
        pts.append(PathCmd("M" if i == 0 else "L", [cx + math.cos(ang) * r, cy + math.sin(ang) * r]))
    sc.get_layer("detail").add_path(pts, Style(fill=None, stroke=th.accent_glow, stroke_width=14.0, stroke_linecap="round"))
    sc.get_layer("highlight").add_circle(cx, cy - r, 10, Style(fill="#FFFFFF", stroke=DARK_INK, stroke_width=3.0))


def _draw_ui_glyph(sc: Scene, W: int, H: int, th: GameTheme, st_cols: dict[str, str], *, kind: str) -> None:
    g_m = register_metal_gradient(sc, "gl_m", st_cols["border"], angle_deg=315.0)
    cx, cy = W * 0.5, H * 0.5
    if kind == "close_icon":
        for a, b in [((42, 42), (118, 118)), ((118, 42), (42, 118))]:
            sc.get_layer("base").add_line(a[0], a[1], b[0], b[1], Style(stroke=DARK_INK, stroke_width=28.0, stroke_linecap="round"))
            sc.get_layer("detail").add_line(a[0], a[1], b[0], b[1], Style(stroke=g_m, stroke_width=16.0, stroke_linecap="round"))
    elif kind == "settings_icon":
        # 8-tooth precision forged gear
        pts = []
        for i in range(16):
            ang = math.radians(i * 22.5)
            r = 56 if i % 2 == 0 else 42
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        sc.get_layer("base").add_path(poly_cmds(pts), Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0, stroke_linejoin="round"))
        sc.get_layer("detail").add_circle(cx, cy, 22, Style(fill=th.bg_deep, stroke=DARK_INK, stroke_width=5.0))
    elif kind == "info_icon":
        sc.get_layer("base").add_circle(cx, cy, 56, Style(fill=g_m, stroke=DARK_INK, stroke_width=6.0))
        sc.get_layer("detail").add_circle(cx, cy, 44, Style(fill=th.surface_dark, stroke=DARK_INK, stroke_width=3.0))
        sc.get_layer("highlight").add_circle(cx, cy - 20, 8, Style(fill=th.accent_glow))
        sc.get_layer("highlight").add_rect(cx - 7, cy - 4, 14, 34, Style(fill=th.accent_glow), rx=5)
    elif kind == "check_icon":
        pts = [(36, 84), (66, 114), (124, 48)]
        sc.get_layer("base").add_path(poly_cmds(pts, closed=False), Style(fill=None, stroke=DARK_INK, stroke_width=28.0, stroke_linecap="round", stroke_linejoin="round"))
        sc.get_layer("detail").add_path(poly_cmds(pts, closed=False), Style(fill=None, stroke=th.success, stroke_width=16.0, stroke_linecap="round", stroke_linejoin="round"))
