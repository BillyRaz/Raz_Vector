# ART PRODUCTION GUIDE

A practical walkthrough of the RAZ Vector pipeline: what to pick, how to make it look
intentional, and how to ship it without breaking the studio standards.

Companion documents: `AGENTS.md` (agent rules), `skills/*` (workflow skills),
`docs/standards/*` (commercial acceptance criteria).

---

## 1. The four output families

| Family | Engine | Typical deliverable | Size |
|---|---|---|---|
| Stock vector | V1 | SVG + pure-vector EPS + preview PNG + QA report | 4000×3000 (12 MP) default |
| Premium vector | V2 | SVG with native gradients + PNG previews | profile-dependent, ≥15 MP for Adobe |
| Game sprite | Game Art | SVG source + PNG at 256/128/64/48/32 | POT, transparent |
| Texture / VFX / motion | V2 | PNG map set, flipbook sheet, MP4 | 512–2048, 4×4 frames, 1080p |

Never mix them: a 256 px game sprite is not a stock illustration, and an experimental V2
composition must not enter a published V1 volume.

---

## 2. Picking a palette and style

### V1 — 10 curated palettes, 90 presets, 5 collections

```
business_finance          corporate_blue, emerald_cream, pastel_minimal, ocean_blue
technology_cybersecurity  cyberpunk_neon, ocean_blue, emerald_cream
abstract_backgrounds      ocean_blue, luxury_black_gold, emerald_cream, monochrome
decorative_patterns       luxury_black_gold, emerald_cream, warm_sunset
fantasy_scifi_hud         cyberpunk_neon, dark_fantasy, luxury_black_gold
```

```bash
python3 raz_vector.py collections     # collection + preset + palette inventory
python3 raz_vector.py presets         # one line per preset with its default palette
```

### V2 — 5 locked style palettes, 15 materials

`dark_fantasy_rpg`, `emerald_gold_luxury`, `scifi_cyan_hud`, `botanical_editorial`,
`corporate_cobalt`.

Materials: `gold`, `silver`, `copper`, `brushed_metal`, `polished_metal`, `ceramic`,
`enamel`, `glass`, `neon`, `holographic`, `leather`, `fabric`, `paper`, `stone`, `wood`.

```bash
python3 raz_art.py list-presets
```

### Game Art — 8 themes × 5 rendering profiles

Themes set colour, rarity ramp and light direction:
`broken_fairytale`, `dark_fantasy_gothic`, `high_fantasy_gold`, `scifi_tactical`,
`cyberpunk_neon`, `stylized_mobile_rpg`, `clean_modern_strategy`, `medieval_leather_iron`.

Rendering profiles are independent of theme and set *artistic sophistication*:

| Profile | Character | Use for |
|---|---|---|
| `stylized_casual` | bold silhouettes, dark ink outline (V1.0 baseline) | casual/mobile |
| `premium_painted` | painterly shading, tinted contours | premium RPG |
| `gothic_premium` | engraved aged metal, AO crevices, rivets | dark fantasy |
| `tactical_precision` | machined chamfers, thin seams | sci-fi / military |
| `anime_fantasy` | stepped cel shading, hue-shifted outline | anime / JRPG |

Mixing a sci-fi theme with `gothic_premium` is legitimate and often useful (ornate
tech); mixing two *themes* is not — pick one and let the profile do the rest.

---

## 3. Seeds are art direction

A seed is not noise; it is the composition variant. The same preset at different seeds
produces genuinely different layouts.

```bash
# explore 6 variants quickly, low-cost previews only
for s in 1 2 3 4 5 6; do
  python3 raz_vector.py generate --collection abstract_backgrounds --preset waves \
    --seed $s --formats svg --preview-width 700 --name waves_s$s
done
```

Determinism guarantee: same engine + preset + seed + parameters ⇒ **byte-identical SVG**
(verified; see `docs/VERIFICATION.md`). That makes a chosen seed a reproducible
production instruction, not a lucky accident.

Keep a record per asset: `preset | palette | seed | density | parameters | reviewer`.
Without it you cannot reproduce your best output.

---

## 4. Output profiles

### V1 `--formats`

`svg,eps,png,jpg` — comma separated. `png` always emits a full and a transparent
variant. `--preview-width` controls raster resolution only; the vector master is always
4000×3000 unless `--width/--height` are set.

Seamless collections also emit a `_3x3_tile.png` proof plus an automated edge-continuity
check in the report.

### V2 profiles A–F

| Profile | Code | Best for |
|---|---|---|
| `stock_pure_vector` | A | marketplace SVG + EPS Level 2, Ghostscript QA |
| `premium_vector` | B | gradients, lighting, hero illustrations |
| `game_ui` | C | transparent sprites, 9-slice, WCAG contrast, Unity USS |
| `game_textures` | D | seamless albedo/height/normal/roughness/mask |
| `game_vfx` | E | emissive runes, flipbook sheets, URP metadata |
| `motion_graphics` | F | keyframes, PNG sequences, MP4/WebM |

### Game Art

```bash
--sizes 256,128,64,48,32        # sprite ladder
--profile gothic_premium        # rendering sophistication
--outline-mode dark_ink|tinted|tinted_dark|colored|none
--outline-scale 0.4             # thickness multiplier
--plate                          # add a rarity plate (off by default)
```

---

## 5. Quality gate (do not skip)

### Technical

```bash
python3 raz_vector.py validate output/eps/design.eps
python3 raz_art.py validate output/png/preview.png
python3 raz_game_art.py validate output/item/item_256.png
```

V1 reports must show:

```json
"valid_eps_syntax": "PASS",
"ghostscript_rendering": "PASS",
"vector_geometry_integrity": "PASS",
"illustrator_compatibility": "unverified",
"marketplace_technical_compliance": "unverified"
```

`unverified` is correct unless you actually opened the file in Illustrator 8/10 and
checked marketplace policy. Never flip it to `PASS` because Ghostscript succeeded.

### Artistic (mandatory)

Open the rendered PNG and look at it. Check:

1. **Silhouette** — readable at 32 px for sprites, at thumbnail size for illustrations.
2. **Value structure** — at least three distinguishable depth layers.
3. **Contrast** — holds on dark *and* light backgrounds.
4. **Consistency** — one light direction, one palette logic, one line-weight family.
5. **Craft** — no accidental overlaps, no clipped 9-slice borders, no dark fringe on
   alpha edges, no stray text.
6. **Intent** — could this have been produced by "six circles and four lines"? If yes,
   iterate before exporting.

Record `PASS`/`WARN` honestly. `WARN` is not a pass.

---

## 6. Avoiding generic primitive art

The failure mode is real and easy to detect: flat fills, one shape family, centred
composition, default palette. The countermeasures, in the order that matters:

1. **Depth stack** — background / midground / foreground / lighting, always three+ layers.
2. **Material** — replace flat fills with `gold`, `brushed_metal`, `leather`, `neon`, etc.
3. **Light** — bevel + rim + specular + contact shadow, one consistent direction.
4. **Motif layers** — primary motif → ornament → texture/grain → accent glints.
5. **Asymmetry with purpose** — offset the focal point, vary density, use negative space.
6. **Style memory** — encode a good motif in the generator so the next asset inherits it.
7. **Self-review** — compare against `examples/gallery/`; if yours is weaker, redo it.

---

## 7. Batch production and the sample gate

Hard rule: **do not exceed 24 assets in a commercial collection before approval.**

```bash
# 1. samples only
python3 raz_vector_vol2.py --collection christmas_winter --preview-width 1200

# 2. build the review sheet
python3 raz_vector.py contact-sheet --help

# 3. studio-owner review → SAMPLE_GATE_APPROVED.json

# 4. only then, full volume
```

`core/quality_gate.py::require_sample_gate_approval` enforces this in code for V2.
See `docs/standards/ARTISTIC_ACCEPTANCE_GATE.md`.

---

## 8. Exporting game-ready assets

```bash
# sprite ladder
python3 raz_game_art.py build-item --item sword --theme dark_fantasy_gothic \
  --profile gothic_premium --rarity epic --sizes 256,128,64,48,32 --out out/sword

# full themed kit + atlas + Unity package
python3 raz_game_art.py build-theme --theme dark_fantasy_gothic --out out/theme
python3 raz_game_art.py build-atlas --src out/sword --out-png out/atlas.png \
  --out-json out/atlas.json --padding 2
python3 raz_game_art.py export-unity --help
```

The Unity package contains:

```
unity_game_art_manifest.json     sprite metadata + bottom-left slicing coordinates
Editor/RazGameArtImporter.cs     import settings (point, no compression artefacts, 9-slice)
Runtime/RazModularBarController.cs
UI/raz_theme.uss                 UI Toolkit theme
```

Nine-slice sprites carry `--plate` off and zero baked text; labels belong in
TextMeshPro so localisation works.

---

## 9. Packaging and provenance

```bash
python3 raz_vector.py package --help     # commercial ZIP + provenance
python3 raz_art.py package ...           # V2 equivalent (see docs/CLI_REFERENCE.md)
```

Every packaged asset carries a provenance record (engine version, preset, seed,
parameters, generated timestamp, QA statuses). Keep it — marketplace review and
internal reproduction both depend on it.

---

## 10. Common mistakes

| Mistake | Consequence | Fix |
|---|---|---|
| Changing a V1 preset while experimenting | breaks published-volume reproducibility | branch or use V2 |
| Upscaling a 256 px sprite into stock art | instant rejection | compose at vector scale via `generators/commercial_stock.py` |
| Treating a technical PASS as artistic approval | ships weak work | human look at the PNG, every time |
| Hardcoding `#RRGGBB` outside a palette | art direction drift | use a locked palette + explicit accent |
| Baking UI labels into sprites | untranslatable UI | keep text in TextMeshPro |
| Exporting EPS at 900×675 and inflating it | marketplace rejection | use the permanent marketplace profiles |
| Committing `output/` or `runtime/` | repo bloat, binary noise | `.gitignore` already covers it |
| Claiming ARM64 works untested | broken handoff | run `scripts/smoke_art.py` on device first |
