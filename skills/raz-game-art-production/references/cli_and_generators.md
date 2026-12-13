# RAZ Game Art Studio — CLI & Generator Reference

## CLI Commands (`raz_game_art.py`)
- `doctor [--save-baseline]` — Verify V2 bridge hashes, `rsvg-convert`, Unity 6 editors, and generator counts.
- `capabilities` — Output machine-readable JSON of all rendering, generator, theme, and Unity capabilities.
- `list-themes` — List all built-in design-system themes with corner treatments, motif languages, and WCAG contrast.
- `list-profiles` — List all 5 V1.1 artistic rendering profiles (`stylized_casual`, `premium_painted`, `gothic_premium`, `tactical_precision`, `anime_fantasy`).
- `list-generators` — List all item, ability, shop, bar, and UI component generator keys.
- `build-item --item <type> --theme <id> [--profile <p>] [--outline-mode <m>] [--outline-scale <s>] --rarity <tier> --out <dir>` — Multi-res (`256..32`) item sprite.
- `build-icon --kind <item|ability|shop> --subject <name> [--profile <p>] [--outline-mode <m>] --out <dir>` — Single multi-res icon.
- `build-icon-pack --kind <item|ability> --subjects a,b,c [--profile <p>] --out <dir>` — Batch multi-res icon pack.
- `build-shop-pack --theme <id> [--profile <p>] --out <dir>` — Batch shop & currency pack.
- `build-bar --bar-type <health|mana|boss_health|...> --orientation <horizontal|vertical|circular> [--profile <p>] --out <dir>` — Export all separated modular HUD bar layers.
- `build-button --component <primary_button|tab|...> --theme <id> [--profile <p>] --out <dir>` — Export all 6 interaction states.
- `build-ui-kit --theme <id> [--profile <p>] --out <dir>` — Export coordinated UI kit sprites + 9-slice metadata.
- `build-theme --theme <id> --out <dir>` — Export JSON design tokens + Unity UI Toolkit `.uss`.
- `build-atlas --src <dir> --out-png <file> --out-json <file>` — Pack POT atlas with padding & extrusion.
- `export-unity --src <dir> --theme <id> --out <dir>` — Generate Unity 6 import folder (`Sprites/`, `UI/`, `Editor/RazGameArtImporter.cs`, `Runtime/RazModularBarController.cs`, `unity_game_art_manifest.json`).
- `validate --target <file_or_dir>` — Run automated alpha/padding/contrast/9-slice QA.
- `preview --src <dir> --out <png>` — Generate multi-background & gameplay-size contact sheet.
- `benchmark --stage <samples|full> --theme <id> --out <dir>` — Run 14-sample Stage 1 or 64-asset Stage 2 Dark Fantasy RPG benchmark (V1.0 baseline).
- `benchmark-v1-1 --theme <id> --v1-baseline <dir> --out <dir>` — Run the 12-asset V1.1 Artistic Upgrade benchmark and generate side-by-side comparison sheets & 5-profile independence matrix.

## Python API Quick Reference
- `engine.rendering_profiles.get_profile(profile, outline_mode=..., outline_scale=..., surface_wear=..., engraving_density=..., ao_strength=..., specular_strength=..., painterly_glaze=...)`
- `generators.items.build_item_icon(item_type, theme, material=..., accent=..., rarity=..., include_plate=False, profile="stylized_casual")`
- `generators.abilities.build_ability_icon(ability_type, theme, include_plate=False, profile="stylized_casual")` (+ `build_cooldown_overlay`, `build_locked_overlay`)
- `generators.shop.build_shop_icon(shop_type, theme, profile="stylized_casual")`
- `generators.bars.build_modular_bar(bar_type, theme, orientation="horizontal", profile="stylized_casual")`
- `generators.ui_components.build_ui_component(component_type, theme, state="normal", rarity="common", slot_silhouette=None, profile="stylized_casual")`
- `engine.renderer.render_scene_sprite(scene, out_png, RenderConfig(..., raster_grain=0.0))` / `export_multi_resolution_sprite(..., raster_grain=0.0)`
