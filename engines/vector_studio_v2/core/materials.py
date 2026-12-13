"""15 Stylized Procedural Material Appearance Presets for RAZ Vector Studio V2.

IMPORTANT DISCLOSURE:
These are stylized 2D artistic appearance presets (ramps, bevel tones, specular
strength, and stroke hierarchy) — NOT physically measured PBR material datasets.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.gradients import GradientDef, GradientStop, LinearGradientDef, linear_from_angle


@dataclass(frozen=True)
class MaterialAppearancePreset:
    name: str
    category: str  # metallic | translucent | organic | mineral | emissive
    base: str
    highlight: str
    midtone: str
    shadow: str
    rim: str
    specular_strength: float
    bevel_strength: float
    stops: tuple[tuple[float, str], ...]
    appearance_kind: str = "stylized_2d_procedural_appearance"

    def make_gradient(self, grad_id: str, angle_deg: float = 35.0) -> LinearGradientDef:
        return linear_from_angle(grad_id, angle_deg, [GradientStop(off, col) for off, col in self.stops])

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


MATERIAL_PRESETS: dict[str, MaterialAppearancePreset] = {
    "gold": MaterialAppearancePreset(
        name="gold", category="metallic",
        base="#D4AF5A", highlight="#FFF2BE", midtone="#D4AF5A", shadow="#755217", rim="#FFE89C",
        specular_strength=0.88, bevel_strength=0.85,
        stops=((0.0, "#755217"), (0.24, "#CFA54B"), (0.44, "#FFF2BE"), (0.62, "#BA8B30"), (0.84, "#F0CE74"), (1.0, "#664311")),
    ),
    "silver": MaterialAppearancePreset(
        name="silver", category="metallic",
        base="#C4CDD8", highlight="#F8FBFF", midtone="#C4CDD8", shadow="#596370", rim="#FFFFFF",
        specular_strength=0.90, bevel_strength=0.85,
        stops=((0.0, "#596370"), (0.25, "#BCC6D2"), (0.45, "#F8FBFF"), (0.65, "#8E99A8"), (0.86, "#DCE4EE"), (1.0, "#4B535E")),
    ),
    "copper": MaterialAppearancePreset(
        name="copper", category="metallic",
        base="#C96D40", highlight="#FFD2B0", midtone="#C96D40", shadow="#5E2814", rim="#FFB88A",
        specular_strength=0.82, bevel_strength=0.80,
        stops=((0.0, "#5E2814"), (0.26, "#C76B3E"), (0.46, "#FFD2B0"), (0.66, "#A34B24"), (0.86, "#E39162"), (1.0, "#4B1E0E")),
    ),
    "brushed_metal": MaterialAppearancePreset(
        name="brushed_metal", category="metallic",
        base="#8D98A6", highlight="#DCE3EC", midtone="#8D98A6", shadow="#434C57", rim="#CFD8E3",
        specular_strength=0.52, bevel_strength=0.65,
        stops=((0.0, "#4E5763"), (0.2, "#9AA5B3"), (0.45, "#CBD4DF"), (0.7, "#7A8594"), (0.9, "#B2BCC8"), (1.0, "#434C57")),
    ),
    "polished_metal": MaterialAppearancePreset(
        name="polished_metal", category="metallic",
        base="#B5C2D4", highlight="#FFFFFF", midtone="#9EB0C8", shadow="#273242", rim="#EAF3FF",
        specular_strength=0.96, bevel_strength=0.92,
        stops=((0.0, "#273242"), (0.32, "#7C91AD"), (0.48, "#FFFFFF"), (0.54, "#4C5E78"), (0.78, "#D5E2F2"), (1.0, "#1F2836")),
    ),
    "glass": MaterialAppearancePreset(
        name="glass", category="translucent",
        base="#7ED4E6", highlight="#F0FCFF", midtone="#7ED4E6", shadow="#23657A", rim="#D9F9FF",
        specular_strength=0.92, bevel_strength=0.55,
        stops=((0.0, "#D9F9FF"), (0.28, "#7ED4E6"), (0.55, "#429BB2"), (0.82, "#B3EEF7"), (1.0, "#23657A")),
    ),
    "ceramic": MaterialAppearancePreset(
        name="ceramic", category="mineral",
        base="#EFECE4", highlight="#FFFFFF", midtone="#EAE5DA", shadow="#B5AEA0", rim="#FFFDF8",
        specular_strength=0.72, bevel_strength=0.50,
        stops=((0.0, "#FFFFFF"), (0.35, "#F2EFE8"), (0.72, "#DCD6C9"), (1.0, "#B5AEA0")),
    ),
    "paper": MaterialAppearancePreset(
        name="paper", category="organic",
        base="#F6F0E2", highlight="#FFFDF7", midtone="#F6F0E2", shadow="#D8CCB5", rim="#FFFDF7",
        specular_strength=0.12, bevel_strength=0.22,
        stops=((0.0, "#FCF8EE"), (0.5, "#F4ECDC"), (1.0, "#E0D5BE")),
    ),
    "fabric": MaterialAppearancePreset(
        name="fabric", category="organic",
        base="#4B6878", highlight="#7896A6", midtone="#4B6878", shadow="#273B47", rim="#92AEBD",
        specular_strength=0.18, bevel_strength=0.30,
        stops=((0.0, "#688696"), (0.5, "#4B6878"), (1.0, "#273B47")),
    ),
    "leather": MaterialAppearancePreset(
        name="leather", category="organic",
        base="#6B3E28", highlight="#A46B4C", midtone="#6B3E28", shadow="#361C10", rim="#C48966",
        specular_strength=0.38, bevel_strength=0.60,
        stops=((0.0, "#945D40"), (0.38, "#6B3E28"), (0.78, "#4A2717"), (1.0, "#32180D")),
    ),
    "stone": MaterialAppearancePreset(
        name="stone", category="mineral",
        base="#6C7378", highlight="#A1A9AE", midtone="#6C7378", shadow="#383E42", rim="#B8C0C4",
        specular_strength=0.16, bevel_strength=0.62,
        stops=((0.0, "#8E969B"), (0.45, "#6C7378"), (0.82, "#4B5257"), (1.0, "#353B40")),
    ),
    "wood": MaterialAppearancePreset(
        name="wood", category="organic",
        base="#8A5A36", highlight="#BC895C", midtone="#8A5A36", shadow="#4A2D18", rim="#D4A376",
        specular_strength=0.28, bevel_strength=0.52,
        stops=((0.0, "#AB784E"), (0.35, "#8A5A36"), (0.7, "#6B4225"), (1.0, "#4A2D18")),
    ),
    "enamel": MaterialAppearancePreset(
        name="enamel", category="mineral",
        base="#165E52", highlight="#49B5A2", midtone="#165E52", shadow="#082E28", rim="#8CE6D5",
        specular_strength=0.84, bevel_strength=0.72,
        stops=((0.0, "#2F8F7E"), (0.32, "#165E52"), (0.75, "#0D4239"), (1.0, "#082923")),
    ),
    "neon": MaterialAppearancePreset(
        name="neon", category="emissive",
        base="#28F0FF", highlight="#F2FFFF", midtone="#28F0FF", shadow="#0A6699", rim="#B3FBFF",
        specular_strength=0.95, bevel_strength=0.40,
        stops=((0.0, "#E8FFFF"), (0.28, "#38F2FF"), (0.68, "#1498E6"), (1.0, "#0A4B8C")),
    ),
    "holographic": MaterialAppearancePreset(
        name="holographic", category="emissive",
        base="#A88BFF", highlight="#FFF0FC", midtone="#6AE8FF", shadow="#4B2E8A", rim="#FFE5B8",
        specular_strength=0.92, bevel_strength=0.68,
        stops=((0.0, "#5DF2FF"), (0.28, "#A78BFA"), (0.55, "#F472B6"), (0.80, "#FCD34D"), (1.0, "#38BDF8")),
    ),
}


def get_material(name: str) -> MaterialAppearancePreset:
    key = name.strip().lower()
    if key not in MATERIAL_PRESETS:
        raise KeyError(f"Unknown material preset {name!r}. Available: {sorted(MATERIAL_PRESETS)}")
    return MATERIAL_PRESETS[key]


def list_materials() -> list[str]:
    return sorted(MATERIAL_PRESETS.keys())
