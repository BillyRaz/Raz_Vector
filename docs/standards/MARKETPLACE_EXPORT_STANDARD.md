# RAZ STUDIO — Marketplace Export Standard

Implemented permanently in `engines/vector_studio_v2/core/marketplace_profiles.py`.

## 1. Adobe Stock Vector Profile (`adobe_stock_vector`)
- **Minimum Artboard Area:** 15.0 megapixels.
- **Target Artboard Area:** 20–25 megapixels (standard: `5000 × 4000` = `20.0 MP`).
- **Formats:** Editable SVG master + pure-vector EPS Level 2 candidate + 20 MP JPEG preview.
- **File Size Cap:** <= 45 MB per vector asset.
- **Purity:** Zero unintended embedded raster imagery (verified via Ghostscript `pdfwrite` + `pdfimages -list`).
- **Disclosure:** Accurate production-method disclosure recorded in manifest.

## 2. Shutterstock Vector Profile (`shutterstock_vector`)
- **Actual Artwork Bounding Box:** Strictly `4.0` to `25.0` megapixels — measured via Ghostscript `-sDEVICE=bbox`, **NEVER** trusted solely from the declared `%%BoundingBox` header!
- **Format:** Pure-vector EPS Level 2 candidate (`%%LanguageLevel: 2`) with explicit `illustrator_8_10_native_open: UNVERIFIED_EXTERNALLY` honesty flag until opened in Adobe Illustrator.
- **Purity:** Zero embedded raster, zero silent rasterization, verified SVG-vs-EPS visual match (`MAE <= 0.06`).

## 3. Raster Illustration Profile (`raster_illustration`)
- **Format:** High-quality JPEG (`quality=96` / `ffmpeg q:v 2`).
- **Dimensions:** Minimum 4 MP; preferred `5000 × 4000` (`20.0 MP`).
- **Source:** Rendered directly from canonical vector SVG source — NEVER upscaled from 256px game sprites.

## 4. Game-Derived Commercial Stock Profile (`game_derived_stock`)
- **Source:** Composed directly from `RAZ_Game_Art_Studio` editable vector scenes via `generators/commercial_stock.py::embed_scene_vector` at `5000 × 4000` (`20.0 MP`).
- **Separation:** Native `256/128/64/48/32` game sprites remain strictly separated from commercial stock packs.
