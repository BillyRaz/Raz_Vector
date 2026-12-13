"""Advanced Color & Contrast System for RAZ Vector Studio V2.

Provides RGB, HSV, HSL, WCAG 2.1 perceptual contrast measurement, color harmony
generation (analogous, complementary, triadic, split-complementary), warm/cool
lighting shifts, highlight/midtone/shadow derivation, accessible UI contrast
validation, and lockable reusable PalettePreset definitions.
"""

from __future__ import annotations

import colorsys
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from core.color import Color, mix_hex


def _clamp01(v: float) -> float:
    return max(0.0, min(1.0, float(v)))


def hex_to_hsv(hex_color: str) -> tuple[float, float, float]:
    c = Color.from_hex(hex_color)
    h, s, v = colorsys.rgb_to_hsv(c.r, c.g, c.b)
    return (h * 360.0, s, v)


def hsv_to_hex(h_deg: float, s: float, v: float) -> str:
    r, g, b = colorsys.hsv_to_rgb((h_deg % 360.0) / 360.0, _clamp01(s), _clamp01(v))
    return Color(r, g, b, 1.0).to_hex()


def hex_to_hsl(hex_color: str) -> tuple[float, float, float]:
    c = Color.from_hex(hex_color)
    h, l, s = colorsys.rgb_to_hls(c.r, c.g, c.b)
    return (h * 360.0, s, l)


def hsl_to_hex(h_deg: float, s: float, l: float) -> str:
    return Color.from_hsl(h_deg, _clamp01(s), _clamp01(l)).to_hex()


def adjust_hsl(hex_color: str, *, dh: float = 0.0, ds: float = 0.0, dl: float = 0.0) -> str:
    h, s, l = hex_to_hsl(hex_color)
    return hsl_to_hex(h + dh, _clamp01(s + ds), _clamp01(l + dl))


def relative_luminance(hex_color: str) -> float:
    """WCAG 2.1 relative luminance (0.0 black .. 1.0 white)."""
    c = Color.from_hex(hex_color)

    def _lin(ch: float) -> float:
        return ch / 12.92 if ch <= 0.04045 else ((ch + 0.055) / 1.055) ** 2.4

    return 0.2126 * _lin(c.r) + 0.7152 * _lin(c.g) + 0.0722 * _lin(c.b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """WCAG 2.1 contrast ratio in [1.0, 21.0]."""
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 3)


def validate_ui_contrast(fg_hex: str, bg_hex: str) -> dict[str, Any]:
    ratio = contrast_ratio(fg_hex, bg_hex)
    return {
        "fg": fg_hex,
        "bg": bg_hex,
        "contrast_ratio": ratio,
        "wcag_aa_large": ratio >= 3.0,
        "wcag_aa_normal": ratio >= 4.5,
        "wcag_aaa_normal": ratio >= 7.0,
    }


def ensure_contrast(fg_hex: str, bg_hex: str, min_ratio: float = 4.5) -> str:
    """Adjust foreground lightness until it meets at least `min_ratio` against `bg_hex`."""
    if contrast_ratio(fg_hex, bg_hex) >= min_ratio:
        return fg_hex
    bg_lum = relative_luminance(bg_hex)
    direction = 1.0 if bg_lum < 0.5 else -1.0
    h, s, l = hex_to_hsl(fg_hex)
    for step in range(1, 25):
        cand = hsl_to_hex(h, s, _clamp01(l + direction * step * 0.04))
        if contrast_ratio(cand, bg_hex) >= min_ratio:
            return cand
    return "#FFFFFF" if direction > 0 else "#111111"


def shift_temperature(hex_color: str, warmth: float = 0.0) -> str:
    """Shift color toward warm amber (+warmth) or cool cyan/indigo (-warmth), warmth in [-1, 1]."""
    w = max(-1.0, min(1.0, float(warmth)))
    if w >= 0:
        return mix_hex(hex_color, "#FFBA66", w * 0.35)
    return mix_hex(hex_color, "#55A8FF", (-w) * 0.35)


def derive_tone_ramp(base_hex: str, *, warm_light: bool = True) -> dict[str, str]:
    """Derive harmonious highlight, light, midtone, shadow, deep_shadow, and rim colors."""
    hi = adjust_hsl(base_hex, dl=0.22, ds=-0.04)
    lt = adjust_hsl(base_hex, dl=0.11)
    sh = adjust_hsl(base_hex, dl=-0.14, ds=0.05)
    deep = adjust_hsl(base_hex, dl=-0.26, ds=0.08)
    if warm_light:
        hi = shift_temperature(hi, 0.35)
        sh = shift_temperature(sh, -0.30)
        deep = shift_temperature(deep, -0.40)
    else:
        hi = shift_temperature(hi, -0.35)
        sh = shift_temperature(sh, 0.25)
    rim = adjust_hsl(hi, dl=0.10, ds=-0.06)
    return {
        "highlight": hi,
        "light": lt,
        "midtone": base_hex,
        "shadow": sh,
        "deep_shadow": deep,
        "rim": rim,
    }


def generate_harmony(base_hex: str, mode: str = "analogous") -> list[str]:
    """Generate color harmonies: analogous, complementary, triadic, split_complementary."""
    h, s, l = hex_to_hsl(base_hex)
    if mode == "complementary":
        offsets = (0.0, 180.0)
    elif mode == "triadic":
        offsets = (0.0, 120.0, 240.0)
    elif mode == "split_complementary":
        offsets = (0.0, 150.0, 210.0)
    else:  # analogous
        offsets = (-28.0, 0.0, 28.0)
    return [hsl_to_hex(h + dh, s, l) for dh in offsets]


@dataclass
class PalettePreset:
    name: str
    background: str
    surface: str
    primary: str
    secondary: str
    accent: str
    text: str
    locked: bool = True
    tags: list[str] = field(default_factory=list)

    def contrast_report(self) -> dict[str, Any]:
        return {
            "primary_on_bg": validate_ui_contrast(self.primary, self.background),
            "text_on_bg": validate_ui_contrast(self.text, self.background),
            "accent_on_surface": validate_ui_contrast(self.accent, self.surface),
        }

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return p


BUILTIN_STYLE_PALETTES: dict[str, PalettePreset] = {
    "emerald_gold_luxury": PalettePreset(
        name="emerald_gold_luxury",
        background="#0B1F19",
        surface="#133329",
        primary="#E2C074",
        secondary="#1F6352",
        accent="#FFF0C2",
        text="#F7F2E4",
        tags=["art_deco", "luxury", "packaging"],
    ),
    "dark_fantasy_rpg": PalettePreset(
        name="dark_fantasy_rpg",
        background="#110E17",
        surface="#1E1828",
        primary="#C89B4F",
        secondary="#6B253A",
        accent="#5CC8FF",
        text="#EFE7D6",
        tags=["rpg", "game_ui", "fantasy"],
    ),
    "scifi_cyan_hud": PalettePreset(
        name="scifi_cyan_hud",
        background="#07101C",
        surface="#0E2036",
        primary="#33E1FF",
        secondary="#1976A8",
        accent="#FF9E3D",
        text="#E5F7FF",
        tags=["scifi", "hud", "game_ui"],
    ),
    "botanical_editorial": PalettePreset(
        name="botanical_editorial",
        background="#FAF5EB",
        surface="#F0E7D5",
        primary="#2A5440",
        secondary="#C96472",
        accent="#D1A145",
        text="#1E2822",
        tags=["botanical", "packaging", "editorial"],
    ),
    "corporate_cobalt": PalettePreset(
        name="corporate_cobalt",
        background="#0A162B",
        surface="#12274A",
        primary="#3B82F6",
        secondary="#06B6D4",
        accent="#F59E0B",
        text="#F1F5F9",
        tags=["corporate", "abstract", "presentation"],
    ),
}
