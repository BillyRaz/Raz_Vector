# Animation Quality Report — Native V2 on Android ARM64

**Date:** 2026-12-14
**Device:** Android ARM64, Ubuntu 26.04 PRoot, Linux 6.17.0-PRoot-Distro
**Interpreter:** Python 3.14.4 in the repository venv (`.venv`)
**Rendering stack:** RAZ Vector Studio V2 `Scene` → Cairo 1.29.2 → PNG / FFmpeg 8.0.1
**EffectCraft:** not used for these renders (optional interoperability only)
**Evidence:** `/sdcard/Download/RAZ_Mobile/Animation_QA/`
**Review copies:** `/sdcard/Download/RAZ_Mobile/Preview_20261214/`

This report records what was rendered and measured on the device. It does not claim
marketplace approval, Unity import, or visual parity with production masters.

---

## 1. Why this exists

The migration verified static output. It did not verify that V2's gradients, materials
and lighting survive **time** — the failure mode is a scene that looks correct in SVG
but crashes or flattens when the native animator paints it frame by frame.

The V2 animator previously raised `ValueError: Invalid hex color: 'url(#bg_slate)'`
whenever a style used a gradient paint. V2 presets use `url(#…)` heavily, so the
animation path was effectively unusable for premium assets. That defect, and the
visual behaviour of the repaired path, are the subject of this report.

The stable V1 animator was **not modified**. V2 is the upgraded implementation.

---

## 2. Harness and cases

`scripts/mobile_animation_qa.py` builds six canonical scenes from the real generators,
renders transparent frame sequences, and produces static/alpha/temporal evidence.

| ID | Case | Scene source | Animated layers |
|---|---|---|---|
| 01 | Arcane magic circle | V2 preset `fantasy_scifi_hud/arcane_circle` | rings rotate, runes sequential, geometry reveal, medallion pulse, core rotate/pulse/colour |
| 02 | Energy shield pulse | V2 preset `technology_cybersecurity/cyber_shield_core` | circuit reveal, nodes pulse, telemetry rotate, core pulse/colour, arcs rotate |
| 03 | Metallic emblem | V2 `build_bm03_metallic_emblem` (backdrop removed for the transparent case) | emblem rotate, pulse |
| 04 | Glowing gemstone | Game Art `build_item_icon("gem", …)` | base pulse + gentle facet wave, highlight pulse/colour |
| 05 | Magical projectile | Game Art `build_ability_icon("fire", …)` | base pulse/colour, detail rotate, spark wave, shadow pulse |
| 06 | Fantasy UI element | V2 `build_bm06_rpg_inventory` | slot sequential wave, frame pulse |

Case 03 is deliberately cut out of its full-canvas `Backdrop` layer so the alpha
checks are meaningful. That is a QA variant, not a claim that the stock preset is
transparent.

Conservative mobile render budget, one job at a time:

- max side **384 px**, **16 fps**, **2.0 s = 32 frames**
- transparent PNG sequence + alpha WebM (VP9)
- 8×4 sprite sheet, 192 px cells, **8 px** transparent gutters
- 32 / 64 / 128 px gameplay-scale previews
- no parallel renders; peak RSS stayed under **47 MB**

---

## 3. Defects found and fixed

| Defect | Effect | Fix |
|---|---|---|
| Gradient paint parsed as hex | `ValueError: Invalid hex color: 'url(#…)'`; premium presets could not animate | `_resolve_paint` / `_cairo_gradient_pattern` / `_set_paint_source` resolve `url(#id)` against `Scene.gradients` |
| No gradient stroke support | Ring outlines lost their material look | Paint source applied to fill and stroke, preserving stop alpha and spread mode |
| Colour shift only on fills | Material highlights did not animate consistently | Fill/stroke blending now share the layer's shift colour and loop phase |
| Sequential wave had a hard-coded 0.28 alpha floor | Gem facets and UI slots dropped to 28 %, reading as flicker rather than shimmer | `LayerAnimSpec.sequential_min_alpha` (default 0.28, preserves engine recipes); case tuning uses 0.85 / 0.62 |
| Flipbook cells packed edge-to-edge | Filtered sampling could bleed neighbouring frames | `build_flipbook_sheet(..., padding=)` (default 0 preserves old behaviour), 8 px gutters used here |

The fixes are additive or default-preserving. Engine choreography (`ANIMATION_RECIPES`)
is unchanged; the stock arcane/shield recipes still use the original 0.28 floor.

---

## 4. Automated results

All six cases: **PASS** in the animation harness. Static parity compares an
un-animated Cairo frame against the rsvg-rendered static PNG.

| Case | Render | Parity MAD | Max Δ | Alpha corners | Premult. violations | Loop seam ratio | Sprite gutters | Visual QA |
|---|---|---|---|---|---|---|---|---|
| 01 arcane | 8.56 s | 0.0001 | 6 | 0 / 4 | 0 | 1.20 | PASS, 0 | PASS |
| 02 shield | 5.39 s | 0.0000 | 1 | 0 / 4 | 0 | 1.50 | PASS, 0 | PASS |
| 03 emblem | 6.25 s | 0.0175 | 2 | 0 / 4 | 0 | 1.01 | PASS, 0 | PASS |
| 04 gem | 3.86 s | 0.0000 | 1 | 0 / 4 | 0 | 2.49 | PASS, 0 | **WARN** |
| 05 projectile | 6.31 s | 0.0039 | 1 | 0 / 4 | 0 | 0.59 | PASS, 0 | PASS |
| 06 UI | 4.88 s | 0.0038 | 1 | 0 / 4 | 0 | 1.52 | PASS, 0 | PASS |

- Total wall clock for all six: **61.7 s**; peak RSS **46.9 MB**.
- No transparent-colour leak, no premultiplied-alpha violations, no sprite-gutter
  violations, no border clipping in the automated check.
- Parity MAD ≤ **0.0175 / 255**, so the animated renderer matches the static renderer
  to within anti-aliasing noise.
- Loop seam ratios are all below the harness WARN threshold of 3.0. The gem has the
  highest ratio (2.49) because its per-frame change is very small; the absolute
  last→first luma delta is **0.99 / 255**, not a visible pop.
- The gem's visual-QA WARN is `edge_density=0.0036` ("very low visual complexity").
  That threshold is tuned for full illustrations; a single item icon is legitimately
  simple. It is recorded as WARN, not converted to PASS.

### Owner-side WebM inspection

The two alpha WebM previews were also inspected independently by the owner. Reported
result: native **VP9** encoding, **16 fps**, **2.0 s** duration, alpha channel present
and decodable, **384 px** preview resolution. This confirms the FFmpeg export path on
the device, in addition to the PNG-sequence checks above.

---

## 5. Human visual review

Contact sheets and composites over black/white/mid-grey/magenta were inspected at
384 px, and 32/64/128 px copies for silhouette reads.

- **Arcane circle:** ring rotation, rune wave and blue geometry reveal stay legible;
  the core colour shift reads as an energy cycle, not a flicker.
- **Energy shield:** telemetry arcs and progress sweep loop smoothly; the magenta core
  pulse is strong but intentional in the stock recipe. Circuit endpoints reach the
  canvas edge by design; the automated border check reports no clipped asset.
- **Metallic emblem:** gold/silver gradients and bevels survive rotation; no white
  halo on white, no dark fringe on black. The drop shadow explains the 21 % dark
  semi-transparent edge statistic.
- **Gemstone:** after tuning, the body stays vivid through the loop and only facet
  highlights shimmer. The earlier pass washed the whole gem pale mint at mid-loop;
  that was rejected and fixed (the report's first-pass evidence is not shipped).
- **Projectile:** base glow and spark wave read as combustion. At mid-rotation the
  flame tail sweeps around the core and can look like two lobes; this is a visible
  stylistic limitation of rotating the `detail` layer, recorded for the owner rather
  than hidden.
- **Inventory UI:** the sequential slot wave now reads as a scan without slots
  disappearing, and the gold frame no longer swings to a different theme colour.
  Zero baked text, as required for runtime localisation.

The gem's dark-edge fraction (99 % of semi-transparent edge pixels) is its intentional
outline/shadow. Drawn on black it has no white halo; on white it has no black fringe.

---

## 6. What is still not verified

- **V2 12-asset benchmark** was not rerun on the device in this pass.
- **Game Art UI kit / atlas / Unity 6 package** were not re-exported here; only the
  gem, fire icon and inventory scenes were animated.
- **Unity import** was not performed; no Unity editor is installed on the device.
- **Illustrator EPS compatibility** remains `unverified` by definition on Linux.
- **Hardware video encode** was not used; FFmpeg ran on the CPU.
- **Long-duration / high-resolution animation** (1080p, >32 frames) was not profiled.
- The projectile's rotating tail and the shield's full-bleed composition are artistic
  observations for owner review, not automated failures.
- EffectCraft is **not** part of this render path. It was checked only as an optional
  external CLI (0.26.0 headless render-frame works).

---

## 7. Reproduction

```bash
cd /root/RAZ_STUDIO/tools/Raz_Vector
source .venv/bin/activate          # required: pycairo lives in the venv
python3 scripts/mobile_animation_qa.py \
  --out /sdcard/Download/RAZ_Mobile/Animation_QA \
  --max-side 384 --fps 16 --duration 2.0
```

The harness writes the JSON/Markdown reports, all 32-frame sequences, composites,
sprite sheets, scale previews and editable `sources/<case>.scene.json` +
`<case>_frame00.svg`. Engine tests and the smoke suite are separate:

```bash
bash scripts/run_all_tests.sh      # 46 tests, 42 pass, 4 skipped
python3 scripts/smoke_art.py       # 16/16
```
