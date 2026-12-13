# RAZ Vector Studio — Agent & Developer Operating Guide

## Architecture Rules

1. **Canonical Scene First**: All designs build a `core.scene.Scene`. Never write raw SVG or EPS strings inside collection modules.
2. **Do Not Shadow Stdlib `collections`**: Never add `__init__.py` inside `collections/`. Collection modules are loaded dynamically by `core/registry.py`.
3. **Pure Vector Only**: Never embed raster images inside SVG or EPS. Convert any typography to vector paths via `geometry/typography.py`.
4. **Explicit EPS Handling**: Never silently rasterize unsupported EPS Level 2 effects. Record warnings in `EPSExportResult.unsupported_effects` and flatten transparently against backdrop RGB.
5. **Honest Compliance Reporting**: Never mark `illustrator_compatibility` or `marketplace_technical_compliance` as verified based solely on Ghostscript or local checks.
6. **Preserve Existing Assets**: Never overwrite `generate.py`, `output/Ocean_Waves_001.eps`, `~/Downloads/vectorcraft-*.appimage`, or `the external RAZ-DA-001 asset library`.
7. **Artistic Approval Checkpoint**: Complete human review of the 5 initial samples in Vector Craft before scaling each collection to 10 designs.
