#!/usr/bin/env python3
"""RAZ Vector Studio — Volume 02 (Seasonal, Embroidery & Craft) Full Production Runner.

Reuses the existing validated RAZ Vector Studio core engine, SVG/EPS/raster
exporters, QA validator, contact sheet builder, connected-component stencil QA,
and pure-vector A4/Letter embroidery PDF tracing sheet exporter while keeping
Volume 02 outputs 100% separate in `output_vol2/`, `gallery_vol2/`, and `releases_vol2/`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.contact_sheet import generate_3x3_tiled_preview, generate_contact_sheet
from core.controls import DesignControls
from core.scene import Scene
from core.stencil_qa import validate_stencil_scene_and_png
from core.validator import save_validation_report, validate_design_bundle
from exporters.embroidery_pdf import export_embroidery_tracing_pdfs
from exporters.eps import export_eps
from exporters.raster import png_to_jpeg, render_svg_to_png
from exporters.svg import export_svg

VOL2_COLLECTIONS = [
    ("christmas_winter", "Collection A — Christmas & Winter", 20),
    ("embroidery_outlines", "Collection B — Embroidery Outline Designs", 20),
    ("ramadan_eid", "Collection C — Ramadan & Eid", 15),
    ("valentines_day", "Collection D — Valentine's Day", 10),
    ("stencils_cutting", "Collection E — Stencils & Cutting Designs", 15),
    ("wedding_floral", "Collection F — Wedding & Floral", 10),
    ("traditional_textiles", "Collection G — Traditional Textile Motifs", 10),
]

COLLECTION_LABELS = {k: lbl for k, lbl, _ in VOL2_COLLECTIONS}


def load_vol2_presets() -> dict[str, dict[str, Any]]:
    all_p: dict[str, dict[str, Any]] = {}
    for mod_name, _label, _target in VOL2_COLLECTIONS:
        p = ROOT / "collections_vol2" / f"{mod_name}.py"
        spec = importlib.util.spec_from_file_location(f"raz_vol2_{mod_name}", p)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Failed to load {p}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        all_p[mod_name] = dict(getattr(mod, "PRESETS", {}))
    return all_p


def generate_vol2_production(collection_filter: str = "all", preview_width: int = 1200) -> dict[str, Any]:
    out_root = ROOT / "output_vol2"
    masters_dir = out_root / "masters"
    eps_dir = out_root / "eps"
    png_dir = out_root / "png"
    prev_dir = out_root / "previews"
    reports_dir = out_root / "reports"
    pdf_dir = out_root / "pdf_tracing"
    for d in (masters_dir, eps_dir, png_dir, prev_dir, reports_dir, pdf_dir):
        d.mkdir(parents=True, exist_ok=True)

    all_p = load_vol2_presets()
    master_sheet_items: list[tuple[str, str, Path]] = []
    collection_sheets: dict[str, str] = {}
    results: list[dict[str, Any]] = []

    for col_name, presets in all_p.items():
        if collection_filter != "all" and collection_filter != col_name:
            continue
        col_items: list[tuple[str, str, Path]] = []
        for idx, (preset_name, spec) in enumerate(presets.items(), start=1):
            controls = DesignControls(
                width=spec["default_width"],
                height=spec["default_height"],
                seed=200 + idx,
                seamless=bool(spec.get("seamless", False)),
            )
            scene: Scene = spec["builder"](controls)
            if scene.provenance is not None:
                scene.provenance.design_parameters["seamless"] = bool(scene.seamless)

            stem = f"vol2_{col_name}__{preset_name}"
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
                tiled_p = generate_3x3_tiled_preview(png_full, png_dir / f"{stem}_3x3_tile.png", tile_display_size=420)

            pdfs: dict[str, str] = {}
            if col_name == "embroidery_outlines":
                written_pdfs = export_embroidery_tracing_pdfs(scene, pdf_dir, stem)
                pdfs = {k: str(v) for k, v in written_pdfs.items()}

            report = validate_design_bundle(
                svg_path=svg_p,
                eps_path=eps_res.path,
                png_full_path=png_full,
                png_transparent_path=png_trans,
                scene=scene,
                eps_unsupported_effects=eps_res.unsupported_effects,
            )

            stencil_qa = None
            if col_name == "stencils_cutting":
                stencil_qa = validate_stencil_scene_and_png(scene, png_full)
                report["stencil_connected_component_qa"] = stencil_qa

            if pdfs:
                report["embroidery_tracing_pdfs"] = pdfs

            save_validation_report(report, reports_dir / f"{stem}_report.json")
            short_title = scene.title if len(scene.title) <= 32 else scene.title[:31].rstrip() + "…"
            item = (short_title, f"{col_name} / {preset_name}", png_full)
            col_items.append(item)
            master_sheet_items.append(item)

            results.append({
                "stem": stem,
                "collection": col_name,
                "preset": preset_name,
                "title": scene.title,
                "description": spec.get("description", ""),
                "width": scene.width,
                "height": scene.height,
                "seamless": bool(scene.seamless),
                "statuses": report["statuses"],
                "seamless_qa": report["seamless_continuity"]["status"],
                "bbox_within": report["eps"].get("bbox_within_declared"),
                "stencil_qa": stencil_qa["status"] if stencil_qa else "NOT_APPLICABLE",
                "stencil_components": stencil_qa["foreground_components"] if stencil_qa else None,
                "stencil_duplicates": stencil_qa["duplicate_contours"] if stencil_qa else None,
                "tiled": str(tiled_p) if tiled_p else None,
                "pdfs": pdfs,
                "files": {
                    "json": str(masters_dir / f"{stem}.json"),
                    "svg": str(svg_p),
                    "eps": str(eps_res.path),
                    "png_full": str(png_full),
                    "png_transparent": str(png_trans),
                    "jpg": str(jpg_p),
                    "report": str(reports_dir / f"{stem}_report.json"),
                },
            })

        if col_items:
            cs_col = prev_dir / f"contact_sheet_vol2_{col_name}.png"
            cols = 5 if len(col_items) >= 15 else 4
            generate_contact_sheet(
                col_items,
                cs_col,
                sheet_title=f"RAZ VECTOR STUDIO VOL. 02 — {COLLECTION_LABELS[col_name].upper()} ({len(col_items)} DESIGNS)",
                sheet_subtitle="Pure-Vector Procedural Production — Technical QA & Visual Inspection Contact Sheet",
                cols=cols,
                thumb_w=420,
                thumb_h=340,
            )
            collection_sheets[col_name] = str(cs_col)

    master_cs = prev_dir / "vol2_all_100_master_contact_sheet.png"
    if collection_filter == "all" and master_sheet_items:
        generate_contact_sheet(
            master_sheet_items,
            master_cs,
            sheet_title=f"RAZ VECTOR STUDIO — VOLUME 02 COMPLETE MASTER OVERVIEW ({len(master_sheet_items)} DESIGNS)",
            sheet_subtitle="7 Collections (Christmas/Winter, Embroidery, Ramadan/Eid, Valentine's, Stencils, Wedding, Textiles)",
            cols=10,
            thumb_w=260,
            thumb_h=220,
        )

    summary_payload = {
        "volume": "Vol. 02",
        "total_generated": len(results),
        "collection_counts": {k: sum(1 for r in results if r["collection"] == k) for k, _, _ in VOL2_COLLECTIONS},
        "collection_contact_sheets": collection_sheets,
        "master_contact_sheet": str(master_cs) if master_cs.is_file() else None,
        "qa_totals": {
            "eps_pass": sum(1 for r in results if r["statuses"]["valid_eps_syntax"] == "PASS"),
            "gs_pass": sum(1 for r in results if r["statuses"]["ghostscript_rendering"] == "PASS"),
            "geom_pass": sum(1 for r in results if r["statuses"]["vector_geometry_integrity"] == "PASS"),
            "svg_eps_pass": sum(1 for r in results if r["statuses"]["svg_eps_visual_consistency"] == "PASS"),
            "bbox_pass": sum(1 for r in results if r["bbox_within"] is True),
            "seamless_total": sum(1 for r in results if r["seamless"]),
            "seamless_pass": sum(1 for r in results if r["seamless_qa"] == "PASS"),
            "stencil_total": sum(1 for r in results if r["collection"] == "stencils_cutting"),
            "stencil_pass": sum(1 for r in results if r["stencil_qa"] == "PASS"),
            "embroidery_pdf_pairs": sum(1 for r in results if len(r["pdfs"]) == 2),
        },
        "items": results,
    }
    (reports_dir / "vol2_production_summary.json").write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    return summary_payload


def main() -> int:
    ap = argparse.ArgumentParser(description="RAZ Vector Studio — Volume 02 Full Production Runner")
    ap.add_argument("--collection", default="all", help="Collection key or 'all'")
    ap.add_argument("--preview-width", type=int, default=1200)
    args = ap.parse_args()
    out = generate_vol2_production(collection_filter=args.collection, preview_width=args.preview_width)
    failures = [
        {
            "stem": r["stem"],
            "eps": r["statuses"]["valid_eps_syntax"],
            "gs": r["statuses"]["ghostscript_rendering"],
            "geom": r["statuses"]["vector_geometry_integrity"],
            "svg_eps": r["statuses"]["svg_eps_visual_consistency"],
            "bbox": r["bbox_within"],
            "seamless_qa": r["seamless_qa"],
            "stencil_qa": r["stencil_qa"],
            "stencil_components": r["stencil_components"],
            "stencil_duplicates": r["stencil_duplicates"],
        }
        for r in out["items"]
        if (
            r["statuses"]["valid_eps_syntax"] != "PASS"
            or r["statuses"]["ghostscript_rendering"] != "PASS"
            or r["statuses"]["vector_geometry_integrity"] != "PASS"
            or r["statuses"]["svg_eps_visual_consistency"] != "PASS"
            or r["bbox_within"] is not True
            or (r["seamless"] and r["seamless_qa"] != "PASS")
            or (r["collection"] == "stencils_cutting" and r["stencil_qa"] != "PASS")
        )
    ]
    print(json.dumps({
        "total_generated": out["total_generated"],
        "collection_counts": out["collection_counts"],
        "qa_totals": out["qa_totals"],
        "issues_count": len(failures),
        "issues": failures,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
