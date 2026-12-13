# RAZ Art Production Engine V2 — CLI Reference

Entry point: `engines/vector_studio_v2/raz_art.py`

```bash
# Check V2 environment, V1 stable presence, Ghostscript, rsvg-convert, FFmpeg, VectorCraft & EffectCraft
python3 raz_art.py doctor

# Output machine-readable capability JSON
python3 raz_art.py capabilities

# List all 6 production profiles (A-F)
python3 raz_art.py list-profiles

# List all 15 material appearance presets and locked palettes with WCAG contrast reports
python3 raz_art.py list-presets

# Generate seamless procedural stone texture set (albedo, height, Sobel normal, roughness, packed ORM)
python3 raz_art.py build-texture --name dungeon_stone --size 512 --cells 6 --seed 42

# Run automated visual quality gates on any PNG preview
python3 raz_art.py validate --preview output_benchmarks/png/01_emerald_gold_art_deco.png

# Run the complete 12-asset V2 artistic benchmark suite + contact sheet + Unity export
python3 raz_art.py benchmark
```

Stable V1 CLI (`engines/vector_studio_v1/raz_vector.py`) remains completely preserved and unmodified.
