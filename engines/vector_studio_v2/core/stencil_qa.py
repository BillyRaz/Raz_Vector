"""Real connected-component and vector contour QA for Collection E (Stencils & Cutting).

Verifies:
1. Foreground (dark stencil material) connected components via pixel BFS on rendered PNG
   so unintended floating islands or broken bridges are caught automatically.
2. Vector duplicate-path / duplicate-contour detection across the canonical Scene.
3. Open vs closed path audit (cutting designs should consist of clean closed contours).

Note: Physical laser/Cricut/vinyl cutting compatibility still requires hardware testing
and is therefore always recorded honestly as `physical_cutting_verified: false`.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import cairo

from core.scene import Group, PathNode, Scene


def _iter_paths(group: Group):
    for child in group.children:
        if isinstance(child, Group):
            yield from _iter_paths(child)
        elif isinstance(child, PathNode):
            yield child


def _path_signature(node: PathNode) -> str:
    parts = []
    for cmd in node.commands:
        op = cmd[0]
        nums = [round(float(v), 1) for v in cmd[1:]]
        parts.append(f"{op}:{nums}")
    return f"{node.style.fill}|{node.style.stroke}|" + ";".join(parts)


def validate_stencil_scene_and_png(
    scene: Scene,
    png_path: str | Path,
    *,
    dark_threshold: int = 128,
    min_island_pixels: int = 12,
    max_allowed_foreground_components: int = 1,
) -> dict[str, Any]:
    """Run connected-component island analysis and duplicate-contour checks on a stencil."""
    seen_sigs: set[str] = set()
    duplicate_contours = 0
    open_paths = 0
    total_shapes = 0

    for layer in scene.layers:
        for node in _iter_paths(layer):
            total_shapes += 1
            sig = _path_signature(node)
            if sig in seen_sigs:
                duplicate_contours += 1
            else:
                seen_sigs.add(sig)
            if not node.commands or node.commands[-1][0] != "Z":
                open_paths += 1

    # Connected-component analysis on rendered PNG (downsampled to <= 480px for speed)
    surf = cairo.ImageSurface.create_from_png(str(png_path))
    w, h = surf.get_width(), surf.get_height()
    scale = min(1.0, 480.0 / max(w, h))
    sw, sh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))

    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(small)
    ctx.set_source_rgb(1, 1, 1)
    ctx.paint()
    ctx.scale(sw / w, sh / h)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint()
    small.flush()

    data = small.get_data()
    stride = small.get_stride()
    dark = bytearray(sw * sh)
    dark_pixels = 0
    for y in range(sh):
        row = y * stride
        base = y * sw
        for x in range(sw):
            idx = row + x * 4
            b, g, r = data[idx], data[idx + 1], data[idx + 2]
            lum = (r * 77 + g * 150 + b * 29) >> 8
            if lum < dark_threshold:
                dark[base + x] = 1
                dark_pixels += 1

    # 8-connected components for dark stencil material
    visited = bytearray(sw * sh)
    components: list[int] = []
    for y in range(sh):
        for x in range(sw):
            pos = y * sw + x
            if dark[pos] and not visited[pos]:
                q = deque([(x, y)])
                visited[pos] = 1
                size = 0
                while q:
                    cx, cy = q.popleft()
                    size += 1
                    for dx in (-1, 0, 1):
                        nx = cx + dx
                        if nx < 0 or nx >= sw:
                            continue
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            ny = cy + dy
                            if 0 <= ny < sh:
                                npos = ny * sw + nx
                                if dark[npos] and not visited[npos]:
                                    visited[npos] = 1
                                    q.append((nx, ny))
                if size >= min_island_pixels:
                    components.append(size)

    components.sort(reverse=True)
    # Count interior light cutouts (4-connected light regions not touching canvas border)
    l_vis = bytearray(sw * sh)
    interior_cutouts = 0
    for y in range(sh):
        for x in range(sw):
            pos = y * sw + x
            if not dark[pos] and not l_vis[pos]:
                q = deque([(x, y)])
                l_vis[pos] = 1
                touches_border = False
                size = 0
                while q:
                    cx, cy = q.popleft()
                    size += 1
                    if cx == 0 or cy == 0 or cx == sw - 1 or cy == sh - 1:
                        touches_border = True
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < sw and 0 <= ny < sh:
                            npos = ny * sw + nx
                            if not dark[npos] and not l_vis[npos]:
                                l_vis[npos] = 1
                                q.append((nx, ny))
                if size >= min_island_pixels and not touches_border:
                    interior_cutouts += 1

    issues: list[str] = []
    if len(components) == 0:
        issues.append("No dark stencil geometry detected")
    elif len(components) > max_allowed_foreground_components:
        issues.append(
            f"Unbridged floating islands detected: {len(components)} foreground components "
            f"(expected <= {max_allowed_foreground_components}); sizes={components[:6]}"
        )
    if duplicate_contours > 0:
        issues.append(f"Duplicate overlapping vector contours detected: {duplicate_contours}")

    status = "PASS" if not issues else "WARN"
    return {
        "status": status,
        "foreground_components": len(components),
        "component_pixel_sizes": components[:8],
        "interior_cutout_regions": interior_cutouts,
        "dark_coverage_ratio": round(dark_pixels / max(1, sw * sh), 4),
        "total_vector_shapes": total_shapes,
        "duplicate_contours": duplicate_contours,
        "open_paths": open_paths,
        "issues": issues,
        "physical_cutting_verified": False,
        "notes": "Automated connected-component & duplicate-contour QA only; physical Cricut/laser cutting remains unverified.",
    }
