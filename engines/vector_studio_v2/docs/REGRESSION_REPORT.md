# Regression & Performance Report (M8)

## Test Suites Executed
- **Stable V1 (`RAZ_Vector_Studio/tests/test_suite.py`):** **8 / 8 PASS** (unchanged, zero regressions).
- **Experimental V2 (`RAZ_Vector_Studio_V2/tests/`):** **12 / 12 PASS** (all 8 V1 compatibility tests + 4 V2 capability tests covering color/WCAG contrast, 15 materials, 6 profiles, native SVG & EPS vector-band gradients, seamless stone texture + Sobel normals, and isolated temporary Unity project export).
- **Stable Checkpoint (`RAZ_Vector_Studio_Stable_Checkpoint`):** `sha256sum -c CHECKSUMS.sha256` **PASS** + independent CLI asset export verified.

## Performance (Steam Deck CPU)
- Full 12-asset benchmark suite (including 512×512 Voronoi/Sobel 5-map texture set, 16-frame VFX flipbook, FFmpeg MP4, Ghostscript EPS checks, contact sheet, and Unity package export): **~17 seconds**.
- Storage footprint of V2 source + stable checkpoint: **< 10 MB** (no duplication of V1 `output/`, `releases/`, or `runtime/bin/`).

## Promotion Gate
Experimental V2 remains strictly separated in `engines/vector_studio_v2` and has **NOT** been promoted over Stable V1 pending manual acceptance review.
