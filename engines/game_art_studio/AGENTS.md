# RAZ Game Art Studio — Agent Operating Guide

## Architecture & Preservation Rules

1. **Dedicated Game Engine**: Keep game sprite, icon, HUD, UI, atlas, and Unity integration logic inside `engines/game_art_studio`. Never bloat Stable V1 (`engines/vector_studio_v1`) or V2 stock collections with game-specific tooling.
2. **Versioned V2 Bridge**: Always import V2 geometry, gradient, lighting, material, and SVG APIs through `engine/v2_bridge.py`. Never duplicate V2 modules or edit Stable V1 / its checkpoint.
3. **Zero Baked Interface Text**: Never bake button labels, numbers, or localized text into UI sprites. Keep text separate for Unity localization (`TextMeshPro`).
4. **Alpha & Atlas Safety**: Always render transparent sprites with edge color dilation (`dilate_alpha_edges=True`) and safe padding so Unity bilinear filtering and mipmaps never create dark fringes.
5. **Separated Modular HUD Bars**: Always export bar tracks, fills, masks, end caps, frames, and overlays separately so runtime `fillAmount` never stretches decorative end caps.
6. **Two-Stage Visual QA Gate**: Always generate and visually inspect representative samples (contact sheets on dark/light/colored backgrounds + 32/48/64/128/256px readability strips) before scaling to full production.
7. **Isolated Unity Testing**: Never modify active Unity game projects without explicit owner authorization. Always verify imports, 9-slice resizing, and HUD screenshots in isolated demo projects.
8. **Commercial Stock Standards**: Never upscale 256px sprites or dump scattered UI controls as commercial stock. Follow `docs/standards/COMMERCIAL_ART_STANDARD.md`, `MARKETPLACE_EXPORT_STANDARD.md`, and `ARTISTIC_ACCEPTANCE_GATE.md` — always stop at the 24-asset sample gate for studio-owner approval before full batch production.
