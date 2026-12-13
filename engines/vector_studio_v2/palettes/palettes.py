"""10 curated artistic palettes with semantic roles for commercial vector design."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    name: str
    display_name: str
    background: str
    surface: str
    primary: str
    secondary: str
    accent: str
    highlight: str
    ink: str
    muted: str
    ramp: tuple[str, ...]


PALETTES: dict[str, Palette] = {
    "corporate_blue": Palette(
        name="corporate_blue",
        display_name="Corporate Blue",
        background="#F4F7FB",
        surface="#FFFFFF",
        primary="#0F2D52",
        secondary="#1E5AA8",
        accent="#24A19C",
        highlight="#5CC8FF",
        ink="#0A1B33",
        muted="#8EA3BE",
        ramp=("#0A1B33", "#0F2D52", "#1E5AA8", "#2B7CD3", "#24A19C", "#5CC8FF", "#DCE7F5"),
    ),
    "luxury_black_gold": Palette(
        name="luxury_black_gold",
        display_name="Luxury Black & Gold",
        background="#0C0D10",
        surface="#16181F",
        primary="#C9A24B",
        secondary="#8C6A2A",
        accent="#E6C775",
        highlight="#FFF0C2",
        ink="#F5E6C4",
        muted="#4A4234",
        ramp=("#0C0D10", "#1A1B22", "#4A3C22", "#8C6A2A", "#C9A24B", "#E6C775", "#FFF0C2"),
    ),
    "emerald_cream": Palette(
        name="emerald_cream",
        display_name="Emerald & Cream",
        background="#0B2A24",
        surface="#123C34",
        primary="#1F6E5C",
        secondary="#C59B5F",
        accent="#E8C98A",
        highlight="#F7F1E1",
        ink="#F7F1E1",
        muted="#3A6359",
        ramp=("#071E1A", "#0B2A24", "#123C34", "#1F6E5C", "#C59B5F", "#E8C98A", "#F7F1E1"),
    ),
    "cyberpunk_neon": Palette(
        name="cyberpunk_neon",
        display_name="Cyberpunk Neon",
        background="#070B18",
        surface="#0E1730",
        primary="#00E5FF",
        secondary="#7B2CBF",
        accent="#FF2A85",
        highlight="#B8FFF9",
        ink="#E6F4FF",
        muted="#243B6B",
        ramp=("#070B18", "#0E1730", "#1B2A52", "#7B2CBF", "#00B4D8", "#00E5FF", "#FF2A85"),
    ),
    "pastel_minimal": Palette(
        name="pastel_minimal",
        display_name="Pastel Minimal",
        background="#FAF7F2",
        surface="#FFFFFF",
        primary="#4A6B82",
        secondary="#D99B8C",
        accent="#8EB8A5",
        highlight="#F2D7B6",
        ink="#2C3A47",
        muted="#C9C2B8",
        ramp=("#2C3A47", "#4A6B82", "#8EB8A5", "#D99B8C", "#F2D7B6", "#EDE6DC", "#FAF7F2"),
    ),
    "earth_tones": Palette(
        name="earth_tones",
        display_name="Earth Tones",
        background="#F3ECE2",
        surface="#FAF6F0",
        primary="#6C4A33",
        secondary="#B86B43",
        accent="#4D6B53",
        highlight="#DDA15E",
        ink="#2F241D",
        muted="#B7A694",
        ramp=("#2F241D", "#6C4A33", "#B86B43", "#DDA15E", "#4D6B53", "#CBBBA7", "#F3ECE2"),
    ),
    "monochrome": Palette(
        name="monochrome",
        display_name="Monochrome",
        background="#111215",
        surface="#1E2026",
        primary="#E8EAEE",
        secondary="#8D939E",
        accent="#FFFFFF",
        highlight="#C5CAD3",
        ink="#F5F7FA",
        muted="#454A54",
        ramp=("#111215", "#24272E", "#454A54", "#6B7280", "#9CA3AF", "#D1D5DB", "#F9FAFB"),
    ),
    "warm_sunset": Palette(
        name="warm_sunset",
        display_name="Warm Sunset",
        background="#1D1128",
        surface="#331832",
        primary="#C83E4D",
        secondary="#F17105",
        accent="#F7B32B",
        highlight="#FFE5B4",
        ink="#FFF3E6",
        muted="#633252",
        ramp=("#1D1128", "#3B1C3A", "#7A284B", "#C83E4D", "#F17105", "#F7B32B", "#FFE5B4"),
    ),
    "ocean_blue": Palette(
        name="ocean_blue",
        display_name="Ocean Blue",
        background="#041221",
        surface="#09233D",
        primary="#0F4C75",
        secondary="#1B7FA3",
        accent="#2CC5C0",
        highlight="#A8F0E8",
        ink="#E6FAFC",
        muted="#174463",
        ramp=("#041221", "#082038", "#0D3759", "#135882", "#1B82A6", "#2CC5C0", "#7FE3DC", "#C8F7F2"),
    ),
    "dark_fantasy": Palette(
        name="dark_fantasy",
        display_name="Dark Fantasy",
        background="#0A0914",
        surface="#151329",
        primary="#D4A64A",
        secondary="#6B46C1",
        accent="#38BDF8",
        highlight="#FBE7A1",
        ink="#F3EBD8",
        muted="#332E59",
        ramp=("#0A0914", "#151329", "#2A244D", "#6B46C1", "#9D7B36", "#D4A64A", "#FBE7A1"),
    ),
}


def get_palette(name: str) -> Palette:
    key = name.strip().lower()
    if key not in PALETTES:
        available = ", ".join(sorted(PALETTES.keys()))
        raise KeyError(f"Unknown palette {name!r}. Available: {available}")
    return PALETTES[key]


def list_palettes() -> list[Palette]:
    return [PALETTES[k] for k in sorted(PALETTES.keys())]
