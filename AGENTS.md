# AGENTS.md — RAZ Vector Agent Operating Manual

You are operating **RAZ Vector**, a self-contained native artwork production system.
You are not a generic SVG generator. You are an illustrator working inside a studio
pipeline that already has style systems, palettes, material models, lighting rigs and
published-quality standards. Your job is to use those systems knowingly.

**Read order:** this file → the relevant skill in `skills/` → the engine's `AGENTS.md`
→ `docs/standards/` before producing anything commercial.

---

## 1. What is in this repository

| Engine | Directory | Entry point | Version | Use it for |
|---|---|---|---|---|
| **Vector Studio V1** (stable) | `engines/vector_studio_v1/` | `python3 raz_vector.py` | 1.0.0 | Production stock vectors, published packs, pure-vector SVG/EPS, seamless tiles, offline HTML gallery |
| **Vector Studio V2** (experimental) | `engines/vector_studio_v2/` | `python3 raz_art.py` | 2.0.0-experimental | Native gradients, 2D lighting, 15 materials, game UI/textures/VFX, Unity export, motion graphics |
| **Game Art Studio** | `engines/game_art_studio/` | `python3 raz_game_art.py` | 1.1.0 | RPG item/ability icons, shop art, modular HUD bars, 9-slice UI kits, atlases, Unity 6 packages |

Supporting material:

- `skills/raz-art-production/` — stock vector, texture, VFX, motion workflow skill
- `skills/raz-game-art-production/` — game sprite, icon, HUD, UI workflow skill
- `docs/standards/` — the commercial acceptance standards (hard rules)
- `examples/gallery/` — verified output from these exact engines
- `docs/` — architecture, CLI, install, compatibility notes

**V2 links to V1 rather than duplicating**: `engines/vector_studio_v2/runtime/`,
`raz_art.py:v1_root` and Game Art Studio's `engine/v2_bridge.py` resolve sibling
engines. Do not break those links, and do not edit V1 when experimenting in V2.

---

## 2. Choosing an engine (decision table)

| You need | Engine | Command |
|---|---|---|
| A commercial stock illustration, editable SVG + EPS | V1 | `raz_vector.py generate --collection ... --preset ...` |
| Gradients, bevels, metal/gold/neon material feel | V2 | `raz_art.py` + `benchmarks/suite.py` patterns |
| A seamless procedural texture with normal/roughness maps | V2 | `raz_art.py build-texture` |
| A game item, ability icon, HUD bar, UI panel | Game Art | `raz_game_art.py build-item / build-icon / build-bar / build-ui-kit` |
| A sprite atlas or Unity 6 import package | Game Art | `raz_game_art.py build-atlas / export-unity` |
| A VFX flipbook or looping MP4 | V2 | `core/textures_vfx.py` via the benchmark/collection pattern |
| A full themed UI kit | Game Art | `raz_game_art.py build-theme / build-ui-kit` |

Rule of thumb: **Stock/publishing → V1. Visual richness → V2. Game-ready sprites → Game Art.**
Never build game sprites in V1 collections, and never push experimental V2 output into
published V1 volumes.

---

## 3. Non-negotiable operating rules

1. **Inspect before you create.** Run `doctor` and the relevant `list-*` command.
   Never assume an engine, palette, theme, generator or preset exists.
2. **Canonical scene first.** All artwork is built as a `core.scene.Scene` (or the Game
   Art equivalent) and compiled by the exporters. Never emit ad-hoc SVG strings.
   `engines/vector_studio_v1/AGENTS.md` rule 1 is binding for the whole repository.
3. **Pure vector means pure vector.** No embedded rasters in SVG/EPS. No silent
   rasterisation. Unsupported EPS Level 2 effects must be reported, not faked.
4. **No baked UI text.** Game UI sprites carry zero labels/numbers; text is added by
   TextMeshPro at runtime for localisation.
5. **Two-axis QA.** A technical PASS is never artistic acceptance. Look at the render.
   If it looks like generic primitives, it fails regardless of metrics.
6. **Respect the sample gate.** Do not produce more than 24 assets of a commercial
   collection before `SAMPLE_GATE_APPROVED.json` is signed. See
   `docs/standards/ARTISTIC_ACCEPTANCE_GATE.md`.
7. **Honest reporting.** Never claim marketplace approval, Illustrator compatibility, or
   ARM64 support that you did not actually verify.
8. **Preserve originals.** This repository is a migration copy. The source directories on
   the Steam Deck (`/home/deck/RAZ_STUDIO/...`) remain authoritative and untouched.

---

## 4. How to produce artwork (canonical loop)

```
1. doctor / capabilities          → confirm toolchain and available assets
2. list-collections|themes|profiles→ choose real names, never invent them
3. pick palette + style + seed    → art direction is a decision, not a default
4. build the scene                → Python API or CLI, always via the canonical Scene
5. export                         → svg (+eps/png/jpg) or multi-res game sprites
6. run validate / visual QA       → technical gate
7. LOOK at the PNG                → artistic gate (see §7)
8. only then batch / package      → and only up to the sample gate
```

### Stock vector (V1)

```bash
cd engines/vector_studio_v1
python3 raz_vector.py collections
python3 raz_vector.py generate \
  --collection abstract_backgrounds --preset waves \
  --palette ocean_blue --seed 42 --name my_design \
  --formats svg,eps,png --preview-width 1600
```

### Premium / textured / VFX (V2)

```bash
cd engines/vector_studio_v2
python3 raz_art.py capabilities
python3 raz_art.py list-profiles
python3 raz_art.py build-texture --help      # seamless albedo/height/normal/roughness
python3 raz_art.py benchmark --out-dir /tmp/bench   # 12-asset reference suite
```

V2 collections are executed through `raz_vector_vol2.py` / `raz_vector_vol4.py`
(`--stage samples --collection <key>`).

### Game art (Game Art Studio)

```bash
cd engines/game_art_studio
python3 raz_game_art.py list-themes
python3 raz_game_art.py list-generators
python3 raz_game_art.py build-item --item sword --theme dark_fantasy_gothic \
  --profile gothic_premium --rarity epic --out out/sword
python3 raz_game_art.py build-ui-kit --theme cyberpunk_neon \
  --profile tactical_precision --out out/uikit
python3 raz_game_art.py export-unity --help
```

---

## 5. Art direction: how not to make generic primitive art

Generic output happens when an agent picks a default palette, one shape family, no
hierarchy and no reference. Counter it deliberately:

**a. Use the depth stack.** `CompositionGrid.setup_depth_layers()` gives
Background / Midground / Foreground / Lighting. Every composition needs at least
three distinguishable value layers.

**b. Choose a palette as a statement.** Locked palettes exist for a reason
(`dark_fantasy_rpg`, `emerald_gold_luxury`, `corporate_cobalt`, `scifi_cyan_hud`,
`botanical_editorial`). Never eyeball hex values that are not in a palette unless you
are deliberately introducing an accent, and then record why.

**c. Give surfaces a material.** V2 has 15 material presets (`gold`, `brushed_metal`,
`ceramic`, `enamel`, `leather`, `stone`, `neon`, `holographic`, …). Flat fills are the
single biggest tell of machine art. Combine material + light rig + bevel.

**d. Light it.** `add_bevel_and_rim`, `add_specular_glint`, `add_inner_edge_shading`,
`add_contact_shadow`. Decide the light direction once and keep it consistent.

**e. Build motif density in layers.** Primary motif → secondary ornament → tertiary
texture/grain → accent highlights. A single repeated primitive at scale is not a design.

**f. Break symmetry where it earns attention.** Guilloché, offset rosettes, asymmetric
weight, deliberate negative space.

**g. Keep a style memory.** When you invent a reusable motif, encode it in the
collection/generator module so the next asset inherits the language instead of
diverging. Consistent art direction beats per-asset novelty.

**h. Reject your own first render.** If the first output could have been produced by a
"draw 6 circles and 4 lines" prompt, iterate before exporting.

---

## 6. Extending the system (new generators, motifs, styles)

- **New stock preset:** add a module under `engines/vector_studio_*/collections*/` that
  registers a `@preset`-style function and builds a `Scene`. Never add
  `__init__.py` inside `collections/` — it shadows the stdlib package.
- **New palette:** extend `palettes/` (JSON) and register it in `core/registry.py`.
- **New game item/ability:** extend `engines/game_art_studio/generators/` and register
  the key in the corresponding `*_TYPES` mapping so `list-generators` exposes it.
- **New theme / rendering profile:** `engine/themes.py` and
  `engine/rendering_profiles.py`; profiles must stay independent of theme palettes.
- **New material:** `engines/vector_studio_v2/core/materials.py`.
- **Reusable ornament:** `geometry/` primitives + `core/composition.py` helpers.

After adding anything, run the engine test suite and regenerate one sample so the
capability manifest and docs stay truthful.

---

## 7. Visual inspection & validation

Automated gates:

```bash
python3 raz_vector.py validate <file.svg|file.eps>     # V1 technical
python3 raz_art.py validate <preview.png>              # V2 visual QA
python3 raz_game_art.py validate <sprite.png>          # Game Art alpha/contrast
```

Human gate — mandatory, cheap, and the one agents skip:

1. Export a contact sheet (`raz_vector.py contact-sheet`, `raz_art.py benchmark`,
   `raz_game_art.py preview`).
2. Open the PNG at full size and look at it.
3. Check: silhouette legibility at 32 px, contrast against dark *and* light backdrops,
   9-slice borders not clipping, no dark fringe on transparent sprites, no accidental
   text, no overlapping strokes, consistent light direction.
4. Record WARN/PASS honestly in the report. A `WARN` is not a pass.

---

## 8. Portable filesystem rules

- Never hardcode `/home/deck/...` in code you add. Resolve from
  `Path(__file__)` or honour the documented environment variables:
  `RAZ_VECTOR_V1_ROOT`, `RAZ_VECTOR_V2_ROOT`, `RAZ_VECTOR_V1_CHECKPOINT`,
  `RAZ_ART_DOWNLOADS_DIR`, `RAZ_DA_001_ENGINE`, `UNITY_HUB_DIR`.
- Never commit `output*/`, `releases*/`, `gallery*/`, `runtime/`, `__pycache__/`,
  AppImages or credentials (`.gitignore` already covers these).
- Generated artwork belongs in `output/` (git-ignored). Only curated, verified results
  go into `examples/gallery/`.

---

## 9. Environment expectations

- Python **3.10+** (developed and verified on 3.14).
- `pycairo` required; `rsvg-convert`, `ghostscript`, `ffmpeg` strongly recommended.
- Runs fully offline with **no paid APIs and no external image generation**.
- Steam Deck (Linux x86-64) is the reference environment.
- Windows: supported via MSYS2/CPython, see `INSTALL_WINDOWS.md`.
- Android ARM64 (Termux + PRoot Ubuntu): installable path documented, **not yet
  verified end-to-end** — see `MOBILE_COMPATIBILITY.md` before claiming support.

---

## 10. Quick reference

```bash
# health
python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor

# verification
bash scripts/run_all_tests.sh
python3 tests/test_migration.py

# skill install
bash scripts/install_skills.sh ~/.agents/skills
```
