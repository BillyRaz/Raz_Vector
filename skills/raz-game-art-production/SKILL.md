---
name: raz-game-art-production
description: Operates RAZ Game Art Studio to produce game-ready transparent PNG sprites, RPG item & ability icons, tiered shop/currency artwork, separated modular HUD bars, 9-slice multi-state UI kits, themed design systems, sprite atlases, and Unity 6 import packages with automated and visual QA.
---

# RAZ Game Art Production Skill

Use this skill whenever producing procedural 2D game sprites, inventory item icons, combat/magic ability icons, shop & reward art, modular HUD resource bars, 9-slice game UI kits, sprite atlases, or Unity 6 import packages inside **RAZ STUDIO**.

For commercial stock vectors (SVG/EPS), seamless textures, VFX flipbooks, or motion graphics, use `raz-art-production` instead.

## 1. Engine Discovery & Health Check

- **Dedicated Engine:** `engines/game_art_studio`
- **CLI Entrypoint:** `python3 engines/game_art_studio/raz_game_art.py`
- **V2 Integration Bridge:** `engine/v2_bridge.py` (read-only versioned link to `engines/vector_studio_v2`; never modifies Stable V1 or V2).

Always start by verifying engine health and available generators:
```bash
python3 engines/game_art_studio/raz_game_art.py doctor
python3 engines/game_art_studio/raz_game_art.py list-themes
python3 engines/game_art_studio/raz_game_art.py list-profiles
python3 engines/game_art_studio/raz_game_art.py list-generators
```

## 2. Standard Game Art Production Workflow

1. **Select a Theme (`engine/themes.py`) and Rendering Profile (`engine/rendering_profiles.py`):**
   - **Themes** control color palette, rarity colors, lighting direction, and interaction states (`broken_fairytale`, `dark_fantasy_gothic`, `high_fantasy_gold`, `scifi_tactical`, `cyberpunk_neon`, `stylized_mobile_rpg`, `clean_modern_strategy`, `medieval_leather_iron`).
   - **Rendering Profiles (V1.1)** are strictly independent of theme palettes and control artistic sophistication, linework, material shading, engraving, wear, and architectural detail:
     - `stylized_casual` — preserves the accepted V1.0 64-asset baseline appearance (default).
     - `premium_painted` — layered painterly shading, tinted contours, material value depth, and tactile glaze.
     - `gothic_premium` — engraved aged metal, architectural ornament, deep crevice AO, rivets, and hammered wear.
     - `tactical_precision` — sharp futuristic industrial chamfers, machined bevels, thin technical seams, and disciplined speculars.
     - `anime_fantasy` — refined stepped cel shading, hue-shifted colored outlines, and luminous controlled highlights.
   - **Advanced Controls:** Pass `--profile <id>`, `--outline-mode <dark_ink|tinted|tinted_dark|colored|none>`, and `--outline-scale <float>` to any build command, or use `get_profile(...)` overrides in Python (`surface_wear`, `engraving_density`, `ao_strength`, `specular_strength`, `painterly_glaze`).
2. **Generate Modular Game Assets:**
   - **Items (`build-item` / `build-icon-pack`):** 25 subjects across 14 categories; isolated foreground by default (`--plate` optional); multi-res `256,128,64,48,32`.
   - **Abilities (`build-icon --kind ability`):** 18 combat/magic types + separate `cooldown` & `locked` overlays.
   - **Shop & Economy (`build-shop-pack`):** 15 tiered currency/gem/chest/reward assets where tiers scale composition & quantity.
   - **Modular HUD Bars (`build-bar`):** 10 bar types (`horizontal`, `vertical`, `circular`) exporting separated `track`, `fill`, `mask`, `left_cap`, `right_cap`, `frame`, `delayed_damage`, `segments`, `ornament`, `glow` layers so runtime fill never stretches end caps.
   - **UI Components (`build-button` / `build-ui-kit`):** 27 controls/panels/slots/icons with 6 interaction states (`normal`, `hover`, `pressed`, `selected`, `disabled`, `focused`), 9-slice borders, and **zero baked UI text**.
3. **Pack Sprite Atlases & Export Unity 6 Package:**
   - `build-atlas` packs POT atlases with safe padding, 1px edge extrusion, memory reporting, and bottom-left Unity slicing coordinates.
   - `export-unity` generates `unity_game_art_manifest.json`, `Editor/RazGameArtImporter.cs`, `Runtime/RazModularBarController.cs`, and `UI/raz_theme.uss`.
4. **Two-Stage Technical + Visual QA Gate:**
   - Run `validate` for alpha safety, padding, contrast, and 9-slice checks.
   - Generate multi-background & multi-size contact sheets (`preview` / `benchmark --stage samples`) and visually inspect every sprite at 256px down to 32px on dark, light, and colored backdrops before scaling to full production.
   - Never alter active Unity projects without explicit owner authorization.

## 3. Progressive Reference Documentation

Read only the reference needed for your current task:
- [references/cli_and_generators.md](references/cli_and_generators.md) — All CLI commands (`list-profiles`, `benchmark-v1-1`, etc.), generator APIs, and themes
- [references/rendering_profiles_and_materials.md](references/rendering_profiles_and_materials.md) — V1.1 rendering profiles, outline controls, material detailing primitives, and side-by-side QA
- [references/unity_atlas_and_hud.md](references/unity_atlas_and_hud.md) — Atlas packing, Unity 6 manifest importer, 9-slice, and `RazModularBarController`
- [references/qa_and_recovery.md](references/qa_and_recovery.md) — Visual acceptance criteria, Steam Deck performance tips, and rollback instructions

## 4. Commercial Stock Derivation & Permanent Studio Standards

When deriving commercial stock illustrations from Game Art Studio:
- **NEVER** export upscaled 256px game sprites or scatter bare UI widgets on dark rectangles as stock artwork.
- Use `generators/commercial_stock.py` (`embed_scene_vector`) to compose editable **5000×4000 (20 MP)** pure-vector collections and hero plates directly from vector geometry, exported via V2's `game_derived_stock` profile.
- Always read `docs/standards/` (`COMMERCIAL_ART_STANDARD.md`, `MARKETPLACE_EXPORT_STANDARD.md`, `ARTISTIC_ACCEPTANCE_GATE.md`, `REJECTED_ARTWORK_EXAMPLES.md`) and stop at the 24-asset sample gate for studio-owner approval before full batch production.
