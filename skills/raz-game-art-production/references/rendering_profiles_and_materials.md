# RAZ Game Art Studio V1.1 — Rendering Profiles, Material Detailing & Advanced Controls

## 1. Selecting a Rendering Profile (`engine/rendering_profiles.py`)

Rendering profiles are **independent of theme color palettes**. Pair any of the built-in themes with any of the 5 profiles:

| Profile ID | Artistic Character | Outline Treatment | Key Material Controls |
|---|---|---|---|
| `stylized_casual` | Accepted V1.0 baseline (bold cartoon shapes) | `dark_ink`, scale `1.0` | Clean V1.0 geometry (`use_v1_baseline=True`) |
| `premium_painted` | Layered painterly shading & rich value depth | `tinted`, scale `0.40` | High `painterly_glaze` (`0.75`), `ao_strength` (`0.68`), subtle `raster_grain` (`0.028`) |
| `gothic_premium` | Engraved aged metal & architectural ornament | `tinted_dark`, scale `0.46` | Max `engraving_density` (`0.95`), `ao_strength` (`0.80`), `surface_wear` (`0.60`), `ornament_scale` (`1.22`) |
| `tactical_precision` | Sharp futuristic industrial plates & seams | `tinted_dark`, scale `0.30` | `hard_edge_factor` (`1.0`), crisp bevels, glowing fuller/tech accents, low wear |
| `anime_fantasy` | Refined stepped cel shading & vivid highlights | `colored`, scale `0.52` | `cel_steps` (`3`), hue-shifted colored outlines, `specular_strength` (`0.96`), zero raster grain |

## 2. Advanced Rendering Controls

Override any profile parameter via CLI flags (`--outline-mode`, `--outline-scale`) or Python `get_profile(...)`:
- **Outline modes:** `dark_ink`, `tinted`, `tinted_dark`, `colored`, or `none` (outline-free rendering).
- **Variable outline thickness:** Automatically scales by structural role (`outer`, `inner`, `detail`, `micro`).
- **Material & surface detailing (`generators/materials_art.py`):**
  - `make_clipped_group`: clips all interior glazes, textures, wear, and engravings strictly to the silhouette so outer edges stay razor-sharp.
  - `register_rich_metal_gradient`: 7-stop anisotropic metallic shading (or crisp stepped cel bands when `cel_steps > 0`).
  - `draw_engraved_path`: double-pass carved dark channel + bright catch-light lip.
  - `draw_wood_planks`: individual plank bevels, curved wood grain fibers, and knots.
  - `draw_leather_stitching`: recessed stitch channel + warm linen saddle stitching.
  - `draw_crystal_gem_premium`: multi-plane refraction facets, internal caustic bounce, and 4-point specular stars.
  - `draw_ambient_occlusion` & `draw_painterly_glaze`: crevice depth and controlled translucent glaze passes.
  - `draw_surface_wear_scratches` & `draw_rivet`: battle wear and multi-layer domed rivets.
- **Controlled raster micro-grain (`engine/renderer.py`):** Deterministic alpha-bounded luminance micro-grain (`raster_grain`) automatically applies only at `>=96px` and disables at `<=64px` to keep 32px/64px icons noise-free.

## 3. Upgraded Subject & UI Systems (V1.1)

- **Items (`generators/items_premium.py`):** Dual-bevel greatswords with engraved fullers and wrapped grips; layered riveted shields with material thickness; multi-plate knight helms with flowing plumes and breathing perforations; fluted glass potions with wall thickness, liquid meniscus, and cork/brass closures; 3/4 grimoire spellbooks with gilded pages, stitched leather, and brass corner clasps.
- **Shop & Economy (`generators/shop_premium.py`):** True three-quarter perspective treasure chests (wood planks, metal reinforcement straps, visible hinges, lock escutcheon, overflowing treasure) and multi-layer embossed gold currency piles.
- **Action-Oriented Abilities (`generators/abilities_premium.py`):** Directional fireball projectile, ice lance with fractured crystals, branching lightning strike, sweeping sword slash, healing magic with luminous particles, dark magic vortex, shield impact with fractured energy, and corrosive poison projectile.
- **Modular HUD Bars (`generators/bars_premium.py`) & Premium UI (`generators/ui_premium.py`):** Sculpted architectural end caps, layered engraved rails, distinct non-rectangular button/panel silhouettes, corner hardware with rivets/gems, full 6-state interaction feedback, and preserved modular layers & 9-slice borders.

## 4. Checkpoint & Benchmark Governance

- **V1.0 Recoverable Checkpoint:** `engines/game_art_studio_V1_0_Checkpoint`
- **V1.0 64-Asset Baseline:** `engines/game_art_studio/output_benchmark_64/` (preserved untouched).
- **V1.1 12-Asset Upgrade Benchmark:** Run `python3 engines/game_art_studio/raz_game_art.py benchmark-v1-1` to produce upgraded sprites and side-by-side comparison sheets in `output_benchmark_v1_1/previews/`. Require manual artistic acceptance before expanding full 64-asset production.
