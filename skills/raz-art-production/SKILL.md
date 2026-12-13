---
name: raz-art-production
description: Operates RAZ Vector Studio (Stable V1 and Experimental V2) to produce commercial pure-vector artwork, Unity Game UI kits, seamless procedural textures with derived normal/roughness maps, VFX sprites/flipbooks, and motion graphics with automated technical and visual QA.
---

# RAZ Art Production Skill

Use this skill whenever producing procedural vector art, commercial stock packs, Unity Game UI sprites/themes, seamless game textures, VFX flipbooks, or 2D motion graphics inside RAZ STUDIO.

## 1. Engine Discovery & Version Selection

Always check which engine version is appropriate before writing code:
- **Stable V1 (Production Stock & Published Packs):** `engines/vector_studio_v1` (`python3 raz_vector.py doctor`)
- **Experimental V2 (Gradients, 2D Lighting, 15 Materials, Game UI, Textures, VFX, Unity Export):** `engines/vector_studio_v2` (`python3 raz_art.py doctor`)
- **Independent Stable Fallback Checkpoint:** `engines/vector_studio_v1` (with `CHECKSUMS.sha256`)

Never modify Stable V1 or overwrite published volumes/releases when experimenting in V2.

## 2. Choose the Right Output Profile (A–F)

Run `python3 engines/vector_studio_v2/raz_art.py list-profiles` to inspect all 6 profiles:
- **Profile A (`stock_pure_vector`):** Editable SVG + pure-vector EPS Level 2 (documented vector-band gradient approximations, zero raster) + Ghostscript QA.
- **Profile B (`premium_vector`):** Native SVG multi-stop gradients, 2D lighting/bevels, JSON source, high-res PNG previews.
- **Profile C (`game_ui`):** Transparent PNG sprites, safe padding, 9-slice borders, WCAG contrast checks, Unity USS theme & importer manifest.
- **Profile D (`game_textures`):** Seamless procedural albedo, height, derived Sobel normal, roughness, and packed channel masks (always disclose as procedural, not physically measured scans).
- **Profile E (`game_vfx`):** Emissive runes, transparent energy sprites, NxM flipbook sheets + Unity URP metadata.
- **Profile F (`motion_graphics`):** Keyframe + easing animations, loopable PNG sequences, FFmpeg 1080p MP4/WebM (Python+Cairo+FFmpeg default; EffectCraft optional).

## 3. Standard Production Workflow

1. **Inspect capabilities:** `python3 raz_art.py capabilities` and `python3 raz_art.py list-presets`.
2. **Compose with visual hierarchy:** Use `CompositionGrid.setup_depth_layers(scene)` (Background / Midground / Foreground / Lighting) + locked `PalettePreset` + WCAG contrast validation.
3. **Apply gradients, lighting & materials:** Register native gradients via `scene.add_gradient(...)`, select stylized presets from `core.materials.get_material(...)`, and add depth via `core.lighting` (`add_drop_shadow`, `add_bevel_and_rim`, `add_specular_glint`, `add_inner_edge_shading`).
4. **Render & run Technical + Visual QA:** Export SVG/EPS/PNG, run `core.validator.validate_design_bundle` (for Stock EPS) and `core.visual_qa.evaluate_visual_quality` (contrast, edge density, sprite padding, seamless continuity).
5. **Inspect contact sheets visually:** Automated metrics never replace human visual inspection. Always view rendered contact sheets and repair weak contrast, overlapping lines, or clipped sprite borders before packaging.
6. **Export & Package:** Use `exporters/unity.py` for Unity packages (never alter active game projects without authorization) or `core/packager.py` for commercial ZIPs with provenance records.

## 4. Progressive Discovery References

Read only the reference file needed for your current task:
- [references/architecture_and_apis.md](references/architecture_and_apis.md) — Scene, Style, Color, Gradient, Lighting, Material & Composition APIs
- [references/cli_and_workflows.md](references/cli_and_workflows.md) — Complete V1/V2 CLI commands, stock vector & motion workflows
- [references/unity_and_vfx.md](references/unity_and_vfx.md) — Unity sprite/9-slice/texture/VFX export & `RazAssetImporter.cs`
- [references/qa_troubleshooting_rollback.md](references/qa_troubleshooting_rollback.md) — Quality gates, troubleshooting, and stable fallback recovery
## 5. Mandatory Commercial Quality Standards & Sample Gate (Read First)

Before generating ANY commercial stock collection, read `docs/standards/`:
- `COMMERCIAL_ART_STANDARD.md` — 10 mandatory rules & explicitly rejected artwork patterns
- `MARKETPLACE_EXPORT_STANDARD.md` — 4 profiles (`adobe_stock_vector` >=15 MP, `shutterstock_vector` 4–25 MP GS-bbox verified, `raster_illustration` 5000×4000, `game_derived_stock`)
- `EPS_COMPATIBILITY_GUIDE.md` — Pure-vector EPS Level 2 scaling, zero-raster audit & honest Illustrator disclosure
- `ARTISTIC_ACCEPTANCE_GATE.md` — Dual-axis QA (`core/quality_gate.py`); hard lock blocks >24 assets until `SAMPLE_GATE_APPROVED.json` is signed by the studio owner
- `REJECTED_ARTWORK_EXAMPLES.md`, `VOLUME05_FAILURE_ANALYSIS.md`, `PRODUCTION_HANDOFF.md`

**Hard Rules:** Never prioritize quantity over quality; never assume a technical PASS means artistic acceptance; never generate >24 designs before studio-owner approval; never artificially inflate EPS file size.
