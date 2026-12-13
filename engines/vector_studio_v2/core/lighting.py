"""2D Artistic Lighting, Shading & Shadow System for RAZ Vector Studio V2.

Provides artist-controllable 2D simulated lighting effects (NOT a 3D PBR renderer):
- Directional light vector, intensity, light color, ambient illumination
- Layered drop shadows, contact shadows, and ambient occlusion approximation
- Directional bevel highlights, edge shading, rim lighting, inner shadow/glow, and specular glints
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from core.color import mix_hex
from core.color_system import derive_tone_ramp
from core.scene import Group, PathCmd
from core.style import Style
from core.transform import Transform
from geometry.primitives import star_polygon_points


@dataclass
class LightingRig:
    direction_deg: float = 315.0  # Light coming from top-left (-45 deg / 315 deg)
    intensity: float = 0.78
    light_color: str = "#FFF5E0"
    ambient: float = 0.25
    highlight_strength: float = 0.65
    shadow_strength: float = 0.52
    shadow_offset: float = 20.0
    shadow_softness: int = 3
    shadow_color: str = "#050A0E"
    rim_strength: float = 0.45
    rim_color: str = "#FFE9A8"
    occlusion_strength: float = 0.35

    def light_vector(self) -> tuple[float, float]:
        rad = math.radians(self.direction_deg)
        return (math.cos(rad), math.sin(rad))

    def shadow_vector(self) -> tuple[float, float]:
        lx, ly = self.light_vector()
        return (-lx, -ly)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def add_drop_shadow(
    group: Group,
    commands: list[PathCmd],
    rig: LightingRig,
    *,
    fill_rule: str = "nonzero",
) -> None:
    """Emit a layered soft drop shadow behind a vector path."""
    sx, sy = rig.shadow_vector()
    steps = max(1, min(6, int(rig.shadow_softness)))
    for i in range(steps, 0, -1):
        frac = i / steps
        dx = sx * rig.shadow_offset * frac
        dy = sy * rig.shadow_offset * frac
        op = rig.shadow_strength * (0.45 / steps) * (1.25 - 0.5 * frac)
        group.add_path(
            commands,
            Style(fill=rig.shadow_color, fill_opacity=round(op, 4), fill_rule=fill_rule),
            transform=Transform.translate(dx, dy),
        )


def add_contact_shadow(
    group: Group,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rig: LightingRig,
) -> None:
    """Emit a grounded elliptical contact + occlusion shadow."""
    for mult, op_scale in ((1.35, 0.22), (1.0, 0.38), (0.62, 0.55)):
        group.add_ellipse(
            cx, cy, rx * mult, ry * mult,
            Style(fill=rig.shadow_color, fill_opacity=round(rig.occlusion_strength * op_scale, 4)),
        )


def add_bevel_and_rim(
    group: Group,
    commands: list[PathCmd],
    base_hex: str,
    rig: LightingRig,
    *,
    stroke_width: float = 10.0,
    bevel_shift: float = 4.0,
) -> None:
    """Simulate 2D directional bevel highlight on the lit edge and shadow on the opposite edge."""
    lx, ly = rig.light_vector()
    tones = derive_tone_ramp(base_hex, warm_light=True)
    hi_col = mix_hex(tones["highlight"], rig.light_color, 0.35 * rig.intensity)
    sh_col = mix_hex(tones["deep_shadow"], rig.shadow_color, 0.35)

    # Shadow bevel (opposite light)
    group.add_path(
        commands,
        Style(stroke=sh_col, stroke_width=stroke_width, stroke_opacity=round(0.75 * rig.shadow_strength + 0.2, 3)),
        transform=Transform.translate(-lx * bevel_shift, -ly * bevel_shift),
    )
    # Lit bevel edge
    group.add_path(
        commands,
        Style(stroke=hi_col, stroke_width=max(2.0, stroke_width * 0.72), stroke_opacity=round(0.85 * rig.highlight_strength + 0.15, 3)),
        transform=Transform.translate(lx * bevel_shift * 0.7, ly * bevel_shift * 0.7),
    )
    # Crisp rim highlight
    if rig.rim_strength > 0.05:
        group.add_path(
            commands,
            Style(stroke=rig.rim_color, stroke_width=max(1.5, stroke_width * 0.30), stroke_opacity=round(rig.rim_strength, 3)),
            transform=Transform.translate(lx * bevel_shift * 1.05, ly * bevel_shift * 1.05),
        )


def add_specular_glint(
    group: Group,
    cx: float,
    cy: float,
    radius: float,
    rig: LightingRig,
) -> None:
    """Add a stylized 4-point specular glint + soft halo."""
    group.add_circle(cx, cy, radius * 0.55, Style(fill=rig.light_color, fill_opacity=round(0.28 * rig.highlight_strength, 3)))
    group.add_polygon(
        star_polygon_points(cx, cy, radius, radius * 0.14, 4),
        Style(fill=rig.light_color, fill_opacity=round(0.85 * rig.highlight_strength + 0.1, 3)),
    )
    group.add_circle(cx, cy, radius * 0.18, Style(fill="#FFFFFF", fill_opacity=round(0.9 * rig.intensity, 3)))


def add_inner_edge_shading(
    group: Group,
    x: float,
    y: float,
    w: float,
    h: float,
    rx: float,
    rig: LightingRig,
    *,
    depth_px: float = 14.0,
) -> None:
    """Simulate recessed inner shadow + bottom rim catchlight inside a rectangular UI panel."""
    steps = max(2, min(4, rig.shadow_softness))
    for i in range(steps):
        inset = i * (depth_px / steps)
        op = rig.occlusion_strength * (0.55 / steps) * (steps - i)
        group.add_rect(
            x + inset, y + inset, max(2.0, w - 2 * inset), max(2.0, h - 2 * inset),
            Style(stroke=rig.shadow_color, stroke_width=max(2.0, depth_px / steps), stroke_opacity=round(op, 4)),
            rx=max(0.0, rx - inset),
        )
    # Bottom inner rim catchlight
    group.add_line(
        x + rx + 4, y + h - 3, x + w - rx - 4, y + h - 3,
        Style(stroke=rig.rim_color, stroke_width=3.0, stroke_opacity=round(rig.rim_strength * 0.65, 3)),
    )
