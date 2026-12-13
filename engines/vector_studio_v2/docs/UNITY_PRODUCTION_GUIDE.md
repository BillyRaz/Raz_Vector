# Unity Production Integration Guide (M5)

## Detected Local Unity Installations
- `6000.3.20f1` (`~/Unity/Hub/Editor/6000.3.20f1`)
- `6000.6.10f1` (`~/Unity/Hub/Editor/6000.6.10f1`)

## Headless Export Structure (`RAZ_Art_Export/`)
- `Sprites/` — Transparent PNG sprites (`Sprite`, `Clamp`, `mipmaps=false`, configurable PPU & pivot).
- `UI/` — 9-slice UI panels (`spriteBorder` L/B/R/T), `raz_design_tokens.json`, and `raz_theme.uss` (UI Toolkit).
- `Textures/` — Seamless sRGB albedo + linear `NormalMap` + linear roughness/ORM masks (`Repeat`, `mipmaps=true`).
- `VFX/` — Emissive rune masks + NxM transparent flipbook sprite sheets (`flipbooks` layout metadata).
- `Editor/RazAssetImporter.cs` — Unity Editor menu `Tools > RAZ Art Studio > Apply Asset Manifest` using standard `UnityEditor.TextureImporter` APIs.
- `unity_asset_manifest.json` — Complete import specification including platform max-size recommendations (Standalone/Android/iOS).

## Safety Policy
Tested exclusively inside isolated temporary project directories (`/tmp/...`). Active game projects (`Broken Fairytale`, `NEST ZERO`) are **never** modified without explicit authorization.
