# Unity Asset Export & VFX Workflow (M5)

## Headless Export (Unity Does Not Need to Be Running)
`exporters/unity.py::export_unity_package_folder(export_root, entries, palette=..., flipbooks=...)` creates:
- `Sprites/` — Transparent PNGs with atlas-safe padding, PPU, pivot metadata
- `UI/` — 9-slice UI panels + `raz_design_tokens.json` + `raz_theme.uss` (UI Toolkit)
- `Textures/` — Seamless sRGB albedo + linear NormalMap + linear roughness & packed channel masks
- `VFX/` — Emission textures + NxM transparent flipbook sprite sheets
- `Editor/RazAssetImporter.cs` — Standard Unity 6 (`6000.3+` / `6000.6+`) `TextureImporter` script
- `unity_asset_manifest.json` — Machine-readable import configuration (sRGB/linear, wrap mode, mipmaps, 9-slice borders, platform max sizes)

## Importing into a Unity Project
1. Copy `RAZ_Art_Export/` into `Assets/RAZ_Art_Export/` of a **test** or explicitly authorized Unity project (NEVER modify Broken Fairytale or NEST ZERO without owner permission).
2. In Unity Editor, run **Tools → RAZ Art Studio → Apply Asset Manifest**.
3. For Profile D textures, remember normal/roughness maps are procedurally derived from synthetic heightfields, not physically measured material scans.
