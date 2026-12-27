# INSTALL — Linux / SteamOS (Steam Deck)

Reference environment: SteamOS 3.x (Arch-based), Python 3.14.6, Cairo 1.29, Ghostscript
10.07, rsvg-convert 2.62. This is the environment the engines were built and verified on.

---

## 1. System packages

### SteamOS / Arch

```bash
sudo pacman -S --needed \
  python python-pip cairo pkgconf \
  librsvg ghostscript ffmpeg libjpeg-turbo poppler
```

> On a stock Steam Deck the root filesystem is read-only and is reset by OS updates.
> Two supported options:
> - **Disable the read-only lock:** `sudo steamos-readonly disable` (changes are lost on the
>   next major SteamOS update).
> - **Preferred:** install into a user location — `python -m venv` and `distrobox`/`podman`
>   both survive OS updates. A venv needs only `pycairo` from the distro or built against
>   the system `libcairo2`.

### Debian / Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-cairo pkg-config \
  libcairo2-dev librsvg2-bin ghostscript ffmpeg libjpeg-turbo-progs poppler-utils
```

### Fedora

```bash
sudo dnf install -y python3 python3-pip python3-cairo-devel cairo-devel \
  librsvg2-tools ghostscript ffmpeg libjpeg-turbo-utils poppler-utils
```

## 2. Repository

```bash
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector
```

No `pip install -e .` step is required — the engines run directly from their own
directories and resolve each other as siblings. If you want an isolated interpreter:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/base.txt
```

## 3. Verify

```bash
python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor
```

Expected (abridged):

```json
{ "python": "3.14.x",
  "tools": { "ghostscript": {"version": "10.07.1"},
             "rsvg_convert": {"version": "rsvg-convert version 2.62.3"},
             "ffmpeg": {"version": "ffmpeg version 8.x"} },
  "python_modules": { "cairo": "1.29.0" } }
```

`cairo: null` means PNG rendering will fail — fix pycairo before continuing.
`vectorcraft: available: false` is fine; it is optional.

## 4. First artwork

```bash
cd engines/vector_studio_v1
python3 raz_vector.py generate \
  --collection abstract_backgrounds --preset waves \
  --seed 42 --formats svg,eps,png --preview-width 1600 --name first_artwork
```

Outputs land in `engines/vector_studio_v1/output/` (git-ignored):

```
output/masters/first_artwork.svg
output/eps/first_artwork.eps
output/png/first_artwork_full.png
output/png/first_artwork_transparent.png
output/reports/first_artwork_report.json
```

## 5. Full verification

```bash
bash scripts/run_all_tests.sh     # 29 engine tests + 17 migration tests
python3 scripts/smoke_art.py      # 16 end-to-end artwork checks
```

## 6. Optional: Vector Craft / Effect Craft

```bash
# AppImages in ~/Downloads are auto-discovered
ls ~/Downloads/vectorcraft-*.appimage ~/Downloads/effectcraft-*.appimage
# override the search location if they live elsewhere
export RAZ_ART_DOWNLOADS_DIR="$HOME/Applications"
```

Without them the engines still produce SVG/EPS/PNG; only the GUI hand-off and CLI
round-trip verification are unavailable.

## 7. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: cairo` | pycairo missing | install `python-cairo`, or `pip install pycairo` with `libcairo2-dev` + `pkg-config` |
| `rsvg-convert: not found` | librsvg absent | install `librsvg2-bin` / `librsvg` — Game Art sprites need it |
| QA report `ghostscript_rendering: FAIL` | `gs` missing or broken | install `ghostscript`; confirm `gs --version` |
| `ffmpeg` step skipped | ffmpeg absent | install `ffmpeg` (only motion/VFX/MP4 need it) |
| Fonts render as boxes | Cairo font fallback | install `ttf-dejavu` / `noto-fonts` |
| Vector Craft not detected | AppImage not in Downloads | set `RAZ_ART_DOWNLOADS_DIR` or place the AppImage in `~/Downloads` |
