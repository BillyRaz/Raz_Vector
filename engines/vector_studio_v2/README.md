# RAZ Vector Studio V1

Local-first, pure-vector procedural design and production toolkit built for SteamOS/Linux (Steam Deck OLED) with zero paid dependencies and full **Vector Craft** round-trip integration.

## Features

- **Canonical Vector Scene Graph (`core/scene.py`)**: Single scene representation compiling consistently to SVG 1.1, pure-vector EPSF-3.0 (LanguageLevel 2), JSON scene configs, and high-res PNG/JPEG previews.
- **Pure-Vector Guarantees**: Zero embedded bitmaps, zero silent rasterization, explicit structured reporting of unsupported EPS Level 2 effects, and Cairo-outlined pure-vector typography (adapted from `RAZ-DA-001`).
- **5 Commercial Collections** (V1 includes 1 refined development sample per collection, ready to scale to 10/collection after human artistic review):
  - `business_finance` (`executive_analytics_suite`)
  - `technology_cybersecurity` (`cyber_shield_core`)
  - `abstract_backgrounds` (`waves`)
  - `decorative_patterns` (`art_deco_rosette` — mathematically seamless tile with automated edge-continuity QA & 3×3 preview)
  - `fantasy_scifi_hud` (`arcane_circle` — original astrolabe HUD with transparent game-sprite support)
- **10 Curated Palettes**: `corporate_blue`, `luxury_black_gold`, `emerald_cream`, `cyberpunk_neon`, `pastel_minimal`, `earth_tones`, `monochrome`, `warm_sunset`, `ocean_blue`, `dark_fantasy`.
- **Vector Craft Integration**: Round-trip verified with Vector Craft 0.24.1 (`open-in-vectorcraft` + `vectorcraft-cli` QA). See [docs/VECTOR_CRAFT_INTEGRATION.md](docs/VECTOR_CRAFT_INTEGRATION.md).
- **Offline HTML Gallery**: Self-contained `gallery/index.html` with zero frameworks or external CDNs.

## Quick Start

```bash
python3 raz_vector.py doctor
python3 raz_vector.py collections
python3 raz_vector.py presets
python3 raz_vector.py generate --collection abstract --preset waves --verify-vectorcraft
python3 raz_vector.py generate --collection fantasy --preset arcane_circle --verify-vectorcraft
python3 raz_vector.py contact-sheet --collection all
python3 raz_vector.py gallery
python3 raz_vector.py open-in-vectorcraft
python3 raz_vector.py package --collection fantasy --game-sprites --marketing
```

## Compliance & Provenance

- Every design includes a structured provenance record (`human_review_status`, `marketplace_eligibility_status`, parameters, generator version).
- `illustrator_compatibility` and `marketplace_technical_compliance` are explicitly reported as `unverified` until verified in Adobe Illustrator and cleared under target marketplace contributor policies.
- Preserved original prototype files: `generate.py` and `output/Ocean_Waves_001.eps`.
