"""Composition, Layout & Visual Hierarchy System for RAZ Vector Studio V2.

Provides reusable artistic layout controls:
- Focal points (center, rule-of-thirds, golden ratio)
- Safe areas & margins
- Modular spacing scale, stroke hierarchy, typography hierarchy
- 3-tier depth layer scaffolding (Background / Midground / Foreground / Lighting)
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.scene import Group, Scene


@dataclass
class CompositionGrid:
    width: int
    height: int
    margin_ratio: float = 0.06
    safe_area_ratio: float = 0.86
    focal_x_ratio: float = 0.50
    focal_y_ratio: float = 0.50
    negative_space_ratio: float = 0.35
    symmetry: str = "bilateral"  # bilateral | radial | asymmetric
    complexity: float = 0.65

    @property
    def margin(self) -> float:
        return min(self.width, self.height) * self.margin_ratio

    @property
    def safe_rect(self) -> tuple[float, float, float, float]:
        sw = self.width * self.safe_area_ratio
        sh = self.height * self.safe_area_ratio
        return ((self.width - sw) * 0.5, (self.height - sh) * 0.5, sw, sh)

    @property
    def focal_point(self) -> tuple[float, float]:
        return (self.width * self.focal_x_ratio, self.height * self.focal_y_ratio)

    def spacing(self, level: int = 1) -> float:
        base = min(self.width, self.height) * 0.015
        return round(base * (1.5 ** max(0, level - 1)), 2)

    def stroke_weight(self, tier: str = "primary") -> float:
        unit = min(self.width, self.height) / 1000.0
        multipliers = {
            "hero": 7.0,
            "primary": 4.2,
            "secondary": 2.4,
            "detail": 1.4,
            "hairline": 0.9,
        }
        return round(max(1.5, unit * multipliers.get(tier, 3.0)), 2)

    def type_size(self, tier: str = "heading") -> float:
        unit = min(self.width, self.height)
        ratios = {
            "display": 0.14,
            "heading": 0.075,
            "subheading": 0.048,
            "label": 0.034,
            "caption": 0.022,
        }
        return round(unit * ratios.get(tier, 0.05), 2)

    def setup_depth_layers(self, scene: Scene) -> dict[str, Group]:
        """Create canonical 4-tier visual hierarchy groups on `scene`."""
        return {
            "background": scene.add_layer("01_Background_Atmosphere"),
            "midground": scene.add_layer("02_Midground_Structure"),
            "foreground": scene.add_layer("03_Foreground_Focal"),
            "lighting": scene.add_layer("04_Lighting_Highlights"),
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            **asdict(self),
            "margin": round(self.margin, 2),
            "safe_rect": [round(v, 2) for v in self.safe_rect],
            "focal_point": [round(v, 2) for v in self.focal_point],
        }
