"""Automated Visual Quality Gates for RAZ Vector Studio V2 (Section 10).

Evaluates rendered previews for:
- Contrast & dynamic luminance range
- Edge density / visual complexity balance
- Sprite padding & alpha-border clipping safety (for Game UI / VFX)
- Seamless border continuity (for Tileable Textures / Patterns)
- Actionable warnings and suggestions

IMPORTANT: Automated visual metrics NEVER replace human artistic inspection.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cairo


def evaluate_visual_quality(
    png_path: str | Path,
    *,
    expect_transparent_padding: bool = False,
    expect_seamless: bool = False,
    padding_px: int = 4,
) -> dict[str, Any]:
    """Inspect a rendered PNG preview via Cairo pixel buffer and return structured QA metrics."""
    p = Path(png_path)
    if not p.is_file():
        return {"status": "FAIL", "issues": [f"Preview file missing: {p}"], "automated_metrics_replace_human_inspection": False}

    surf = cairo.ImageSurface.create_from_png(str(p))
    w, h = surf.get_width(), surf.get_height()
    # Downsample to <= 320px for fast Steam Deck evaluation
    sc = min(1.0, 320.0 / max(w, h))
    sw, sh = max(4, int(round(w * sc))), max(4, int(round(h * sc)))
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(small)
    ctx.set_operator(cairo.OPERATOR_SOURCE)
    ctx.scale(sw / w, sh / h)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint()
    small.flush()

    data = small.get_data()
    stride = small.get_stride()

    lums: list[float] = []
    edge_sum = 0.0
    opaque_count = 0
    border_clipped = 0

    prev_row = [0.0] * sw
    for y in range(sh):
        row_off = y * stride
        cur_row = [0.0] * sw
        for x in range(sw):
            idx = row_off + x * 4
            b, g, r, a = data[idx], data[idx + 1], data[idx + 2], data[idx + 3]
            if a > 16:
                opaque_count += 1
                if expect_transparent_padding and (x < padding_px or y < padding_px or x >= sw - padding_px or y >= sh - padding_px):
                    border_clipped += 1
            lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
            cur_row[x] = lum
            lums.append(lum)
            if x > 0:
                edge_sum += abs(lum - cur_row[x - 1])
            if y > 0:
                edge_sum += abs(lum - prev_row[x])
        prev_row = cur_row

    lums_sorted = sorted(lums)
    n = max(1, len(lums_sorted))
    p05 = lums_sorted[int(n * 0.05)]
    p95 = lums_sorted[min(n - 1, int(n * 0.95))]
    dynamic_range = round(p95 - p05, 4)
    edge_density = round(edge_sum / max(1, sw * sh * 2), 4)
    opaque_ratio = round(opaque_count / max(1, sw * sh), 4)

    seamless_diff = None
    if expect_seamless:
        diff_h = 0.0
        for y in range(sh):
            r0 = y * stride
            i_l = r0
            i_r = r0 + (sw - 1) * 4
            diff_h += (abs(data[i_l] - data[i_r]) + abs(data[i_l + 1] - data[i_r + 1]) + abs(data[i_l + 2] - data[i_r + 2])) / (3.0 * 255.0)
        diff_v = 0.0
        for x in range(sw):
            i_t = x * 4
            i_b = (sh - 1) * stride + x * 4
            diff_v += (abs(data[i_t] - data[i_b]) + abs(data[i_t + 1] - data[i_b + 1]) + abs(data[i_t + 2] - data[i_b + 2])) / (3.0 * 255.0)
        seamless_diff = round(max(diff_h / sh, diff_v / sw), 4)

    warnings: list[str] = []
    suggestions: list[str] = []
    if dynamic_range < 0.14:
        warnings.append(f"Low tonal contrast (p95-p05={dynamic_range})")
        suggestions.append("Increase foreground/background luminance separation or add highlight/shadow accents.")
    if edge_density < 0.004:
        warnings.append(f"Very low visual complexity (edge_density={edge_density})")
        suggestions.append("Add secondary focal details or framing hierarchy.")
    elif edge_density > 0.22:
        warnings.append(f"High visual clutter risk (edge_density={edge_density})")
        suggestions.append("Increase negative space around focal elements.")
    if expect_transparent_padding and border_clipped > 0:
        warnings.append(f"Sprite padding warning: {border_clipped} opaque pixels touch outer {padding_px}px border")
        suggestions.append("Increase sprite safe margin before atlas packing to prevent UV bleed.")
    if seamless_diff is not None and seamless_diff > 0.12:
        warnings.append(f"Seamless edge discontinuity detected (max_edge_diff={seamless_diff})")
        suggestions.append("Verify periodic wrap-around coordinates on tile edges.")

    status = "PASS" if not warnings else "WARN"
    return {
        "status": status,
        "resolution": [w, h],
        "dynamic_range_p95_p05": dynamic_range,
        "edge_density": edge_density,
        "opaque_ratio": opaque_ratio,
        "border_clipped_pixels": border_clipped if expect_transparent_padding else 0,
        "seamless_edge_diff": seamless_diff,
        "warnings": warnings,
        "suggestions": suggestions,
        "automated_metrics_replace_human_inspection": False,
    }
