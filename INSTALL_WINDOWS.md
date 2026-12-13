# INSTALL — Windows

> **Status: supported secondary environment, not yet verified on this migration.**
> The engines were built and validated on Linux. Nothing in the Python code is
> Linux-specific (no `fcntl`, no POSIX-only calls), but the Windows dependency chain
> below has not been executed end-to-end by the migration author. Treat the first run
> as a validation exercise and record what breaks.

There are two working routes. Pick **A** for the smallest install, **B** if you want the
full Ghostscript/rsvg toolchain with the least friction.

---

## Route A — Native CPython + MSYS2 DLLs (recommended)

1. **Python 3.11+ (64-bit)** from <https://www.python.org/downloads/windows/>.
   Tick *Add python.exe to PATH*.

2. **Cairo runtime.** pycairo is a compiled extension that needs `cairo-2.dll`.
   The simplest reliable source is MSYS2:

   ```powershell
   # install MSYS2 from https://www.msys2.org, then in an MSYS2 MINGW64 shell:
   pacman -S --needed mingw-w64-x86_64-cairo mingw-w64-x86_64-pkg-config
   ```

   Locate the DLLs (typically `C:\msys64\mingw64\bin`) and add that folder to `PATH`
   **before** running Python.

3. **Install pycairo** against those headers:

   ```powershell
   set PKG_CONFIG_PATH=C:\msys64\mingw64\lib\pkgconfig
   pip install pycairo
   ```

   If the build fails, install the matching prebuilt wheel instead
   (`pip install pycairo --only-binary :all:`).

4. **Command-line tools** (each optional but recommended):

   | Tool | Source | Needed for |
   |---|---|---|
   | `rsvg-convert` | MSYS2 `mingw-w64-x86_64-librsvg` | Game Art sprite rendering |
   | `gs` | <https://ghostscript.com/releases/gsdnld.html> | EPS validation |
   | `ffmpeg` | <https://www.gyan.dev/ffmpeg/builds/> | motion graphics / MP4 |
   | `cjpeg` | libjpeg-turbo Windows build | JPEG output |
   | `pdftoppm` | poppler for Windows | PDF raster checks |

   Add each `bin` directory to `PATH`.

5. **Verify**

   ```powershell
   git clone https://github.com/BillyRaz/Raz_Vector.git
   cd Raz_Vector
   python engines\vector_studio_v1\raz_vector.py doctor
   python engines\vector_studio_v2\raz_art.py doctor
   python engines\game_art_studio\raz_game_art.py doctor
   ```

   All three must report `cairo` (V1/V2) and `rsvg-convert` (Game Art) as available.

## Route B — MSYS2 Python (heaviest, fewest surprises)

Use the MSYS2 MINGW64 shell for everything; the distro packages supply Cairo, rsvg,
Ghostscript and Python together.

```bash
pacman -S --needed mingw-w64-x86_64-python mingw-w64-x86_64-python-cairo \
  mingw-w64-x86_64-librsvg mingw-w64-x86_64-ghostscript mingw-w64-x86_64-ffmpeg
git clone https://github.com/BillyRaz/Raz_Vector.git
cd Raz_Vector
python engines/vector_studio_v1/raz_vector.py doctor
```

Trade-off: paths are POSIX-style inside MSYS2, which is what the scripts expect, but
the resulting environment is less "native Windows" for downstream tools such as Unity.

---

## Path handling

The code resolves everything relative to each engine directory, so cloning anywhere
works. Only these are configurable via environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `RAZ_VECTOR_V1_ROOT` | sibling `engines/vector_studio_v1` | V1 location for Game Art bridge |
| `RAZ_VECTOR_V2_ROOT` | sibling `engines/vector_studio_v2` | V2 location for Game Art bridge |
| `RAZ_ART_DOWNLOADS_DIR` | `%USERPROFILE%\Downloads` | AppImage / CLI discovery |
| `UNITY_HUB_DIR` | `%USERPROFILE%\Unity\Hub\Editor` | Unity editor discovery in `doctor` |

---

## Known Windows limitations

- **AppImages do not run on Windows.** Vector Craft / Effect Craft integration
  (`core/vectorcraft.py`, `core/effectcraft_bridge.py`) will report
  `available: false`. Build the Rust CLIs from upstream source, or accept that only the
  native Python/Cairo path is used — SVG/EPS/PNG output is unaffected.
- **`dolphin`** (KDE file manager) is used only by a convenience helper and is reported
  as missing; harmless.
- Long paths: keep the clone path short (e.g. `C:\dev\Raz_Vector`) to avoid
  `MAX_PATH` issues with deep `output/` trees.
- `scripts/*.sh` need Git Bash, WSL, or MSYS2. Equivalent direct commands are in the
  install sections above; the Python scripts run natively.

---

## If you hit a blocker

Record the exact command, the traceback, and `python -c "import cairo; print(cairo.version)"`,
then either fix forward in a branch or note it in `docs/VERIFICATION.md`. Do not mark
Windows as verified until all three `doctor` calls pass and one artwork is generated
per engine.
