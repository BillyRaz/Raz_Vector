# VERIFICATION REPORT

**Date:** 2026-12-13 (SteamOS baseline); 2026-12-14 (Android ARM64 addendum)
**Environment (baseline):** SteamOS, Linux x86-64, Python 3.14.6, Cairo 1.29.0,
Ghostscript 10.07.1, rsvg-convert 2.62.3, ffmpeg 8.1.2
**Environment (addendum):** Android ARM64, Ubuntu 26.04.1 PRoot, Python 3.14.4,
Cairo 1.29.2, Ghostscript 10.06.0, rsvg-convert 2.61.3, ffmpeg 8.0.1
**Commit under test:** the migration commit plus the 2026-12-14 mobile/animation
working-tree changes (committed locally for owner review; see `git log`)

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
| Android ARM64 (Termux + PRoot) | **Verified 2026-12-14** for doctors, all 46 tests, `smoke_art.py` 16/16, native animation QA, and real output from all three engines. Full V2 benchmark, Game Art UI kit/atlas/Unity export and 1080p animation were **not** run. See §10. |
| Vector Craft / Effect Craft CLI | **Native ARM64 CLI verified on-device** (0.25.3 / 0.26.0). AppImage ARM64 builds are still unavailable. |
| Illustrator 8/10 opening of exported EPS | **Unverified by definition** on Linux. QA reports correctly say `unverified`. |
| Marketplace acceptance | **Unverified.** Local geometric prechecks only. |
| Unity import into a live project | Manifest/importer generation verified on desktop; importing into an actual Unity project requires an isolated project and owner authorization. No Unity editor on the Android device. |
| V2 `05–08` visual QA | WARN (see §3). |
| Android full V2 12-asset benchmark | **Not rerun on device.** Animation QA used six scenes instead. |
| Android long/high-res animation | **Not profiled.** Only 384 px / 16 fps / 2 s / 32 frames. |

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

---

## 10. Android ARM64 on-device verification (2026-12-14)

**Device environment:** Android ARM64, Ubuntu 26.04.1 PRoot, kernel
`6.17.0-PRoot-Distro`, `aarch64`, glibc 2.43, Python 3.14.4 in the repo `.venv`,
pycairo/Cairo 1.29.2, rsvg-convert 2.61.3, Ghostscript 10.06.0, ffmpeg 8.0.1,
7.5 GB RAM. `/sdcard/Download` writable.

**Important environment note:** the bare `/usr/bin/python3` has no pycairo. All
commands below were run with `.venv/bin/python3` or after
`source .venv/bin/activate`. A bare `python3` fails at `import cairo`.

### 10.1 Test suites

Command: `bash scripts/run_all_tests.sh`

| Suite | Tests | Result |
|---|---|---|
| Vector Studio V1 | 8 | **OK** (2 skipped) |
| Vector Studio V2 | 12 | **OK** (2 skipped) |
| Game Art Studio | 9 | **OK** |
| Migration / integration | 17 | **OK** |
| **Total** | **46** | **ALL SUITES PASSED** (42 passed, 4 skipped) |

The same four production-artifact checks skip by design (see §1). No failures.

### 10.2 End-to-end artwork

Command: `python3 scripts/smoke_art.py` → **16/16 checks passed**

- V1 `smoke_waves`: SVG + EPS (30,401 B) + transparent PNG + report;
  `valid_eps_syntax`, `ghostscript_rendering`, `vector_geometry_integrity`,
  `svg_eps_visual_consistency` all **PASS**; `raster_elements=0`; deterministic seed
  `e9558e774e71`; seed 43 differs.
- V2 texture: 5 maps (albedo, height, normal, roughness, packed mask).
- Game Art: sword item, 5 PNGs (256/128/64/48/32), transparent background sampled.
- Visual inspection on-device: V1 waves, V2 stone normal, Game Art sword. The sword
  silhouette reads at 128 px with clean alpha edges.

### 10.3 Doctors and native CLI integration

| Check | Result |
|---|---|
| V1 `doctor` | OK; pycairo 1.29.2, gs 10.06.0, rsvg-convert 2.61.3, ffmpeg 8.0.1 |
| V2 `doctor` | OK; 6 profiles, 15 materials, 5 palettes |
| Game Art `doctor` | OK; 8 themes, 5 profiles, 25 item categories, 18 abilities |
| VectorCraft CLI | `vectorcraft-cli 0.25.3` at `/usr/bin`, also `runtime/bin` symlink |
| EffectCraft CLI | `effectcraft-cli 0.26.0` at `/usr/bin`, also `runtime/bin` symlink |

Live checks (not only discovery):

- `vectorcraft-cli info <smoke_waves.svg>` → artboard `4000×3000`, no fonts.
- `vectorcraft-cli convert <svg> /tmp/vc_roundtrip.pdf` → PDF, 9,619 bytes,
  `warnings: []`; re-import `info` reads the same 4000×3000 artboard.
- `effectcraft-cli render-frame --comp 517 --time 2.5 --max-side 256 --transparent`
  → 256×144 PNG in **553 ms**, headless; image inspected.
- No AppImage is used. ARM64 AppImage builds remain unavailable upstream.

### 10.4 Native animation QA

Command: `python3 scripts/mobile_animation_qa.py --out <dir> --max-side 384 --fps 16 --duration 2.0`

Six canonical scenes (arcane circle, cyber shield, metallic emblem, gemstone, fire
projectile, inventory UI), 32 frames each, transparent PNG + alpha WebM + 8×4 sprite
sheets with 8 px gutters.

- Harness result: **6 PASS, 0 WARN, 0 FAIL**; peak RSS **46.9 MB**; total 61.7 s.
- Static parity MAD ≤ **0.0175 / 255**; no alpha-corner, premultiplied-alpha,
  transparent-colour-leak or sprite-gutter violations.
- Loop-seam ratios 0.59–2.49, below the harness WARN threshold; absolute gem seam is
  0.99 luma levels.
- `visual_qa` reports one **WARN** (gem, `edge_density=0.0036`, very low complexity).
  Recorded as WARN; it is a single icon against a full-illustration threshold.
- Owner independently inspected both alpha WebM files: native VP9, 16 fps, 2.0 s,
  alpha present and decodable, 384 px preview resolution.

Full details and visual observations (including the projectile's rotating-tail
limitation) are in `docs/ANIMATION_QUALITY_REPORT.md`. Evidence:
`/sdcard/Download/RAZ_Mobile/Animation_QA/`.

### 10.5 Reproduce

```bash
cd ~/Raz_Vector
source .venv/bin/activate
bash scripts/run_all_tests.sh
python3 scripts/smoke_art.py
python3 scripts/mobile_animation_qa.py --out /sdcard/Download/RAZ_Mobile/Animation_QA \
  --max-side 384 --fps 16 --duration 2.0
```
