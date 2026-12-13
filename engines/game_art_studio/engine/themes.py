"""Game Theme & Design System Architecture.

A theme controls the complete visual identity of generated game assets —
not merely swapping colors — including:
- Material appearance & surface shading
- Corner geometry & silhouette treatment (gothic arches, chamfered tech, riveted iron, etc.)
- Border hierarchy & stroke weights
- Directional lighting angle & shadow intensity
- Decorative motif language (filigree, rivets, runes, scanlines, bevels)
- Icon viewing angle
- Rarity palette system
- Interaction state transforms (normal, hover, pressed, selected, disabled, focused)
- Spacing, padding, scale, and accessibility contrast targets
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from engine.v2_bridge import LightingRig, contrast_ratio, derive_tone_ramp, mix_hex


@dataclass(frozen=True)
class RarityPalette:
    common: str = "#9EA6B2"
    uncommon: str = "#38B86A"
    rare: str = "#3B8CE8"
    epic: str = "#A84CE6"
    legendary: str = "#F0A830"
    mythic: str = "#E63E5C"


@dataclass(frozen=True)
class ThemeTypography:
    display_font: str = "Cinzel"
    body_font: str = "Inter"
    numeric_font: str = "Cinzel"
    recommended_unity_tmp_fallback: str = "LiberationSans SDF"


@dataclass(frozen=True)
class GameTheme:
    id: str
    name: str
    description: str
    # Palette
    bg_deep: str
    surface_dark: str
    surface_mid: str
    surface_light: str
    primary_metal: str
    secondary_metal: str
    accent: str
    accent_glow: str
    text_primary: str
    text_muted: str
    danger: str
    success: str
    warning: str
    mana: str
    # Material & Surface Identity
    primary_material: str  # V2 material preset key (e.g. gold, silver, stone, leather, neon, brushed_metal)
    secondary_material: str
    surface_shading: str  # "carved_stone" | "polished_marble" | "matte_composite" | "dark_glass" | "painted_wood" | "clean_slate" | "stitched_leather"
    # Geometry & Structural Language
    corner_treatment: str  # "gothic_bevel" | "ornate_filigree" | "chamfer_tech" | "cyber_cut" | "rounded_chunky" | "clean_radius" | "riveted_iron"
    corner_radius: float
    chamfer_size: float
    border_outer_width: float
    border_inner_width: float
    stroke_outline: float
    motif_language: str  # "gothic_spires" | "laurel_scrolls" | "tactical_ticks" | "neon_circuits" | "gem_studs" | "minimal_bars" | "iron_rivets"
    # Lighting & Depth
    light_direction_deg: float  # 315 = top-left standard RPG lighting
    light_intensity: float
    shadow_intensity: float
    bevel_depth: float
    icon_angle_deg: float  # consistent object orientation across pack (e.g., 45.0 deg diagonal)
    # Spacing, Scale & Accessibility
    padding_ratio: float
    component_scale: float
    min_text_contrast: float
    rarity: RarityPalette = field(default_factory=RarityPalette)
    typography: ThemeTypography = field(default_factory=ThemeTypography)

    def lighting_rig(self, scale: float = 1.0) -> LightingRig:
        return LightingRig(
            direction_deg=self.light_direction_deg,
            intensity=self.light_intensity,
            shadow_offset=6.0 * scale,
            shadow_softness=3,
            rim_strength=min(0.9, self.light_intensity * 0.72),
            ambient_occlusion=self.shadow_intensity,
        )

    def metal_ramp(self) -> dict[str, str]:
        return derive_tone_ramp(self.primary_metal, warm_light=(self.primary_material in ("gold", "copper", "leather", "wood")))

    def surface_ramp(self) -> dict[str, str]:
        return derive_tone_ramp(self.surface_mid, warm_light=False)

    def state_colors(self, state: str = "normal") -> dict[str, str]:
        """Compute deterministic interaction state palette without baking text."""
        st = state.lower()
        if st == "hover" or st == "highlighted":
            return {
                "surface_top": mix_hex(self.surface_light, self.accent, 0.16),
                "surface_bot": mix_hex(self.surface_mid, self.accent, 0.10),
                "border": mix_hex(self.primary_metal, "#FFFFFF", 0.28),
                "accent": mix_hex(self.accent, "#FFFFFF", 0.22),
                "rim_opacity": "0.95",
                "inset_shadow": "0.28",
            }
        if st == "pressed":
            return {
                "surface_top": mix_hex(self.surface_dark, "#000000", 0.28),
                "surface_bot": mix_hex(self.surface_mid, "#000000", 0.12),
                "border": mix_hex(self.primary_metal, "#000000", 0.22),
                "accent": mix_hex(self.accent, "#000000", 0.15),
                "rim_opacity": "0.35",
                "inset_shadow": "0.68",
            }
        if st == "selected":
            return {
                "surface_top": mix_hex(self.surface_light, self.accent, 0.28),
                "surface_bot": mix_hex(self.surface_dark, self.accent, 0.20),
                "border": mix_hex(self.accent, "#FFFFFF", 0.30),
                "accent": self.accent_glow,
                "rim_opacity": "1.0",
                "inset_shadow": "0.22",
            }
        if st == "disabled":
            gray_surf = mix_hex(self.surface_dark, "#4A4E57", 0.55)
            gray_bdr = mix_hex(self.primary_metal, "#555A63", 0.72)
            return {
                "surface_top": gray_surf,
                "surface_bot": mix_hex(gray_surf, "#1A1C20", 0.35),
                "border": gray_bdr,
                "accent": "#666B75",
                "rim_opacity": "0.25",
                "inset_shadow": "0.45",
            }
        if st == "focused":
            return {
                "surface_top": mix_hex(self.surface_light, self.accent_glow, 0.14),
                "surface_bot": self.surface_dark,
                "border": self.accent_glow,
                "accent": self.accent_glow,
                "rim_opacity": "0.95",
                "inset_shadow": "0.30",
            }
        # normal
        return {
            "surface_top": self.surface_light,
            "surface_bot": self.surface_dark,
            "border": self.primary_metal,
            "accent": self.accent,
            "rim_opacity": "0.75",
            "inset_shadow": "0.38",
        }

    def rarity_color(self, rarity: str) -> str:
        return getattr(self.rarity, rarity.lower(), self.rarity.common)

    def accessibility_report(self) -> dict[str, Any]:
        cr_main = round(contrast_ratio(self.text_primary, self.surface_dark), 2)
        cr_accent = round(contrast_ratio(self.accent, self.surface_dark), 2)
        return {
            "text_on_surface_contrast": cr_main,
            "accent_on_surface_contrast": cr_accent,
            "meets_min_text_contrast": cr_main >= self.min_text_contrast,
        }

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["accessibility"] = self.accessibility_report()
        return d

    def save_json(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return p


BUILTIN_THEMES: dict[str, GameTheme] = {
    "broken_fairytale": GameTheme(
        id="broken_fairytale",
        name="Broken Fairytale Gothic Iron & Gold",
        description="Dark forged iron framing with aged royal gold filigree, obsidian-midnight surfaces, Gothic spire ornamentation, and high-contrast gameplay colors for Steam Deck readability.",
        bg_deep="#0A0C12",
        surface_dark="#141721",
        surface_mid="#1F2433",
        surface_light="#2D3448",
        primary_metal="#CFA24E",
        secondary_metal="#5E6578",
        accent="#D9414E",
        accent_glow="#F6CA65",
        text_primary="#F5ECD8",
        text_muted="#AEB4C4",
        danger="#D63242",
        success="#3BC26E",
        warning="#E8A435",
        mana="#3488E8",
        primary_material="gold",
        secondary_material="stone",
        surface_shading="carved_stone",
        corner_treatment="gothic_bevel",
        corner_radius=8.0,
        chamfer_size=18.0,
        border_outer_width=5.0,
        border_inner_width=2.0,
        stroke_outline=3.5,
        motif_language="gothic_spires",
        light_direction_deg=315.0,
        light_intensity=0.90,
        shadow_intensity=0.60,
        bevel_depth=6.0,
        icon_angle_deg=45.0,
        padding_ratio=0.09,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Cinzel", "Inter", "Cinzel"),
    ),
    "dark_fantasy_gothic": GameTheme(
        id="dark_fantasy_gothic",
        name="Dark Fantasy Gothic",
        description="Aged bronze and wrought iron framing, carved obsidian stone surfaces, crimson/amber accents, and pointed Gothic corner finials.",
        bg_deep="#0B0B10",
        surface_dark="#17151D",
        surface_mid="#24202C",
        surface_light="#322C3B",
        primary_metal="#C79B4B",
        secondary_metal="#767B8C",
        accent="#C8343E",
        accent_glow="#F4B955",
        text_primary="#F2E8D5",
        text_muted="#A59B90",
        danger="#C82834",
        success="#3DA35D",
        warning="#E09A2B",
        mana="#2F7CD4",
        primary_material="gold",
        secondary_material="stone",
        surface_shading="carved_stone",
        corner_treatment="gothic_bevel",
        corner_radius=8.0,
        chamfer_size=18.0,
        border_outer_width=5.0,
        border_inner_width=2.0,
        stroke_outline=3.5,
        motif_language="gothic_spires",
        light_direction_deg=315.0,
        light_intensity=0.88,
        shadow_intensity=0.62,
        bevel_depth=6.0,
        icon_angle_deg=45.0,
        padding_ratio=0.09,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Cinzel", "Crimson Pro", "Cinzel"),
    ),
    "high_fantasy_gold": GameTheme(
        id="high_fantasy_gold",
        name="High Fantasy Polished Gold",
        description="Burnished royal gold filigree, ivory-sapphire enamel surfaces, warm celestial specular lighting, and ornate scroll finials.",
        bg_deep="#0E1526",
        surface_dark="#18243E",
        surface_mid="#223357",
        surface_light="#304675",
        primary_metal="#E8BC52",
        secondary_metal="#D7E0EE",
        accent="#3FA7E8",
        accent_glow="#FFE694",
        text_primary="#FAF5E6",
        text_muted="#B8C3D9",
        danger="#D93848",
        success="#3BB873",
        warning="#F2B233",
        mana="#3A8DF0",
        primary_material="gold",
        secondary_material="enamel",
        surface_shading="polished_marble",
        corner_treatment="ornate_filigree",
        corner_radius=12.0,
        chamfer_size=14.0,
        border_outer_width=5.5,
        border_inner_width=2.2,
        stroke_outline=3.0,
        motif_language="laurel_scrolls",
        light_direction_deg=310.0,
        light_intensity=0.92,
        shadow_intensity=0.45,
        bevel_depth=6.5,
        icon_angle_deg=45.0,
        padding_ratio=0.09,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Cinzel Decorative", "Lato", "Cinzel"),
    ),
    "scifi_tactical": GameTheme(
        id="scifi_tactical",
        name="Modern Sci-Fi Tactical",
        description="Brushed titanium armor plates, 45-degree tactical chamfers, precision tick markings, and disciplined cyan/amber telemetry accents.",
        bg_deep="#070D14",
        surface_dark="#101B26",
        surface_mid="#192A3B",
        surface_light="#243C52",
        primary_metal="#8CA3B8",
        secondary_metal="#4A6075",
        accent="#29C7E8",
        accent_glow="#7AEBFF",
        text_primary="#E6F4FA",
        text_muted="#8BA4B8",
        danger="#E84343",
        success="#2ED47A",
        warning="#F2A922",
        mana="#29C7E8",
        primary_material="brushed_metal",
        secondary_material="polished_metal",
        surface_shading="matte_composite",
        corner_treatment="chamfer_tech",
        corner_radius=2.0,
        chamfer_size=22.0,
        border_outer_width=3.5,
        border_inner_width=1.5,
        stroke_outline=2.8,
        motif_language="tactical_ticks",
        light_direction_deg=300.0,
        light_intensity=0.80,
        shadow_intensity=0.50,
        bevel_depth=4.0,
        icon_angle_deg=45.0,
        padding_ratio=0.08,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Rajdhani", "Inter", "JetBrains Mono"),
    ),
    "cyberpunk_neon": GameTheme(
        id="cyberpunk_neon",
        name="Cyberpunk Neon",
        description="Dark carbon-glass panels, asymmetric cyber-notched corners, electric magenta/cyan edge rails, and crisp circuit traces.",
        bg_deep="#090612",
        surface_dark="#120E21",
        surface_mid="#1D1636",
        surface_light="#2A204D",
        primary_metal="#F038A8",
        secondary_metal="#28E5F0",
        accent="#28E5F0",
        accent_glow="#FF5CC8",
        text_primary="#F5EEFF",
        text_muted="#9D92BD",
        danger="#FF2E63",
        success="#2CE8A2",
        warning="#FFE033",
        mana="#28E5F0",
        primary_material="neon",
        secondary_material="glass",
        surface_shading="dark_glass",
        corner_treatment="cyber_cut",
        corner_radius=2.0,
        chamfer_size=24.0,
        border_outer_width=3.5,
        border_inner_width=1.5,
        stroke_outline=2.8,
        motif_language="neon_circuits",
        light_direction_deg=315.0,
        light_intensity=0.90,
        shadow_intensity=0.65,
        bevel_depth=4.0,
        icon_angle_deg=45.0,
        padding_ratio=0.08,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Orbitron", "Space Grotesk", "JetBrains Mono"),
    ),
    "stylized_mobile_rpg": GameTheme(
        id="stylized_mobile_rpg",
        name="Stylized Colorful Mobile RPG",
        description="Chunky tactile rounded silhouettes, rich painted wood and warm gold trim, vibrant readable colors, and strong outer outlines for small mobile screens.",
        bg_deep="#1A132B",
        surface_dark="#2B2142",
        surface_mid="#3E305E",
        surface_light="#54427D",
        primary_metal="#F5B83D",
        secondary_metal="#B8743B",
        accent="#45D178",
        accent_glow="#FFE169",
        text_primary="#FFFDF7",
        text_muted="#C8BCE0",
        danger="#F04658",
        success="#45D178",
        warning="#FFB72B",
        mana="#3FA9FF",
        primary_material="gold",
        secondary_material="wood",
        surface_shading="painted_wood",
        corner_treatment="rounded_chunky",
        corner_radius=22.0,
        chamfer_size=0.0,
        border_outer_width=6.0,
        border_inner_width=2.5,
        stroke_outline=4.5,
        motif_language="gem_studs",
        light_direction_deg=315.0,
        light_intensity=0.95,
        shadow_intensity=0.45,
        bevel_depth=7.5,
        icon_angle_deg=45.0,
        padding_ratio=0.10,
        component_scale=1.05,
        min_text_contrast=6.0,
        typography=ThemeTypography("Fredoka", "Nunito", "Fredoka"),
    ),
    "clean_modern_strategy": GameTheme(
        id="clean_modern_strategy",
        name="Clean Modern Strategy",
        description="Architectural slate surfaces, crisp hairline brass dividers, disciplined low-clutter geometry, and high information density.",
        bg_deep="#12161C",
        surface_dark="#1B212A",
        surface_mid="#252D38",
        surface_light="#323C4A",
        primary_metal="#C9A86A",
        secondary_metal="#7A8799",
        accent="#4B9CE2",
        accent_glow="#8AC2F5",
        text_primary="#EFF3F7",
        text_muted="#9AA6B5",
        danger="#D94A4A",
        success="#42B874",
        warning="#E0A538",
        mana="#4B9CE2",
        primary_material="brushed_metal",
        secondary_material="stone",
        surface_shading="clean_slate",
        corner_treatment="clean_radius",
        corner_radius=6.0,
        chamfer_size=8.0,
        border_outer_width=3.0,
        border_inner_width=1.2,
        stroke_outline=2.4,
        motif_language="minimal_bars",
        light_direction_deg=315.0,
        light_intensity=0.72,
        shadow_intensity=0.40,
        bevel_depth=3.0,
        icon_angle_deg=45.0,
        padding_ratio=0.08,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("Montserrat", "Inter", "IBM Plex Mono"),
    ),
    "medieval_leather_iron": GameTheme(
        id="medieval_leather_iron",
        name="Medieval Leather & Iron",
        description="Hammered forged iron bands, stitched saddle leather inlays, riveted corner plates, and warm hearth-lit specular edges.",
        bg_deep="#120E0B",
        surface_dark="#261A13",
        surface_mid="#3A281D",
        surface_light="#4F3829",
        primary_metal="#8A8E96",
        secondary_metal="#B87A3E",
        accent="#D97A2B",
        accent_glow="#F5C06B",
        text_primary="#F5EBDC",
        text_muted="#B5A391",
        danger="#B82C2C",
        success="#4C9A48",
        warning="#D98B26",
        mana="#3B79B8",
        primary_material="silver",
        secondary_material="leather",
        surface_shading="stitched_leather",
        corner_treatment="riveted_iron",
        corner_radius=6.0,
        chamfer_size=12.0,
        border_outer_width=5.5,
        border_inner_width=2.0,
        stroke_outline=3.5,
        motif_language="iron_rivets",
        light_direction_deg=315.0,
        light_intensity=0.82,
        shadow_intensity=0.58,
        bevel_depth=5.5,
        icon_angle_deg=45.0,
        padding_ratio=0.09,
        component_scale=1.0,
        min_text_contrast=7.0,
        typography=ThemeTypography("IM Fell English", "Source Serif 4", "Cinzel"),
    ),
}


def get_theme(theme_id: str) -> GameTheme:
    key = theme_id.strip().lower()
    if key not in BUILTIN_THEMES:
        raise KeyError(f"Unknown theme '{theme_id}'. Available: {', '.join(BUILTIN_THEMES.keys())}")
    return BUILTIN_THEMES[key]


def list_themes() -> list[dict[str, Any]]:
    return [
        {
            "id": t.id,
            "name": t.name,
            "corner_treatment": t.corner_treatment,
            "motif_language": t.motif_language,
            "primary_material": t.primary_material,
            "accessibility": t.accessibility_report(),
        }
        for t in BUILTIN_THEMES.values()
    ]


def load_theme_json(path: str | Path) -> GameTheme:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    raw.pop("accessibility", None)
    rarity = RarityPalette(**raw.pop("rarity", {}))
    typo = ThemeTypography(**raw.pop("typography", {}))
    return GameTheme(rarity=rarity, typography=typo, **raw)
