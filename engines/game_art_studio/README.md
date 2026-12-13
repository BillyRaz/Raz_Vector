# RAZ Game Art Studio

Dedicated procedural game art production engine built on **RAZ Vector Studio V2** via a versioned, zero-duplication integration bridge (`engine/v2_bridge.py`).

## Core Capabilities

- **Game Rendering (`engine/renderer.py`)**: 2×/4× supersampled SVG→PNG rendering, stepped high-quality downsampling, controlled edge sharpening, transparent alpha-safe output, and RGB edge dilation for Unity texture atlas safety.
- **7 Complete Design-System Themes (`engine/themes.py`)**: `dark_fantasy_gothic`, `high_fantasy_gold`, `scifi_tactical`, `cyberpunk_neon`, `stylized_mobile_rpg`, `clean_modern_strategy`, `medieval_leather_iron`.
- **Procedural Item Icons (`generators/items.py`)**: 25 item subjects across all 14 RPG categories with material/rarity/orientation customization.
- **Ability Icons (`generators/abilities.py`)**: 18 combat & magic archetypes + separate cooldown & locked overlays.
- **Shop & Economy Art (`generators/shop.py`)**: 15 tiered shop/currency/reward generators with composition & quantity scaling.
- **Modular HUD Bars (`generators/bars.py`)**: 10 bar types in horizontal, vertical, and circular variants with separated track/fill/mask/caps/frame/damage/segments/ornament/glow layers.
- **UI Component System (`generators/ui_components.py`)**: 27 UI controls/panels/slots/icons with 6 interaction states, 9-slice borders, and zero baked text.
- **Sprite Atlas & Unity 6 Integration (`engine/atlas.py`, `engine/unity_export.py`)**: POT atlas packing, Unity `TextureImporter` C# script, `RazModularBarController.cs`, and UI Toolkit `.uss` themes.

## Quickstart

```bash
python3 raz_game_art.py doctor --save-baseline
python3 raz_game_art.py list-themes
python3 raz_game_art.py benchmark --stage samples --out output_benchmark_64
python3 raz_game_art.py benchmark --stage full --out output_benchmark_64
```
