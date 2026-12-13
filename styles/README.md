# Style System

The style system is not centralised here on purpose. Palettes, presets and rendering
profiles live **inside each engine**, next to the code that consumes them, so there is
exactly one source of truth. This directory documents the map so you do not create a
duplicate copy that drifts.

## Where style actually lives

| Layer | Location | What it controls |
|---|---|---|
| V1 palettes (10) | `engines/vector_studio_v1/palettes/palettes.py` | background/surface/primary/accent/highlight + derived ramp |
| V1 presets (90) | `engines/vector_studio_v1/collections/<collection>/designs.py` → `PRESETS` | composition builder, default palette, default canvas, description |
| V2 locked palettes (5) | `engines/vector_studio_v2/core/color_system.py` → `BUILTIN_STYLE_PALETTES` | curated stock-grade palettes with contrast validation |
| V2 materials (15) | `engines/vector_studio_v2/core/materials.py` | surface appearance: metal, ceramic, enamel, leather, stone, neon, holographic … |
| V2 profiles (6) | `engines/vector_studio_v2/core/profiles.py` | export contract per output family (A–F) |
| Game themes (8) | `engines/game_art_studio/engine/themes.py` | colour ramp, rarity colours, light direction, interaction states |
| Game rendering profiles (5) | `engines/game_art_studio/engine/rendering_profiles.py` | artistic sophistication, linework, AO, engraving, wear, glaze |

## The separation rule that matters

**Theme ≠ rendering profile.** In Game Art Studio a theme decides *what palette* and a
profile decides *how sophisticated*. They compose. That is what lets `cyberpunk_neon`
render as `gothic_premium` (ornate tech) without forking either system.

In Vector Studio, **palette ≠ collection**. A collection is a composition family; the
palette is a parameter. Never encode colour into a builder's geometry.

## V1 palette inventory

`corporate_blue`, `luxury_black_gold`, `emerald_cream`, `cyberpunk_neon`,
`pastel_minimal`, `earth_tones`, `monochrome`, `warm_sunset`, `ocean_blue`,
`dark_fantasy`

## V2 palette inventory

`emerald_gold_luxury`, `dark_fantasy_rpg`, `scifi_cyan_hud`, `botanical_editorial`,
`corporate_cobalt`

## Adding a style

1. Put the values in the owning engine's module (never here).
2. Register it so the CLI can list it.
3. Add a reference entry in the matching `skills/*/references/*.md`.
4. Regenerate one sample and inspect it: a palette that looks good as hex often fails
   as a composition.

See `ART_PRODUCTION_GUIDE.md` §2 for how to choose between them.
