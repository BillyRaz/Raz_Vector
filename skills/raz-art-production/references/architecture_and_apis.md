# RAZ Vector Studio V2 — Architecture & Core APIs

## Canonical Scene & Gradients (`core/scene.py`, `core/gradients.py`)
```python
from core.scene import Scene
from core.style import Style
from core.gradients import metallic_gold_gradient, soft_radial_glow

scene = Scene(width=4000, height=3000, background="#0A1D17", title="My Asset")
g_gold = scene.add_gradient(metallic_gold_gradient("gold_main", angle_deg=35.0))
layer = scene.add_layer("Focal")
layer.add_rect(400, 400, 3200, 2200, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=12), rx=32)
```
- **SVG (`exporters/svg.py`):** Emits native `<linearGradient>` / `<radialGradient>` in `<defs>`.
- **EPS (`exporters/eps.py`):** Pure-vector Level 2 deterministic clipped color-band approximation (24 bands) with explicit entries in `EPSExportResult.unsupported_effects`. Never silently rasterizes.

## Color & Contrast (`core/color_system.py`)
- `contrast_ratio(fg, bg)`, `validate_ui_contrast(fg, bg)`, `ensure_contrast(fg, bg, min_ratio=4.5)`
- `generate_harmony(base_hex, mode="analogous"|"complementary"|"triadic"|"split_complementary")`
- `derive_tone_ramp(base_hex, warm_light=True)` -> `{highlight, light, midtone, shadow, deep_shadow, rim}`
- `BUILTIN_STYLE_PALETTES`: `emerald_gold_luxury`, `dark_fantasy_rpg`, `scifi_cyan_hud`, `botanical_editorial`, `corporate_cobalt`.

## 2D Artistic Lighting & Materials (`core/lighting.py`, `core/materials.py`, `core/composition.py`)
- `LightingRig(direction_deg=315.0, intensity=0.8, shadow_offset=20.0, shadow_softness=3, rim_strength=0.5)`
- Functions: `add_drop_shadow`, `add_contact_shadow`, `add_bevel_and_rim`, `add_specular_glint`, `add_inner_edge_shading`.
- 15 Stylized Material Presets (`get_material(name)`): `gold`, `silver`, `copper`, `brushed_metal`, `polished_metal`, `glass`, `ceramic`, `paper`, `fabric`, `leather`, `stone`, `wood`, `enamel`, `neon`, `holographic`.
- `CompositionGrid(w, h).setup_depth_layers(scene)` creates 4 depth tiers (`background`, `midground`, `foreground`, `lighting`).
