# CLI Reference & Production Workflows

## V2 Experimental CLI (`engines/vector_studio_v2/raz_art.py`)
```bash
python3 raz_art.py doctor
python3 raz_art.py capabilities
python3 raz_art.py list-profiles
python3 raz_art.py list-presets
python3 raz_art.py build-texture --name stone_wall --size 512 --cells 6 --seed 42
python3 raz_art.py validate --preview output_benchmarks/png/05_scifi_game_hud.png --expect-padding
python3 raz_art.py benchmark
```

## V1 Stable CLI (`engines/vector_studio_v1/raz_vector.py`)
```bash
python3 raz_vector.py doctor
python3 raz_vector.py collections
python3 raz_vector.py generate --collection abstract --preset waves --width 4000 --height 3000 --seed 101
python3 raz_vector.py validate --all
python3 raz_vector.py animate --recipe arcane_circle --duration 3.0 --fps 30
```

## Stock Pure Vector Workflow (Profile A)
1. Build canonical `Scene` using pure vector paths (no `<image>` nodes, outline any typography via `geometry/typography.py`).
2. Export SVG + EPS Level 2 and run `core.validator.validate_design_bundle`.
3. Keep `illustrator_compatibility` and `marketplace_technical_compliance` honestly marked `unverified`, and track Shutterstock procedural eligibility separately in `RAZ_Publisher`.

## Motion Graphics Workflow (Profile F)
- Default backend: Python + Cairo + FFmpeg (`core/animator.py` & `core/textures_vfx.py` easing curves).
- Optional experimental backend: EffectCraft (`core/effectcraft_bridge.py`, persistent binary `runtime/bin/effectcraft-cli`).
