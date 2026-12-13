"""Artistic Rendering Profiles & Advanced Rendering Controls (V1.1).

Rendering profiles are strictly independent of GameTheme color palettes:
any of the 8 built-in themes can be rendered through any of the 5 artistic
profiles without altering the theme's color identity.

Profiles:
- stylized_casual   : Preserves the V1.0 baseline appearance (chunky dark outlines,
                      bold simplified cartoon geometry).
- premium_painted   : Layered painterly shading, soft tinted outlines, rich material
                      value transitions, subtle surface wear & glaze depth.
- gothic_premium    : Engraved aged metal, architectural ornament, deep crevice AO,
                      layered bevels, rivets, and high-contrast metallic speculars.
- tactical_precision: Sharp futuristic industrial bevels, crisp thin hairline seams,
                      brushed anodized sheen, precision tick engravings.
- anime_fantasy     : Refined cel shading with crisp stepped value bands, colored
                      linework, luminous controlled highlights, and clean readability.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import Any

from engine.v2_bridge import mix_hex


DARK_INK = "#0B0910"


@dataclass(frozen=True)
class RenderingProfile:
    id: str
    name: str
    description: str
    # Outline controls
    outline_mode: str = "dark_ink"  # "dark_ink" | "tinted" | "tinted_dark" | "colored" | "none"
    outline_scale: float = 1.0      # multiplier relative to V1.0 base stroke width
    outline_opacity: float = 1.0
    inner_outline_scale: float = 0.55
    # Material & shading controls
    bevel_layers: int = 1
    ao_strength: float = 0.0        # 0.0 .. 1.0 ambient occlusion intensity
    specular_strength: float = 0.70 # 0.0 .. 1.0 directional specular highlight intensity
    rim_light_strength: float = 0.50
    surface_wear: float = 0.0       # 0.0 .. 1.0 scratches, patina, edge chips
    engraving_density: float = 0.0  # 0.0 .. 1.0 metal filigree, runic & border engraving
    micro_texture: float = 0.0      # 0.0 .. 1.0 wood grain, leather grain, brushed metal
    painterly_glaze: float = 0.0    # 0.0 .. 1.0 layered translucent glaze strokes
    ornament_scale: float = 1.0     # decorative hardware scale multiplier
    cel_steps: int = 0              # >0 enables crisp stepped cel-shading bands
    hard_edge_factor: float = 0.0   # >0 biases toward crisp industrial chamfers/seams
    # Controlled raster finishing (strictly alpha-bounded, auto-tapers at <=64px)
    raster_grain: float = 0.0       # 0.0 .. 0.06 subtle tactile micro-grain
    edge_sharpness: float = 0.22    # controlled unsharp mask amount
    # Geometry pipeline selector
    use_v1_baseline: bool = False

    def is_upgraded(self) -> bool:
        return not self.use_v1_baseline

    def outline_color(self, base_hex: str, accent_hex: str | None = None) -> str | None:
        """Compute outline color based on profile mode and material base color."""
        mode = self.outline_mode.lower()
        if mode == "none" or self.outline_scale <= 0.001:
            return None
        if mode == "dark_ink":
            return DARK_INK
        if mode == "tinted_dark":
            return mix_hex(base_hex, "#0A0810", 0.78)
        if mode == "tinted":
            return mix_hex(base_hex, "#140E1A", 0.68)
        if mode == "colored":
            # Anime fantasy: saturated deep hue-shifted colored linework
            dark_tint = mix_hex(base_hex, "#160D26", 0.58)
            if accent_hex:
                return mix_hex(dark_tint, accent_hex, 0.14)
            return dark_tint
        return DARK_INK

    def stroke_w(self, base_width: float, role: str = "outer") -> float:
        """Compute variable outline thickness by structural role."""
        if self.outline_mode.lower() == "none" or self.outline_scale <= 0.001:
            return 0.0
        role_mult = {
            "outer": 1.0,
            "inner": self.inner_outline_scale,
            "detail": 0.42,
            "micro": 0.25,
        }.get(role, 1.0)
        return round(max(0.0, base_width * self.outline_scale * role_mult), 2)

    def with_overrides(self, **kwargs: Any) -> "RenderingProfile":
        """Return a new profile instance with selective advanced rendering control overrides."""
        valid = {k: v for k, v in kwargs.items() if v is not None and hasattr(self, k)}
        if not valid:
            return self
        return replace(self, **valid)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BUILTIN_PROFILES: dict[str, RenderingProfile] = {
    "stylized_casual": RenderingProfile(
        id="stylized_casual",
        name="Stylized Casual (V1.0 Baseline)",
        description="Preserves the accepted V1.0 64-asset benchmark appearance with bold cartoon silhouettes and crisp dark ink outlines.",
        outline_mode="dark_ink",
        outline_scale=1.0,
        outline_opacity=1.0,
        inner_outline_scale=0.65,
        bevel_layers=1,
        ao_strength=0.0,
        specular_strength=0.72,
        rim_light_strength=0.50,
        surface_wear=0.0,
        engraving_density=0.0,
        micro_texture=0.0,
        painterly_glaze=0.0,
        ornament_scale=1.0,
        cel_steps=0,
        hard_edge_factor=0.0,
        raster_grain=0.0,
        edge_sharpness=0.22,
        use_v1_baseline=True,
    ),
    "premium_painted": RenderingProfile(
        id="premium_painted",
        name="Premium Painted",
        description="Layered painterly shading, soft tinted contours, rich material value transitions, localized edge highlights, and tactile surface detail.",
        outline_mode="tinted",
        outline_scale=0.40,
        outline_opacity=0.78,
        inner_outline_scale=0.48,
        bevel_layers=3,
        ao_strength=0.68,
        specular_strength=0.90,
        rim_light_strength=0.80,
        surface_wear=0.42,
        engraving_density=0.55,
        micro_texture=0.65,
        painterly_glaze=0.75,
        ornament_scale=1.10,
        cel_steps=0,
        hard_edge_factor=0.0,
        raster_grain=0.028,
        edge_sharpness=0.24,
        use_v1_baseline=False,
    ),
    "gothic_premium": RenderingProfile(
        id="gothic_premium",
        name="Gothic Premium",
        description="Engraved aged metal, layered architectural ornament, deep crevice ambient occlusion, hammered surface wear, and dramatic directional speculars.",
        outline_mode="tinted_dark",
        outline_scale=0.46,
        outline_opacity=0.86,
        inner_outline_scale=0.50,
        bevel_layers=3,
        ao_strength=0.80,
        specular_strength=0.94,
        rim_light_strength=0.84,
        surface_wear=0.60,
        engraving_density=0.95,
        micro_texture=0.70,
        painterly_glaze=0.48,
        ornament_scale=1.22,
        cel_steps=0,
        hard_edge_factor=0.25,
        raster_grain=0.032,
        edge_sharpness=0.26,
        use_v1_baseline=False,
    ),
    "tactical_precision": RenderingProfile(
        id="tactical_precision",
        name="Tactical Precision",
        description="Sharp futuristic industrial construction, precision machined bevels, thin technical seams, disciplined specular sheen, and crisp micro-markings.",
        outline_mode="tinted_dark",
        outline_scale=0.30,
        outline_opacity=0.82,
        inner_outline_scale=0.42,
        bevel_layers=2,
        ao_strength=0.55,
        specular_strength=0.88,
        rim_light_strength=0.92,
        surface_wear=0.22,
        engraving_density=0.72,
        micro_texture=0.40,
        painterly_glaze=0.14,
        ornament_scale=0.95,
        cel_steps=0,
        hard_edge_factor=1.0,
        raster_grain=0.012,
        edge_sharpness=0.28,
        use_v1_baseline=False,
    ),
    "anime_fantasy": RenderingProfile(
        id="anime_fantasy",
        name="Anime Fantasy",
        description="Refined cel shading with crisp stepped value planes, colored hue-shifted linework, luminous controlled highlights, and ultra-clean small-size silhouettes.",
        outline_mode="colored",
        outline_scale=0.52,
        outline_opacity=0.92,
        inner_outline_scale=0.45,
        bevel_layers=2,
        ao_strength=0.48,
        specular_strength=0.96,
        rim_light_strength=0.95,
        surface_wear=0.10,
        engraving_density=0.48,
        micro_texture=0.25,
        painterly_glaze=0.22,
        ornament_scale=1.05,
        cel_steps=3,
        hard_edge_factor=0.20,
        raster_grain=0.0,
        edge_sharpness=0.24,
        use_v1_baseline=False,
    ),
}

PROFILE_IDS = list(BUILTIN_PROFILES.keys())


def get_profile(
    profile: RenderingProfile | str | None = None,
    *,
    outline_mode: str | None = None,
    outline_scale: float | None = None,
    surface_wear: float | None = None,
    engraving_density: float | None = None,
    ao_strength: float | None = None,
    specular_strength: float | None = None,
    painterly_glaze: float | None = None,
) -> RenderingProfile:
    """Resolve a RenderingProfile by name or instance, applying optional advanced control overrides."""
    if profile is None:
        base = BUILTIN_PROFILES["stylized_casual"]
    elif isinstance(profile, RenderingProfile):
        base = profile
    else:
        key = profile.strip().lower()
        if key not in BUILTIN_PROFILES:
            raise KeyError(
                f"Unknown rendering profile '{profile}'. Available: {', '.join(BUILTIN_PROFILES.keys())}"
            )
        base = BUILTIN_PROFILES[key]

    return base.with_overrides(
        outline_mode=outline_mode,
        outline_scale=outline_scale,
        surface_wear=surface_wear,
        engraving_density=engraving_density,
        ao_strength=ao_strength,
        specular_strength=specular_strength,
        painterly_glaze=painterly_glaze,
    )


def list_profiles() -> list[dict[str, Any]]:
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "outline_mode": p.outline_mode,
            "outline_scale": p.outline_scale,
            "ao_strength": p.ao_strength,
            "engraving_density": p.engraving_density,
            "painterly_glaze": p.painterly_glaze,
            "surface_wear": p.surface_wear,
            "use_v1_baseline": p.use_v1_baseline,
        }
        for p in BUILTIN_PROFILES.values()
    ]
