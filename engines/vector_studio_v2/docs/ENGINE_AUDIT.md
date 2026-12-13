# RAZ Vector Studio — Read-Only Engineering Audit (M0)

Date: 2026-12-06

## 1. Audited Paths & Inventory
- **Stable V1 Production Engine:** `engines/vector_studio_v1`
  - Core modules: `core/{scene,style,color,transform,controls,registry,validator,stencil_qa,animator,contact_sheet,gallery,packager,marketing,provenance,release_builder,vectorcraft,vectorcraft_backend,effectcraft_bridge,motion_collections,environment}.py`
  - Exporters: `exporters/{svg,eps,raster,embroidery_pdf}.py`
  - Geometry: `geometry/{primitives,curves,math_curves,symmetry,typography,craft_motifs}.py`
  - Collections: `collections/` (5 Vol. 01 packages, 90 designs), `collections_vol2/` (7 modules, 100 designs), `collections_vol3/` (`art_deco.py`, `packaging_batch.py`)
  - Persistent Runtimes: `runtime/bin/vectorcraft-cli` (122 MB), `runtime/bin/effectcraft-cli` (72 MB)
- **RAZ Publisher V2:** `the external RAZ_STUDIO production rootRAZ_Publisher`
  - Core: `metadata_engine.py`, `quality_gates.py`, `shutterstock_browser.py`, `portfolio_db.py`, `pipeline_v2.py`
  - Adapters: `shutterstock.py`, `itch.py` (`fab.py`, `unity.py`, `gumroad.py` unimplemented)
- **Skills Infrastructure:** the external Scenario Expert Skills tree, symlinked into the agent skills directory.
- **Unity Editors Installed:** `6000.3.20f1` and `6000.6.10f1` under `~/Unity/Hub/Editor/`.

## 2. Baseline Verification Results
- **RAZ Vector Studio V1 Tests (`tests/test_suite.py`):** **8 / 8 PASS** (0.427s).
- **RAZ Publisher Tests:** `tests/test_publisher.py` **4 / 4 PASS**; `tests/test_pipeline_v2.py` currently expects `output_vol3/reports/vol3_production_summary.json` (left untouched per non-interference rule).
- **Git Status:** `engines/vector_studio_v1` is not a Git repository; full file-level SHA-256 checkpointing is therefore mandatory before V2 work.

## 3. Environment & Resource Constraints (Steam Deck)
- Python: `3.14.6`
- `pycairo`: `1.29.0` (no PIL/numpy installed — V2 will remain pure Python + `pycairo` + stdlib `struct`/`zlib`/`math` so zero heavy dependencies are needed!)
- Ghostscript: `10.07.1`
- `rsvg-convert`: `2.62.3` (Cairo 1.18.4, Pango 1.58.0)
- `ffmpeg`: `n8.1.2`
- Disk space on `/home`: `23 GB` available (`96%` used) — **strictly avoid duplicating `output/`, `output_vol2/`, `releases/`, or `runtime/bin/`**.
