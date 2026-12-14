# MOBILE COMPATIBILITY

Honest status of every target environment. "Documented" is not "verified" — this file
exists so nobody inherits a false claim.

**Last updated:** 2026-12-14
**Verified by:** SteamOS x86-64 migration run (2026-12-13) and an on-device
Android ARM64 (Ubuntu PRoot) verification run (2026-12-14). See
`docs/VERIFICATION.md` §10 and `docs/ANIMATION_QUALITY_REPORT.md`.

---

## 1. Status matrix

| Capability | SteamOS x86-64 | Windows x86-64 | Android ARM64 (PRoot) |
|---|---|---|---|
| V1 `doctor` | ✅ verified | ⚠️ documented, untested | ✅ verified 2026-12-14 |
| V1 generate SVG/EPS/PNG | ✅ verified | ⚠️ expected | ✅ verified (`smoke_art.py`) |
| V1 Ghostscript EPS QA | ✅ verified | ⚠️ expected | ✅ verified (EPS 30,401 B) |
| V1 deterministic seed | ✅ verified | ⚠️ expected | ✅ verified (identical hash) |
| V2 `doctor` (6 profiles / 15 materials) | ✅ verified | ⚠️ expected | ✅ verified |
| V2 12-asset benchmark | ✅ verified | ⚠️ untested | ⚠️ not rerun in this pass |
| V2 procedural texture + Sobel normal | ✅ verified | ⚠️ expected | ✅ verified (5 maps) |
| V2 VFX flipbook + MP4 | ✅ verified | ⚠️ untested | ✅ flipbook + alpha WebM; MP4 not exercised |
| V2 native animation (gradients/materials) | ✅ verified | ⚠️ untested | ✅ 6 cases, 32 frames each |
| Game Art single sprite | ✅ verified | ⚠️ expected | ✅ verified (sword, 5 PNG sizes) |
| Game Art UI kit / atlas / Unity export | ✅ verified | ⚠️ expected | ⚠️ scene animated only; kit/atlas/Unity not run |
| Unity 6 headless export | ✅ verified (editor discovery) | ⚠️ path differs | ❌ no editor installed |
| Vector Craft native CLI | ✅ AppImage detected | ⚠️ path differs | ✅ `0.25.3` at `/usr/bin` |
| Effect Craft native CLI | ✅ AppImage detected | ⚠️ path differs | ✅ `0.26.0` at `/usr/bin` |
| Vector Craft / Effect Craft AppImage | ✅ detected | ❌ AppImage unsupported | ❌ no ARM64 build published |
| External AI / paid API | ✅ none required | ✅ none required | ✅ none required |
| GPU acceleration | not used (CPU only) | not used | not used (CPU only) |

Legend: ✅ verified here · ⚠️ plausible but unproven · ❌ known not to work.

The Android native CLIs are real Linux ARM64 binaries symlinked into
`engines/vector_studio_v*/runtime/bin/`; they are not AppImages.

---

## 2. What "verified" means in this repository

A capability is verified only if it was actually executed on the platform named:

- All three engine test suites + migration suite pass on the device:
  **46 tests, 42 passed, 4 skipped by design** (`~13–16 s` of test time).
- `scripts/smoke_art.py`: **16/16 checks** on the device, including pure-vector EPS,
  Ghostscript render, zero embedded rasters, byte-identical seed reproduction, alpha
  transparency, and texture map completeness.
- `scripts/mobile_animation_qa.py`: **6/6 animation cases** at 384 px / 16 fps /
  32 frames, with 0 parity failures, 0 alpha violations and 0 sprite-gutter
  violations; peak RSS 46.9 MB. See `docs/ANIMATION_QUALITY_REPORT.md`.
- The 12-asset V2 benchmark completed in ~17 s wall clock **on desktop**; it was not
  rerun on the phone in this pass.
- The gallery in `examples/gallery/` was produced by these exact commands on desktop.

See `docs/VERIFICATION.md` for raw numbers and `docs/standards/` for the art review gates.

---

## 3. Android ARM64 specifics

### Environment actually used

- Ubuntu 26.04.1 PRoot, kernel `6.17.0-PRoot-Distro`, `aarch64`, glibc 2.43.
- Python **3.14.4** inside the repository venv (`.venv`). The system
  `/usr/bin/python3` is also 3.14.4 but **does not have pycairo**; running the engines
  with the bare system interpreter fails at `import cairo`. Activate the venv or use
  `.venv/bin/python3`.
- pycairo **1.29.2** (Cairo 1.29.2), `rsvg-convert` 2.61.3, Ghostscript 10.06.0,
  FFmpeg 8.0.1, `cjpeg`, `pdftoppm`.
- `/sdcard/Download` is writable; evidence was written there.
- Native VectorCraft **0.25.3** and EffectCraft **0.26.0** CLIs at `/usr/bin`,
  also symlinked into each engine's `runtime/bin/`. No AppImage is involved.
- No paid API, no network dependency, no GPU path.

### What was measured on the device

| Operation | Result |
|---|---|
| `bash scripts/run_all_tests.sh` | **46 tests, 42 passed, 4 skipped**, ~13–16 s |
| `python3 scripts/smoke_art.py` | **16/16 checks passed** |
| Three `doctor` runs | OK; pycairo, rsvg-convert, gs, ffmpeg found |
| Six-case native animation QA | 61.7 s total, 3.9–8.6 s per case, peak **46.9 MB** |
| Alpha WebM (owner inspection) | VP9, 16 fps, 2.0 s, alpha decodable, 384 px |
| V1 `smoke_waves` | SVG + EPS (30,401 B) + PNG + JSON; 4/4 technical QA `PASS`; Illustrator/marketplace `unverified` |
| Game Art sword | 5 PNGs: 256/128/64/48/32 |
| VectorCraft `convert` | SVG→PDF, 9,619 B, no warnings |
| EffectCraft `render-frame` | 256×144 frame at t=2.5 s in **553 ms** (headless) |

### Remaining risks / gotchas

| Risk | Impact | Mitigation |
|---|---|---|
| pycairo missing from bare `python3` | `ModuleNotFoundError: No module named 'cairo'` | activate `.venv` first; this was observed |
| PRoot `/proc` quirks | `gs`/`rsvg-convert` may abort on start | not observed here; fall back to Termux native packages |
| 8 GB RAM | 2048² textures + long flipbooks can swap-thrash | animation QA stayed under 47 MB; cap texture size at 512–1024 |
| No hardware video encode | WebM/MP4 export is CPU-bound | 384 px / 32-frame previews first; keep clips short |
| Android process suspension | long renders killed mid-run | `termux-wake-lock` + `tmux` |
| Python version drift | toolchain may differ from 3.14 | supported: 3.10+; this run used 3.14.4 in the venv |
| No V2 12-asset benchmark on device | full benchmark timing unknown | run `raz_art.py benchmark` separately before claiming it |

### Desktop baseline vs. this device

Desktop (x86-64) numbers are in `docs/VERIFICATION.md` §§2–3. The device completed the
same test and smoke suites and rendered the six 384 px animations in about one minute;
that is the honest comparison available today. Vector construction is cheaper than
PNG rasterisation, so prefer SVG masters for large canvases on the phone.

---

## 4. Reproducing the Android verification

All commands below were executed on 2026-12-14 from the repository root. Activation
of the venv is required:

```bash
cd /root/RAZ_STUDIO/tools/Raz_Vector
source .venv/bin/activate

python3 engines/vector_studio_v1/raz_vector.py doctor
python3 engines/vector_studio_v2/raz_art.py doctor
python3 engines/game_art_studio/raz_game_art.py doctor

bash scripts/run_all_tests.sh
python3 scripts/smoke_art.py
python3 scripts/mobile_animation_qa.py \
  --out /sdcard/Download/RAZ_Mobile/Animation_QA \
  --max-side 384 --fps 16 --duration 2.0

free -m
```

Results recorded in `docs/VERIFICATION.md` §10:

1. Three `doctor` runs report cairo, rsvg-convert, gs, ffmpeg, and both native CLIs.
2. `run_all_tests.sh` → `ALL SUITES PASSED` (46 tests, 42 passed, 4 skipped).
3. `smoke_art.py` → `16/16 checks passed`.
4. Real output from each engine was inspected: V1 `smoke_waves`, V2 stone texture and
   six animation cases, Game Art sword and inventory/fire/gem scenes.

If a future run fails, record the failure rather than deleting the row from the matrix.

---

## 5. Windows notes

- Everything is expected to work through CPython + MSYS2 Cairo DLLs (see
  `INSTALL_WINDOWS.md`).
- AppImage-based Vector Craft / Effect Craft integration cannot work on Windows. The
  engines degrade gracefully (`available: false`) and SVG/EPS/PNG output is unaffected.
- Unity export writes editor scripts that are themselves cross-platform; only the
  editor auto-discovery path differs (`UNITY_HUB_DIR`).

---

## 6. Downgrading a claim

If a previously verified environment later fails, change its row to ⚠️ or ❌ in the same
commit that fixes or investigates it. A stale ✅ is worse than no matrix at all.
