# RAZ Vector Studio V2 — Architecture Overview

## Layered Design
1. **Canonical Scene Graph (`core/scene.py`):** Extended with `Scene.gradients` (`LinearGradientDef`, `RadialGradientDef`) and `Scene.add_gradient(...)`, preserving 100% V1 JSON compatibility.
2. **Advanced Style & Color (`core/color_system.py`, `core/gradients.py`):** RGB/HSV/HSL conversions, WCAG 2.1 contrast validation, harmonies, tone ramps, warm/cool shifts, locked `PalettePreset`s, and multi-stop metallic/lighting gradient factories.
3. **2D Artistic Lighting, Materials & Composition (`core/lighting.py`, `core/materials.py`, `core/composition.py`):** Artist-controllable `LightingRig`, drop/contact shadows, bevel/rim highlights, specular glints, inner edge shading, 15 stylized procedural material appearance presets, and 4-tier `CompositionGrid` depth layers.
4. **Output Profiles A–F (`core/profiles.py`, `core/textures_vfx.py`):** Stock Pure Vector, Premium Vector, Game UI, Game Textures (seamless Voronoi/fBM + Sobel normal/roughness/packed ORM), Game VFX (emissive runes, energy sprites, NxM flipbooks), and Motion Graphics (keyframes, easing, FFmpeg MP4).
5. **Dual Vector Exporters (`exporters/svg.py`, `exporters/eps.py`):** Native `<linearGradient>`/`<radialGradient>` in SVG 1.1; deterministic 24-band pure-vector clipped approximation in EPS Level 2 with explicit `EPSExportResult.unsupported_effects` disclosures (zero silent rasterization).
6. **Headless Unity Pipeline (`exporters/unity.py`):** Exports `Sprites/`, `UI/` (9-slice + design tokens + USS), `Textures/`, `VFX/`, `unity_asset_manifest.json`, and `Editor/RazAssetImporter.cs` for Unity 6 (`6000.3+` / `6000.6+`).
7. **Automated Technical & Visual QA (`core/validator.py`, `core/visual_qa.py`):** Combines EPS/Ghostscript/geometry checks with dynamic contrast, edge density, sprite padding, and seamless continuity gates (always paired with human visual inspection).
