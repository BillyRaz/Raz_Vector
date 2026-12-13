# Artistic Benchmark Report — RAZ Vector Studio V2 (M7)

Contact Sheet: `output_benchmarks/benchmark_suite_12_contact_sheet.png`
Summary JSON: `output_benchmarks/reports/benchmark_suite_summary.json`

## 12-Asset Benchmark Results (Steam Deck CPU)
| # | Benchmark | Profile | Render Time | Notes |
| :-: | :--- | :--- | :-: | :--- |
| 01 | Luxury Emerald & Gold Art Deco Frame (V2) | A (Stock Vector) | 1582.6 ms | Preserves V1 `collections_vol3/art_deco.py` geometry; adds radial emerald atmosphere, multi-stop metallic gold gradients, bevels, drop shadows & specular glints. EPS vector-band approximation documented. |
| 02 | Botanical Packaging Illustration | B (Premium Vector) | 505.3 ms | Paper gradient, gold foil border, enamel crest with contact shadow, peonies, roses, eucalyptus & lotus. |
| 03 | Metallic Embossed Gold & Silver Emblem | A (Stock Vector) | 2087.0 ms | Multi-stop gold/silver metallic gradients, embossed drop shadows, bevel/rim & specular glints. |
| 04 | Corporate Cobalt & Cyan Abstract | B (Premium Vector) | 336.0 ms | Smooth layered cobalt/cyan gradients with radial highlight & clean negative space. |
| 05 | Sci-Fi Tactical Game HUD Overlay | C (Game UI + Unity) | 192.4 ms | Translucent glass telemetry bars, recessed shading & tactical reticle. |
| 06 | Dark Fantasy RPG Inventory Panel | C (Game UI + Unity) | 256.0 ms | 4×3 rarity-framed recessed slots, gilded border, 9-slice Unity manifest + USS theme. |
| 07 | Fantasy Health, Mana & Stamina Bars | C (Game UI + Unity) | 214.8 ms | Liquid crimson/sapphire/emerald bars with glass sheen & gilded orbs. |
| 08 | Mobile Game Ability Icon Collection | C (Game UI + Unity) | 319.0 ms | 6 cohesive glowing icons (Fire, Ice, Shield, Bolt, Heal, Heart). |
| 09 | Seamless Stylized Stone Texture Set | D (Textures + Unity) | 8823.0 ms | 512×512 seamless albedo + height + Sobel normal + roughness + packed ORM + 3×3 tile proof (`PASS`). |
| 10 | Arcane Magical Rune Emission Texture | E (VFX + Unity) | 327.3 ms | High-contrast emissive cyan/white arcane rune on black for URP shaders. |
| 11 | Plasma Energy Shield VFX Sprite | E (VFX + Unity) | 391.4 ms | Transparent hexagonal Fresnel energy shield sprite (`PASS`). |
| 12 | Animated Magic Circle 4×4 Flipbook | E+F (VFX+Motion) | 853.7 ms | 16 seamless rotating frames packed into 1024×1024 transparent flipbook + H.264 MP4 loop. |

**Total Suite Time:** ~17 seconds end-to-end on Steam Deck CPU.
**Human Visual Inspection:** Contact sheet directly inspected; all 12 benchmarks display crisp hierarchy, distinct visual styles, smooth gradients, and zero seamless tiling artifacts.
