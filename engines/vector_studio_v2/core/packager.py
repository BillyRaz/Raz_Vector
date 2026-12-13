"""Commercial asset packager and optional game-ready HUD sprite exporter."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.contact_sheet import generate_contact_sheet
from exporters.raster import render_svg_to_png

PACK_NAMES: dict[str, str] = {
    "business_finance": "RAZ_Business_Finance_Vector_Pack_Vol_01",
    "technology_cybersecurity": "RAZ_Technology_Cybersecurity_Vector_Pack_Vol_01",
    "abstract_backgrounds": "RAZ_Abstract_Backgrounds_Vol_01",
    "decorative_patterns": "RAZ_Decorative_Seamless_Patterns_Vol_01",
    "fantasy_scifi_hud": "RAZ_Fantasy_SciFi_HUD_Elements_Vol_01",
}

DRAFT_LICENSE = """RAZ STUDIO — DRAFT COMMERCIAL LICENSE (RELEASE CANDIDATE)

Status: DRAFT — Not yet cleared for marketplace distribution until human artistic review
and marketplace-specific compliance checks are completed.

Permitted Use (upon final release):
- Commercial and personal use in digital, print, web, UI, and game projects.
- Modification, recoloring, and scaling of vector master files.

Prohibited Use:
- Reselling or redistributing the raw vector/raster pack as a competing stock asset pack.
- Claiming copyright over unmodified base files.
"""


def package_collection(
    root_dir: str | Path,
    collection: str,
    include_game_hud_sprites: bool = False,
) -> Path:
    """Assemble a structured release candidate folder for a collection."""
    root = Path(root_dir).resolve()
    pack_name = PACK_NAMES.get(collection, f"RAZ_{collection}_Vol_01")
    rel_dir = root / "releases" / f"{pack_name}_RC"
    for sub in ("svg", "eps", "png_full", "png_transparent", "previews", "docs"):
        (rel_dir / sub).mkdir(parents=True, exist_ok=True)

    reports_dir = root / "output" / "reports"
    inventory: list[dict[str, Any]] = []
    provenance_list: list[dict[str, Any]] = []
    sheet_items: list[tuple[str, str, Path]] = []

    for rpt_file in sorted(reports_dir.glob("*_report.json")):
        rpt = json.loads(rpt_file.read_text(encoding="utf-8"))
        if rpt.get("collection") != collection:
            continue
        stem = rpt_file.stem.replace("_report", "")
        svg_src = root / "output" / "masters" / f"{stem}.svg"
        eps_src = root / "output" / "eps" / f"{stem}.eps"
        png_full = root / "output" / "png" / f"{stem}_full.png"
        png_trans = root / "output" / "png" / f"{stem}_transparent.png"
        jpg_prev = root / "output" / "previews" / f"{stem}.jpg"

        if svg_src.is_file():
            shutil.copy2(svg_src, rel_dir / "svg" / svg_src.name)
        if eps_src.is_file():
            shutil.copy2(eps_src, rel_dir / "eps" / eps_src.name)
        if png_full.is_file():
            shutil.copy2(png_full, rel_dir / "png_full" / png_full.name)
            sheet_items.append((rpt.get("design_title", stem), rpt.get("preset", ""), png_full))
        if png_trans.is_file():
            shutil.copy2(png_trans, rel_dir / "png_transparent" / png_trans.name)
        if jpg_prev.is_file():
            shutil.copy2(jpg_prev, rel_dir / "previews" / jpg_prev.name)

        if include_game_hud_sprites and collection == "fantasy_scifi_hud":
            trans_svg = root / "output" / "masters" / f"{stem}_transparent.svg"
            src_for_sprite = trans_svg if trans_svg.is_file() else svg_src
            if src_for_sprite.is_file():
                for sz in (256, 512, 1024, 2048):
                    sp_dir = rel_dir / "game_hud_sprites" / str(sz)
                    sp_dir.mkdir(parents=True, exist_ok=True)
                    render_svg_to_png(src_for_sprite, sp_dir / f"{stem}_{sz}.png", width=sz, height=sz)

        inventory.append({
            "id": stem,
            "title": rpt.get("design_title", stem),
            "preset": rpt.get("preset"),
            "statuses": rpt.get("statuses"),
        })
        if rpt.get("provenance"):
            provenance_list.append(rpt["provenance"])

    if sheet_items:
        generate_contact_sheet(
            sheet_items,
            rel_dir / "previews" / f"{pack_name}_contact_sheet.png",
            sheet_title=pack_name.replace("_", " "),
            sheet_subtitle=f"Release Candidate — {len(sheet_items)} Assets (Unverified for Marketplace)",
        )

    (rel_dir / "docs" / "ASSET_INVENTORY.json").write_text(
        json.dumps(
            {
                "package": pack_name,
                "release_status": "release_candidate_unverified",
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "asset_count": len(inventory),
                "assets": inventory,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (rel_dir / "docs" / "PROVENANCE_REPORT.json").write_text(
        json.dumps(provenance_list, indent=2),
        encoding="utf-8",
    )
    (rel_dir / "LICENSE_DRAFT.txt").write_text(DRAFT_LICENSE, encoding="utf-8")
    (rel_dir / "README.md").write_text(
        f"# {pack_name.replace('_', ' ')} (Release Candidate)\n\n"
        f"- **Target Channels (Priority):** itch.io, Gumroad, and suitable Fab game-dev/design categories\n"
        f"- **Stock Marketplace Status:** NOT cleared for Shutterstock/stock submission. Only independently cleared artwork belongs in `releases/stock_cleared/`.\n"
        f"- **Assets included:** {len(inventory)}\n"
        f"- **Formats:** SVG 1.1 editable masters, EPSF-3.0 Level 2 pure vector, PNG (full & transparent), JPEG previews"
        + (", Game-ready transparent HUD sprites (256, 512, 1024, 2048 px)" if include_game_hud_sprites else "")
        + "\n- **Illustrator 8/10 compatibility:** Unverified on Linux; verify in Adobe Illustrator on Windows/macOS before stock use.\n",
        encoding="utf-8",
    )

    # Ensure separate stock_cleared directory exists with explicit eligibility guard
    stock_dir = root / "releases" / "stock_cleared"
    stock_dir.mkdir(parents=True, exist_ok=True)
    stock_readme = stock_dir / "README.md"
    if not stock_readme.is_file():
        stock_readme.write_text(
            "# Stock-Cleared Export Directory\n\n"
            "This directory is reserved strictly for artwork that has been:\n"
            "1. Independently verified in Adobe Illustrator 8/10 on Windows/macOS.\n"
            "2. Independently confirmed eligible under the target stock marketplace's authorship policy.\n\n"
            "Do NOT assume manual editing automatically makes AI-assisted artwork eligible for Shutterstock.\n",
            encoding="utf-8",
        )
    return rel_dir
