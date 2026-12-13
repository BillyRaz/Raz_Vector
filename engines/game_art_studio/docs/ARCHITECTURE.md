# RAZ Game Art Studio — Architecture & Rollback Guide

## 1. Versioned V2 Integration (`engine/v2_bridge.py`)

`RAZ_Game_Art_Studio` consumes `engines/vector_studio_v2` read-only through `engine/v2_bridge.py` (`V2_INTEGRATION_CONTRACT_VERSION = "1.0.0"`).

- **Consumed V2 APIs:** `Scene`, `Group`, `Style`, `PathCmd`, `Transform`, `LinearGradientDef`, `RadialGradientDef`, `GradientStop`, `linear_from_angle`, `LightingRig`, `MATERIAL_PRESETS`, `derive_tone_ramp`, `contrast_ratio`, `mix_hex`, `export_svg`.
- **Baseline Integrity:** `python3 raz_game_art.py doctor --save-baseline` records SHA-256 hashes of all 12 consumed V2 modules into `docs/v2_integration_baseline.json`.
- **Isolation Guarantee:** Zero files in Stable V1 (`engines/vector_studio_v1`), its checkpoint (`engines/vector_studio_v1`), or V2 are modified during game art production.

## 2. Game Rendering Pipeline (`engine/renderer.py`)

1. Generator constructs a transparent canonical V2 `Scene` (typically `512×512` for icons, custom aspect for bars/UI).
2. `rsvg-convert` rasterizes at `2×` or `4×` target resolution (`supersample`).
3. Cairo performs multi-step halving downsampling (`FILTER_BEST`) to `256`, `128`, `64`, `48`, and `32` px.
4. Alpha-aware controlled unsharp pass enhances silhouette crispness without ringing halos.
5. Non-premultiplied RGBA PNG edge color dilation bleeds adjacent opaque RGB into transparent neighbors (`alpha=0`) for fringe-free Unity GPU bilinear filtering and mipmaps.

## 3. Rollback & Recovery Procedure

1. **Verify Stable V1 is untouched:**
   ```bash
   python3 -m unittest discover -s engines/vector_studio_v1/tests -v
   ```
2. **Verify V2 integration baseline:**
   ```bash
   python3 -c "import sys; sys.path.insert(0, 'engines/game_art_studio'); from engine.v2_bridge import verify_v2_baseline; print(verify_v2_baseline('engines/game_art_studio/docs/v2_integration_baseline.json'))"
   ```
3. **Full Rollback of Game Art Studio:** Because `RAZ_Game_Art_Studio` is completely isolated from V1 and V2, rolling back simply requires removing `engines/game_art_studio` and the `raz-game-art-production` skill symlinks without affecting any commercial stock production pipeline.
