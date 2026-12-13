"""Permanent Marketplace Export Profiles (Section 4 Recovery Standard).

Defines 4 strict, distinct export profiles so stock assets are never
misclassified, under-scaled, artificially inflated, or upscaled from tiny sprites:

1. adobe_stock_vector:
   - Min artboard area: 15 MP; target: 20-25 MP (default 5000x4000 = 20.0 MP)
   - Editable SVG + pure-vector EPS candidate, max file size 45 MB
   - Zero unintended embedded raster imagery; honest production disclosure

2. shutterstock_vector:
   - Actual rendered artwork bounding box (measured via Ghostscript `bbox` device,
     NOT just the declared header!) strictly between 4.0 and 25.0 MP
   - Target artboard: 4000x3000 (12.0 MP) or 5000x4000 (20.0 MP)
   - Pure-vector EPS Level 2 candidate; Illustrator 8/10 opening explicitly flagged
     as `unverified_externally` until tested in Adobe Illustrator

3. raster_illustration:
   - High-quality JPEG rendered directly from vector source (NEVER upscaled sprites)
   - Min 4.0 MP; preferred 5000x4000 (20.0 MP)

4. game_derived_stock:
   - High-resolution commercial stock illustrations / composed icon collections
     rendered directly from Game Art Studio vector geometry (5000x4000 / 4500x4500)
   - Separate from native 256px/128px/64px game sprites
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from core.scene import Scene
from exporters.eps import export_eps
from exporters.raster import png_to_jpeg, render_eps_to_png, render_svg_to_png
from exporters.svg import export_svg


@dataclass(frozen=True)
class MarketplaceProfileSpec:
    id: str
    name: str
    target_width: int
    target_height: int
    min_megapixels: float
    max_megapixels: float
    max_file_size_mb: float
    requires_eps: bool
    requires_svg: bool
    requires_jpeg: bool
    requires_zero_raster_in_vector: bool
    production_disclosure: str


MARKETPLACE_PROFILES: dict[str, MarketplaceProfileSpec] = {
    "adobe_stock_vector": MarketplaceProfileSpec(
        id="adobe_stock_vector",
        name="Adobe Stock Vector Profile",
        target_width=5000,
        target_height=4000,
        min_megapixels=15.0,
        max_megapixels=65.0,
        max_file_size_mb=45.0,
        requires_eps=True,
        requires_svg=True,
        requires_jpeg=True,
        requires_zero_raster_in_vector=True,
        production_disclosure="Original procedural vector artwork authored in RAZ Vector Studio V2 / RAZ Game Art Studio.",
    ),
    "shutterstock_vector": MarketplaceProfileSpec(
        id="shutterstock_vector",
        name="Shutterstock Vector Profile",
        target_width=5000,
        target_height=4000,
        min_megapixels=4.0,
        max_megapixels=25.0,
        max_file_size_mb=100.0,
        requires_eps=True,
        requires_svg=True,
        requires_jpeg=True,
        requires_zero_raster_in_vector=True,
        production_disclosure="Original procedural pure-vector EPS Level 2 candidate. Native Illustrator 8/10 opening requires external verification.",
    ),
    "raster_illustration": MarketplaceProfileSpec(
        id="raster_illustration",
        name="Raster Illustration Profile",
        target_width=5000,
        target_height=4000,
        min_megapixels=4.0,
        max_megapixels=100.0,
        max_file_size_mb=45.0,
        requires_eps=False,
        requires_svg=True,
        requires_jpeg=True,
        requires_zero_raster_in_vector=False,
        production_disclosure="High-resolution raster illustration rendered directly from canonical vector geometry.",
    ),
    "game_derived_stock": MarketplaceProfileSpec(
        id="game_derived_stock",
        name="Game-Derived Commercial Stock Profile",
        target_width=5000,
        target_height=4000,
        min_megapixels=15.0,
        max_megapixels=25.0,
        max_file_size_mb=45.0,
        requires_eps=True,
        requires_svg=True,
        requires_jpeg=True,
        requires_zero_raster_in_vector=True,
        production_disclosure="Commercial stock illustration composed directly from Game Art Studio editable vector geometry (never upscaled from 256px sprites).",
    ),
}


def measure_eps_actual_bbox(eps_path: Path) -> dict[str, Any]:
    """Measure BOTH declared header %%BoundingBox and ACTUAL rendered artwork bbox via Ghostscript `bbox`."""
    head = eps_path.read_text(encoding="latin-1", errors="ignore")[:4096]
    m_decl = re.search(r"^%%BoundingBox:\s*(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", head, re.MULTILINE)
    decl = [int(x) for x in m_decl.groups()] if m_decl else [0, 0, 0, 0]
    decl_w = max(0, decl[2] - decl[0])
    decl_h = max(0, decl[3] - decl[1])

    gs = shutil.which("gs")
    actual = [0.0, 0.0, 0.0, 0.0]
    gs_ok = False
    gs_err = ""
    if gs:
        proc = subprocess.run(
            [gs, "-q", "-dSAFER", "-dNOPAUSE", "-dBATCH", "-sDEVICE=bbox", str(eps_path)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        gs_ok = proc.returncode == 0
        gs_err = proc.stderr.strip()
        m_hi = re.search(
            r"%%HiResBoundingBox:\s*([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)",
            proc.stderr,
        )
        if m_hi:
            actual = [float(x) for x in m_hi.groups()]

    act_w = max(0.0, actual[2] - actual[0])
    act_h = max(0.0, actual[3] - actual[1])
    return {
        "gs_valid": gs_ok,
        "declared_bbox": decl,
        "declared_width": decl_w,
        "declared_height": decl_h,
        "declared_megapixels": round((decl_w * decl_h) / 1_000_000.0, 3),
        "actual_artwork_bbox": [round(v, 2) for v in actual],
        "actual_artwork_width": round(act_w, 2),
        "actual_artwork_height": round(act_h, 2),
        "actual_artwork_megapixels": round((act_w * act_h) / 1_000_000.0, 3),
        "gs_error": "" if gs_ok else gs_err[:300],
    }


def check_eps_zero_raster(eps_path: Path) -> bool:
    """Verify EPS contains zero embedded raster images via Ghostscript pdfwrite + pdfimages."""
    gs = shutil.which("gs")
    pdfimages = shutil.which("pdfimages")
    if not gs or not pdfimages:
        # Fallback lexical check
        txt = eps_path.read_text(encoding="latin-1", errors="ignore")
        return ("colorimage" not in txt) and ("/ImageType" not in txt)
    with tempfile.TemporaryDirectory(prefix="raz_eps_audit_") as tmp:
        pdf = Path(tmp) / "audit.pdf"
        p1 = subprocess.run(
            [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dEPSCrop", "-sDEVICE=pdfwrite", f"-sOutputFile={pdf}", str(eps_path)],
            capture_output=True, text=True, timeout=60,
        )
        if p1.returncode != 0 or not pdf.is_file():
            return False
        p2 = subprocess.run([pdfimages, "-list", str(pdf)], capture_output=True, text=True, timeout=30)
        rows = [ln for ln in p2.stdout.splitlines()[2:] if ln.strip()]
        return len(rows) == 0


def compare_svg_vs_eps(svg_path: Path, eps_path: Path, width: int = 800, height: int = 640) -> dict[str, Any]:
    """Render both SVG and EPS at identical resolution and compute mean/max normalized RGB difference."""
    import cairo

    with tempfile.TemporaryDirectory(prefix="raz_svg_eps_cmp_") as tmp:
        t = Path(tmp)
        svg_png = render_svg_to_png(svg_path, t / "svg.png", width=width, height=height)
        eps_png = render_eps_to_png(eps_path, t / "eps.png", width=width, height=height)
        s1 = cairo.ImageSurface.create_from_png(str(svg_png))
        s2 = cairo.ImageSurface.create_from_png(str(eps_png))
        d1, d2 = s1.get_data(), s2.get_data()
        st1, st2 = s1.get_stride(), s2.get_stride()
        w, h = min(s1.get_width(), s2.get_width()), min(s1.get_height(), s2.get_height())
        diff_sum = 0.0
        large_diff_px = 0
        # Sample every 2nd pixel for speed on Steam Deck
        sampled = 0
        for y in range(0, h, 2):
            r1, r2 = y * st1, y * st2
            for x in range(0, w, 2):
                i1, i2 = r1 + x * 4, r2 + x * 4
                delta = (abs(d1[i1] - d2[i2]) + abs(d1[i1 + 1] - d2[i2 + 1]) + abs(d1[i1 + 2] - d2[i2 + 2])) / (3.0 * 255.0)
                diff_sum += delta
                if delta > 0.12:
                    large_diff_px += 1
                sampled += 1
        mae = round(diff_sum / max(1, sampled), 4)
        large_ratio = round(large_diff_px / max(1, sampled), 4)
        return {
            "mean_abs_error": mae,
            "large_diff_pixel_ratio": large_ratio,
            "status": "PASS" if (mae <= 0.06 and large_ratio <= 0.12) else "WARN",
        }


def export_for_marketplace_profiles(
    scene: Scene,
    out_dir: str | Path,
    base_name: str,
    *,
    profile_id: str = "adobe_stock_vector",
    preview_width: int = 1250,
    preview_height: int = 1000,
) -> dict[str, Any]:
    """Export SVG master, properly scaled pure-vector EPS candidate, 20 MP JPEG, preview PNG, and full diagnostics."""
    spec = MARKETPLACE_PROFILES[profile_id]
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)

    svg_path = export_svg(scene, root / f"{base_name}.svg")
    scene_json_path = root / f"{base_name}.scene.json"
    scene.save_json(scene_json_path)

    eps_path = root / f"{base_name}.eps"
    eps_res = export_eps(scene, eps_path, target_width=spec.target_width, target_height=spec.target_height)

    # Render high-res raster (5000x4000 = 20 MP) directly from SVG vector master -> JPEG
    jpeg_path = root / f"{base_name}.jpg"
    preview_png_path = root / f"{base_name}_preview.png"
    with tempfile.TemporaryDirectory(prefix="raz_mkt_raster_") as tmp:
        hi_png = render_svg_to_png(svg_path, Path(tmp) / "hi.png", width=spec.target_width, height=spec.target_height)
        png_to_jpeg(hi_png, jpeg_path, quality=96)
    render_svg_to_png(svg_path, preview_png_path, width=preview_width, height=preview_height)

    bbox_info = measure_eps_actual_bbox(eps_path)
    zero_raster = check_eps_zero_raster(eps_path)
    svg_eps_cmp = compare_svg_vs_eps(svg_path, eps_path, width=800, height=int(800 * spec.target_height / spec.target_width))

    adobe_ok = (
        bbox_info["gs_valid"]
        and zero_raster
        and bbox_info["declared_megapixels"] >= 15.0
        and (eps_res.file_size_bytes / (1024 * 1024)) <= 45.0
    )
    shutterstock_ok = (
        bbox_info["gs_valid"]
        and zero_raster
        and (4.0 <= bbox_info["actual_artwork_megapixels"] <= 25.0)
        and svg_eps_cmp["status"] == "PASS"
    )

    return {
        "profile": asdict(spec),
        "files": {
            "svg": str(svg_path),
            "eps": str(eps_path),
            "jpeg": str(jpeg_path),
            "preview_png": str(preview_png_path),
            "scene_json": str(scene_json_path),
        },
        "artboard_dimensions": [spec.target_width, spec.target_height],
        "artboard_megapixels": round((spec.target_width * spec.target_height) / 1_000_000.0, 2),
        "eps_bbox_diagnostics": bbox_info,
        "zero_embedded_raster": zero_raster,
        "vector_object_count": eps_res.path_count,
        "file_sizes_bytes": {
            "svg": svg_path.stat().st_size,
            "eps": eps_res.file_size_bytes,
            "jpeg": jpeg_path.stat().st_size,
            "preview_png": preview_png_path.stat().st_size,
        },
        "svg_vs_eps_comparison": svg_eps_cmp,
        "eps_unsupported_effects_count": len(eps_res.unsupported_effects),
        "compatibility_assessment": {
            "adobe_stock_vector_technical": "CANDIDATE_PASS" if adobe_ok else "FAIL",
            "shutterstock_vector_technical": "CANDIDATE_PASS" if shutterstock_ok else "FAIL",
            "raster_illustration_technical": "CANDIDATE_PASS" if jpeg_path.is_file() else "FAIL",
            "illustrator_8_10_native_open": "UNVERIFIED_EXTERNALLY",
            "marketplace_submission_ready": False,  # Requires manual artistic acceptance + policy check!
        },
    }
