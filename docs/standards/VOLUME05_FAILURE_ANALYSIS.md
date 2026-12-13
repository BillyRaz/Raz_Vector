# Volume 05 Failure Analysis & Recovery Log

## 1. Root Causes of Failure
- **Bypassed Sample Acceptance Gate:** The previous agent generated 300 designs (`1.86 GB` total) and reported "276 finished / PASS" without stopping for studio-owner artistic review.
- **Broken EPS Export Pipeline:** `eps_export_batch.py` exported `1200×900` SVGs through `rsvg-convert -f eps`, causing Cairo's 72/96 DPI scaling to emit `900×675` pt (`0.61 MP`) EPSF-3.0 files — failing both Shutterstock (4–25 MP) and Adobe Stock (15+ MP) requirements.
- **Artificial File-Size Inflation:** `eps_flatten.py` sliced backgrounds into 113 horizontal 8px strips with 41-stop gradients, inflating EPS files to 730 KB – 3.6 MB of uneditable PostScript.
- **Artistic Shortcuts:** Generic empty boxes (Collection B), repeated isometric templates (Collections C–D), scattered HUD bars (Collection K), and enlarged basic game icons (Collection L).

## 2. Reusable Improvements Preserved
- Dec 7 upgrades in `RAZ_Game_Art_Studio` (`engine/rendering_profiles.py`, `generators/*_premium.py`, `output_benchmark_v1_1`) were preserved untouched.

## 3. Scoped Deletion Log
- Archived diagnostic samples in `the external vol5_failure_diagnostics archive (7.2 MB of PNG/EPS evidence, not migrated)`.
- Deleted ONLY `the external RAZ_Commercial_Vol05 working directory` (~1.86 GB reclaimed; exact directory list in `deleted_directories.log`).
- Stable V1, Stable Checkpoint, Volumes 01–04, Game Art benchmarks, and active Unity projects remained 100% untouched.

## 4. Permanent Fixes Implemented
1. Fixed V2 `exporters/eps.py` (clean `target_width/target_height` scaling to `5000×4000` = 20 MP, linear gradient `spreadMethod="pad"` extension, elliptical radial gradients).
2. Added `core/marketplace_profiles.py` (4 distinct export profiles + Ghostscript `sDEVICE=bbox` actual artwork MP verification + `pdfimages` zero-raster audit + SVG-vs-EPS visual diff).
3. Added `core/quality_gate.py` (dual-axis Technical vs Artistic evaluation + hard `require_sample_gate_approval` production lock for any batch > 24 designs).
4. Added `RAZ_Game_Art_Studio/generators/commercial_stock.py` (lossless pure-vector `5000×4000` commercial stock composition directly from vector geometry).
