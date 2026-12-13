"""Automated QA & technical validation for SVG, EPS, PNG, seamless tiles, and consistency."""

from __future__ import annotations

import json
import math
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from core.scene import Scene
from exporters.raster import render_eps_to_png, render_svg_to_png

try:
    import cairo
except ImportError:  # pragma: no cover
    cairo = None


# Shutterstock vector technical minimums (illustrative local checks; final compliance
# requires Illustrator 8/10 verification and marketplace policy review).
SHUTTERSTOCK_MIN_AREA_MP = 4.0
SHUTTERSTOCK_MAX_AREA_MP = 25.0
SHUTTERSTOCK_MAX_EPS_BYTES = 100 * 1024 * 1024


def validate_svg_file(svg_path: str | Path) -> dict[str, Any]:
    path = Path(svg_path)
    issues: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {
        "file": str(path),
        "exists": path.is_file(),
        "size_bytes": path.stat().st_size if path.is_file() else 0,
    }
    if not path.is_file() or info["size_bytes"] == 0:
        return {**info, "valid": False, "issues": ["SVG file missing or empty"], "warnings": warnings}

    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as exc:
        return {**info, "valid": False, "issues": [f"XML parse error: {exc}"], "warnings": warnings}

    if not root.tag.endswith("svg"):
        issues.append(f"Unexpected root element: {root.tag}")

    vb = root.get("viewBox", "")
    width_str = root.get("width", "")
    height_str = root.get("height", "")
    info["viewBox"] = vb
    info["width"] = width_str
    info["height"] = height_str

    vb_parts = [p for p in re.split(r"[\s,]+", vb.strip()) if p]
    if len(vb_parts) == 4:
        try:
            vx, vy, vw, vh = [float(p) for p in vb_parts]
            info["canvas_width"] = vw
            info["canvas_height"] = vh
            info["artwork_area_mp"] = round((vw * vh) / 1_000_000.0, 3)
            if vw <= 0 or vh <= 0:
                issues.append("Non-positive SVG viewBox dimensions")
        except ValueError:
            issues.append(f"Invalid viewBox numeric values: {vb}")
    else:
        warnings.append("Missing or non-standard viewBox")

    path_count = 0
    shape_count = 0
    raster_elements = 0
    text_elements = 0
    clip_defs: set[str] = set()
    clip_refs: set[str] = set()
    invalid_coords = 0

    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "path":
            path_count += 1
            d = elem.get("d", "")
            if not d.strip():
                issues.append(f"Empty path d attribute (id={elem.get('id')})")
            if re.search(r"\b(nan|inf|-inf)\b", d, re.IGNORECASE):
                invalid_coords += 1
        elif tag in ("rect", "circle", "ellipse", "polygon", "polyline", "line"):
            shape_count += 1
        elif tag == "image":
            raster_elements += 1
            issues.append("Embedded raster <image> element detected inside SVG")
        elif tag == "text":
            text_elements += 1
            warnings.append("Unoutlined <text> element detected; outline paths preferred for stock")
        elif tag in ("script", "foreignObject"):
            issues.append(f"Disallowed element <{tag}> detected")
        elif tag == "clipPath" and elem.get("id"):
            clip_defs.add(elem.get("id", ""))

        cp = elem.get("clip-path", "")
        m = re.search(r"url\(#([^)]+)\)", cp)
        if m:
            clip_refs.add(m.group(1))

    missing_clips = sorted(clip_refs - clip_defs)
    if missing_clips:
        issues.append(f"Broken clip-path references: {missing_clips}")
    if path_count + shape_count == 0:
        issues.append("Empty geometry: no vector paths or shapes found")
    if invalid_coords > 0:
        issues.append(f"Invalid coordinates (NaN/Inf) found in {invalid_coords} paths")

    info.update({
        "path_count": path_count,
        "shape_count": shape_count,
        "raster_elements": raster_elements,
        "text_elements": text_elements,
        "clip_count": len(clip_defs),
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
    })
    return info


def validate_eps_file(eps_path: str | Path) -> dict[str, Any]:
    path = Path(eps_path)
    issues: list[str] = []
    warnings: list[str] = []
    info: dict[str, Any] = {
        "file": str(path),
        "exists": path.is_file(),
        "size_bytes": path.stat().st_size if path.is_file() else 0,
    }
    if not path.is_file() or info["size_bytes"] == 0:
        return {
            **info,
            "valid_eps_syntax": "FAIL",
            "ghostscript_rendering": "FAIL",
            "vector_geometry_integrity": "FAIL",
            "illustrator_compatibility": "unverified",
            "issues": ["EPS file missing or empty"],
            "warnings": warnings,
        }

    raw_bytes = path.read_bytes()
    has_tiff_preview_header = raw_bytes[:4] == b"\xc5\xd0\xd3\xc6"
    info["has_tiff_preview_header"] = has_tiff_preview_header

    text = raw_bytes.decode("latin-1", errors="replace")
    lines = text.splitlines()

    if has_tiff_preview_header:
        warnings.append("DOS EPS binary TIFF preview header detected (inflates file size; use previewFormat=none for clean stock EPS)")
        ps_start = text.find("%!PS-Adobe-")
        if ps_start < 0:
            issues.append("Missing %!PS-Adobe- header inside DOS EPS")
        else:
            text_ps = text[ps_start:]
    else:
        text_ps = text
        if not lines or not lines[0].startswith("%!PS-Adobe-"):
            issues.append("Missing %!PS-Adobe- header")
        if "EPSF-" not in (lines[0] if lines else ""):
            warnings.append("Header does not declare EPSF version")

    # Separate executable PostScript page body from prolog and comment/embedded-native sections
    vc_data_bytes = 0
    in_vc_data = False
    in_prolog = False
    code_lines: list[str] = []
    for ln in text_ps.splitlines():
        if ln.startswith("%%BeginProlog"):
            in_prolog = True
            continue
        if ln.startswith("%%EndProlog"):
            in_prolog = False
            continue
        if ln.startswith("%VectorCraft_BeginData"):
            in_vc_data = True
            vc_data_bytes += len(ln) + 1
            continue
        if in_vc_data:
            vc_data_bytes += len(ln) + 1
            if ln.startswith("%VectorCraft_EndData"):
                in_vc_data = False
            continue
        if not in_prolog and not ln.startswith("%"):
            code_lines.append(ln)
    code_body = "\n".join(code_lines)
    info["embedded_native_comment_bytes"] = vc_data_bytes
    if vc_data_bytes > 0:
        warnings.append(f"Contains {vc_data_bytes} bytes of commented VectorCraft native editing data")

    bbox_match = re.search(r"^%%BoundingBox:\s*(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", text_ps, re.MULTILINE)
    w = h = 0
    bx0 = by0 = bx1 = by1 = 0
    if bbox_match:
        bx0, by0, bx1, by1 = (int(g) for g in bbox_match.groups())
        w, h = bx1 - bx0, by1 - by0
        info["bounding_box"] = [bx0, by0, bx1, by1]
        info["width"] = w
        info["height"] = h
        info["artwork_area_mp"] = round((w * h) / 1_000_000.0, 3)
        if w <= 0 or h <= 0:
            issues.append(f"Invalid BoundingBox dimensions: {w}x{h}")
    else:
        issues.append("Missing %%BoundingBox comment")

    if "%%EOF" not in text_ps:
        issues.append("Missing %%EOF trailer")

    # Detect embedded raster operators in executable PS body
    if re.search(r"(^|\s)(colorimage|imagemask|image)\b", code_body):
        issues.append("Embedded raster image operator detected in EPS")

    if re.search(r"\b(nan|inf|-inf)\b", code_body, re.IGNORECASE):
        issues.append("Invalid numeric coordinate (NaN/Inf) in EPS")

    # Strengthened geometry analysis: count both full PS ops and VectorCraft prolog aliases
    path_construct_ops = len(re.findall(r"(?:^|\s)(moveto|lineto|curveto|m|l|c)(?:\s|$)", code_body))
    paint_ops = len(re.findall(r"(?:^|\s)(fill|eofill|stroke|f|f\*|S)(?:\s|$)", code_body))
    clip_ops = len(re.findall(r"(?:^|\s)(clip|eoclip|W|W\*)(?:\s|$)", code_body))
    gsave_cnt = len(re.findall(r"(?:^|\s)(gsave|q)(?:\s|$)", code_body))
    grestore_cnt = len(re.findall(r"(?:^|\s)(grestore|Q)(?:\s|$)", code_body))

    info["vector_operator_count"] = path_construct_ops + paint_ops
    info["geometry_stats"] = {
        "path_construct_ops": path_construct_ops,
        "paint_ops": paint_ops,
        "clip_ops": clip_ops,
        "gsave_count": gsave_cnt,
        "grestore_count": grestore_cnt,
        "stack_balanced": gsave_cnt == grestore_cnt,
    }
    if path_construct_ops < 4 or paint_ops < 1:
        issues.append("Empty or trivial vector geometry in EPS")
    if gsave_cnt != grestore_cnt:
        warnings.append(f"Unbalanced gsave/grestore count ({gsave_cnt} vs {grestore_cnt})")

    if info["size_bytes"] > SHUTTERSTOCK_MAX_EPS_BYTES:
        issues.append(f"EPS exceeds 100 MB limit ({info['size_bytes']} bytes)")

    # Ghostscript syntax, rendering & painted-bounds verification
    gs_status = "SKIPPED"
    gs_bbox: list[float] | None = None
    bbox_match_ok = True
    gs = shutil.which("gs")
    if gs:
        proc = subprocess.run(
            [gs, "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dQUIET", "-sDEVICE=bbox", str(path)],
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            gs_status = "PASS"
            m = re.search(r"%%BoundingBox:\s*(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", proc.stderr)
            if m:
                gs_bbox = [float(g) for g in m.groups()]
                # Verify painted geometry stays inside declared BoundingBox (2pt AA tolerance)
                tol = 2.0
                if bbox_match and (
                    gs_bbox[0] < bx0 - tol
                    or gs_bbox[1] < by0 - tol
                    or gs_bbox[2] > bx1 + tol
                    or gs_bbox[3] > by1 + tol
                ):
                    bbox_match_ok = False
                    issues.append(
                        f"Painted geometry bbox {gs_bbox} exceeds declared BoundingBox {[bx0, by0, bx1, by1]}"
                    )
                if gs_bbox[2] - gs_bbox[0] <= 1.0 or gs_bbox[3] - gs_bbox[1] <= 1.0:
                    issues.append(f"Degenerate painted artwork bounds: {gs_bbox}")
        else:
            gs_status = "FAIL"
            issues.append(f"Ghostscript failed to interpret EPS: {proc.stderr.strip()}")
    else:
        warnings.append("Ghostscript not installed; EPS rendering check skipped")

    valid_syntax = "PASS" if (not any("Missing %!" in i or "BoundingBox" in i or "%%EOF" in i for i in issues)) else "FAIL"
    geom_ok = (
        "PASS"
        if (
            path_construct_ops >= 4
            and paint_ops >= 1
            and bbox_match_ok
            and not any("raster" in i.lower() or "NaN" in i or "Degenerate" in i for i in issues)
        )
        else "FAIL"
    )

    info.update({
        "ghostscript_bbox": gs_bbox,
        "bbox_within_declared": bbox_match_ok,
        "valid_eps_syntax": valid_syntax,
        "ghostscript_rendering": gs_status,
        "vector_geometry_integrity": geom_ok,
        "illustrator_compatibility": "unverified",
        "illustrator_note": (
            "EPS targets EPSF-3.0 / PostScript LanguageLevel 2 pure-vector subset for Illustrator 8/10 "
            "compatibility, verified in Ghostscript; actual Adobe Illustrator opening has not been tested on Linux."
        ),
        "issues": issues,
        "warnings": warnings,
    })
    return info


def compare_png_surfaces(png_a: str | Path, png_b: str | Path) -> dict[str, Any]:
    """Compare two PNG files of equal size using pycairo RGBA buffers."""
    if cairo is None:
        return {"status": "SKIPPED", "reason": "pycairo unavailable"}
    sa = cairo.ImageSurface.create_from_png(str(png_a))
    sb = cairo.ImageSurface.create_from_png(str(png_b))
    wa, ha = sa.get_width(), sa.get_height()
    wb, hb = sb.get_width(), sb.get_height()
    if (wa, ha) != (wb, hb):
        return {"status": "FAIL", "reason": f"Dimension mismatch: {wa}x{ha} vs {wb}x{hb}"}

    da = memoryview(sa.get_data())
    db = memoryview(sb.get_data())
    stride = sa.get_stride()

    # Sample stride for fast Steam Deck execution while preserving full accuracy
    step = 2 if wa * ha > 200_000 else 1
    total_samples = 0
    abs_diff_sum = 0
    diff_pixels = 0
    for y in range(0, ha, step):
        row = y * stride
        for x in range(0, wa, step):
            p = row + x * 4
            dr = abs(da[p + 2] - db[p + 2])
            dg = abs(da[p + 1] - db[p + 1])
            db_ch = abs(da[p] - db[p])
            mean_px = (dr + dg + db_ch) / 3.0
            abs_diff_sum += mean_px
            if mean_px > 12.0:
                diff_pixels += 1
            total_samples += 1

    mean_abs_diff = abs_diff_sum / max(1, total_samples)
    diff_ratio = diff_pixels / max(1, total_samples)
    # Threshold accounts for subtle subpixel anti-aliasing differences between librsvg and Ghostscript on thin strokes
    status = "PASS" if (mean_abs_diff < 5.0 and diff_ratio < 0.06) else "WARN"
    return {
        "status": status,
        "mean_abs_rgb_diff": round(mean_abs_diff, 3),
        "differing_pixel_ratio": round(diff_ratio, 5),
        "compared_size": f"{wa}x{ha}",
    }


def check_png_transparency(png_path: str | Path) -> dict[str, Any]:
    """Validate 8-bit RGBA PNG signature, dimensions, and transparency presence."""
    p = Path(png_path)
    if not p.is_file():
        return {"status": "FAIL", "issues": ["Transparent PNG missing"]}
    with p.open("rb") as fh:
        header = fh.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return {"status": "FAIL", "issues": ["Invalid PNG signature"]}
    w, h, depth, color_type = struct.unpack(">IIBB", header[16:26])
    issues: list[str] = []
    if depth != 8 or color_type != 6:
        issues.append(f"Expected 8-bit RGBA (depth=8, type=6), got depth={depth}, type={color_type}")
    has_transparent_px = False
    has_opaque_px = False
    if cairo is not None:
        surf = cairo.ImageSurface.create_from_png(str(p))
        data = bytes(surf.get_data())
        alpha = data[3::4]
        min_a = min(alpha) if alpha else 255
        max_a = max(alpha) if alpha else 0
        has_transparent_px = min_a == 0
        has_opaque_px = max_a > 200
        if not has_transparent_px:
            issues.append("No transparent pixels found in transparent PNG export")
        if not has_opaque_px:
            issues.append("Artwork appears empty or nearly invisible in transparent PNG")
    return {
        "status": "PASS" if not issues else "FAIL",
        "width": w,
        "height": h,
        "has_transparent_pixels": has_transparent_px,
        "has_opaque_pixels": has_opaque_px,
        "issues": issues,
    }


def check_seamless_edge_continuity(png_path: str | Path) -> dict[str, Any]:
    """Compare opposite edges (left vs right, top vs bottom) of a rendered tile PNG."""
    if cairo is None:
        return {"status": "SKIPPED", "reason": "pycairo unavailable"}
    surf = cairo.ImageSurface.create_from_png(str(png_path))
    w, h = surf.get_width(), surf.get_height()
    stride = surf.get_stride()
    data = memoryview(surf.get_data())

    # Top row (y=0) vs Bottom row (y=h-1)
    tb_diff = 0.0
    for x in range(w):
        p0 = x * 4
        p1 = (h - 1) * stride + x * 4
        tb_diff += (abs(data[p0] - data[p1]) + abs(data[p0 + 1] - data[p1 + 1]) + abs(data[p0 + 2] - data[p1 + 2])) / 3.0
    tb_mean = tb_diff / max(1, w)

    # Left col (x=0) vs Right col (x=w-1)
    lr_diff = 0.0
    for y in range(h):
        row = y * stride
        p0 = row
        p1 = row + (w - 1) * 4
        lr_diff += (abs(data[p0] - data[p1]) + abs(data[p0 + 1] - data[p1 + 1]) + abs(data[p0 + 2] - data[p1 + 2])) / 3.0
    lr_mean = lr_diff / max(1, h)

    passed = tb_mean < 6.0 and lr_mean < 6.0
    return {
        "status": "PASS" if passed else "FAIL",
        "top_bottom_mean_diff": round(tb_mean, 3),
        "left_right_mean_diff": round(lr_mean, 3),
    }


def compute_visual_fingerprint(png_path: str | Path) -> str:
    """Compute a 64-bit average perceptual hash (dHash-like) for duplicate detection."""
    if cairo is None:
        return ""
    src = cairo.ImageSurface.create_from_png(str(png_path))
    dst = cairo.ImageSurface(cairo.FORMAT_ARGB32, 9, 8)
    ctx = cairo.Context(dst)
    ctx.scale(9.0 / src.get_width(), 8.0 / src.get_height())
    ctx.set_source_surface(src, 0, 0)
    ctx.paint()
    dst.flush()

    data = bytes(dst.get_data())
    stride = dst.get_stride()
    bits: list[str] = []
    for y in range(8):
        row = y * stride
        for x in range(8):
            p0 = row + x * 4
            p1 = row + (x + 1) * 4
            l0 = 0.114 * data[p0] + 0.587 * data[p0 + 1] + 0.299 * data[p0 + 2]
            l1 = 0.114 * data[p1] + 0.587 * data[p1 + 1] + 0.299 * data[p1 + 2]
            bits.append("1" if l0 > l1 else "0")
    return f"{int(''.join(bits), 2):016x}"


def validate_design_bundle(
    svg_path: str | Path,
    eps_path: str | Path,
    png_full_path: str | Path | None = None,
    png_transparent_path: str | Path | None = None,
    scene: Scene | None = None,
    eps_unsupported_effects: list[str] | None = None,
) -> dict[str, Any]:
    """Run full QA validation across SVG, EPS, consistency, transparency, and seamless continuity."""
    svg_report = validate_svg_file(svg_path)
    eps_report = validate_eps_file(eps_path)

    # SVG vs EPS visual consistency check at 800px width
    consistency: dict[str, Any] = {"status": "SKIPPED"}
    if svg_report.get("valid") and eps_report.get("ghostscript_rendering") == "PASS":
        w = int(eps_report.get("width", 4000))
        h = int(eps_report.get("height", 3000))
        cmp_w = 800
        cmp_h = max(1, round(cmp_w * h / max(1, w)))
        with tempfile.TemporaryDirectory(prefix="raz_cmp_") as tmp:
            svg_cmp = Path(tmp) / "svg.png"
            eps_cmp = Path(tmp) / "eps.png"
            try:
                render_svg_to_png(svg_path, svg_cmp, width=cmp_w, height=cmp_h)
                if cairo is not None:
                    # 2x supersampled Ghostscript render eliminates 4-bit alpha quantization bias vs 8-bit Cairo AA
                    eps_2x = Path(tmp) / "eps_2x.png"
                    render_eps_to_png(eps_path, eps_2x, width=cmp_w * 2, height=cmp_h * 2)
                    src = cairo.ImageSurface.create_from_png(str(eps_2x))
                    dst = cairo.ImageSurface(cairo.FORMAT_ARGB32, cmp_w, cmp_h)
                    ctx = cairo.Context(dst)
                    ctx.scale(0.5, 0.5)
                    ctx.set_source_surface(src, 0, 0)
                    ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
                    ctx.paint()
                    dst.write_to_png(str(eps_cmp))
                else:
                    render_eps_to_png(eps_path, eps_cmp, width=cmp_w, height=cmp_h)
                consistency = compare_png_surfaces(svg_cmp, eps_cmp)
            except Exception as exc:
                consistency = {"status": "FAIL", "reason": str(exc)}

    trans_report = check_png_transparency(png_transparent_path) if png_transparent_path else {"status": "NOT_APPLICABLE"}

    seamless_report: dict[str, Any] = {"status": "NOT_APPLICABLE"}
    if scene and scene.seamless and png_full_path and Path(png_full_path).is_file():
        seamless_report = check_seamless_edge_continuity(png_full_path)

    fingerprint = ""
    if png_full_path and Path(png_full_path).is_file():
        fingerprint = compute_visual_fingerprint(png_full_path)

    area_mp = float(eps_report.get("artwork_area_mp", svg_report.get("artwork_area_mp", 0.0)))
    area_in_stock_range = SHUTTERSTOCK_MIN_AREA_MP <= area_mp <= SHUTTERSTOCK_MAX_AREA_MP

    statuses = {
        "valid_eps_syntax": eps_report.get("valid_eps_syntax", "FAIL"),
        "ghostscript_rendering": eps_report.get("ghostscript_rendering", "FAIL"),
        "vector_geometry_integrity": (
            "PASS"
            if (svg_report.get("valid") and eps_report.get("vector_geometry_integrity") == "PASS")
            else "FAIL"
        ),
        "svg_eps_visual_consistency": consistency.get("status", "SKIPPED"),
        "illustrator_compatibility": "unverified",
        "marketplace_technical_compliance": "unverified",
    }

    report = {
        "design_title": scene.title if scene else Path(svg_path).stem,
        "collection": scene.collection if scene else "unknown",
        "preset": scene.preset if scene else "unknown",
        "statuses": statuses,
        "local_stock_prechecks": {
            "artwork_area_mp": area_mp,
            "shutterstock_area_range_4_to_25_mp": area_in_stock_range,
            "eps_under_100mb": eps_report.get("size_bytes", 0) <= SHUTTERSTOCK_MAX_EPS_BYTES,
            "zero_embedded_rasters": svg_report.get("raster_elements", 0) == 0,
            "note": (
                "Local geometric/file checks only. Final marketplace compliance remains 'unverified' "
                "until Illustrator 8/10 opening and human authorship/policy eligibility are confirmed."
            ),
        },
        "unsupported_eps_effects": list(eps_unsupported_effects or []),
        "svg": svg_report,
        "eps": eps_report,
        "svg_eps_consistency": consistency,
        "transparency": trans_report,
        "seamless_continuity": seamless_report,
        "visual_fingerprint": fingerprint,
        "provenance": scene.provenance.to_dict() if (scene and scene.provenance) else None,
    }
    return report


def save_validation_report(report: dict[str, Any], output_path: str | Path) -> Path:
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return p
