"""Artist-directed design controls for RAZ Vector Studio."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class DesignControls:
    """Configurable artistic parameters exposed to the human designer."""

    width: int = 4000
    height: int = 3000
    palette: str = "ocean_blue"
    seed: int = 101
    composition: str = "balanced"  # balanced | centered | asymmetric | grid | radial
    density: float = 0.65  # 0.1 .. 1.0
    negative_space: float = 0.30  # 0.0 .. 0.8
    color_balance: float = 0.50  # 0.0 .. 1.0 (cool/dark vs bright/accent bias)
    stroke_width: float = 12.0  # base stroke thickness in canvas units
    shape_scale: float = 1.0  # multiplier on primary motif scale
    symmetry: int = 8  # symmetry fold count where applicable
    repetition: int = 4  # repetition count for patterns/layers
    curve_smoothness: float = 0.85  # 0.1 .. 1.0
    background_color: str | None = None  # optional hex override
    ornament_complexity: float = 0.70  # 0.1 .. 1.0
    seamless: bool = False  # seamless tile mode

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DesignControls":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)
