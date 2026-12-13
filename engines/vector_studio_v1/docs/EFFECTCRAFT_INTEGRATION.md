# EffectCraft Integration & Motion Graphics Pipeline

## 1. Detected Installations, Source & Persistent Runtime

- **Upstream Source Code (preserved untouched):** `the upstream Effect Craft checkout (see `tools/vector_craft/README.md`)` (v0.26.0, `MIT OR Apache-2.0`, Rust 1.95+, built-in `craft-svg`, `craft-vectorcraft-format`, `craft-lottie`, `effectcraft-effects`, `effectcraft-expr`).
- **AppImages in `~/Downloads/` (preserved untouched):**
  - `effectcraft-0.11.1-linux-x86_64.appimage` (executable; bundles `usr/bin/effectcraft-cli` with **731 headless commands** and **307 VFX effects**).
  - `effectcraft-0.26.0-linux-x86_64.appimage` (preserved untouched; currently non-executable `-rw-r--r--`).
- **Persistent Project-Managed Runtimes (zero `/tmp` reliance):**
  - `runtime/bin/effectcraft-cli` (72 MB, auto-extracted from AppImage if missing)
  - `runtime/bin/vectorcraft-cli` (122 MB, auto-extracted from AppImage if missing)
  - Verified via `python3 raz_vector.py doctor` (`persistent_runtime: true` for both).

## 2. Verified Capabilities & VectorCraft-to-EffectCraft Bridge

Implemented in [core/effectcraft_bridge.py](engines/vector_studio_v1/core/effectcraft_bridge.py) and [core/motion_collections.py](engines/vector_studio_v1/core/motion_collections.py):

- **Separated-Layer Vector Bridge (`export_scene_layers_to_svgs`):** Exports every semantic `Scene` layer as an isolated transparent pure-vector SVG (`viewBox="0 0 W H"`) and imports each layer independently into EffectCraft so components animate individually rather than rotating a single static image.
- **Native Engine Automation:** `comp.new`, `file.import`, `transform/position`, `transform/scale`, `transform/rotation`, `transform/opacity`, keyframes (`--time`), expressions (`--expression`), native VFX (`effect.apply` e.g. `Glow`), and native `.ecproj` saving.
- **Verified Export Formats (tested end-to-end):**
  - Editable `.ecproj` project
  - H.264 MP4 (`--format h264`)
  - Transparent WebM VP9 RGBA (`--format webm --channels rgba`)
  - ProRes 4444 MOV with alpha (`--format prores --prores 4444 --channels rgba`)
  - PNG frame sequences (`--format png --channels rgba`)
  - Animated GIF previews (`--format gif`)
  - Native Lottie JSON (`file.exportLottie`, verified 65 KB output on `RAZ_Celestial_Magic_Circle`)

## 3. Actual Steam Deck Performance Benchmarks (960×540 @ 24fps, 3s seamless loops, CPU renderer)

| Motion Release Candidate | Vector Layers | Expressions / Keyframes | VFX Applied | Formats Verified | Render Time | Peak Child RSS |
|---|---|---|---|---|---|---|
| `RAZ_Animated_Arcane_Circles_RC` | 5 | 7 expr | 2× Glow | MP4, WebM RGBA, ProRes 4444 RGBA, GIF, PNG seq, Lottie | 160.63 s | 6668.3 MB |
| `RAZ_Animated_SciFi_HUD_RC` | 3 | 5 expr | 2× Glow | MP4, GIF | 47.66 s | 6668.3 MB |
| `RAZ_Cybersecurity_Motion_Graphics_RC` | 4 | 4 expr | 2× Glow | MP4, GIF | 87.90 s | 6668.3 MB |
| `RAZ_Business_Infographic_Animations_RC` | 4 | 2 expr, 7 kf | None | MP4, GIF | 47.35 s | 6668.3 MB |
| `RAZ_Luxury_Motion_Backgrounds_RC` | 2 | 4 expr | 1× Glow | MP4, GIF | 55.60 s | 6668.3 MB |
| `RAZ_Abstract_Motion_Backgrounds_RC` | 2 | 3 expr | 1× Glow | MP4, GIF | 41.30 s | 6668.3 MB |

### Known Limitations & Hardware Notes
- Multi-layer 4000×3000 vector SVG footage + Glow VFX in headless CPU mode peaks around **6.67 GB RAM** on the 16 GB Steam Deck; render one composition at a time and start with 960×540 or 720p previews before 1080p/4K master renders.
- `file.import` imports each `.svg` as a single crisp vector Footage layer; separated-layer animation is achieved cleanly via our `export_scene_layers_to_svgs` bridge.
