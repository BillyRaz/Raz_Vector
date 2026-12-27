# RAZ Vector

**Native procedural vector, game-art, texture and VFX production for Linux, Windows and Android ARM64.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements/base.txt)
[![CI](https://github.com/BillyRaz/Raz_Vector/actions/workflows/tests.yml/badge.svg)](https://github.com/BillyRaz/Raz_Vector/actions/workflows/tests.yml)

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

## Requirements

Most install problems come from a missing **system tool** or from running a venv without
`pycairo`. Check this table before opening an issue.

| Requirement | Needed for | Install (Linux / SteamOS) |
|---|---|---|
| **Python 3.10+** | All engines (verified on 3.14) | `python` |
| **pycairo** | Required Python package; PNG/JPEG previews and Cairo backend | `pip install -r requirements/base.txt` |
| **Cairo headers + `pkg-config`** | Building `pycairo` from source | `cairo pkgconf` (Arch) · `libcairo2-dev pkg-config` (Debian/Ubuntu) |
| **`rsvg-convert`** | SVG → PNG rendering for V1/V2 previews and **required** Game Art sprites | `librsvg` (Arch) · `librsvg2-bin` (Debian/Ubuntu) |
| **Ghostscript (`gs`)** | EPS syntax check and EPS → PNG QA rendering | `ghostscript` |
| **FFmpeg** | **Motion/VFX video export** (MP4, WebM/GIF), animation previews, and JPEG encoding fallback when `cjpeg` is absent | `ffmpeg` |
| `cjpeg` | Optional JPEG encoder when FFmpeg is not installed | `libjpeg-turbo` (Arch) · `libjpeg-turbo-progs` (Debian/Ubuntu) |
| `pdftoppm` | Optional PDF raster checks | `poppler` (Arch) · `poppler-utils` (Debian/Ubuntu) |
| Inkscape | Optional extra SVG preview backend | `inkscape` |
| DejaVu / Noto fonts | Recommended for readable text and fallbacks | `ttf-dejavu` / `noto-fonts` |
| Vector Craft / Effect Craft | Optional SVG round-trip and GUI hand-off; **not bundled** | See [`tools/vector_craft/README.md`](tools/vector_craft/README.md) |

**What works without FFmpeg?** Static SVG, EPS and PNG generation, procedural textures,
sprite atlases and Game Art icons all work without FFmpeg. Install FFmpeg if you need
MP4/WebM/GIF animation export, the VFX video path, or if `cjpeg` is not installed.

Machine-readable manifests live in [`requirements/base.txt`](requirements/base.txt) and
[`requirements/system-tools.txt`](requirements/system-tools.txt).

---

## Install

### Linux / SteamOS quick start

```bash
# Arch / SteamOS packages
sudo pacman -S --needed python python-pip cairo pkgconf librsvg ghostscript ffmpeg \
  libjpeg-turbo poppler

# Debian / Ubuntu equivalent
# sudo apt update && sudo apt install -y python3 python3-pip python3-venv pkg-config \
#   libcairo2-dev librsvg2-bin ghostscript ffmpeg libjpeg-turbo-progs poppler-utils \
#   fonts-dejavu-core

git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/base.txt

python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor
```

All three `doctor` commands should report `cairo`/`pycairo` and the installed tools.
FFmpeg should show a version when video/motion output is needed. The Android/PRoot
workspace on the original device requires the venv because its bare `python3` has no
`pycairo`; activating `.venv` first is always the safest habit.

Platform guides:

- [`INSTALL_LINUX.md`](INSTALL_LINUX.md) — Arch/SteamOS, Debian/Ubuntu, Fedora, troubleshooting
- [`INSTALL_WINDOWS.md`](INSTALL_WINDOWS.md) — native CPython + MSYS2 Cairo route (documented, not yet verified end-to-end)
- [`INSTALL_ANDROID_ARM64.md`](INSTALL_ANDROID_ARM64.md) — Termux + Ubuntu PRoot mobile setup
- [`MOBILE_COMPATIBILITY.md`](MOBILE_COMPATIBILITY.md) — honest status matrix and limitations

### Verify the install

```bash
source .venv/bin/activate     # if you created a venv
bash scripts/run_all_tests.sh # 46 tests across all engines + migration checks
python3 scripts/smoke_art.py  # 16 end-to-end artwork checks
```

Expected: `ALL SUITES PASSED` and `16/16 checks passed`. The four production-artifact
tests skip by design in a source-only checkout. See [`docs/VERIFICATION.md`](docs/VERIFICATION.md)
for exact captured results and known gaps.

### First artwork

```bash
cd engines/vector_studio_v1
python3 raz_vector.py generate \
  --collection abstract_backgrounds --preset waves \
  --seed 42 --formats svg,eps,png --preview-width 1600 --name first_artwork
```

Outputs land in `engines/vector_studio_v1/output/` (git-ignored):

```text
output/masters/first_artwork.svg
output/eps/first_artwork.eps
output/png/first_artwork_full.png
output/png/first_artwork_transparent.png
output/reports/first_artwork_report.json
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

![RAZ Vector V2 benchmark contact sheet](examples/gallery/v2_premium/benchmark_contact_sheet.png)

More examples and regeneration commands: [`examples/gallery/README.md`](examples/gallery/README.md).

## Supported environments

| Platform | Status |
|---|---|
| SteamOS / Linux x86-64 | ✅ Verified (baseline) |
| Android ARM64 (Ubuntu PRoot) | ✅ Verified 2026-12-14 (tests, smoke art, mobile animation QA) |
| Windows x86-64 | ⚠️ Documented, not yet verified end-to-end |

No GPU, paid API or network service is required at runtime. Everything is CPU-only
Python + Cairo + the optional command-line tools listed above.

## Documentation

| Document | Purpose |
|---|---|
| [`AGENTS.md`](AGENTS.md) | How an agent should operate the engines, art direction rules |
| [`ART_PRODUCTION_GUIDE.md`](ART_PRODUCTION_GUIDE.md) | Human walkthrough: styles, seeds, export profiles, QA |
| [`AGENT_SKILLS_GUIDE.md`](AGENT_SKILLS_GUIDE.md) | Installing `skills/` into OpenCode / other harnesses |
| [`MOBILE_COMPATIBILITY.md`](MOBILE_COMPATIBILITY.md) | Honest ARM64/Android status and limitations |
| [`docs/standards/`](docs/standards/) | Commercial art standard, marketplace export, EPS rules, acceptance gate |
| [`docs/LICENSING.md`](docs/LICENSING.md) | Repository licence and third-party notices |
| [`docs/VERIFICATION.md`](docs/VERIFICATION.md) | Exactly what was tested, what passed, what did not |
| [`CHANGELOG.md`](CHANGELOG.md) | Version history |

## License

Repository source code, documentation and example gallery are released under the
[MIT License](LICENSE). Third-party tools such as FFmpeg, Ghostscript, librsvg, Inkscape,
Vector Craft and Effect Craft are not bundled and remain under their own licences. See
[`docs/LICENSING.md`](docs/LICENSING.md) for the full notices and redistribution notes.

## Repository status

**Public, MIT-licensed.** `engines/`, `skills/`, `docs/standards/` and `examples/gallery/`
are the migrated production system. The original production directories on the Steam
Deck were not modified by this migration.
