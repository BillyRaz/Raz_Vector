"""2D Affine Transformation Matrix matching SVG and PostScript conventions."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Transform:
    """2D affine matrix [a c e; b d f; 0 0 1].

    x' = a*x + c*y + e
    y' = b*x + d*y + f
    Matches SVG matrix(a, b, c, d, e, f) and PostScript [a b c d e f] concat.
    """

    a: float = 1.0
    b: float = 0.0
    c: float = 0.0
    d: float = 1.0
    e: float = 0.0
    f: float = 0.0

    @classmethod
    def identity(cls) -> "Transform":
        return cls()

    @classmethod
    def translate(cls, tx: float, ty: float = 0.0) -> "Transform":
        return cls(1.0, 0.0, 0.0, 1.0, float(tx), float(ty))

    @classmethod
    def scale(cls, sx: float, sy: float | None = None, cx: float = 0.0, cy: float = 0.0) -> "Transform":
        sy_val = sx if sy is None else sy
        if cx == 0.0 and cy == 0.0:
            return cls(float(sx), 0.0, 0.0, float(sy_val), 0.0, 0.0)
        return cls.translate(cx, cy).compose(cls(float(sx), 0.0, 0.0, float(sy_val), 0.0, 0.0)).compose(cls.translate(-cx, -cy))

    @classmethod
    def rotate(cls, degrees: float, cx: float = 0.0, cy: float = 0.0) -> "Transform":
        rad = math.radians(degrees)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        rot = cls(cos_a, sin_a, -sin_a, cos_a, 0.0, 0.0)
        if cx == 0.0 and cy == 0.0:
            return rot
        return cls.translate(cx, cy).compose(rot).compose(cls.translate(-cx, -cy))

    @classmethod
    def skew_x(cls, degrees: float) -> "Transform":
        return cls(1.0, 0.0, math.tan(math.radians(degrees)), 1.0, 0.0, 0.0)

    @classmethod
    def skew_y(cls, degrees: float) -> "Transform":
        return cls(1.0, math.tan(math.radians(degrees)), 0.0, 1.0, 0.0, 0.0)

    def compose(self, other: "Transform") -> "Transform":
        """Matrix multiplication self * other (applies other first, then self)."""
        return Transform(
            a=self.a * other.a + self.c * other.b,
            b=self.b * other.a + self.d * other.b,
            c=self.a * other.c + self.c * other.d,
            d=self.b * other.c + self.d * other.d,
            e=self.a * other.e + self.c * other.f + self.e,
            f=self.b * other.e + self.d * other.f + self.f,
        )

    def apply(self, x: float, y: float) -> Tuple[float, float]:
        return (
            self.a * x + self.c * y + self.e,
            self.b * x + self.d * y + self.f,
        )

    def is_identity(self, tol: float = 1e-9) -> bool:
        return (
            abs(self.a - 1.0) <= tol
            and abs(self.b) <= tol
            and abs(self.c) <= tol
            and abs(self.d - 1.0) <= tol
            and abs(self.e) <= tol
            and abs(self.f) <= tol
        )

    def to_svg(self) -> str:
        if self.is_identity():
            return ""
        return (
            f"matrix({self.a:.6f} {self.b:.6f} {self.c:.6f} "
            f"{self.d:.6f} {self.e:.6f} {self.f:.6f})"
        )

    def to_eps(self) -> str:
        if self.is_identity():
            return ""
        return (
            f"[{self.a:.6f} {self.b:.6f} {self.c:.6f} "
            f"{self.d:.6f} {self.e:.6f} {self.f:.6f}] concat"
        )

    def to_dict(self) -> list[float]:
        return [self.a, self.b, self.c, self.d, self.e, self.f]

    @classmethod
    def from_dict(cls, data: list[float] | None) -> "Transform":
        if not data:
            return cls.identity()
        return cls(*[float(v) for v in data])
