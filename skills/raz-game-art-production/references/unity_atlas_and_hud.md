# Unity 6 Integration, Atlases & Modular HUD Reference

## Headless Unity Export Structure
Running `export-unity` or `benchmark --stage full` writes a self-contained folder:
- `Sprites/` — Transparent, edge-dilated RGBA PNGs organized by category
- `Atlases/` — Power-of-two packed atlas PNGs + bottom-left Unity slicing JSON metadata
- `UI/raz_theme_tokens.json` & `UI/raz_theme.uss` — Design tokens and UI Toolkit stylesheet
- `Editor/RazGameArtImporter.cs` — Unity 6000.3+ / 6000.6+ `TextureImporter` script configuring Sprite mode, PPU, pivot, 9-slice `spriteBorder`, sRGB/linear masks, mipmaps, and Desktop (`Standalone`) + Mobile (`Android` ASTC 6x6) platform compression profiles
- `Runtime/RazModularBarController.cs` — Runtime uGUI controller for Horizontal, Vertical, and Radial360 bar fills + smooth delayed-damage drain without stretching decorative end caps
- `unity_game_art_manifest.json` — Machine-readable import manifest

## Usage in Unity 6
1. Copy the exported folder into `Assets/RAZ_Game_Art/` of a **test** or explicitly authorized Unity project.
2. Run **Tools → RAZ Game Art Studio → Apply Game Art Manifest** (or invoke `RazGameArtStudio.Editor.RazGameArtImporter.ApplyManifestBatch` in batchmode).
3. Attach `RazModularBarController` to a HUD bar GameObject and wire `fillImage`, `delayedDamageImage`, and `glowOverlayImage` while keeping `left_cap` and `right_cap` anchored to the bar ends.
