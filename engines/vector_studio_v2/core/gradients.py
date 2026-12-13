"""Reusable Gradient System for RAZ Vector Studio V2.

Supports:
- Linear & radial multi-stop gradients with configurable angle, position & scale
- Built-in metallic (gold/silver/copper), soft lighting, highlight, and edge-shading ramps
- Controlled stop interpolation (`sample_gradient`) for deterministic pure-vector EPS bands
- Native SVG 1.1 `<linearGradient>` / `<radialGradient>` serialization
- Standalone Cairo PNG gradient preview rendering
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cairo

from core.color import Color, mix_hex


@dataclass
class GradientStop:
    offset: float  # 0.0 .. 1.0
    color: str
    opacity: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {"offset": round(float(self.offset), 4), "color": self.color, "opacity": round(float(self.opacity), 4)}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GradientStop":
        return cls(offset=float(data["offset"]), color=str(data["color"]), opacity=float(data.get("opacity", 1.0)))


@dataclass
class LinearGradientDef:
    id: str
    x1: float = 0.0
    y1: float = 0.0
    x2: float = 1.0
    y2: float = 1.0
    stops: list[GradientStop] = field(default_factory=list)
    units: str = "objectBoundingBox"  # objectBoundingBox | userSpaceOnUse
    spread: str = "pad"  # pad | reflect | repeat
    kind: str = "linear"

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": "linear",
            "id": self.id,
            "x1": self.x1, "y1": self.y1, "x2": self.x2, "y2": self.y2,
            "units": self.units, "spread": self.spread,
            "stops": [s.to_dict() for s in self.stops],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LinearGradientDef":
        return cls(
            id=str(data["id"]),
            x1=float(data.get("x1", 0.0)), y1=float(data.get("y1", 0.0)),
            x2=float(data.get("x2", 1.0)), y2=float(data.get("y2", 1.0)),
            units=str(data.get("units", "objectBoundingBox")),
            spread=str(data.get("spread", "pad")),
            stops=[GradientStop.from_dict(s) for s in data.get("stops", [])],
        )


@dataclass
class RadialGradientDef:
    id: str
    cx: float = 0.5
    cy: float = 0.5
    r: float = 0.5
    fx: float | None = None
    fy: float | None = None
    stops: list[GradientStop] = field(default_factory=list)
    units: str = "objectBoundingBox"
    spread: str = "pad"
    kind: str = "radial"

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": "radial",
            "id": self.id,
            "cx": self.cx, "cy": self.cy, "r": self.r,
            "fx": self.fx, "fy": self.fy,
            "units": self.units, "spread": self.spread,
            "stops": [s.to_dict() for s in self.stops],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RadialGradientDef":
        return cls(
            id=str(data["id"]),
            cx=float(data.get("cx", 0.5)), cy=float(data.get("cy", 0.5)),
            r=float(data.get("r", 0.5)),
            fx=float(data["fx"]) if data.get("fx") is not None else None,
            fy=float(data["fy"]) if data.get("fy") is not None else None,
            units=str(data.get("units", "objectBoundingBox")),
            spread=str(data.get("spread", "pad")),
            stops=[GradientStop.from_dict(s) for s in data.get("stops", [])],
        )


GradientDef = LinearGradientDef | RadialGradientDef


def gradient_from_dict(data: dict[str, Any]) -> GradientDef:
    if data.get("kind") == "radial":
        return RadialGradientDef.from_dict(data)
    return LinearGradientDef.from_dict(data)


def linear_from_angle(grad_id: str, angle_deg: float, stops: list[tuple[float, str] | GradientStop]) -> LinearGradientDef:
    """Create an objectBoundingBox LinearGradientDef along `angle_deg`."""
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad) * 0.5, math.sin(rad) * 0.5
    parsed = [s if isinstance(s, GradientStop) else GradientStop(s[0], s[1]) for s in stops]
    return LinearGradientDef(
        id=grad_id,
        x1=round(0.5 - dx, 4), y1=round(0.5 - dy, 4),
        x2=round(0.5 + dx, 4), y2=round(0.5 + dy, 4),
        stops=parsed,
    )


def sample_gradient(grad: GradientDef, t: float) -> tuple[str, float]:
    """Deterministically interpolate (hex_color, opacity) at normalized position t in [0, 1]."""
    stops = sorted(grad.stops, key=lambda s: s.offset)
    if not stops:
        return ("#808080", 1.0)
    t = max(0.0, min(1.0, float(t)))
    if t <= stops[0].offset:
        return (stops[0].color, stops[0].opacity)
    if t >= stops[-1].offset:
        return (stops[-1].color, stops[-1].opacity)
    for a, b in zip(stops[:-1], stops[1:]):
        if a.offset <= t <= b.offset:
            span = max(1e-6, b.offset - a.offset)
            u = (t - a.offset) / span
            col = mix_hex(a.color, b.color, u)
            op = a.opacity + (b.opacity - a.opacity) * u
            return (col, op)
    return (stops[-1].color, stops[-1].opacity)


# --- Ready-to-use Metallic, Lighting & Shading Gradient Factories ---

def metallic_gold_gradient(grad_id: str = "grad_gold", angle_deg: float = 35.0) -> LinearGradientDef:
    return linear_from_angle(grad_id, angle_deg, [
        (0.00, "#7C581B"),
        (0.22, "#D4AF5A"),
        (0.42, "#FFF0B8"),
        (0.58, "#C99A3B"),
        (0.82, "#F2D27C"),
        (1.00, "#6E4A14"),
    ])


def metallic_silver_gradient(grad_id: str = "grad_silver", angle_deg: float = 35.0) -> LinearGradientDef:
    return linear_from_angle(grad_id, angle_deg, [
        (0.00, "#5B6470"),
        (0.25, "#BCC6D2"),
        (0.45, "#F6FAFF"),
        (0.65, "#8E99A8"),
        (0.86, "#D7E0EA"),
        (1.00, "#4B535E"),
    ])


def metallic_copper_gradient(grad_id: str = "grad_copper", angle_deg: float = 35.0) -> LinearGradientDef:
    return linear_from_angle(grad_id, angle_deg, [
        (0.00, "#5E2A16"),
        (0.25, "#C76B3E"),
        (0.46, "#FFD0AD"),
        (0.66, "#A64E27"),
        (0.86, "#E39162"),
        (1.00, "#4D2010"),
    ])


def soft_radial_glow(grad_id: str, inner_hex: str, outer_hex: str, *, cx: float = 0.5, cy: float = 0.5, r: float = 0.55) -> RadialGradientDef:
    return RadialGradientDef(
        id=grad_id,
        cx=cx, cy=cy, r=r, fx=cx, fy=cy,
        stops=[
            GradientStop(0.0, inner_hex, 1.0),
            GradientStop(0.45, mix_hex(inner_hex, outer_hex, 0.45), 0.72),
            GradientStop(1.0, outer_hex, 0.0),
        ],
    )


def render_gradient_preview(grad: GradientDef, out_path: str | Path, width: int = 480, height: int = 96) -> Path:
    """Render a standalone PNG preview swatch of a GradientDef using Cairo."""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surf)
    if isinstance(grad, RadialGradientDef):
        pat = cairo.RadialGradient(
            width * (grad.fx if grad.fx is not None else grad.cx),
            height * (grad.fy if grad.fy is not None else grad.cy),
            0.0,
            width * grad.cx,
            height * grad.cy,
            max(width, height) * grad.r,
        )
    else:
        pat = cairo.LinearGradient(width * grad.x1, height * grad.y1, width * grad.x2, height * grad.y2)
    for st in sorted(grad.stops, key=lambda s: s.offset):
        c = Color.from_hex(st.color)
        pat.add_color_stop_rgba(st.offset, c.r, c.g, c.b, c.a * st.opacity)
    ctx.set_source(pat)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()
    surf.write_to_png(str(p))
    return p
