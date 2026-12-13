# RAZ Vector Studio — Stable Baseline & Checkpoint (M1)

Date: 2026-12-06

## Stable vs. Experimental Separation
- **Stable Production Engine (Untouched):** `engines/vector_studio_v1`
- **Independent Stable Source Checkpoint:** `engines/vector_studio_v1`
- **Experimental V2 Development Engine:** `engines/vector_studio_v2`

## Checkpoint Contents & Storage Efficiency
- Copies source code, presets, collections, tests, and docs (~2 MB total) without duplicating large `output*`, `releases*`, or `runtime/bin/` binaries (`runtime/` is symlinked read-only).
- SHA-256 checksums for every source file are recorded in `engines/vector_studio_v1/CHECKSUMS.sha256`.
- Verified independently by generating and exporting `abstract/waves` (`SVG` + `EPS`) and verifying `sha256sum -c CHECKSUMS.sha256`.
