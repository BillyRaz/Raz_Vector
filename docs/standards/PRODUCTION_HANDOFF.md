# RAZ STUDIO — Production Handoff & Resume Protocol

## Current State of Volume 05 Recovery
- **Rejected Volume 05:** Forensically archived and cleanly deleted.
- **Source Checkpoints:**
  - `an external V2 source checkpoint (not migrated)`
  - `an external Game Art source checkpoint (not migrated)`
- **Stage 1 Commercial Acceptance Gate (24 Designs):**
  - Output directory: ``output_vol5_sample_gate_24/` (not migrated)`
  - Master contact sheet: `contact_sheets/vol05_24_sample_gate_master_sheet.png`
  - Diagnostics report: `reports/vol05_24_sample_diagnostics.json`
  - Status: **STOPPED — AWAITING STUDIO-OWNER ARTISTIC ACCEPTANCE.**

## How to Resume Full Volume 05 Production (200–300 Designs)
1. Studio owner visually reviews `vol05_24_sample_gate_master_sheet.png` and per-collection sheets.
2. Repair any rejected sample designs before unlocking full production.
3. Once approved, create `SAMPLE_GATE_APPROVED.json` in the target Volume 05 root with:
   ```json
   {"approved": true, "approved_by": "studio_owner", "date": "YYYY-MM-DD"}
   ```
4. Only then may a future agent unlock `require_sample_gate_approval(...)` and scale to 200–300 designs using the 4 marketplace profiles (`adobe_stock_vector`, `shutterstock_vector`, `raster_illustration`, `game_derived_stock`).
