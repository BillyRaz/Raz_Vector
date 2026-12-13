# RAZ Vector Studio V2 — Agent & Developer Operating Guide

## Mandatory Commercial & Preservation Rules

Read `docs/standards/` (`COMMERCIAL_ART_STANDARD.md`, `MARKETPLACE_EXPORT_STANDARD.md`, `EPS_COMPATIBILITY_GUIDE.md`, `ARTISTIC_ACCEPTANCE_GATE.md`, `VOLUME05_FAILURE_ANALYSIS.md`) before generating commercial artwork.

1. **Never Prioritize Quantity Over Quality**: Stop at the 24-asset Commercial Sample Gate (`core/quality_gate.py::require_sample_gate_approval`) until studio-owner approval (`SAMPLE_GATE_APPROVED.json`).
2. **Dual-Axis Quality Separation**: Never treat a technical PASS as artistic acceptance. A failed artistic review always overrides a technical PASS.
3. **Permanent Marketplace Profiles**: Use `core/marketplace_profiles.py` (`adobe_stock_vector` >=15 MP, `shutterstock_vector` 4–25 MP verified via Ghostscript `sDEVICE=bbox`, `raster_illustration` 5000×4000, `game_derived_stock`). Never export under-scaled 900×675 Cairo EPS files or artificially inflate EPS with horizontal strips.
4. **Honest Compliance**: Never claim native Illustrator 8/10 opening or marketplace approval based solely on Ghostscript.
5. **Preserve Stable V1 & Accepted Volumes**: Never modify `engines/vector_studio_v1`, its checkpoint, Volumes 01–04, or Game Art benchmarks.
6. **Reproducible Sources**: Always save `.scene.json` alongside SVG/EPS/JPEG exports.
