# Production Taskboard

Living status of the RAZ Vector system. Update in the same commit that changes reality.

**Last updated:** 2026-12-13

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

## Next — mobile handoff (highest priority)

| # | Item | Status | Notes |
|---|---|---|---|
| 13 | Install on Android ARM64 (Termux + PRoot Ubuntu) | ⏳ Not started | `INSTALL_ANDROID_ARM64.md` |
| 14 | Run `scripts/run_all_tests.sh` on ARM64 | ⏳ Not started | acceptance gate for the matrix |
| 15 | Run `scripts/smoke_art.py` on ARM64 | ⏳ Not started | 16 checks, incl. Ghostscript + alpha |
| 16 | Profile texture/VFX memory on 8 GB device | ⏳ Not started | cap at 512–1024 px |
| 17 | Record ARM64 timings in `docs/VERIFICATION.md` | ⏳ Not started | converts ⚠️ to ✅ |
| 18 | Verify Windows route A | ⏳ Not started | `INSTALL_WINDOWS.md` |

## Next — production

| # | Item | Status | Notes |
|---|---|---|---|
| 19 | Authorise / retire the 5 V2 benchmark WARN assets | ⏳ Owner decision | WARNs are heuristic, renders inspected |
| 20 | Studio-owner review of a 24-asset commercial sample | ⏳ Awaiting owner | required by `ARTISTIC_ACCEPTANCE_GATE.md` |
| 21 | Regenerate published V1 volumes from this repo | ⏳ Not started | off-repo until output parity is confirmed |
| 22 | Verify EPS opening in Illustrator 8/10 | ⏳ Not possible on Linux | keep `unverified` until a Windows/macOS check exists |
| 23 | Unity import into an isolated project | ⏳ Not started | needs explicit owner authorization |
| 24 | Decide whether to vendor Vector Craft CLI | ⏳ Owner decision | 127 MB/binary, no ARM64 build |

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
