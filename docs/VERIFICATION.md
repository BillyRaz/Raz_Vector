# VERIFICATION REPORT

**Date:** 2026-12-13
**Environment:** SteamOS, Linux x86-64, Python 3.14.6, Cairo 1.29.0,
Ghostscript 10.07.1, rsvg-convert 2.62.3, ffmpeg 8.1.2
**Commit under test:** the migration commit on `main` (see `git log`)

This file records what was actually executed. Anything not listed here was not tested.

---

## 1. Test suites

Command: `bash scripts/run_all_tests.sh`

| Suite | Tests | Result |
|---|---|---|
| Vector Studio V1 | 8 | **OK** (2 skipped by design) |
| Vector Studio V2 | 12 | **OK** (2 skipped by design) |
| Game Art Studio | 9 | **OK** |
| Migration / integration | 17 | **OK** |
| **Total** | **46** | **ALL SUITES PASSED** |

The four skips are production-artifact checks (`output/Ocean_Waves_001.eps`,
`output/reports/*_report.json`). They assert that **when** a full production `output/`
tree is present it is internally consistent; they skip in this source-only repository
rather than fail. This is deliberate and documented in the test bodies.

---

## 2. End-to-end artwork checks

Command: `python3 scripts/smoke_art.py` → **16/16 checks passed**

| Check | Result | Evidence |
|---|---|---|
| Skills present with frontmatter | PASS | `skills/*/SKILL.md` |
| V1 generate | PASS | exit 0 |
| V1 SVG exists, pure vector | PASS | no `<image>` / embedded data URI |
| V1 EPS exists | PASS | 30,401 bytes |
| V1 transparent PNG | PASS | separate `_transparent.png` emitted |
| V1 QA statuses | PASS | `valid_eps_syntax`, `ghostscript_rendering`, `vector_geometry_integrity`, `svg_eps_visual_consistency` all `PASS` |
| V1 zero embedded rasters | PASS | `raster_elements = 0` |
| V1 deterministic seed | PASS | `e9558e774e71…` twice, byte-identical |
| V1 seed sensitivity | PASS | seed 43 produces a different hash |
| V2 texture map set | PASS | 5 maps: albedo, height, normal, roughness, packed mask |
| V2 albedo / normal / roughness | PASS | present |
| Game Art `build-item` | PASS | 5 PNGs (256/128/64/48/32) |
| Game Art transparency | PASS | sampled rows contain alpha < 8 |

---

## 3. V2 12-asset benchmark

Command: `python3 engines/vector_studio_v2/raz_art.py benchmark --out-dir <tmp>`

```
benchmark_count: 12
unity_export.asset_count: 11
total wall clock: 17.5 s
```

| Asset | Profile | Time | Visual QA |
|---|---|---|---|
| 01 emerald gold art deco | stock_pure_vector | 1.48 s | PASS |
| 02 botanical packaging | premium_vector | 0.38 s | PASS |
| 03 metallic embossed emblem | stock_pure_vector | 2.49 s | PASS |
| 04 corporate abstract bg | premium_vector | 0.37 s | WARN |
| 05 sci-fi game HUD | game_ui | 0.22 s | WARN |
| 06 dark fantasy inventory | game_ui | 0.29 s | WARN |
| 07 fantasy health/mana bars | game_ui | 0.24 s | WARN |
| 08 mobile ability icons | game_ui | 0.33 s | WARN |
| 09 seamless stone texture | game_textures | 9.09 s | PASS |
| 10 magical rune emission | game_vfx | 0.36 s | PASS |
| 11 energy shield VFX | game_vfx | 0.42 s | PASS |
| 12 animated magic circle | vfx + motion | 0.95 s | PASS |

**The five WARN results are reported as WARN, not converted to PASS.** They are
heuristic density/contrast warnings on UI-heavy compositions, not rendering failures;
the rendered contact sheet was inspected and the assets are visually sound. The honest
status remains WARN.

Outputs: `examples/gallery/v2_premium/` (contact sheet, HUD, VFX, flipbook, texture
maps, MP4).

---

## 4. Game Art Studio asset coverage

Executed during the migration:

| Command | Result |
|---|---|
| `build-item --item sword --profile gothic_premium --rarity epic` | 6 files (SVG + 5 PNG sizes) |
| `build-icon-pack --kind ability --subjects fire,ice,lightning,holy` | batch OK |
| `build-shop-pack --theme high_fantasy_gold` | batch OK |
| `build-ui-kit --theme cyberpunk_neon --profile tactical_precision` | 8 components |
| `build-bar --bar-type health --orientation horizontal` | 11 separated layers + composite preview |
| `build-atlas --src <item dir>` | atlas PNG + JSON OK |

Visual inspection (performed): sword silhouette reads at 32 px, gold hilt and steel
blade separate cleanly, no dark fringe on alpha edges, UI panels have intact 9-slice
borders, HUD bar layers are separable for runtime `fillAmount`.

---

## 5. V1 vector output coverage

| Preset | Collection | Formats | QA |
|---|---|---|---|
| `waves` | abstract_backgrounds | SVG, EPS, PNG full + transparent, JSON | all PASS |
| `arcane_circle` | fantasy_scifi_hud | SVG, PNG full + transparent | OK |
| `art_deco_rosette` | decorative_patterns | SVG, EPS, PNG, 3×3 tile | seamless continuity check OK |

Gallery: `examples/gallery/v1_vectors/` (includes the two QA reports as JSON evidence).

---

## 6. Determinism

```
seed 42, run 1: e9558e774e715fcebab54c08ce7fa48ec373623962ce7c7765cadae4f280bc0f
seed 42, run 2: e9558e774e715fcebab54c08ce7fa48ec373623962ce7c7765cadae4f280bc0f
seed 43      : 2a729ea5ab9ac14f27e44a6758d67069ef332d85d625ed6baadb853381c689cc
```

Same seed ⇒ identical SVG bytes. Different seed ⇒ different composition. Seeds are
therefore usable as reproducible production instructions.

---

## 7. Portability audit

Command: `python3 tests/test_migration.py`

| Check | Result |
|---|---|
| No `/home/<user>/` paths in shipped engine code | PASS |
| Game Art bridge resolves V2 as a sibling via `Path(__file__)` | PASS |
| `requirements/base.txt` declares pycairo | PASS |
| `.gitignore` covers `output/`, `__pycache__/`, `runtime/`, `*.appimage` | PASS |
| Skill frontmatter names match directories | PASS |
| Skill `references/*` links all resolve | PASS |

Hardcoded paths were removed during migration from:

- `engines/game_art_studio/engine/v2_bridge.py` → sibling resolution + env overrides
- `engines/game_art_studio/raz_game_art.py` → `UNITY_HUB_DIR`
- `engines/vector_studio_v2/raz_art.py` → `RAZ_VECTOR_V1_ROOT`
- `engines/vector_studio_v{1,2}/core/vectorcraft.py` → `RAZ_ART_DOWNLOADS_DIR`
- `engines/vector_studio_v{1,2}/core/effectcraft_bridge.py` → `RAZ_ART_DOWNLOADS_DIR`
- `engines/vector_studio_v{1,2}/core/environment.py` → `RAZ_DA_001_ENGINE`
- both `tests/test_suite.py` files → sibling-relative output paths

---

## 8. Known gaps / not verified

| Item | Status |
|---|---|
| Windows end-to-end | **Not run.** Documented in `INSTALL_WINDOWS.md`. |
| Android ARM64 (Termux + PRoot) | **Not run.** Documented in `INSTALL_ANDROID_ARM64.md`; matrix in `MOBILE_COMPATIBILITY.md`. |
| Vector Craft CLI round-trip in this repo | Not executable here — the repo intentionally does not vendor the 127 MB AppImage binaries. Detection code path is unit-tested; a live round-trip requires the upstream AppImage. |
| Illustrator 8/10 opening of exported EPS | **Unverified by definition** on Linux. QA reports correctly say `unverified`. |
| Marketplace acceptance | **Unverified.** Local geometric prechecks only. |
| Unity import into a live project | Manifest/importer generation verified; importing into an actual Unity project requires an isolated project and owner authorization. |
| V2 `05–08` visual QA | WARN (see §3). |

---

## 9. Reproduction

```bash
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector
bash scripts/run_all_tests.sh
python3 scripts/smoke_art.py
python3 engines/vector_studio_v2/raz_art.py benchmark --out-dir /tmp/raz_bench
```

Expected: `ALL SUITES PASSED`, `16/16 checks passed`, a 12-asset benchmark with
`benchmark_count: 12`.
