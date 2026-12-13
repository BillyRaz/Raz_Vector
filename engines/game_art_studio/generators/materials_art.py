"""Advanced Material Shading, Texture & Architectural Ornament Helpers (V1.1).

Provides profile-aware layered SVG construction primitives that deliver:
- Multi-layer metallic shading (7-stop anisotropic, cel-stepped, brushed, aged patina)
- Variable / colored / outline-free contour rendering
- Clipped interior shading & painterly glaze layering (keeps silhouettes razor-sharp)
- Localized edge highlights & directional specular bands
- Ambient occlusion approximation (contact & crevice depth)
- Metal engraving (double-pass carved shadow + catch-light)
- Wood plank seams, grain fibers, and knots
- Tooled leather shading, creases, and saddle stitching
- Crystal refraction approximation with internal caustic bounce
- Glass wall thickness, Fresnel edge rim, and curved reflections
- Surface wear (micro-scratches, edge nicks)
- Fine architectural hardware (rivets, bevel moldings, filigree scrolls)
"""

from __future__ import annotations

import math
from typing import Sequence, Tuple

from engine.rendering_profiles import RenderingProfile
from engine.v2_bridge import (
    ClipPathDef,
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
from generators.motifs import poly_cmds


def outline_style(
    profile: RenderingProfile,
    base_hex: str,
    base_w: float,
    *,
    role: str = "outer",
    accent_hex: str | None = None,
    linejoin: str = "round",
    linecap: str = "round",
) -> dict:
    """Return stroke kwargs for Style(...) honoring variable/colored/none outline controls."""
    col = profile.outline_color(base_hex, accent_hex)
    sw = profile.stroke_w(base_w, role=role)
    if not col or sw <= 0.01:
        return {"stroke": None, "stroke_width": 0.0}
    return {
        "stroke": col,
        "stroke_width": sw,
        "stroke_opacity": profile.outline_opacity,
        "stroke_linejoin": linejoin,
        "stroke_linecap": linecap,
    }


def make_clipped_group(scene: Scene, parent: Group, clip_id: str, clip_cmds: Sequence[PathCmd]) -> Group:
    """Register a ClipPathDef and return a child Group clipped strictly to clip_cmds."""
    scene.clips[clip_id] = ClipPathDef(id=clip_id, commands=list(clip_cmds))
    g = Group(name=f"clip_{clip_id}", clip_id=clip_id)
    parent.add(g)
    return g


def register_rich_metal_gradient(
    scene: Scene,
    grad_id: str,
    base_hex: str,
    profile: RenderingProfile,
    angle_deg: float = 315.0,
    warm: bool = True,
) -> str:
    """Register a 7-stop anisotropic metallic gradient (or crisp stepped cel gradient for anime_fantasy)."""
    ramp = derive_tone_ramp(base_hex, warm_light=warm)
    spec = mix_hex(ramp["highlight"], "#FFFFFF", 0.52)
    bounce = mix_hex(ramp["light"], ramp["midtone"], 0.55)
    dark_core = mix_hex(ramp["deep_shadow"], "#05040A", 0.35)

    if profile.cel_steps > 0:
        # Anime fantasy: crisp stepped metallic cel bands with bright specular ribbon
        stops = [
            GradientStop(0.00, spec),
            GradientStop(0.18, ramp["highlight"]),
            GradientStop(0.20, ramp["light"]),
            GradientStop(0.54, ramp["midtone"]),
            GradientStop(0.56, ramp["shadow"]),
            GradientStop(0.86, ramp["deep_shadow"]),
            GradientStop(0.89, bounce),
            GradientStop(1.00, ramp["shadow"]),
        ]
    else:
        # Anisotropic brushed/forged metal with hot specular band, deep core shadow & cool/warm rim bounce
        stops = [
            GradientStop(0.00, ramp["light"]),
            GradientStop(0.16, spec),
            GradientStop(0.32, ramp["highlight"]),
            GradientStop(0.52, ramp["midtone"]),
            GradientStop(0.74, ramp["shadow"]),
            GradientStop(0.88, dark_core),
            GradientStop(1.00, bounce),
        ]
    return scene.add_gradient(linear_from_angle(grad_id, angle_deg, stops))


def register_rich_surface_gradient(
    scene: Scene,
    grad_id: str,
    base_hex: str,
    profile: RenderingProfile,
    angle_deg: float = 135.0,
    warm: bool = False,
) -> str:
    """Multi-layer surface gradient with rich value range and subtle bounce light."""
    ramp = derive_tone_ramp(base_hex, warm_light=warm)
    if profile.cel_steps > 0:
        stops = [
            GradientStop(0.00, ramp["highlight"]),
            GradientStop(0.32, ramp["light"]),
            GradientStop(0.35, ramp["midtone"]),
            GradientStop(0.76, ramp["shadow"]),
            GradientStop(0.79, ramp["deep_shadow"]),
            GradientStop(1.00, ramp["deep_shadow"]),
        ]
    else:
        stops = [
            GradientStop(0.00, ramp["highlight"]),
            GradientStop(0.24, ramp["light"]),
            GradientStop(0.56, ramp["midtone"]),
            GradientStop(0.84, ramp["shadow"]),
            GradientStop(1.00, mix_hex(ramp["deep_shadow"], "#05040A", 0.28)),
        ]
    return scene.add_gradient(linear_from_angle(grad_id, angle_deg, stops))


def draw_ambient_occlusion(
    group: Group,
    cmds: Sequence[PathCmd],
    profile: RenderingProfile,
    *,
    width: float = 10.0,
    fill_opacity: float = 0.0,
    color: str = "#07050C",
) -> None:
    """Add soft crevice / contact ambient occlusion along or inside a path."""
    if profile.ao_strength <= 0.01:
        return
    ao = profile.ao_strength
    if fill_opacity > 0.0:
        group.add_path(list(cmds), Style(fill=color, fill_opacity=min(0.85, fill_opacity * ao)))
    if width > 0.0:
        group.add_path(
            list(cmds),
            Style(fill=None, stroke=color, stroke_width=width, stroke_opacity=0.22 * ao, stroke_linejoin="round", stroke_linecap="round"),
        )
        group.add_path(
            list(cmds),
            Style(fill=None, stroke=color, stroke_width=width * 0.45, stroke_opacity=0.40 * ao, stroke_linejoin="round", stroke_linecap="round"),
        )


def draw_painterly_glaze(
    scene: Scene,
    clipped_group: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    light_hex: str,
    shadow_hex: str,
    profile: RenderingProfile,
    tag: str,
) -> None:
    """Layer controlled translucent painterly light & shadow glazes inside a clipped form."""
    g_amt = profile.painterly_glaze
    if g_amt <= 0.05:
        return
    g_hi = scene.add_gradient(
        RadialGradientDef(
            f"pgl_hi_{tag}", 0.36, 0.32, 0.65,
            stops=[
                GradientStop(0.0, light_hex, min(0.55, 0.45 * g_amt)),
                GradientStop(0.6, light_hex, min(0.22, 0.18 * g_amt)),
                GradientStop(1.0, light_hex, 0.0),
            ],
        )
    )
    g_sh = scene.add_gradient(
        RadialGradientDef(
            f"pgl_sh_{tag}", 0.72, 0.75, 0.68,
            stops=[
                GradientStop(0.0, shadow_hex, min(0.52, 0.44 * g_amt)),
                GradientStop(0.65, shadow_hex, min(0.20, 0.16 * g_amt)),
                GradientStop(1.0, shadow_hex, 0.0),
            ],
        )
    )
    clipped_group.add_ellipse(cx - rx * 0.14, cy - ry * 0.14, rx * 0.85, ry * 0.82, Style(fill=g_hi))
    clipped_group.add_ellipse(cx + rx * 0.18, cy + ry * 0.20, rx * 0.88, ry * 0.84, Style(fill=g_sh))


def draw_surface_wear_scratches(
    clipped_group: Group,
    scratches: Sequence[Tuple[float, float, float, float]],
    base_hex: str,
    profile: RenderingProfile,
) -> None:
    """Render subtle carved battle wear / brushed scratches with dark trough + bright catch edge."""
    if profile.surface_wear <= 0.05:
        return
    w_amt = profile.surface_wear
    dark = mix_hex(base_hex, "#05040A", 0.75)
    light = mix_hex(base_hex, "#FFFFFF", 0.65)
    for x1, y1, x2, y2 in scratches:
        clipped_group.add_line(
            x1, y1, x2, y2,
            Style(stroke=dark, stroke_width=2.2, stroke_opacity=0.52 * w_amt, stroke_linecap="round"),
        )
        clipped_group.add_line(
            x1 + 1.4, y1 + 1.4, x2 + 1.4, y2 + 1.4,
            Style(stroke=light, stroke_width=1.4, stroke_opacity=0.58 * w_amt, stroke_linecap="round"),
        )


def draw_engraved_path(
    group: Group,
    cmds: Sequence[PathCmd],
    metal_hex: str,
    profile: RenderingProfile,
    *,
    width: float = 2.4,
    opacity_scale: float = 1.0,
) -> None:
    """Carved metal engraving: recessed dark channel + offset bright catch-light lip."""
    if profile.engraving_density <= 0.05:
        return
    eng = min(1.0, profile.engraving_density * opacity_scale)
    dark = mix_hex(metal_hex, "#07050B", 0.78)
    hi = mix_hex(metal_hex, "#FFF7E0", 0.65)
    # Catch-light bottom-right offset
    shifted = _offset_cmds(cmds, 1.3, 1.4)
    group.add_path(
        shifted,
        Style(fill=None, stroke=hi, stroke_width=max(1.0, width * 0.72), stroke_opacity=0.55 * eng, stroke_linecap="round", stroke_linejoin="round"),
    )
    # Recessed dark groove
    group.add_path(
        list(cmds),
        Style(fill=None, stroke=dark, stroke_width=width, stroke_opacity=0.72 * eng, stroke_linecap="round", stroke_linejoin="round"),
    )


def _offset_cmds(cmds: Sequence[PathCmd], dx: float, dy: float) -> list[PathCmd]:
    out: list[PathCmd] = []
    for cmd in cmds:
        op = cmd[0]
        if op in ("M", "L"):
            out.append(PathCmd(op, [cmd[1] + dx, cmd[2] + dy]))
        elif op == "Q":
            out.append(PathCmd("Q", [cmd[1] + dx, cmd[2] + dy, cmd[3] + dx, cmd[4] + dy]))
        elif op == "C":
            out.append(PathCmd("C", [cmd[1] + dx, cmd[2] + dy, cmd[3] + dx, cmd[4] + dy, cmd[5] + dx, cmd[6] + dy]))
        else:
            out.append(cmd)
    return out


def draw_rivet(
    group: Group,
    cx: float,
    cy: float,
    r: float,
    metal_hex: str,
    profile: RenderingProfile,
) -> None:
    """Multi-layered domed metallic rivet with recessed socket shadow & directional specular."""
    ramp = derive_tone_ramp(metal_hex, warm_light=True)
    # Recessed socket AO
    if profile.ao_strength > 0.05:
        group.add_circle(cx + r * 0.18, cy + r * 0.22, r * 1.18, Style(fill="#06040A", fill_opacity=0.50 * profile.ao_strength))
    # Rivet dome
    ost = outline_style(profile, metal_hex, max(1.8, r * 0.35), role="detail")
    group.add_circle(cx, cy, r, Style(fill=ramp["midtone"], **ost))
    # Shaded lower crescent
    group.add_circle(cx + r * 0.14, cy + r * 0.16, r * 0.72, Style(fill=ramp["shadow"], fill_opacity=0.55))
    # Bright upper-left highlight
    group.add_circle(cx - r * 0.26, cy - r * 0.26, r * 0.42, Style(fill=ramp["highlight"], fill_opacity=0.88))
    group.add_circle(cx - r * 0.32, cy - r * 0.32, r * 0.18, Style(fill="#FFFFFF", fill_opacity=0.90 * profile.specular_strength))


def draw_wood_planks(
    scene: Scene,
    clipped_group: Group,
    x: float,
    y: float,
    w: float,
    h: float,
    wood_hex: str,
    profile: RenderingProfile,
    tag: str,
    *,
    planks: int = 4,
    horizontal: bool = True,
) -> None:
    """Draw individual wood planks with beveled seams, curved grain fibers, and subtle knots."""
    ramp = derive_tone_ramp(wood_hex, warm_light=True)
    dark = mix_hex(wood_hex, "#0A0503", 0.72)
    hi = mix_hex(wood_hex, "#FFE4B5", 0.35)
    mt = max(0.25, profile.micro_texture)

    for i in range(planks):
        # Slight per-plank value variation for organic handcrafted look
        tint = 0.08 * ((i % 3) - 1)
        p_col = mix_hex(wood_hex, "#FFFFFF" if tint > 0 else "#000000", abs(tint))
        if horizontal:
            py = y + (h * i / planks)
            ph = h / planks
            g_p = register_rich_surface_gradient(scene, f"wdp_{tag}_{i}", p_col, profile, angle_deg=90.0, warm=True)
            clipped_group.add_rect(x, py, w, ph, Style(fill=g_p))
            # Top bevel catch-light & bottom AO seam
            if i > 0:
                clipped_group.add_line(x, py, x + w, py, Style(stroke=dark, stroke_width=3.2, stroke_opacity=0.82))
                clipped_group.add_line(x, py + 2.4, x + w, py + 2.4, Style(stroke=hi, stroke_width=1.6, stroke_opacity=0.45))
            # Flowing wood grain curves
            for g_idx in range(3):
                gy = py + ph * (0.24 + 0.26 * g_idx)
                wave = (4.0 if (i + g_idx) % 2 == 0 else -3.5)
                grain_cmds = [
                    PathCmd("M", [x + 4, gy]),
                    PathCmd("C", [x + w * 0.30, gy + wave, x + w * 0.65, gy - wave, x + w - 4, gy + wave * 0.4]),
                ]
                clipped_group.add_path(
                    grain_cmds,
                    Style(fill=None, stroke=dark, stroke_width=1.5, stroke_opacity=0.28 * mt, stroke_linecap="round"),
                )
            # Subtle wood knot on alternating planks
            if i % 2 == 1 and mt >= 0.35:
                kx = x + w * (0.28 + 0.38 * ((i * 7) % 3) / 2.0)
                ky = py + ph * 0.52
                clipped_group.add_ellipse(kx, ky, 12, 4.5, Style(fill=dark, fill_opacity=0.22 * mt, stroke=dark, stroke_width=1.2, stroke_opacity=0.35 * mt))
        else:
            px = x + (w * i / planks)
            pw = w / planks
            g_p = register_rich_surface_gradient(scene, f"wdp_{tag}_{i}", p_col, profile, angle_deg=0.0, warm=True)
            clipped_group.add_rect(px, y, pw, h, Style(fill=g_p))
            if i > 0:
                clipped_group.add_line(px, y, px, y + h, Style(stroke=dark, stroke_width=3.0, stroke_opacity=0.80))
                clipped_group.add_line(px + 2.2, y, px + 2.2, y + h, Style(stroke=hi, stroke_width=1.4, stroke_opacity=0.42))
            for g_idx in range(2):
                gx = px + pw * (0.32 + 0.36 * g_idx)
                wave = 3.5 if g_idx == 0 else -3.0
                clipped_group.add_path(
                    [PathCmd("M", [gx, y + 4]), PathCmd("C", [gx + wave, y + h * 0.35, gx - wave, y + h * 0.70, gx, y + h - 4])],
                    Style(fill=None, stroke=dark, stroke_width=1.4, stroke_opacity=0.26 * mt),
                )


def draw_leather_stitching(
    group: Group,
    cmds: Sequence[PathCmd],
    leather_hex: str,
    profile: RenderingProfile,
    *,
    thread_hex: str = "#D8B982",
    dash: tuple[float, float] = (8.0, 6.0),
) -> None:
    """Draw recessed stitch channel + warm linen/sinew saddle stitches on leather."""
    dark = mix_hex(leather_hex, "#0A0503", 0.76)
    group.add_path(
        list(cmds),
        Style(fill=None, stroke=dark, stroke_width=3.2, stroke_opacity=0.55, stroke_linecap="round"),
    )
    group.add_path(
        list(cmds),
        Style(fill=None, stroke=thread_hex, stroke_width=2.0, stroke_opacity=0.85, stroke_dasharray=[dash[0], dash[1]], stroke_linecap="round"),
    )


def draw_crystal_gem_premium(
    scene: Scene,
    layer: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_hex: str,
    profile: RenderingProfile,
    gem_id: str,
    cut: str = "hex",
    base_outline: float = 5.0,
) -> None:
    """Upgraded crystal refraction gem with internal caustic bounce, facet planes, and specular stars."""
    hi = mix_hex(color_hex, "#FFFFFF", 0.80)
    bright = mix_hex(color_hex, "#FFFFFF", 0.42)
    deep = mix_hex(color_hex, "#06040E", 0.64)
    bounce = mix_hex(color_hex, "#FFF2B2", 0.48)

    g_core = scene.add_gradient(
        RadialGradientDef(
            f"pgem_{gem_id}", 0.34, 0.28, 0.76, fx=0.30, fy=0.24,
            stops=[
                GradientStop(0.00, hi),
                GradientStop(0.28, bright),
                GradientStop(0.62, color_hex),
                GradientStop(0.88, deep),
                GradientStop(1.00, mix_hex(deep, bounce, 0.30)),
            ],
        )
    )

    if cut == "hex":
        outer = [
            (cx, cy - ry),
            (cx + rx * 0.88, cy - ry * 0.46),
            (cx + rx * 0.88, cy + ry * 0.46),
            (cx, cy + ry),
            (cx - rx * 0.88, cy + ry * 0.46),
            (cx - rx * 0.88, cy - ry * 0.46),
        ]
        table = [
            (cx, cy - ry * 0.50),
            (cx + rx * 0.44, cy - ry * 0.22),
            (cx + rx * 0.44, cy + ry * 0.22),
            (cx, cy + ry * 0.50),
            (cx - rx * 0.44, cy + ry * 0.22),
            (cx - rx * 0.44, cy - ry * 0.22),
        ]
    elif cut == "oct":
        outer = [
            (cx - rx * 0.45, cy - ry), (cx + rx * 0.45, cy - ry),
            (cx + rx, cy - ry * 0.45), (cx + rx, cy + ry * 0.45),
            (cx + rx * 0.45, cy + ry), (cx - rx * 0.45, cy + ry),
            (cx - rx, cy + ry * 0.45), (cx - rx, cy - ry * 0.45),
        ]
        table = [(cx + (px - cx) * 0.52, cy + (py - cy) * 0.52) for px, py in outer]
    else:
        outer = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
        table = [(cx, cy - ry * 0.48), (cx + rx * 0.48, cy), (cx, cy + ry * 0.48), (cx - rx * 0.48, cy)]

    ost = outline_style(profile, color_hex, base_outline, role="outer")
    layer.add_path(poly_cmds(outer), Style(fill=g_core, **ost))

    # Individual bevel facet planes with directional refraction contrast
    n = len(outer)
    for i in range(n):
        ni = (i + 1) % n
        quad = [outer[i], outer[ni], table[ni], table[i]]
        mx = (outer[i][0] + outer[ni][0]) * 0.5 - cx
        my = (outer[i][1] + outer[ni][1]) * 0.5 - cy
        dot = -(mx * 0.707 + my * 0.707)
        if dot > 0.15 * max(rx, ry):
            col, op = hi, 0.46
        elif dot > -0.15 * max(rx, ry):
            col, op = bright, 0.22
        else:
            col, op = deep, 0.56
        layer.add_path(
            poly_cmds(quad),
            Style(fill=col, fill_opacity=op, stroke=hi, stroke_width=1.0, stroke_opacity=0.42),
        )

    # Internal caustic refraction glow in lower-right (light entering top-left, exiting bottom-right!)
    layer.add_ellipse(cx + rx * 0.18, cy + ry * 0.24, rx * 0.28, ry * 0.20, Style(fill=bounce, fill_opacity=0.42))
    # Table facet sheen
    layer.add_path(poly_cmds(table), Style(fill=hi, fill_opacity=0.28, stroke="#FFFFFF", stroke_width=1.2, stroke_opacity=0.68))
    # Crisp 4-point specular sparkle at top-left shoulder
    sx, sy = cx - rx * 0.22, cy - ry * 0.28
    sr = max(4.0, min(rx, ry) * 0.24)
    star = [
        (sx, sy - sr), (sx + sr * 0.24, sy - sr * 0.24),
        (sx + sr, sy), (sx + sr * 0.24, sy + sr * 0.24),
        (sx, sy + sr), (sx - sr * 0.24, sy + sr * 0.24),
        (sx - sr, sy), (sx - sr * 0.24, sy - sr * 0.24),
    ]
    layer.add_path(poly_cmds(star), Style(fill="#FFFFFF", fill_opacity=0.92 * profile.specular_strength))


def draw_localized_edge_highlight(
    group: Group,
    pts: Sequence[Tuple[float, float]],
    profile: RenderingProfile,
    *,
    color: str = "#FFFFFF",
    width: float = 3.2,
    opacity: float = 0.82,
) -> None:
    """Crisp directional edge catch-light (top-left grazing reflection)."""
    if profile.rim_light_strength <= 0.05:
        return
    group.add_path(
        poly_cmds(pts, closed=False),
        Style(
            fill=None,
            stroke=color,
            stroke_width=width,
            stroke_opacity=min(1.0, opacity * profile.rim_light_strength),
            stroke_linecap="round",
            stroke_linejoin="round",
        ),
    )
