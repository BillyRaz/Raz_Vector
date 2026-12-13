"""Fill, stroke, cap/join, dash, and opacity style definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

LineCap = Literal["butt", "round", "square"]
LineJoin = Literal["miter", "round", "bevel"]
FillRule = Literal["nonzero", "evenodd"]


@dataclass
class Style:
    fill: str | None = None
    fill_opacity: float = 1.0
    fill_rule: FillRule = "nonzero"
    stroke: str | None = None
    stroke_width: float = 0.0
    stroke_opacity: float = 1.0
    stroke_linecap: LineCap = "round"
    stroke_linejoin: LineJoin = "round"
    stroke_miterlimit: float = 4.0
    stroke_dasharray: list[float] = field(default_factory=list)
    stroke_dashoffset: float = 0.0

    def has_fill(self) -> bool:
        return bool(self.fill) and self.fill.lower() != "none" and self.fill_opacity > 0.0

    def has_stroke(self) -> bool:
        return (
            bool(self.stroke)
            and self.stroke.lower() != "none"
            and self.stroke_width > 0.0
            and self.stroke_opacity > 0.0
        )

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.fill is not None:
            d["fill"] = self.fill
        if self.fill_opacity != 1.0:
            d["fill_opacity"] = self.fill_opacity
        if self.fill_rule != "nonzero":
            d["fill_rule"] = self.fill_rule
        if self.stroke is not None:
            d["stroke"] = self.stroke
        if self.stroke_width != 0.0:
            d["stroke_width"] = self.stroke_width
        if self.stroke_opacity != 1.0:
            d["stroke_opacity"] = self.stroke_opacity
        if self.stroke_linecap != "round":
            d["stroke_linecap"] = self.stroke_linecap
        if self.stroke_linejoin != "round":
            d["stroke_linejoin"] = self.stroke_linejoin
        if self.stroke_miterlimit != 4.0:
            d["stroke_miterlimit"] = self.stroke_miterlimit
        if self.stroke_dasharray:
            d["stroke_dasharray"] = list(self.stroke_dasharray)
        if self.stroke_dashoffset != 0.0:
            d["stroke_dashoffset"] = self.stroke_dashoffset
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "Style":
        if not data:
            return cls()
        return cls(
            fill=data.get("fill"),
            fill_opacity=float(data.get("fill_opacity", 1.0)),
            fill_rule=data.get("fill_rule", "nonzero"),
            stroke=data.get("stroke"),
            stroke_width=float(data.get("stroke_width", 0.0)),
            stroke_opacity=float(data.get("stroke_opacity", 1.0)),
            stroke_linecap=data.get("stroke_linecap", "round"),
            stroke_linejoin=data.get("stroke_linejoin", "round"),
            stroke_miterlimit=float(data.get("stroke_miterlimit", 4.0)),
            stroke_dasharray=[float(v) for v in data.get("stroke_dasharray", [])],
            stroke_dashoffset=float(data.get("stroke_dashoffset", 0.0)),
        )
