# Changelog

All notable changes to the RAZ Vector consolidated repository.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

---

## [Unreleased] — 2026-12-14 — Android ARM64 verification & native animation quality

On-device verification of the existing engines, plus the fixes needed to make V2's
gradient/material animation path usable. V1's animator is intentionally unchanged.

### Added

- `scripts/mobile_animation_qa.py` — six-case native V2 animation QA harness
  (arcane circle, cyber shield, metallic emblem, gemstone, projectile, inventory UI).
  Renders transparent PNG sequences, alpha WebM, padded 8×4 sprite sheets, static
  parity, alpha/fringe checks, temporal/loop-seam analysis and scale previews.
- `docs/ANIMATION_QUALITY_REPORT.md` — per-case results, visual review, defects and
  remaining limitations. Evidence exported to `/sdcard/Download/RAZ_Mobile/`.
- `LayerAnimSpec.sequential_min_alpha` in the V2 animator (default `0.28`, preserving
  existing choreography) so sequential waves can be tuned without flicker.
- `build_flipbook_sheet(..., padding=)` in `core/textures_vfx.py` (default `0`,
  preserving old behaviour) to leave transparent gutters and stop texture bleed.
- Robust VectorCraft/EffectCraft CLI discovery in both engines: persistent runtime →
  PATH → system prefixes → AppImage extraction, with Windows/AppImage guards.
- `doctor` now reports each external CLI's `source` and `version` (V1 and V2).

### Fixed

- V2 animator now resolves `Style(fill='url(#grad)')` and `stroke='url(#grad)'` against
  `Scene.gradients` instead of trying to parse the URL as a hex colour.
- Gradient stop opacity, spread modes and colour-shift blending now apply to fills and
  strokes; animated frames match the static rsvg render at ≤0.0175 MAD.
- `_render_path_cairo` receives the scene so gradient/material paints resolve per frame.
- Alpha sprite-sheet export no longer packs cells edge-to-edge when `padding` is used.

### Verified on Android ARM64 (Ubuntu 26.04 PRoot)

- `bash scripts/run_all_tests.sh` → **ALL SUITES PASSED**: 46 tests, 42 passed,
  4 skipped by design.
- `python3 scripts/smoke_art.py` → **16/16 checks passed** (pure-vector EPS,
  Ghostscript QA, deterministic seed, alpha, 5 texture maps, Game Art sprites).
- Three `doctor` runs OK; native VectorCraft `0.25.3` and EffectCraft `0.26.0`
  live convert / headless render-frame (553 ms at 256×144).
- Six animation cases: **6 PASS**, 32 frames each at 384 px / 16 fps / 2 s;
  peak RSS 46.9 MB; zero alpha, parity or sprite-gutter failures.
- Owner independently inspected both alpha WebM files: VP9, 16 fps, 2.0 s,
  alpha decodable, 384 px.

### Known / not claimed

- Gemstone `visual_qa` is **WARN** (`edge_density=0.0036`); recorded, not upgraded.
- Projectile flame tail sweeps visibly at mid-rotation; artistic limitation recorded.
- V2 12-asset benchmark, Game Art UI kit/atlas/Unity export, 1080p animation and
  Unity import were not run on the device.
- ARM64 AppImage builds are still unavailable; only native Linux CLIs are used.
- Illustrator EPS compatibility remains `unverified`; marketplace acceptance is not
  claimed.

---

## [1.0.0] — 2026-12-13 — Consolidation & portability migration

First commit of the unified repository. This is a **migration and preservation** release:
the engines are the existing production systems, not rewrites.

### Added

- Repository structure: `engines/`, `skills/`, `docs/`, `examples/`, `scripts/`,
  `tests/`, `templates/`, `styles/`, `tools/`, `requirements/`.
- `AGENTS.md` — root operating manual: engine selection, hard rules, art-direction
  principles, visual QA loop, extension points, portability rules.
- `README.md`, `ART_PRODUCTION_GUIDE.md`, `AGENT_SKILLS_GUIDE.md`,
  `MOBILE_COMPATIBILITY.md`, `INSTALL_LINUX.md`, `INSTALL_WINDOWS.md`,
  `INSTALL_ANDROID_ARM64.md`.
- `docs/VERIFICATION.md` — exact test results, benchmark timings, known gaps.
- `docs/LICENSING.md` — third-party licences and redistribution position.
- `docs/standards/` — commercial art standard, marketplace export standard, EPS
  compatibility guide, artistic acceptance gate, rejected-artwork examples, handoff.
- `tests/test_migration.py` — 17 cross-engine migration tests (layout, portability,
  skills, engine health, declared capabilities).
- `scripts/run_all_tests.sh`, `scripts/smoke_art.py` (16 end-to-end checks),
  `scripts/install_skills.sh`.
- `templates/preset_module.py` — scaffold for new V1 collection presets.
- `styles/README.md` — authoritative map of where each style layer lives.
- `tools/vector_craft/` — integration notes and a read-only runtime probe.
- `examples/gallery/` — verified output: V1 vectors (SVG/EPS/PNG), V2 premium set,
  textures, VFX, flipbook, MP4, Game Art sprites and UI.
- `requirements/base.txt` (pycairo) and `requirements/system-tools.txt`.
- `.gitignore` covering generated output, runtime binaries, caches and secrets.

### Changed (portability only — no behaviour changes)

- `engines/game_art_studio/engine/v2_bridge.py`: absolute `/home/deck/RAZ_STUDIO/...`
  roots replaced with sibling-relative resolution plus `RAZ_VECTOR_V1_ROOT`,
  `RAZ_VECTOR_V2_ROOT`, `RAZ_VECTOR_V1_CHECKPOINT` overrides.
- `engines/vector_studio_v2/raz_art.py`: V1 root resolved as a sibling with
  `RAZ_VECTOR_V1_ROOT` override.
- `engines/vector_studio_v{1,2}/core/vectorcraft.py` and `core/effectcraft_bridge.py`:
  `~/Downloads` resolved from `Path.home()` with `RAZ_ART_DOWNLOADS_DIR` override.
- `engines/vector_studio_v{1,2}/core/environment.py`: RAZ-DA-001 probe is now opt-in via
  `RAZ_DA_001_ENGINE` instead of a hardcoded absolute path.
- `engines/game_art_studio/raz_game_art.py`: Unity hub path from `UNITY_HUB_DIR`.
- Both `tests/test_suite.py` files: production-artifact assertions skip cleanly in a
  source-only checkout instead of failing, and no longer reference absolute paths.
- Skill and engine documentation rewritten to use repository-relative paths.

### Fixed

- Restored `core/gallery.py` in both Vector Studio engines; it was excluded by a
  directory-name filter during the initial copy and broke `raz_vector.py collections`.
- Removed the accidentally copied `runtime/` binaries (127 MB each) from the migration
  set; they are now git-ignored and resolved from the operator's own install.

### Verified

- 46 tests pass across four suites (4 skips by design).
- 16/16 smoke checks pass, including pure-vector EPS, Ghostscript render, zero embedded
  rasters, byte-identical seed reproduction and sprite alpha transparency.
- V2 12-asset benchmark: 12 assets, 11 in the Unity export, ~17.5 s.
- Determinism: identical seed ⇒ identical SVG hash; different seed ⇒ different hash.

### Not verified

- Windows end-to-end (documented only).
- Android ARM64 / Termux + PRoot (documented only).
- Illustrator 8/10 opening and marketplace acceptance (reported `unverified`).
- Live Unity import into a project (manifest generation only).

### Known issues carried over

- V2 visual QA reports `WARN` on 5 of 12 benchmark assets (density/contrast heuristics on
  UI-heavy compositions). Reported as-is; not converted to PASS.
- Vector Craft / Effect Craft AppImages and their ARM64 availability remain an operator
  responsibility; they are not bundled.
