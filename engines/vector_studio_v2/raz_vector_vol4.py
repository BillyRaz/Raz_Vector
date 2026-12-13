#!/usr/bin/env python3
"""RAZ Vector Studio V2 — Volume 04 Resumable Production Runner.

Supports:
- `--stage samples` (14 initial samples, 2 per collection A-G)
- `--stage all` (all 100 designs across 7 collections)
- Automatic checkpoint resume (`output_vol4/reports/vol4_checkpoint.json`)
- Profile A (pure-vector EPS + Ghostscript + 4-25 MP bbox check) & Profile B (native SVG master)
- Automated Visual QA (`core/visual_qa.py`) + 3x3 seamless tile verification
- Per-collection contact sheets + master overview sheet
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

V2_ROOT = Path(__file__).resolve().parent
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

from core.contact_sheet import generate_3x3_tiled_preview, generate_contact_sheet
from core.controls import DesignControls
from core.scene import Scene
from core.validator import save_validation_report, validate_design_bundle
from core.visual_qa import evaluate_visual_quality
from exporters.eps import export_eps
from exporters.raster import png_to_jpeg, render_svg_to_png
from exporters.svg import export_svg

VOL4_COLLECTIONS = [
    ("packaging_branding", "Collection A — Luxury Packaging & Branding", 15),
    ("premium_abstract", "Collection B — Premium Abstract Backgrounds", 20),
    ("tech_innovation", "Collection C — Technology & Digital Innovation", 15),
    ("botanical_ornamental", "Collection D — Botanical & Ornamental Artwork", 15),
    ("business_finance", "Collection E — Business & Finance", 15),
    ("metallic_emblems", "Collection F — Metallic Emblems & Symbols", 10),
    ("seamless_patterns", "Collection G — Premium Seamless Patterns", 10),
]

COLLECTION_LABELS = {k: lbl for k, lbl, _ in VOL4_COLLECTIONS}


def load_vol4_presets() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for mod_name, _, _ in VOL4_COLLECTIONS:
        p = V2_ROOT / "collections_vol4" / f"{mod_name}.py"
        spec = importlib.util.spec_from_file_location(f"raz_vol4_{mod_name}", p)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Failed to load {p}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out[mod_name] = dict(getattr(mod, "PRESETS", {}))
    return out


def run_vol4(stage: str = "samples", collection_filter: str = "all", preview_width: int = 1200, resume: bool = True) -> dict[str, Any]:
    out_root = V2_ROOT / "output_vol4"
    masters_dir = out_root / "masters"
    eps_dir = out_root / "eps"
    png_dir = out_root / "png"
    prev_dir = out_root / "previews"
    reports_dir = out_root / "reports"
    for d in (masters_dir, eps_dir, png_dir, prev_dir, reports_dir):
        d.mkdir(parents=True, exist_ok=True)

    ckpt_path = reports_dir / "vol4_checkpoint.json"
    ckpt: dict[str, Any] = json.loads(ckpt_path.read_text(encoding="utf-8")) if (resume and ckpt_path.is_file()) else {"completed": {}}

    all_p = load_vol4_presets()
    master_items: list[tuple[str, str, Path]] = []
    col_sheets: dict[str, str] = {}
    results: list[dict[str, Any]] = []
    t_all = time.perf_counter()

    for col_name, presets in all_p.items():
        if collection_filter != "all" and collection_filter != col_name:
            continue
        col_items: list[tuple[str, str, Path]] = []
        for idx, (preset_name, spec) in enumerate(presets.items(), start=1):
            if stage == "samples" and not spec.get("sample", False):
                continue
            stem = f"vol4_{col_name}__{preset_name}"
            if resume and stem in ckpt["completed"] and Path(ckpt["completed"][stem]["files"]["eps"]).is_file() and Path(ckpt["completed"][stem]["files"]["png_full"]).is_file():
                rec = ckpt["completed"][stem]
                results.append(rec)
                short_t = rec["title"] if len(rec["title"]) <= 32 else rec["title"][:31].rstrip() + "…"
                item = (short_t, f"{col_name} / {preset_name}", Path(rec["files"]["png_full"]))
                col_items.append(item)
                master_items.append(item)
                continue

            t0 = time.perf_counter()
            controls = DesignControls(
                width=spec["default_width"],
                height=spec["default_height"],
                seed=400 + idx,
                seamless=bool(spec.get("seamless", False)),
            )
            scene: Scene = spec["builder"](controls)
            if scene.provenance is not None:
                scene.provenance.design_parameters["seamless"] = bool(scene.seamless)

            scene.save_json(masters_dir / f"{stem}.json")
            svg_p = export_svg(scene, masters_dir / f"{stem}.svg", include_background=True)
            eps_res = export_eps(scene, eps_dir / f"{stem}.eps")

            prev_h = max(1, round(preview_width * scene.height / max(1, scene.width)))
            png_full = render_svg_to_png(svg_p, png_dir / f"{stem}_full.png", width=preview_width, height=prev_h)
            trans_svg = export_svg(scene, masters_dir / f"{stem}_transparent.svg", include_background=False)
            png_trans = render_svg_to_png(trans_svg, png_dir / f"{stem}_transparent.png", width=preview_width, height=prev_h)
            jpg_p = png_to_jpeg(png_full, prev_dir / f"{stem}.jpg", quality=94)

            tiled_p = None
            if scene.seamless:
                tiled_p = generate_3x3_tiled_preview(png_full, png_dir / f"{stem}_3x3_tile.png", tile_display_size=400)

            report = validate_design_bundle(
                svg_path=svg_p,
                eps_path=eps_res.path,
                png_full_path=png_full,
                png_transparent_path=png_trans,
                scene=scene,
                eps_unsupported_effects=eps_res.unsupported_effects,
            )
            vqa = evaluate_visual_quality(png_full, expect_seamless=bool(scene.seamless))
            report["visual_qa"] = vqa
            report["area_mp"] = round((scene.width * scene.height) / 1_000_000.0, 2)
            report["area_within_shutterstock_4_25mp"] = (4.0 <= report["area_mp"] <= 25.0)
            save_validation_report(report, reports_dir / f"{stem}_report.json")

            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
            rec = {
                "stem": stem,
                "collection": col_name,
                "preset": preset_name,
                "title": scene.title,
                "description": spec.get("description", ""),
                "width": scene.width,
                "height": scene.height,
                "area_mp": report["area_mp"],
                "seamless": bool(scene.seamless),
                "elapsed_ms": elapsed_ms,
                "statuses": report["statuses"],
                "seamless_qa": report["seamless_continuity"]["status"],
                "bbox_within": report["eps"].get("bbox_within_declared"),
                "visual_qa_status": vqa["status"],
                "eps_unsupported_effects_count": len(eps_res.unsupported_effects),
                "tiled": str(tiled_p) if tiled_p else None,
                "files": {
                    "json": str(masters_dir / f"{stem}.json"),
                    "svg": str(svg_p),
                    "eps": str(eps_res.path),
                    "png_full": str(png_full),
                    "png_transparent": str(png_trans),
                    "jpg": str(jpg_p),
                    "report": str(reports_dir / f"{stem}_report.json"),
                },
            }
            results.append(rec)
            ckpt["completed"][stem] = rec
            ckpt_path.write_text(json.dumps(ckpt, indent=2), encoding="utf-8")

            short_t = scene.title if len(scene.title) <= 32 else scene.title[:31].rstrip() + "…"
            item = (short_t, f"{col_name} / {preset_name}", png_full)
            col_items.append(item)
            master_items.append(item)

        if col_items and stage == "all":
            cs_col = prev_dir / f"contact_sheet_vol4_{col_name}.png"
            cols = 5 if len(col_items) >= 15 else 4
            generate_contact_sheet(
                col_items, cs_col,
                sheet_title=f"RAZ VECTOR STUDIO V2 — VOL. 04 {COLLECTION_LABELS[col_name].upper()} ({len(col_items)} DESIGNS)",
                sheet_subtitle="Premium Commercial Vector Collection — Gradients, Lighting, Material Depth & Technical QA",
                cols=cols, thumb_w=420, thumb_h=340,
            )
            col_sheets[col_name] = str(cs_col)

    sheet_name = "vol4_stage1_14_samples_contact_sheet.png" if stage == "samples" else "vol4_all_100_master_contact_sheet.png"
    master_cs = prev_dir / sheet_name
    if master_items:
        generate_contact_sheet(
            master_items, master_cs,
            sheet_title=f"RAZ VECTOR STUDIO V2 — VOLUME 04 {'STAGE 1 SAMPLES' if stage == 'samples' else 'COMPLETE MASTER'} ({len(master_items)} DESIGNS)",
            sheet_subtitle="7 Commercial Collections (Packaging, Abstract, Tech, Botanical, Business, Emblems, Seamless Patterns)",
            cols=4 if stage == "samples" else 10,
            thumb_w=440 if stage == "samples" else 260,
            thumb_h=350 if stage == "samples" else 220,
        )

    total_sec = round(time.perf_counter() - t_all, 2)
    summary = {
        "volume": "Vol. 04",
        "stage": stage,
        "engine": "RAZ Vector Studio V2 (Experimental)",
        "total_generated": len(results),
        "total_seconds": total_sec,
        "collection_counts": {k: sum(1 for r in results if r["collection"] == k) for k, _, _ in VOL4_COLLECTIONS},
        "collection_contact_sheets": col_sheets,
        "master_contact_sheet": str(master_cs) if master_cs.is_file() else None,
        "qa_totals": {
            "eps_pass": sum(1 for r in results if r["statuses"]["valid_eps_syntax"] == "PASS"),
            "gs_pass": sum(1 for r in results if r["statuses"]["ghostscript_rendering"] == "PASS"),
            "geom_pass": sum(1 for r in results if r["statuses"]["vector_geometry_integrity"] == "PASS"),
            "bbox_pass": sum(1 for r in results if r["bbox_within"] is True),
            "area_4_25mp_pass": sum(1 for r in results if 4.0 <= r["area_mp"] <= 25.0),
            "seamless_total": sum(1 for r in results if r["seamless"]),
            "seamless_pass": sum(1 for r in results if r["seamless_qa"] == "PASS"),
            "visual_qa_pass": sum(1 for r in results if r["visual_qa_status"] == "PASS"),
        },
        "items": results,
    }
    (reports_dir / "vol4_production_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description="RAZ Vector Studio V2 — Volume 04 Runner")
    ap.add_argument("--stage", default="samples", choices=["samples", "all"])
    ap.add_argument("--collection", default="all")
    ap.add_argument("--preview-width", type=int, default=1200)
    ap.add_argument("--no-resume", action="store_true")
    args = ap.parse_args()
    out = run_vol4(stage=args.stage, collection_filter=args.collection, preview_width=args.preview_width, resume=not args.no_resume)
    print(json.dumps({
        "stage": out["stage"],
        "total_generated": out["total_generated"],
        "total_seconds": out["total_seconds"],
        "qa_totals": out["qa_totals"],
        "master_contact_sheet": out["master_contact_sheet"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
