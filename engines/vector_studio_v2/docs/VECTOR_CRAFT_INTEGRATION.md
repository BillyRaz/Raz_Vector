# Vector Craft Integration Guide & Verification Report

## 1. Detected Installation & Upstream Source

- **Primary AppImage:** `~/Downloads/vectorcraft-0.24.1-linux-x86_64.appimage` (v0.24.1, executable)
- **Older AppImage (preserved untouched):** `~/Downloads/vectorcraft-0.13.1-linux-x86_64.appimage` (v0.13.1)
- **Upstream Source Code (preserved untouched):** `the upstream Vector Craft checkout (see `tools/vector_craft/README.md`)` (v0.25.1, dual-licensed `MIT OR Apache-2.0`, Rust 1.95+, 25+ workspace crates including `crates/eps`, `crates/svg`, `crates/geom`, `crates/engine`, `crates/doc`, `crates/mcp`, `apps/vectorcraft-cli`).
- **Bundled CLI Binary:** `usr/bin/vectorcraft-cli` inside the v0.24.1 AppImage (self-contained ELF x86-64 linking only `libc`, `libm`, `libgcc_s`). Exposes **1,430 live engine commands** (`vectorcraft-cli commands`).
- **Build Decision (Steam Deck Optimization):** No Rust workspace compilation is needed. The precompiled `vectorcraft-cli` v0.24.1 inside the AppImage already provides `file.new`, `shape.*`, `path.*`, `layer.*`, `paint.*`, `document.export`, `document.exportEps` (PostScript Level 2 & 3), `convert` (including `--ai-version 7`), `info`, `run`, and `mcp`.
- **REA Assessment:** Local REA installation was located at a local REA installation. Following the mandated investigation priority (1. Source code & docs → 2. Native MCP/CLI → 3. AppImage runtime → 4. REA only if insufficient), full upstream source code (`0.25.1`) plus live precompiled CLI introspection (`0.24.1`) answered every architectural, serialization, and rendering question (`vello_cpu` renderer, `crates/eps` Level 2/3 writer, JSON-lines control protocol) directly, so binary reverse-engineering via REA was not required.
- **Modification Policy:** Neither the AppImage nor `the upstream Vector Craft checkout (see `tools/vector_craft/README.md`)` is modified. When CLI automation is requested, `core/vectorcraft.py` extracts `usr/bin/vectorcraft-cli` read-only into `/tmp/raz_vectorcraft_cli/`.

### Python Automation Bridge (`core/vectorcraft_backend.py`)
- `VectorCraftBatch`: Headless JSON-lines batch automation via `vectorcraft-cli run --commands -` supporting document creation (`file.new`), geometry drawing (`shape.rectangle`, `shape.ellipse`, `shape.polygon`, `shape.star`, `shape.line`), paint styling, and native multi-format export (`.vectorcraft`, `.svg`, `.eps` Level 2, `.png`, `.jpg`).
- `VectorCraftControlClient`: Live localhost TCP client for `vectorcraft --control <port>` (`127.0.0.1`).
- Integrated into `raz_vector.py generate --backend vectorcraft` (alongside `--backend python` independent pure-Python fallback).

## 2. Verified Capabilities (Empirically Tested)

### Desktop GUI (`vectorcraft`)
- Accepts multiple file paths via `vectorcraft [--new-instance] -- file1.svg file2.svg ...`.
- Supports `--control <port>` localhost JSON-lines control server, `--automation-read-root`, `--automation-write-root`, and `--safe-mode`.
- Integrated into RAZ Vector Studio via:
  ```bash
  python3 raz_vector.py open-in-vectorcraft
  python3 raz_vector.py open-in-vectorcraft output/masters/abstract_backgrounds__waves.svg
  ```

### Headless CLI (`vectorcraft-cli`)
Verified subcommands:
- `vectorcraft-cli info FILE`: Prints JSON document metadata (`artboards`, `colorMode`, `units`, `kinds`, `fonts`, `warnings`).
- `vectorcraft-cli convert IN OUT [...]`: Headless conversion between vector and raster formats.
  - **Readable formats:** `.vectorcraft`, `.svg`, `.svgz`, `.pdf`, `.ai`, `.ait`, `.eps`, `.epsf`, `.ps`, `.dxf`, `.emf`, `.wmf`, `.psd`, `.afdesign`, `.png`, `.jpg`, `.webp`, etc.
  - **Writable formats:** `.vectorcraft`, `.svg`, `.svgz`, `.pdf`, `.ai` (including `--ai-version 7` legacy Illustrator 7), `.eps`, `.dxf`, `.emf`, `.wmf`, `.psd`, `.png`, `.jpg`, etc.
- `vectorcraft-cli run [--in FILE] [--cmd ID --params JSON] [--export FILE]`: Headless batch scripting.
- `vectorcraft-cli commands`: Full JSON command catalogue.
- `vectorcraft-cli mcp`: Headless or connected MCP server on stdio.

## 3. Verified Round-Trip Workflow

Workflow: **Python Canonical Scene → SVG 1.1 Master → Vector Craft Editing/CLI → SVG Master → EPS / PNG / JPEG Export**

All 5 V1 development samples were tested through `verify_svg_roundtrip()` (`python3 raz_vector.py generate ... --verify-vectorcraft`):

| Collection Sample | Input Objects | Post-Round-Trip SVG Objects | Artboard Preserved | Import Warnings | VectorCraft EPS Export |
|---|---|---|---|---|---|
| Business & Finance (`executive_analytics_suite`) | 5 Layers, 7 Groups, 2 Compound Paths, 167 Paths | Exact match (5/7/2/167) | Yes (4000×3000) | None (`[]`) | Non-zero vector EPS |
| Tech & Cyber (`cyber_shield_core`) | 5 Layers, 193 Paths | Exact match (5/193) | Yes (4000×3000) | None (`[]`) | Non-zero vector EPS |
| Abstract (`waves`) | 3 Layers, 7 Groups, 37 Paths | Exact match (3/7/37) | Yes (4000×3000) | None (`[]`) | Non-zero vector EPS |
| Decorative Seamless (`art_deco_rosette`) | 4 Layers, 357 Paths | Exact match (4/357) | Yes (3000×3000) | None (`[]`) | Non-zero vector EPS |
| Fantasy & Sci-Fi HUD (`arcane_circle`) | 5 Layers, 30 Groups, 164 Paths | Exact match (5/30/164) | Yes (4000×3000) | None (`[]`) | Non-zero vector EPS |

Also verified: `vectorcraft-cli info` opened the legacy prototype `output/Ocean_Waves_001.eps` with zero warnings (`3200×2000`, 1 Layer, 5 Paths, RGB).

## 4. Dual EPS Pipeline Strategy

Even though Vector Craft 0.24.1 supports `.eps` and legacy `.ai` (`--ai-version 7`) export via `vectorcraft-cli convert`, RAZ Vector Studio **retains its independent pure-Python EPSF-3.0 Level 2 exporter (`exporters/eps.py`)** as the primary deterministic pipeline because:
1. It guarantees zero silent rasterization and explicit structured reporting of unsupported EPS Level 2 effects.
2. It works 100% offline with Python standard library alone, even if Vector Craft is not present.
3. Vector Craft serves as both an interactive artist refinement studio and an optional secondary converter/verifier (including `.ai --ai-version 7` inspection).

## 5. Known Limitations

- **Adobe Illustrator compatibility remains `unverified`:** Neither Ghostscript rendering nor Vector Craft export constitutes formal Adobe Illustrator 8/10 verification. Final stock submission files must be opened and checked in Adobe Illustrator on Windows or macOS.
- **Sandbox/path visibility:** Because the AppImage resides in `~/Downloads/`, launching Vector Craft requires standard user filesystem access to `~/Downloads/` (or setting `VECTORCRAFT_APPIMAGE`).
- **Commercial eligibility:** Human artistic direction and manual editing in Vector Craft are strongly encouraged to establish clear human-authored provenance prior to any stock marketplace review.

## 6. Reused Existing RAZ-DA-001 Infrastructure

Inspected `the external RAZ-DA-001 asset library` without modifying any files:
- Reused the `cairo.RecordingSurface` + `ctx.text_path()` outline-vectorization technique from `Tools/vector_engine.py` inside `geometry/typography.py` so labels (`+28.4%`, `Q4`, `$4.8M`) export as pure vector paths with zero `<text>` tags.
- Reused the PNG header + Cairo RGBA alpha validation pattern from `Tools/validate_assets.py` inside `core/validator.py`.
- Reused the dark-studio Cairo contact sheet & marketing banner layout discipline from `Tools/generate_contact_sheets.py` and `Tools/generate_marketplace.py`.
