# RAZ STUDIO — Artistic Acceptance Gate

Enforced in code via `engines/vector_studio_v2/core/quality_gate.py`.

## Mandatory Two-Stage Production Protocol
1. **Stage 1 — 24-Asset Commercial Sample Gate:**
   - Produce **24 representative designs** spanning all planned collections.
   - For every sample, export: high-res preview, editable SVG master, EPS candidate, 20 MP JPEG, actual GS `bbox` dimensions, artboard dimensions, file sizes, vector object count, SVG-vs-EPS comparison, and intended commercial use.
   - Generate a high-resolution master contact sheet and diagnostics report.
   - **STOP** and wait for studio-owner visual review.
2. **Stage 2 — Full Production (Hard Locked):**
   - `require_sample_gate_approval(volume_root, requested_count)` raises `PermissionError` for any batch `> 24` assets unless `<volume_root>/SAMPLE_GATE_APPROVED.json` exists with `{"approved": true, "approved_by": "studio_owner"}`.

## Dual-Axis Evaluation Rule
- **Technical Quality** (`PASS` / `WARN` / `FAIL`) and **Artistic Quality** (`PENDING_HUMAN_REVIEW` / `APPROVED` / `REJECTED`) are NEVER merged into a single automated PASS.
- **Artistic Override:** A failed artistic review ALWAYS overrides a passing technical test (`combined_status = REJECTED_ARTISTIC`).
