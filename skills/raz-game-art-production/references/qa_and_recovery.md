# QA, Steam Deck Performance & Recovery

## Visual Acceptance Gate (Mandatory)
Never ship assets based on automated checks alone. Always inspect:
- Native resolution (256px) AND gameplay sizes (`128`, `64`, `48`, `32` px)
- Dark, light, and colored game backdrops (verify zero black alpha fringes and crisp edge silhouettes)
- Separated bar layers & 9-slice corners (verify center panels scale cleanly without warping corner finials)
- Zero baked text inside buttons, tabs, badges, or frames

## Steam Deck Optimization
- Uses system `rsvg-convert` + `pycairo` with zero GPU/ML dependencies and minimal RAM footprint.
- `export_multi_resolution_sprite` rasterizes once at supersampled resolution (`2x`) and performs stepped Cairo halving down to `32px`, keeping 64-asset full packs well under 2 minutes.

## Rollback & Baseline Verification
- Verify Stable V1 stock tests: `python3 -m unittest discover -s engines/vector_studio_v1/tests -v`
- Verify V2 read-only baseline: `engine.v2_bridge.verify_v2_baseline("engines/game_art_studio/docs/v2_integration_baseline.json")`
- Because `RAZ_Game_Art_Studio` never edits V1 or V2, removing `engines/game_art_studio` cleanly rolls back the entire game engine.
