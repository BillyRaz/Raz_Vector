# MOBILE COMPATIBILITY

Honest status of every target environment. "Documented" is not "verified" — this file
exists so nobody inherits a false claim.

**Last updated:** 2026-12-13
**Verified by:** migration run on SteamOS, Linux x86-64.

---

## 1. Status matrix

| Capability | SteamOS x86-64 | Windows x86-64 | Android ARM64 (PRoot) |
|---|---|---|---|
| V1 `doctor` | ✅ verified | ⚠️ documented, untested | ⚠️ documented, untested |
| V1 generate SVG/EPS/PNG | ✅ verified | ⚠️ expected | ⚠️ expected |
| V1 Ghostscript EPS QA | ✅ verified | ⚠️ expected | ⚠️ expected |
| V1 deterministic seed | ✅ verified | ⚠️ expected | ⚠️ expected |
| V2 `doctor` (6 profiles / 15 materials) | ✅ verified | ⚠️ expected | ⚠️ expected |
| V2 12-asset benchmark | ✅ verified | ⚠️ untested | ⚠️ untested |
| V2 procedural texture + Sobel normal | ✅ verified | ⚠️ expected | ⚠️ expected, slower |
| V2 VFX flipbook + MP4 | ✅ verified | ⚠️ untested | ❌ needs ffmpeg build check |
| Game Art single sprite | ✅ verified | ⚠️ expected | ⚠️ expected |
| Game Art UI kit / atlas / Unity export | ✅ verified | ⚠️ expected | ⚠️ untested |
| Unity 6 headless export | ✅ verified (editor discovery) | ⚠️ path differs | ❌ not applicable |
| Vector Craft AppImage integration | ✅ detected | ❌ AppImage unsupported | ❌ no ARM64 build published |
| Effect Craft AppImage integration | ✅ detected | ❌ AppImage unsupported | ❌ no ARM64 build published |
| External AI / paid API | ✅ none required | ✅ none required | ✅ none required |
| GPU acceleration | not used (CPU only) | not used | not used |

Legend: ✅ verified here · ⚠️ plausible but unproven · ❌ known not to work.

---

## 2. What "verified" means in this repository

A capability is verified only if it was actually executed during the migration:

- All three engine test suites pass (`29 engine tests`, 4 skipped by design).
- `scripts/smoke_art.py`: 16/16 checks, including pure-vector EPS, Ghostscript render,
  zero embedded rasters, byte-identical seed reproduction, alpha transparency, and
  texture map completeness.
- The 12-asset V2 benchmark completed in ~17 s wall clock.
- The gallery in `examples/gallery/` was produced by these exact commands.

See `docs/VERIFICATION.md` for raw numbers and `docs/standards/` for the art review gates.

---

## 3. Android ARM64 specifics

### Why it should work

- No compiled engine: all three are pure Python; the only native extension is `pycairo`,
  which builds on ARM64 Linux from `libcairo2-dev`.
- No GPU path: rendering is Cairo CPU rasterisation, same code the desktop runs.
- No absolute paths in shipped code (enforced by `tests/test_migration.py`).
- No network dependency at runtime.

### What will actually bite

| Risk | Impact | Mitigation |
|---|---|---|
| No PyPI ARM64 wheel for pycairo | install fails without headers | `apt install libcairo2-dev pkg-config build-essential` |
| PRoot `/proc` quirks | `gs`/`rsvg-convert` may abort on start | run those via Termux native packages, or `--isolated` login |
| 8 GB RAM | 2048² textures + 16-frame flipbooks can swap-thrash | cap texture size at 512–1024, 4×4 frames at 128 px |
| No hardware video encode | MP4 export is slow | render 640×360 previews before 1080p |
| Android process suspension | long renders killed mid-run | `termux-wake-lock` + `tmux` |
| Termux Python version | may differ from 3.14 | supported: 3.10+ is fine; build 3.14 only if tooling needs it |

### Measured desktop baseline to extrapolate from

| Operation | This repository (x86-64) |
|---|---|
| V1 generate (SVG+EPS+PNG, 12 MP) | ~1.0 s |
| V2 12-asset benchmark (all 6 profiles) | ~17.5 s |
| V2 stone texture (512–1024, Sobel normal) | ~9.1 s |
| Game Art item, 5 sprite sizes | < 1 s |
| Game Art full UI kit | < 2 s |

A mid-range ARM64 phone with no hardware acceleration should be expected to run roughly
3–8× slower on Cairo-heavy rasterisation. Vector construction (SVG/EPS) is far cheaper
than PNG rasterisation, so prefer SVG output for large canvases on mobile.

---

## 4. Turning "documented" into "verified"

Run this on the device and paste the result into `docs/VERIFICATION.md`:

```bash
cd ~/Raz_Vector
python3 engines/vector_studio_v1/raz_vector.py doctor   > /tmp/v1.json
python3 engines/vector_studio_v2/raz_art.py doctor      > /tmp/v2.json
python3 engines/game_art_studio/raz_game_art.py doctor  > /tmp/ga.json
python3 tests/test_migration.py                         2>&1 | tail -5
bash scripts/run_all_tests.sh                           2>&1 | tail -8
python3 scripts/smoke_art.py                            2>&1 | tail -6
free -m
```

Acceptance to mark ARM64 verified:

1. Three `doctor` runs with `cairo` populated and `rsvg_convert`/`ghostscript` found.
2. `run_all_tests.sh` → `ALL SUITES PASSED`.
3. `smoke_art.py` → `16/16 checks passed`.
4. One real artwork from each engine, visually inspected.

If any step fails, record the failure rather than deleting the row from the matrix.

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
