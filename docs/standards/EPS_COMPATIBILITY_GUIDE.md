# RAZ STUDIO — EPS Compatibility & Diagnostics Guide

## Why Volume 05 EPS Exports Failed
1. **72/96 DPI Cairo Scaling Bug:** Exporting a `1200 × 900` SVG through `rsvg-convert -f eps` produced a `900 × 675` pt (`0.61 MP`) EPSF-3.0 file — **6.6× below Shutterstock's 4 MP minimum** and **24.7× below Adobe Stock's 15 MP minimum**.
2. **Horizontal Strip Inflation:** Slicing background gradients into 113 horizontal 8px strips inflated files to 730 KB – 3.6 MB of uneditable PostScript strip soup.
3. **Angled Gradient Pad Clipping (Fixed in V2 `exporters/eps.py`):** Previous V2 linear gradient bands only painted `[0, dist]` without extending stops `0.0` and `1.0` to `-diag` / `+diag`, risking unpainted corners on angled gradients.

## Fixed V2 Pure-Vector EPS Pipeline (`exporters/eps.py`)
- Clean `%%LanguageLevel: 2` pure-vector PostScript with optional `target_width` / `target_height` scaling (`5000 × 4000` = `20.0 MP`).
- Extended `spreadMethod="pad"` bands on linear gradients and true elliptical `objectBoundingBox` radial gradients.
- Zero embedded raster images (verified via `gs -sDEVICE=pdfwrite` + `pdfimages -list`).
- Actual rendered artwork bounding box verified via `gs -sDEVICE=bbox`.
- SVG vs EPS visual consistency verified via `compare_svg_vs_eps`.

## Honest Compliance Rule
Passing Ghostscript (`gs`) proves PostScript syntactic validity and bounding-box geometry, **NOT** native Adobe Illustrator 8/10 opening or marketplace editorial approval. Always report `illustrator_8_10_native_open: UNVERIFIED_EXTERNALLY` until tested directly in Adobe Illustrator.
