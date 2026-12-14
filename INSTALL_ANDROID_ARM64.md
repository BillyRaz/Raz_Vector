# INSTALL — Android ARM64 (Termux + Ubuntu PRoot)

Target device class: Android phone/tablet used as a mobile workstation, ARM64,
~8 GB RAM, no guaranteed GPU acceleration, Python 3.14, Blender 5.0, Godot 4.8,
OpenCode.

> **Status: verified end-to-end on Android ARM64 (Ubuntu 26.04 PRoot), 2026-12-14.**
> Environment: Python 3.14.4 in the repository venv, pycairo 1.29.2, Cairo 1.29.2,
> rsvg-convert 2.61.3, Ghostscript 10.06.0, FFmpeg 8.0.1, 7.5 GB RAM.
> `run_all_tests.sh` passed (46 tests, 42 passed, 4 skipped), `smoke_art.py`
> passed **16/16**, and six native V2 animation cases rendered on-device. Evidence:
> `/sdcard/Download/RAZ_Mobile/Animation_QA/`; details in `docs/VERIFICATION.md` §10
> and `docs/ANIMATION_QUALITY_REPORT.md`.
>
> **Venv is mandatory.** The system `python3` on this image does not import pycairo.
> Run `source .venv/bin/activate` (or `.venv/bin/python3`) before any engine command.

Everything runs on CPU. The engines are pure Python + Cairo; there is no CUDA, no
Metal, no external API.

---

## 1. Termux base

Install **Termux from F-Droid** (the Play Store build is outdated and its package
repository is broken for this use case).

```bash
pkg update && pkg upgrade -y
pkg install -y proot-distro git
termux-setup-storage        # grant storage permission once
```

Give Termux a wake-lock so Android does not freeze long renders:

```bash
termux-wake-lock
```

## 2. Ubuntu PRoot

```bash
proot-distro install ubuntu
proot-distro login ubuntu
```

Inside the container you are `root` on Ubuntu ARM64 with `/home` shared.

## 3. Toolchain and libraries

```bash
apt update && apt upgrade -y
apt install -y \
  python3 python3-venv python3-dev python3-pip \
  build-essential pkg-config \
  libcairo2-dev \
  librsvg2-bin \
  ghostscript \
  ffmpeg \
  libjpeg-turbo-progs \
  poppler-utils \
  git ca-certificates fonts-dejavu-core
```

Sizes to expect: PRoot Ubuntu ~400 MB, toolchain ~600 MB, Python venv + pycairo
~250 MB. Budget ~2 GB free before you start.

### Python 3.14

Ubuntu 24.04 ships Python 3.12, which is supported by all three engines. If you
specifically need 3.14 (to match Blender/Godot tooling on the device), build it:

```bash
apt install -y libssl-dev libbz2-dev libreadline-dev libsqlite3-dev \
  libffi-dev zlib1g-dev liblzma-dev tk-dev
cd /tmp
curl -LO https://www.python.org/ftp/python/3.14.4/Python-3.14.4.tgz
tar xf Python-3.14.4.tgz && cd Python-3.14.4
./configure --enable-optimizations --with-ensurepip=install
make -j"$(nproc)"          # ~25-40 min on a phone; run under wake-lock
make altinstall
python3.14 --version
```

Using the distro 3.12 is significantly faster to set up and fully supported.

## 4. Install RAZ Vector

```bash
cd ~
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements/base.txt     # builds pycairo against libcairo2-dev
```

If the pycairo build fails, it is almost always a missing header:

```bash
pkg-config --cflags --libs cairo         # must print -I... -lcairo
python3 -c "import cairo; print(cairo.version)"
```

## 5. Verify

```bash
python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor
```

You should see `cairo` populated, `rsvg_convert` and `ghostscript` paths present, and
`vectorcraft`/`effectcraft` **available: true** with versions. On the verified device
they resolve to native Linux ARM64 binaries at `/usr/bin` (symlinked from each
engine's `runtime/bin/`): VectorCraft `0.25.3`, EffectCraft `0.26.0`.

There is still no ARM64 AppImage upstream; the AppImage column stays unavailable.
The native CLI is a different distribution and does not block SVG/EPS/PNG output.

If `python3 -c "import cairo"` fails, you are using the system interpreter instead of
the venv:

```bash
source .venv/bin/activate
python3 -c "import cairo; print(cairo.version)"
```

## 6. First artwork on the phone

```bash
cd engines/vector_studio_v1
python3 raz_vector.py generate \
  --collection abstract_backgrounds --preset waves \
  --seed 42 --width 2000 --height 1500 \
  --formats svg,png --preview-width 1000 \
  --name phone_first
```

Outputs: `output/masters/phone_first.svg`, `output/png/phone_first_full.png`,
`output/reports/phone_first_report.json`.

Then a game sprite:

```bash
cd ../../game_art_studio
python3 raz_game_art.py build-item --item sword --theme dark_fantasy_gothic \
  --profile gothic_premium --rarity epic --out output/phone_sword
```

## 7. Performance guidance for mobile

| Task | Recommended mobile settings | Why |
|---|---|---|
| Vector illustration | `--width 2000 --height 1500`, `--preview-width 1000` | 12 MP canvases are fast but PNG rasterisation is the slow part |
| EPS + Ghostscript QA | keep enabled, it is the only real compliance check | `gs` is CPU-bound but single-asset |
| Procedural textures | `--size 512` (max 1024) | Sobel normal + mask generation is the heaviest operation in V2 (~9 s at desktop scale for stone) |
| VFX flipbooks | 4×4 frames at 128 px | 16 frames × 1024² would exhaust memory |
| Animation QA / previews | 384 px side, 16 fps, 2 s = 32 frames, one job | measured 61.7 s for 6 cases, peak 46.9 MB |
| Motion/MP4 | 640×360 preview before 1080p | ffmpeg on ARM without hardware encode is slow |
| Batch runs | one collection at a time, `--stage samples` | avoids swap thrash on 8 GB |

Practical tips:

- Run long jobs inside `tmux` so Android/Termux suspension does not kill them.
- Keep `termux-wake-lock` active.
- Write output to internal storage (`/home` inside PRoot = Termux home), not to a
  slow SD card.
- If the process is killed, check available memory with `free -m`; 8 GB is enough for
  one engine at a time, not for parallel V2 benchmarks.

## 8. Run the verification suite

```bash
cd ~/Raz_Vector
source .venv/bin/activate
bash scripts/run_all_tests.sh
python3 scripts/smoke_art.py
python3 scripts/mobile_animation_qa.py \
  --out /sdcard/Download/RAZ_Mobile/Animation_QA \
  --max-side 384 --fps 16 --duration 2.0
```

Recorded on 2026-12-14: `ALL SUITES PASSED` (46 tests, 42 passed, 4 skipped),
`16/16 checks passed`, and six animation cases with 6 PASS in the harness. The
per-case parity, alpha, sprite-gutter and loop-seam numbers are in
`docs/ANIMATION_QUALITY_REPORT.md`; do not convert a WARN into a PASS.

Keep the exported evidence on `/sdcard/Download/...` for owner review. Re-run and
update `docs/VERIFICATION.md` if the device, Python or Cairo version changes.

## 9. Known ARM64 risks to watch

1. **pycairo is only in the venv.** On the verified device the venv has pycairo 1.29.2,
   but `/usr/bin/python3` does not, so a bare `python3` fails with
   `ModuleNotFoundError: No module named 'cairo'`. Activate `.venv` first. If building
   from source, `libcairo2-dev` + `pkg-config` + `build-essential` are mandatory.
2. **PRoot syscall quirks.** Some tools probe `/proc` oddly under PRoot. If `gs` or
   `rsvg-convert` crashes on start, try `proot-distro login ubuntu --isolated` or run
   that single command outside PRoot via Termux's native package
   (`pkg install ghostscript librsvg`).
3. **Memory during Sobel/normal generation.** Cap texture size; avoid >2048².
4. **Font availability.** Install `fonts-dejavu-core` or typography falls back poorly.
5. **No GPU.** Everything is already CPU-only, so this is a speed issue, not a
   compatibility issue.

## 10. If you prefer native Termux (no PRoot)

```bash
pkg install -y python python-pip cairo pkg-config librsvg ghostscript ffmpeg \
  libjpeg-turbo poppler git
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector
pip install pycairo
python3 engines/vector_studio_v1/raz_vector.py doctor
```

This avoids PRoot overhead but couples you to Termux's Python version and its
non-standard `/data/data/com.termux/files/usr` prefix. The engines resolve paths
relatively, so it works — but the PRoot route is closer to the verified Linux
environment and is the recommended one.
