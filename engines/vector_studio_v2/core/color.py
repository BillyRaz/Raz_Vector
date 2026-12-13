"""Color utilities for RAZ Vector Studio (hex, RGB, HSL, blending, luminance)."""

from __future__ import annotations

import colorsys
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Color:
    r: float  # 0.0 .. 1.0
    g: float  # 0.0 .. 1.0
    b: float  # 0.0 .. 1.0
    a: float = 1.0  # 0.0 .. 1.0

    @classmethod
    def from_hex(cls, value: str, alpha: float | None = None) -> "Color":
        s = value.strip().lstrip("#")
        if len(s) == 3:
            s = "".join(c * 2 for c in s)
        if len(s) == 6:
            r = int(s[0:2], 16) / 255.0
            g = int(s[2:4], 16) / 255.0
            b = int(s[4:6], 16) / 255.0
            a = 1.0 if alpha is None else _clamp01(alpha)
            return cls(r, g, b, a)
        if len(s) == 8:
            r = int(s[0:2], 16) / 255.0
            g = int(s[2:4], 16) / 255.0
            b = int(s[4:6], 16) / 255.0
            a = int(s[6:8], 16) / 255.0 if alpha is None else _clamp01(alpha)
            return cls(r, g, b, a)
        raise ValueError(f"Invalid hex color: {value!r}")

    @classmethod
    def from_rgb255(cls, r: int, g: int, b: int, a: float = 1.0) -> "Color":
        return cls(_clamp01(r / 255.0), _clamp01(g / 255.0), _clamp01(b / 255.0), _clamp01(a))

    @classmethod
    def from_hsl(cls, h: float, s: float, l: float, a: float = 1.0) -> "Color":
        # h in [0, 360), s, l in [0, 1]
        r, g, b = colorsys.hls_to_rgb((h % 360.0) / 360.0, _clamp01(l), _clamp01(s))
        return cls(r, g, b, _clamp01(a))

    def to_hex(self, include_alpha: bool = False) -> str:
        ri = round(_clamp01(self.r) * 255)
        gi = round(_clamp01(self.g) * 255)
        bi = round(_clamp01(self.b) * 255)
        if include_alpha:
            ai = round(_clamp01(self.a) * 255)
            return f"#{ri:02X}{gi:02X}{bi:02X}{ai:02X}"
        return f"#{ri:02X}{gi:02X}{bi:02X}"

    def to_rgb_tuple(self) -> Tuple[float, float, float]:
        return (_clamp01(self.r), _clamp01(self.g), _clamp01(self.b))

    def to_hsl(self) -> Tuple[float, float, float]:
        h, l, s = colorsys.rgb_to_hls(self.r, self.g, self.b)
        return (h * 360.0, s, l)

    def with_alpha(self, alpha: float) -> "Color":
        return Color(self.r, self.g, self.b, _clamp01(alpha))

    def blend(self, other: "Color", t: float) -> "Color":
        t = _clamp01(t)
        return Color(
            self.r + (other.r - self.r) * t,
            self.g + (other.g - self.g) * t,
            self.b + (other.b - self.b) * t,
            self.a + (other.a - self.a) * t,
        )

    def flatten_over(self, backdrop: "Color", opacity: float | None = None) -> "Color":
        """Composite this color over an opaque backdrop for EPS Level 2 output."""
        a = self.a if opacity is None else _clamp01(self.a * opacity)
        return Color(
            self.r * a + backdrop.r * (1.0 - a),
            self.g * a + backdrop.g * (1.0 - a),
            self.b * a + backdrop.b * (1.0 - a),
            1.0,
        )

    def lighten(self, amount: float) -> "Color":
        h, s, l = self.to_hsl()
        return Color.from_hsl(h, s, _clamp01(l + amount), self.a)

    def darken(self, amount: float) -> "Color":
        h, s, l = self.to_hsl()
        return Color.from_hsl(h, s, _clamp01(l - amount), self.a)

    def shift_hue(self, degrees: float) -> "Color":
        h, s, l = self.to_hsl()
        return Color.from_hsl((h + degrees) % 360.0, s, l, self.a)

    def luminance(self) -> float:
        def _lin(c: float) -> float:
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * _lin(self.r) + 0.7152 * _lin(self.g) + 0.0722 * _lin(self.b)


def parse_color(value: str | Color | None) -> Color | None:
    if value is None:
        return None
    if isinstance(value, Color):
        return value
    s = value.strip()
    if s.lower() in ("none", "transparent", ""):
        return None
    return Color.from_hex(s)


def mix_hex(c1: str, c2: str, t: float) -> str:
    return Color.from_hex(c1).blend(Color.from_hex(c2), t).to_hex()


def _clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else float(v))
