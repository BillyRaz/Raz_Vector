"""Technical & Readability QA Validator for Game Sprites.

Validates:
- Transparent background integrity (corner & perimeter alpha safety)
- Safe sprite margin / padding (no accidental edge clipping)
- Dynamic luminance range & silhouette occupancy (rejects empty/muddy sprites)
- Multi-resolution readability checks at 32, 48, 64, 128, 256 px
- Nine-slice border validity (L+R < width, B+T < height)
- Reminder: automated checks NEVER replace human artistic inspection.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import cairo


def validate_game_sprite(
    png_path: str | Path,
    *,
    expect_transparent: bool = True,
    min_padding_px: int = 2,
    nine_slice_border: Sequence[int] | None = None,
) -> dict[str, Any]:
    p = Path(png_path)
    if not p.is_file():
        return {"status": "FAIL", "file": str(p), "issues": ["File does not exist"], "human_review_required": True}

    surf = cairo.ImageSurface.create_from_png(str(p))
    w, h = surf.get_width(), surf.get_height()
    stride = surf.get_stride()
    data = surf.get_data()

    opaque_px = 0
    semi_px = 0
    border_opaque = 0
    lums: list[float] = []
    edge_sum = 0.0
    prev_row = [0.0] * w

    for y in range(h):
        row = y * stride
        cur_row = [0.0] * w
        for x in range(w):
            i = row + x * 4
            b, g, r, a = data[i], data[i + 1], data[i + 2], data[i + 3]
            if a > 200:
                opaque_px += 1
            elif a > 12:
                semi_px += 1
            if a > 24:
                if expect_transparent and (x < min_padding_px or y < min_padding_px or x >= w - min_padding_px or y >= h - min_padding_px):
                    border_opaque += 1
                # Unpremultiply luminance safely
                inv_a = 255.0 / max(1, a)
                ur = min(255.0, r * inv_a)
                ug = min(255.0, g * inv_a)
                ub = min(255.0, b * inv_a)
                lum = (0.2126 * ur + 0.7152 * ug + 0.0722 * ub) / 255.0
                lums.append(lum)
                cur_row[x] = lum
            if x > 0:
                edge_sum += abs(cur_row[x] - cur_row[x - 1])
            if y > 0:
                edge_sum += abs(cur_row[x] - prev_row[x])
        prev_row = cur_row

    total_px = max(1, w * h)
    coverage = round((opaque_px + semi_px) / total_px, 4)
    if lums:
        ls = sorted(lums)
        n = len(ls)
        dyn_range = round(ls[min(n - 1, int(n * 0.96))] - ls[int(n * 0.04)], 4)
    else:
        dyn_range = 0.0
    edge_density = round(edge_sum / max(1, total_px * 2), 4)

    issues: list[str] = []
    warnings: list[str] = []

    if coverage < 0.04:
        issues.append(f"Sprite appears nearly empty (coverage={coverage})")
    elif coverage > 0.995 and expect_transparent:
        warnings.append(f"Sprite has almost no transparent background (coverage={coverage})")

    if expect_transparent and border_opaque > 0:
        warnings.append(f"{border_opaque} opaque pixels touch outer {min_padding_px}px margin")

    if dyn_range < 0.12:
        warnings.append(f"Low internal tonal contrast (p96-p04={dyn_range})")

    if nine_slice_border and len(nine_slice_border) == 4:
        bl, bb, br, bt = nine_slice_border
        if bl + br >= w or bb + bt >= h:
            issues.append(f"Invalid 9-slice border {list(nine_slice_border)} for size {w}x{h}")

    # Check corner transparency explicitly
    corner_alphas = []
    for cx, cy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        corner_alphas.append(data[cy * stride + cx * 4 + 3])
    if expect_transparent and any(ca > 16 for ca in corner_alphas):
        warnings.append(f"Non-transparent corner pixels detected: {corner_alphas}")

    status = "FAIL" if issues else ("WARN" if warnings else "PASS")
    return {
        "status": status,
        "file": str(p),
        "width": w,
        "height": h,
        "coverage": coverage,
        "dynamic_range": dyn_range,
        "edge_density": edge_density,
        "border_opaque_px": border_opaque,
        "issues": issues,
        "warnings": warnings,
        "human_review_required": True,
    }


def validate_multi_res_bundle(paths_by_size: dict[str, Path], expect_transparent: bool = True) -> dict[str, Any]:
    results = {}
    overall = "PASS"
    for sz_key, path in paths_by_size.items():
        if sz_key == "svg" or not str(path).endswith(".png"):
            continue
        sz = int(sz_key) if sz_key.isdigit() else 128
        res = validate_game_sprite(
            path,
            expect_transparent=expect_transparent,
            min_padding_px=1 if sz <= 48 else 2,
        )
        results[sz_key] = res
        if res["status"] == "FAIL":
            overall = "FAIL"
        elif res["status"] == "WARN" and overall == "PASS":
            overall = "WARN"
    return {"status": overall, "resolutions": results}
