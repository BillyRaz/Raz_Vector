# RAZ Vector

**Native procedural art production for SteamOS, Windows and Android ARM64.**
No paid image APIs, no external generators, no cloud dependency — every asset is built
from vector geometry, material models and lighting rigs running locally on CPU.

This repository is the consolidated, portable home of the RAZ Studio art system. It was
migrated from the production directories on the Steam Deck without rewriting the engines.

---

## Engines

| Engine | Entry point | Version | Produces |
|---|---|---|---|
| **Vector Studio V1** (stable) | `python3 raz_vector.py` | 1.0.0 | Commercial stock vectors: SVG master, pure-vector EPS Level 2, PNG/JPG, JSON scene, QA report, seamless tiles, offline HTML gallery |
| **Vector Studio V2** (experimental) | `python3 raz_art.py` | 2.0.0-experimental | Native SVG gradients, 2D lighting/bevels, 15 materials, 6 output profiles, seamless PBR textures, VFX flipbooks, Unity export, motion graphics |
| **Game Art Studio** | `python3 raz_game_art.py` | 1.1.0 | RPG item & ability icons, shop/currency art, modular HUD bars, 9-slice UI kits, sprite atlases, Unity 6 import packages |

```text
Raz_Vector/
├── AGENTS.md                  ← agent operating manual (read this first)
├── engines/
│   ├── vector_studio_v1/      5 collections · 90 presets · 10 palettes
│   ├── vector_studio_v2/      6 profiles · 15 materials · 5 locked palettes
│   └── game_art_studio/       8 themes · 5 rendering profiles · 90+ generators
├── skills/                    OpenCode/agent skills for both production families
├── docs/                      architecture, CLI, install, compatibility, licensing
│   └── standards/             commercial acceptance & marketplace rules
├── examples/gallery/          verified output from these engines
├── scripts/                   install, verify, smoke-test helpers
├── tests/                     cross-engine integration tests
└── requirements/              Python + system tool manifests
```

---

## What it can actually do

Verified in this repository (see `examples/gallery/` and `docs/VERIFICATION.md`):

- **Vector illustration** — layered Bézier ocean horizon, 12 MP, SVG + EPS + PNG, zero rasters
- **Ornamental / seamless** — Art Deco rosette tile with automated edge-continuity QA and 3×3 proof
- **Fantasy game sprite** — astrolabe HUD with transparent PNG output
- **Premium vector** — gold/silver metallic emblems with real gradient + specular lighting
- **Game UI** — sci-fi HUD, inventory panel, 9-slice buttons and panels, modular HUD bars
- **Ability & item icons** — 18 ability families, 25 item subjects, 5 artistic rendering profiles
- **Procedural textures** — seamless albedo + height + Sobel normal + roughness + packed mask
- **VFX** — Arcane rune emission sprite, plasma shield, 4×4 flipbook sheet + looping MP4
- **Unity** — atlas packing, `unity_game_art_manifest.json`, `RazGameArtImporter.cs`, `raz_theme.uss`
- **Determinism** — identical seed produces byte-identical SVG

## Quick start (Linux / SteamOS)

```bash
sudo pacman -S --needed python python-cairo librsvg ghostscript ffmpeg   # Arch/SteamOS
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector

python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor

# first artwork
cd engines/vector_studio_v1
python3 raz_vector.py generate --collection abstract_backgrounds --preset waves \
  --seed 42 --formats svg,eps,png --name first_artwork
```

See `INSTALL_LINUX.md`, `INSTALL_WINDOWS.md`, `INSTALL_ANDROID_ARM64.md`.

## Documentation

| Document | Purpose |
|---|---|
| `AGENTS.md` | How an agent should operate the engines, art direction rules |
| `ART_PRODUCTION_GUIDE.md` | Human walkthrough: styles, seeds, export profiles, QA |
| `AGENT_SKILLS_GUIDE.md` | Installing `skills/` into OpenCode / other harnesses |
| `MOBILE_COMPATIBILITY.md` | Honest ARM64/Android status and limitations |
| `docs/standards/` | Commercial art standard, marketplace export, EPS rules, acceptance gate |
| `docs/LICENSING.md` | Third-party licences and redistribution position |
| `docs/VERIFICATION.md` | Exactly what was tested, what passed, what did not |

## Requirements

- Python 3.10+ (verified on 3.14)
- `pycairo` (only hard Python dependency)
- `rsvg-convert` (Game Art rendering), `ghostscript` (EPS QA), `ffmpeg` (motion/VFX)
- Optional: Vector Craft / Effect Craft AppImages for SVG round-trip and GUI hand-off

## Repository status

Private. `engines/`, `skills/`, `docs/standards/` and `examples/gallery/` are the
migrated production system. The authoritative originals remain at
`/home/deck/RAZ_STUDIO/` on the Steam Deck and were not modified by this migration.
