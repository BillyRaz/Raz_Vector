# RAZ Vector Studio — V1 vs. V2 Feature Matrix

| Capability | Stable V1 (`RAZ_Vector_Studio`) | Experimental V2 (`RAZ_Vector_Studio_V2`) |
| :--- | :---: | :---: |
| Canonical `Scene` / `Group` / `PathNode` | Yes | Yes (100% backward-compatible) |
| SVG 1.1 & Pure-Vector EPS Level 2 | Yes | Yes + Native SVG Gradients & EPS Vector-Band Approximation |
| WCAG Contrast & Color Harmony Engine | Basic hex mix | Full RGB/HSV/HSL, WCAG AA/AAA, Harmonies, Tone Ramps |
| Multi-Stop Linear & Radial Gradients | No | Yes (`core/gradients.py` + PNG Swatch Preview) |
| 2D Lighting, Bevels, Rim & Shadows | Manual | Full `LightingRig` (`core/lighting.py`) |
| Stylized Material Appearance Presets | No | 15 Presets (`gold`..`holographic`, clearly disclosed as 2D stylized) |
| Composition & 4-Tier Depth Hierarchy | Manual | `CompositionGrid` (`core/composition.py`) |
| Production Profiles A–F | Stock + Motion | All 6 Explicit Profiles (Stock, Premium, Game UI, Textures, VFX, Motion) |
| Procedural Seamless Textures & Sobel Normals | No | Yes (`core/textures_vfx.py` — albedo/height/normal/roughness/ORM) |
| VFX Flipbook Sheets & Keyframe Easing | Basic 1080p MP4 | 4×4 Transparent Flipbooks + Easing + FFmpeg MP4 |
| Headless Unity Export + C# Importer + USS | No | Yes (`exporters/unity.py` + `RazAssetImporter.cs`) |
| Automated Visual QA Gates | Basic | Contrast, Edge Density, Sprite Padding, Seamless Diff |
| Reusable Agent Skill (`raz-art-production`) | No | Installed in `RAZ_STUDIO_Tools`, `.agents/skills`, `.codex/skills` |
