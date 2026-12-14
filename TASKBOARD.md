# Production Taskboard

Living status of the RAZ Vector system. Update in the same commit that changes reality.

**Last updated:** 2026-12-14

---

## Now / verified

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Consolidate V1, V2 and Game Art into one repository | ✅ Done | `engines/` |
| 2 | Preserve the three engines without rewriting them | ✅ Done | only path resolution changed — `CHANGELOG.md` |
| 3 | Carry the two production skills | ✅ Done | `skills/*/SKILL.md` |
| 4 | Carry commercial standards | ✅ Done | `docs/standards/` |
| 5 | Remove hardcoded absolute paths from code | ✅ Done | `tests/test_migration.py::TestPortability` |
| 6 | Deterministic seed reproduction | ✅ Verified | identical SHA-256 across runs |
| 7 | Pure-vector EPS with Ghostscript QA | ✅ Verified | `docs/VERIFICATION.md` §2 |
| 8 | Transparent sprite alpha safety | ✅ Verified | alpha sampling in `scripts/smoke_art.py` |
| 9 | V2 12-asset benchmark across profiles A–F | ✅ Verified | 12 assets, 11 Unity, ~17.5 s |
| 10 | Example gallery from real runs | ✅ Done | `examples/gallery/` |
| 11 | Skill install tooling | ✅ Done | `scripts/install_skills.sh` |
| 12 | Full test suite | ✅ 46 tests | `bash scripts/run_all_tests.sh` |
| 25 | V2 animator gradient/material support | ✅ Fixed | `core/animator.py`; parity MAD ≤0.0175 |
| 26 | Native V2 animation QA on Android | ✅ 6/6 PASS | `docs/ANIMATION_QUALITY_REPORT.md` |
| 27 | Owner-side WebM inspection | ✅ Confirmed | VP9, 16 fps, 2.0 s, alpha, 384 px |

## Mobile handoff — verified on device (2026-12-14)

| # | Item | Status | Evidence |
|---|---|---|---|
| 13 | Install on Android ARM64 (Termux + PRoot Ubuntu 26.04) | ✅ Done | Python 3.14.4 venv, Cairo 1.29.2 |
| 14 | Run `scripts/run_all_tests.sh` on ARM64 | ✅ 46 tests, 42 pass, 4 skip | `docs/VERIFICATION.md` §10.1 |
| 15 | Run `scripts/smoke_art.py` on ARM64 | ✅ 16/16 | §10.2 |
| 16 | Profile animation memory/timing on 8 GB device | ✅ Peak 46.9 MB, 61.7 s / 6 cases | §10.4 |
| 17 | Record ARM64 timings in `docs/VERIFICATION.md` | ✅ Done | §10 |
| 18 | Verify native VectorCraft/EffectCraft CLIs | ✅ 0.25.3 / 0.26.0, live convert/render | §10.3 |

## Remaining mobile / cross-platform

| # | Item | Status | Notes |
|---|---|---|---|
| 19 | V2 12-asset benchmark on ARM64 | ⏳ Not run | would complete benchmark timing claim |
| 20 | Game Art UI kit / atlas / Unity export on ARM64 | ⏳ Not run | single sprites and UI scenes verified |
| 21 | Verify Windows route A | ⏳ Not started | `INSTALL_WINDOWS.md` |

## Next — production

| # | Item | Status | Notes |
|---|---|---|---|
| 28 | Authorise / retire the 5 V2 benchmark WARN assets | ⏳ Owner decision | WARNs are heuristic, renders inspected |
| 29 | Studio-owner review of a 24-asset commercial sample | ⏳ Awaiting owner | required by `ARTISTIC_ACCEPTANCE_GATE.md` |
| 30 | Regenerate published V1 volumes from this repo | ⏳ Not started | off-repo until output parity is confirmed |
| 31 | Verify EPS opening in Illustrator 8/10 | ⏳ Not possible on Linux | keep `unverified` until a Windows/macOS check exists |
| 32 | Unity import into an isolated project | ⏳ Not started | needs explicit owner authorization |
| 33 | Decide whether to vendor Vector Craft CLI | ⏳ Owner decision | native CLI already verified; vendoring 127 MB not required |

## Deferred / explicitly out of scope

| Item | Reason |
|---|---|
| Rewriting engines as a single unified codebase | this was a migration, not a rewrite |
| Vendoring the vol5 failure diagnostics (7.2 MB) | evidence archive stays external |
| Bundling AppImage runtimes | size + licence + no ARM64 build |
| Cloud rendering or paid generation APIs | violates the offline/native constraint |

## How to update this board

1. Move the row, change the icon, add the evidence path or commit hash.
2. Never mark something ✅ without a command that can be re-run.
3. If a verified item regresses, demote it in the same commit that reveals the regression.
