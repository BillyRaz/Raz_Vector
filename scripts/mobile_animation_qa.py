#!/usr/bin/env python3
"""Native V2 animation quality-assurance harness for RAZ Mobile.

Renders a six-piece representative gallery through the approved native
Scene+Cairo+FFmpeg animator (never EffectCraft), at conservative mobile settings,
and produces transparent frames, sprite sheets, alpha composites, contact sheets
and a machine-readable temporal/alpha QA report.

Usage:
    python3 scripts/mobile_animation_qa.py
    python3 scripts/mobile_animation_qa.py --out /sdcard/Download/RAZ_Mobile/Animation_QA
    python3 scripts/mobile_animation_qa.py --max-side 512 --fps 16 --duration 2.0
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import resource

import cairo

ROOT = Path(__file__).resolve().parent.parent
V2_ROOT = ROOT / "engines" / "vector_studio_v2"
GA_ROOT = ROOT / "engines" / "game_art_studio"
for _p in (str(V2_ROOT), str(GA_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from benchmarks.suite import build_bm03_metallic_emblem, build_bm06_rpg_inventory
from core.animator import ANIMATION_RECIPES, LayerAnimSpec, render_animation
from core.contact_sheet import generate_contact_sheet
from core.controls import DesignControls
from core.registry import get_preset
from core.textures_vfx import build_flipbook_sheet
from core.visual_qa import evaluate_visual_quality
from exporters.raster import render_svg_to_png
from exporters.svg import export_svg
from generators.abilities import build_ability_icon
from generators.items import build_item_icon

BG_BLACK = "#000000"
BG_WHITE = "#FFFFFF"
BG_GREY = "#808080"
BG_COLOR = "#C0387A"


def _scene_from_preset(collection: str, preset: str):
    _canonical, spec = get_preset(collection, preset)
    controls = DesignControls(
        width=int(spec["default_width"]),
        height=int(spec["default_height"]),
        palette=spec["default_palette"],
        seed=101,
        seamless=bool(spec.get("seamless", False)),
    )
    return spec["builder"](controls)


def _metallic_emblem_scene():
    scene = build_bm03_metallic_emblem()
    scene.layers = [layer for layer in scene.layers if layer.name == "Embossed Emblem"]
    scene.background = None
    return scene


def _gemstone_scene():
    return build_item_icon(
        "gem",
        "dark_fantasy_gothic",
        material="emerald",
        rarity="epic",
        include_plate=False,
        profile="gothic_premium",
    )


def _projectile_scene():
    return build_ability_icon(
        "fire",
        "dark_fantasy_gothic",
        rarity="epic",
        include_plate=False,
        profile="premium_painted",
    )


def build_cases() -> list[dict]:
    arcane = ANIMATION_RECIPES["arcane_circle"]
    shield = ANIMATION_RECIPES["cyber_shield_core"]
    return [
        {
            "id": "01_arcane_magic_circle",
            "title": "Arcane Magic Circle Rotation",
            "source": "V2 preset fantasy_scifi_hud/arcane_circle + native animator recipe",
            "scene": lambda: _scene_from_preset(arcane["collection"], arcane["preset"]),
            "layer_specs": arcane["layer_specs"],
            "radial_progress_color": arcane["radial_progress_color"],
        },
        {
            "id": "02_energy_shield_pulse",
            "title": "Energy Shield Pulse",
            "source": "V2 preset technology_cybersecurity/cyber_shield_core + native animator recipe",
            "scene": lambda: _scene_from_preset(shield["collection"], shield["preset"]),
            "layer_specs": shield["layer_specs"],
            "radial_progress_color": shield["radial_progress_color"],
        },
        {
            "id": "03_metallic_emblem",
            "title": "Metallic Emblem Animation",
            "source": "V2 benchmark generator build_bm03_metallic_emblem (materials/gradients/lighting)",
            "scene": _metallic_emblem_scene,
            "layer_specs": {
                "Embossed Emblem": LayerAnimSpec(rotate_turns=1.0, pulse_amp=0.02, pulse_freq=1),
            },
        },
        {
            "id": "04_glowing_gemstone",
            "title": "Glowing Gemstone Animation",
            "source": "Game Art item generator build_item_icon('gem') canonical V2 Scene",
            "scene": _gemstone_scene,
            "layer_specs": {
                "base": LayerAnimSpec(pulse_amp=0.03, pulse_freq=1, sequential_children=True, sequential_min_alpha=0.85),
                "highlight": LayerAnimSpec(color_shift_hex="#FFFFFF", pulse_amp=0.03, pulse_freq=1),
            },
        },
        {
            "id": "05_magical_projectile",
            "title": "Magical Projectile VFX",
            "source": "Game Art ability generator build_ability_icon('fire') canonical V2 Scene",
            "scene": _projectile_scene,
            "layer_specs": {
                "base": LayerAnimSpec(pulse_amp=0.04, pulse_freq=1, color_shift_hex="#FFE9A0"),
                "detail": LayerAnimSpec(rotate_turns=1.0),
                "highlight": LayerAnimSpec(pulse_amp=0.06, pulse_freq=2, color_shift_hex="#FFF6C8", sequential_children=True),
                "shadow": LayerAnimSpec(pulse_amp=0.05, pulse_freq=1),
            },
        },
        {
            "id": "06_fantasy_ui_element",
            "title": "Animated Fantasy UI Element",
            "source": "V2 benchmark generator build_bm06_rpg_inventory (game UI, gradients, 9-slice-safe panel)",
            "scene": build_bm06_rpg_inventory,
            "layer_specs": {
                "Inventory Slots": LayerAnimSpec(sequential_children=True, sequential_min_alpha=0.62, pulse_amp=0.008, pulse_freq=1),
                "Inventory Frame": LayerAnimSpec(pulse_amp=0.008, pulse_freq=1),
            },
        },
    ]


def render_dims(scene, max_side: int) -> tuple[int, int]:
    scale = max_side / max(scene.width, scene.height)
    return max(2, int(round(scene.width * scale))), max(2, int(round(scene.height * scale)))


def _load(path: Path) -> cairo.ImageSurface:
    surf = cairo.ImageSurface.create_from_png(str(path))
    surf.flush()
    return surf


def _downsample(surf: cairo.ImageSurface, max_side: int) -> cairo.ImageSurface:
    w, h = surf.get_width(), surf.get_height()
    sc = min(1.0, max_side / max(w, h))
    sw, sh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(small)
    ctx.scale(sw / w, sh / h)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint()
    small.flush()
    return small


def _pixel(data, i: int) -> tuple[int, int, int, int]:
    if sys.byteorder == "little":
        b, g, r, a = data[i], data[i + 1], data[i + 2], data[i + 3]
    else:
        a, r, g, b = data[i], data[i + 1], data[i + 2], data[i + 3]
    return r, g, b, a


def alpha_stats(path: Path) -> dict:
    surf = _load(path)
    w, h = surf.get_width(), surf.get_height()
    data = surf.get_data()
    stride = surf.get_stride()
    transparent = semi = opaque = 0
    premult_viol = 0
    leak = 0
    dark_edge = white_edge = 0
    alpha_sum = 0
    edge_luma_sum = 0.0
    corner_alpha = []
    for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        corner_alpha.append(_pixel(data, y * stride + x * 4)[3])
    border_touch = 0
    border_total = 0
    for y in range(h):
        off = y * stride
        edge_row = y in (0, h - 1)
        for x in range(w):
            r, g, b, a = _pixel(data, off + x * 4)
            alpha_sum += a
            if edge_row or x in (0, w - 1):
                border_total += 1
                if a > 8:
                    border_touch += 1
            if r > a + 1 or g > a + 1 or b > a + 1:
                premult_viol += 1
            if a == 0:
                transparent += 1
                if r or g or b:
                    leak += 1
            else:
                if a >= 250:
                    opaque += 1
                else:
                    semi += 1
                    ur = min(255, round(r * 255.0 / a))
                    ug = min(255, round(g * 255.0 / a))
                    ub = min(255, round(b * 255.0 / a))
                    luma = 0.2126 * ur + 0.7152 * ug + 0.0722 * ub
                    edge_luma_sum += luma
                    if luma < 16:
                        dark_edge += 1
                    elif luma > 240:
                        white_edge += 1
    total = w * h
    return {
        "width": w,
        "height": h,
        "alpha_min": 0 if transparent else (min(corner_alpha) if corner_alpha else 0),
        "alpha_mean": round(alpha_sum / total / 255.0, 4),
        "transparent_frac": round(transparent / total, 4),
        "semi_frac": round(semi / total, 4),
        "opaque_frac": round(opaque / total, 4),
        "corner_alpha": corner_alpha,
        "max_corner_alpha": max(corner_alpha) if corner_alpha else 0,
        "border_touch_frac": round(border_touch / max(1, border_total), 4),
        "premultiplied_violations": premult_viol,
        "premultiplied_violation_frac": round(premult_viol / total, 6),
        "transparent_color_leak": leak,
        "semi_dark_edge_frac": round(dark_edge / semi, 4) if semi else 0.0,
        "semi_white_edge_frac": round(white_edge / semi, 4) if semi else 0.0,
        "semi_edge_luma_mean": round(edge_luma_sum / semi, 2) if semi else 0.0,
    }


def _frame_features(surf: cairo.ImageSurface) -> tuple[float, float]:
    data = surf.get_data()
    stride = surf.get_stride()
    w, h = surf.get_width(), surf.get_height()
    alpha_sum = 0
    luma_premult_sum = 0.0
    for y in range(h):
        off = y * stride
        for x in range(w):
            r, g, b, a = _pixel(data, off + x * 4)
            alpha_sum += a
            luma_premult_sum += 0.2126 * r + 0.7152 * g + 0.0722 * b
    mean_alpha = alpha_sum / (w * h * 255.0)
    mean_luma = (luma_premult_sum / alpha_sum) if alpha_sum else 0.0
    return round(mean_alpha, 5), round(mean_luma, 3)


def _frame_delta(a: cairo.ImageSurface, b: cairo.ImageSurface) -> dict:
    wa, ha = a.get_width(), a.get_height()
    wb, hb = b.get_width(), b.get_height()
    if (wa, ha) != (wb, hb):
        return {"mean_abs": None, "max_abs": None}
    da, db = a.get_data(), b.get_data()
    sa, sb = a.get_stride(), b.get_stride()
    tot = 0
    mx = 0
    n = 0
    for y in range(ha):
        ia, ib = y * sa, y * sb
        for x in range(wa):
            ja, jb = ia + x * 4, ib + x * 4
            for k in range(4):
                d = abs(da[ja + k] - db[jb + k])
                tot += d
                n += 1
                if d > mx:
                    mx = d
    return {"mean_abs": round(tot / max(1, n), 4), "max_abs": mx}


def temporal_stats(frames: list[Path]) -> dict:
    small = [_downsample(_load(p), 128) for p in frames]
    feats = [_frame_features(s) for s in small]
    alphas = [f[0] for f in feats]
    lumas = [f[1] for f in feats]
    adjacent = [_frame_delta(small[i], small[i + 1]) for i in range(len(small) - 1)]
    adjacent_means = [d["mean_abs"] for d in adjacent if d["mean_abs"] is not None]
    seam = _frame_delta(small[-1], small[0])
    adjacent_mean = sum(adjacent_means) / len(adjacent_means) if adjacent_means else 0.0
    adjacent_max = max(adjacent_means) if adjacent_means else 0.0
    luma_deltas = [abs(lumas[i + 1] - lumas[i]) for i in range(len(lumas) - 1)]
    luma_std = math.sqrt(sum((v - sum(lumas) / len(lumas)) ** 2 for v in lumas) / len(lumas)) if lumas else 0.0
    seam_ratio = (seam["mean_abs"] / adjacent_mean) if adjacent_mean else 0.0
    return {
        "frames": len(frames),
        "mean_alpha_series": alphas,
        "mean_visible_luma_series": lumas,
        "alpha_std": round(math.sqrt(sum((v - sum(alphas) / len(alphas)) ** 2 for v in alphas) / len(alphas)), 6) if alphas else 0.0,
        "luma_std": round(luma_std, 4),
        "max_luma_step": round(max(luma_deltas), 4) if luma_deltas else 0.0,
        "adjacent_delta_mean": round(adjacent_mean, 4),
        "adjacent_delta_max": round(adjacent_max, 4),
        "loop_seam_delta": seam["mean_abs"],
        "loop_seam_ratio": round(seam_ratio, 4),
    }


def banding_info(path: Path) -> dict:
    surf = _load(path)
    w, h = surf.get_width(), surf.get_height()
    data = surf.get_data()
    stride = surf.get_stride()
    bins = [0] * 256
    for y in range(h):
        off = y * stride
        for x in range(w):
            r, g, b, a = _pixel(data, off + x * 4)
            if a < 200:
                continue
            luma = int(round(0.2126 * r + 0.7152 * g + 0.0722 * b))
            bins[max(0, min(255, luma))] += 1
    used = [i for i, c in enumerate(bins) if c]
    if not used:
        return {"unique_luma_levels": 0, "used_range": 0, "max_empty_gap": 0}
    lo, hi = min(used), max(used)
    max_gap = cur = 0
    for i in range(lo, hi + 1):
        if bins[i] == 0:
            cur += 1
            max_gap = max(max_gap, cur)
        else:
            cur = 0
    return {
        "unique_luma_levels": len(used),
        "used_range": hi - lo + 1,
        "max_empty_gap": max_gap,
    }


def parity_check(scene, dims: tuple[int, int], work: Path) -> dict:
    w, h = dims
    svg = export_svg(scene, work / "static_parity.svg", include_background=False)
    static_png = render_svg_to_png(svg, work / "static_parity.png", width=w, height=h)
    res = render_animation(
        scene, work, "parity_anim", {}, width=w, height=h, fps=1, duration_sec=1.0, transparent=True
    )
    anim_png = Path(res["frames_dir"]) / "frame_0000.png"
    a, b = _load(static_png), _load(anim_png)
    if (a.get_width(), a.get_height()) != (b.get_width(), b.get_height()):
        return {"status": "FAIL", "reason": "dimension mismatch", "mad": None, "frac_gt32": None}
    d = _frame_delta(a, b)
    wa, ha = a.get_width(), a.get_height()
    da, db = a.get_data(), b.get_data()
    sa, sb = a.get_stride(), b.get_stride()
    over = 0
    for y in range(ha):
        ia, ib = y * sa, y * sb
        for x in range(wa):
            ja, jb = ia + x * 4, ib + x * 4
            if max(abs(da[ja + k] - db[jb + k]) for k in range(4)) > 32:
                over += 1
    frac = over / (wa * ha)
    mad = d["mean_abs"]
    status = "PASS"
    if mad is None or mad > 12.0 or frac > 0.05:
        status = "FAIL"
    elif mad > 2.0 or frac > 0.002:
        status = "WARN"
    return {
        "status": status,
        "mad": mad,
        "max_abs": d["max_abs"],
        "frac_over_32": round(frac, 6),
        "static_png": str(static_png),
        "anim_frame_png": str(anim_png),
    }


def composite_strip(frame_paths: list[Path], bg_hex: str, out_path: Path, gap: int = 8) -> Path:
    imgs = [_load(p) for p in frame_paths]
    h = max(i.get_height() for i in imgs)
    w = sum(i.get_width() for i in imgs) + gap * (len(imgs) - 1)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    from core.color import Color

    c = Color.from_hex(bg_hex)
    ctx.set_source_rgb(c.r, c.g, c.b)
    ctx.paint()
    x = 0
    for img in imgs:
        ctx.save()
        ctx.translate(x, (h - img.get_height()) / 2.0)
        ctx.set_source_surface(img, 0, 0)
        ctx.paint()
        ctx.restore()
        x += img.get_width() + gap
    out_path.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_path))
    return out_path


def scale_copy(src: Path, size: int, out_path: Path) -> Path:
    surf = _load(src)
    w, h = surf.get_width(), surf.get_height()
    sc = size / max(w, h)
    sw, sh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(small)
    ctx.scale(sw / w, sh / h)
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    small.write_to_png(str(out_path))
    return out_path


def sprite_padding_check(sheet_path: Path, cols: int, rows: int, cell: int, pad: int) -> dict:
    surf = _load(sheet_path)
    data = surf.get_data()
    stride = surf.get_stride()
    ring = max(1, min(pad, 4))
    violations = 0
    checked = 0
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * cell, r * cell
            for y in range(y0, y0 + cell):
                for x in range(x0, x0 + cell):
                    if (x - x0) >= ring and (x - x0) < cell - ring and (y - y0) >= ring and (y - y0) < cell - ring:
                        continue
                    a = _pixel(data, y * stride + x * 4)[3]
                    checked += 1
                    if a != 0:
                        violations += 1
    return {"cell_ring_violations": violations, "cell_ring_checked": checked, "status": "PASS" if violations == 0 else "FAIL"}


def local_contact_sheet(items, out_path: Path, title: str, subtitle: str, cols: int = 4, thumb: int = 240) -> Path:
    n = len(items)
    cols = max(1, min(cols, n))
    rows = math.ceil(n / cols)
    pad = 28
    header = 96
    label_h = 44
    cell = thumb + 16
    width = pad * 2 + cols * cell + (cols - 1) * 14
    height = header + rows * (cell + label_h) + (rows - 1) * 14 + pad
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.055, 0.065, 0.085)
    ctx.paint()
    ctx.set_source_rgb(0.17, 0.77, 0.75)
    ctx.rectangle(pad, 26, 7, 44)
    ctx.fill()
    ctx.set_source_rgb(0.95, 0.96, 0.98)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(26)
    ctx.move_to(pad + 20, 56)
    ctx.show_text(title)
    ctx.set_source_rgb(0.62, 0.68, 0.76)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(15)
    ctx.move_to(pad + 20, 80)
    ctx.show_text(subtitle)
    for idx, (label, sub, png) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (cell + 14)
        y = header + r * (cell + label_h + 14)
        ctx.set_source_rgb(0.10, 0.12, 0.15)
        ctx.rectangle(x, y, cell, cell)
        ctx.fill()
        ctx.set_source_rgb(0.20, 0.24, 0.30)
        ctx.set_line_width(1.2)
        ctx.rectangle(x, y, cell, cell)
        ctx.stroke()
        img = _load(Path(png))
        iw, ih = img.get_width(), img.get_height()
        sc = min((thumb) / iw, (thumb) / ih)
        dw, dh = iw * sc, ih * sc
        ctx.save()
        ctx.translate(x + 8 + (thumb - dw) / 2.0, y + 8 + (thumb - dh) / 2.0)
        ctx.scale(sc, sc)
        ctx.set_source_surface(img, 0, 0)
        ctx.paint()
        ctx.restore()
        ctx.set_source_rgb(0.94, 0.96, 0.98)
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(13)
        ext = ctx.text_extents(label)
        ctx.move_to(x + cell / 2 - ext.width / 2, y + cell + 22)
        ctx.show_text(label)
        ctx.set_source_rgb(0.62, 0.69, 0.77)
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(11)
        ext = ctx.text_extents(sub)
        ctx.move_to(x + cell / 2 - ext.width / 2, y + cell + 38)
        ctx.show_text(sub)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    surf.write_to_png(str(out_path))
    return out_path


def _rss_mb() -> float | None:
    try:
        with open("/proc/self/statm") as fh:
            pages = int(fh.read().split()[1])
        return round(pages * os.sysconf("SC_PAGE_SIZE") / (1024 * 1024), 1)
    except Exception:
        return None


def run(out_root: Path, max_side: int, fps: int, duration: float, only: str | None) -> dict:
    out_root.mkdir(parents=True, exist_ok=True)
    frames_root = out_root / "frames"
    report: dict = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "engine": "RAZ Vector Studio V2 native animator (Scene + Cairo + FFmpeg)",
        "effectcraft_used": False,
        "environment": {
            "python": sys.version.split()[0],
            "platform": sys.platform,
            "machine": os.uname().machine,
            "cairo": cairo.version,
            "rsvg_convert": shutil.which("rsvg-convert"),
            "ffmpeg": shutil.which("ffmpeg"),
            "max_side": max_side,
            "fps": fps,
            "duration_sec": duration,
            "expected_frames": max(2, int(round(fps * duration))),
            "peak_rss_mb_start": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
        },
        "cases": {},
    }
    cases = [c for c in build_cases() if only is None or c["id"] == only or c["id"].startswith(only)]
    for case in cases:
        cid = case["id"]
        record: dict = {"title": case["title"], "source": case["source"], "issues": [], "observations": []}
        t_case = time.perf_counter()
        try:
            scene = case["scene"]()
            dims = render_dims(scene, max_side)
            record["scene"] = {
                "width": scene.width,
                "height": scene.height,
                "layers": [layer.name for layer in scene.layers],
                "gradients": sorted(scene.gradients.keys()),
                "background": scene.background,
            }
            record["render"] = {
                "width": dims[0],
                "height": dims[1],
                "fps": fps,
                "duration_sec": duration,
            }
            work = out_root / "_work" / cid
            work.mkdir(parents=True, exist_ok=True)
            t_render = time.perf_counter()
            result = render_animation(
                scene,
                frames_root,
                cid,
                case["layer_specs"],
                width=dims[0],
                height=dims[1],
                fps=fps,
                duration_sec=duration,
                transparent=True,
                radial_progress_color=case.get("radial_progress_color"),
            )
            record["render"].update(
                {
                    "frame_count": result["frame_count"],
                    "frames_dir": result["frames_dir"],
                    "render_seconds": round(time.perf_counter() - t_render, 2),
                    "webm_alpha": result.get("webm_alpha"),
                    "webm_error": result.get("webm_error"),
                }
            )
            frames = sorted(Path(result["frames_dir"]).glob("frame_*.png"))
            if len(frames) < 2:
                raise RuntimeError(f"only {len(frames)} frames rendered")
            record["render"]["frame_files"] = len(frames)

            record["static_parity"] = parity_check(scene, dims, work)
            record["alpha"] = {
                "first": alpha_stats(frames[0]),
                "middle": alpha_stats(frames[len(frames) // 2]),
                "last": alpha_stats(frames[-1]),
            }
            record["temporal"] = temporal_stats(frames)
            record["banding"] = banding_info(frames[len(frames) // 2])
            record["visual_qa_mid"] = evaluate_visual_quality(
                frames[len(frames) // 2], expect_transparent_padding=True
            )

            src_dir = out_root / "sources"
            src_dir.mkdir(parents=True, exist_ok=True)
            scene_json = scene.save_json(src_dir / f"{cid}.scene.json")
            frame0_svg = export_svg(scene, src_dir / f"{cid}_frame00.svg", include_background=False)
            record["sources"] = [str(scene_json), str(frame0_svg)]

            sheet_path = out_root / "spritesheets" / f"{cid}_8x4_pad8.png"
            sheet = build_flipbook_sheet(frames, sheet_path, cols=8, rows=4, cell_size=192, padding=8)
            record["sprite_sheet"] = sheet
            record["sprite_sheet"]["padding_check"] = sprite_padding_check(sheet_path, 8, 4, 192, 8)
            record["sprite_sheet"]["path"] = str(sheet_path)

            composites = []
            picks = [frames[0], frames[len(frames) // 2], frames[-1]]
            for bg_name, bg_hex in (("black", BG_BLACK), ("white", BG_WHITE), ("grey", BG_GREY), ("color", BG_COLOR)):
                cp = composite_strip(picks, bg_hex, out_root / "composites" / f"{cid}_on_{bg_name}.png")
                composites.append(str(cp))
            record["composites"] = composites

            scales = []
            for size in (32, 64, 128):
                sp = scale_copy(frames[len(frames) // 2], size, out_root / "gameplay_scale" / f"{cid}_{size}px.png")
                scales.append(str(sp))
            record["gameplay_scale"] = scales

            items = []
            step = max(1, len(frames) // 8)
            for i in range(0, len(frames), step)[:8]:
                items.append((f"frame {i:02d}", f"t={(i / len(frames)):.2f}", frames[i]))
            cs = local_contact_sheet(
                items,
                out_root / "contact_sheets" / f"{cid}_contact.png",
                f"{case['title']}",
                f"{dims[0]}x{dims[1]} @ {fps}fps • {len(frames)} frames • native Scene+Cairo",
                cols=4,
                thumb=220,
            )
            record["contact_sheet"] = str(cs)

            record["render"]["seconds_total"] = round(time.perf_counter() - t_render, 2)
            record["memory"] = {
                "current_rss_mb_after": _rss_mb(),
                "peak_rss_mb_after": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
            }

            alphas = record["alpha"].values()
            max_corner = max(a["max_corner_alpha"] for a in alphas)
            premult_frac = max(a["premultiplied_violation_frac"] for a in alphas)
            dark_frac = max(a["semi_dark_edge_frac"] for a in alphas)
            white_frac = max(a["semi_white_edge_frac"] for a in alphas)
            border_touch = max(a["border_touch_frac"] for a in alphas)
            parity = record["static_parity"]
            temp = record["temporal"]
            pad_status = record["sprite_sheet"]["padding_check"]["status"]

            if parity.get("status") == "FAIL":
                record["issues"].append(f"static_parity:{parity.get('mad')}>{12.0}")
            elif parity.get("status") == "WARN":
                record["issues"].append(f"static_parity_warn:{parity.get('mad')}")
            if max_corner > 8:
                record["issues"].append(f"corner_alpha:{max_corner}")
            if premult_frac > 0.001:
                record["issues"].append(f"premultiplied_violation_frac:{premult_frac}")
            if temp["loop_seam_ratio"] > 3.0:
                record["issues"].append(f"loop_seam_ratio:{temp['loop_seam_ratio']}")
            if temp["max_luma_step"] > 8.0:
                record["issues"].append(f"luma_step:{temp['max_luma_step']}")
            if pad_status == "FAIL":
                record["issues"].append("sprite_padding_bleed")
            if border_touch > 0.02:
                record["observations"].append(f"content_touches_canvas_border:{border_touch}")
            if dark_frac > 0.5:
                record["observations"].append(f"dark_semi_edge_fraction:{dark_frac}")
            if white_frac > 0.5:
                record["observations"].append(f"white_semi_edge_fraction:{white_frac}")
            record["observations"].append(
                f"banding_unique_levels:{record['banding']['unique_luma_levels']}/range{record['banding']['used_range']}"
            )
            record["status"] = "WARN" if record["issues"] else "PASS"
            if parity.get("status") == "FAIL" or premult_frac > 0.05 or pad_status == "FAIL":
                record["status"] = "FAIL"
        except Exception as exc:  # noqa: BLE001
            record["status"] = "FAIL"
            record["error"] = f"{type(exc).__name__}: {exc}"
        record["case_seconds"] = round(time.perf_counter() - t_case, 2)
        report["cases"][cid] = record
        print(f"[{record['status']}] {cid}  {record.get('render', {}).get('render_seconds', '-')}s  {record.get('error','')}")

    statuses = [c.get("status") for c in report["cases"].values()]
    report["totals"] = {
        "cases": len(statuses),
        "pass": statuses.count("PASS"),
        "warn": statuses.count("WARN"),
        "fail": statuses.count("FAIL"),
        "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
    }

    master_items = []
    for cid, rec in report["cases"].items():
        comp = next((c for c in rec.get("composites", []) if c.endswith("_on_grey.png")), None)
        mid = Path(rec["render"]["frames_dir"]) / "frame_0000.png" if rec.get("render") else None
        img = comp or (str(mid) if mid else None)
        if img and Path(img).is_file():
            master_items.append((cid, rec.get("status", "?"), Path(img)))
    if master_items:
        report["master_contact_sheet"] = str(
            local_contact_sheet(
                master_items,
                out_root / "contact_sheets" / "00_master_contact_sheet.png",
                "RAZ MOBILE — V2 ANIMATION QUALITY GALLERY",
                "Native Scene+Cairo animation • transparent assets composited on mid-grey for review",
                cols=3,
                thumb=300,
            )
        )

    (out_root / "animation_qa_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out_root / "animation_qa_report.md").write_text(render_markdown(report), encoding="utf-8")
    shutil.copy2(__file__, out_root / "mobile_animation_qa.py")
    return report


def render_markdown(report: dict) -> str:
    lines = []
    lines.append("# RAZ Mobile — V2 Animation Quality Report\n")
    lines.append(f"Generated: `{report['generated_at']}`  ")
    lines.append(f"Engine: **{report['engine']}**  ")
    lines.append(f"EffectCraft used: **{report['effectcraft_used']}** (optional interoperability only)\n")
    env = report["environment"]
    lines.append("## Environment\n")
    lines.append(f"- Python {env['python']} on {env['machine']} ({env['platform']})")
    lines.append(f"- Cairo {env['cairo']} · rsvg `{env['rsvg_convert']}` · ffmpeg `{env['ffmpeg']}`")
    lines.append(f"- Mobile-conservative settings: max side {env['max_side']}px · {env['fps']} FPS · {env['duration_sec']}s · {env['expected_frames']} frames\n")
    t = report["totals"]
    lines.append(f"## Summary\n")
    lines.append(f"- Cases: **{t['cases']}** · PASS **{t['pass']}** · WARN **{t['warn']}** · FAIL **{t['fail']}** · peak RSS **{t['peak_rss_mb']} MB**\n")
    lines.append("| Case | Status | Frames | Render s | Parity MAD | Loop seam ratio | Luma step | Sprite pad |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for cid, rec in report["cases"].items():
        r = rec.get("render", {})
        p = rec.get("static_parity", {})
        tp = rec.get("temporal", {})
        sp = rec.get("sprite_sheet", {}).get("padding_check", {})
        lines.append(
            f"| `{cid}` | **{rec.get('status')}** | {r.get('frame_files','-')} | {r.get('render_seconds','-')} | "
            f"{p.get('mad','-')} | {tp.get('loop_seam_ratio','-')} | {tp.get('max_luma_step','-')} | {sp.get('status','-')} |"
        )
    lines.append("\n## Per-case details\n")
    for cid, rec in report["cases"].items():
        lines.append(f"### {rec.get('title')} (`{cid}`)\n")
        lines.append(f"- Source: {rec.get('source')}")
        if rec.get("error"):
            lines.append(f"- **ERROR:** `{rec['error']}`\n")
            continue
        r = rec["render"]
        lines.append(f"- Render: {r['width']}x{r['height']} @ {r['fps']}fps, {r['frame_count']} frames, {r['render_seconds']}s")
        lines.append(f"- Static-frame parity: MAD {rec['static_parity']['mad']} · frac>32 {rec['static_parity']['frac_over_32']} · {rec['static_parity']['status']}")
        mid = rec["alpha"]["middle"]
        lines.append(
            f"- Alpha (middle): transparent {mid['transparent_frac']} · semi {mid['semi_frac']} · opaque {mid['opaque_frac']} · "
            f"corner max {max(a['max_corner_alpha'] for a in rec['alpha'].values())} · premult violations {mid['premultiplied_violations']}"
        )
        tp = rec["temporal"]
        lines.append(f"- Temporal: alpha σ {tp['alpha_std']} · luma σ {tp['luma_std']} · max luma step {tp['max_luma_step']} · loop seam ratio {tp['loop_seam_ratio']}")
        lines.append(f"- Sprite sheet: {rec['sprite_sheet']['frames']} frames, {rec['sprite_sheet']['cols']}x{rec['sprite_sheet']['rows']}, padding {rec['sprite_sheet']['padding']}px, {rec['sprite_sheet']['padding_check']['status']}")
        if rec.get("issues"):
            lines.append(f"- Issues: {', '.join(rec['issues'])}")
        if rec.get("observations"):
            lines.append(f"- Observations: {', '.join(rec['observations'])}")
        lines.append("")
    lines.append("## Evidence\n")
    lines.append("- Transparent PNG frame sequences: `frames/<case>/frames/`")
    lines.append("- Alpha WebM previews: `frames/<case>/*_alpha.webm` (when ffmpeg VP9 is available)")
    lines.append("- Sprite sheets: `spritesheets/` (8x4, 8px transparent gutters)")
    lines.append("- Alpha composites over black/white/grey/colour: `composites/`")
    lines.append("- Gameplay-scale reads (32/64/128 px): `gameplay_scale/`")
    lines.append("- Editable sources: `sources/<case>.scene.json` + `sources/<case>_frame00.svg`")
    lines.append("- Contact sheets: `contact_sheets/`")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    if Path("/sdcard/Download").is_dir():
        default_out = Path("/sdcard/Download/RAZ_Mobile/Animation_QA")
    else:
        default_out = ROOT / "output" / "mobile_animation_qa"
    parser = argparse.ArgumentParser(description="RAZ Mobile native V2 animation quality harness")
    parser.add_argument("--out", default=str(default_out))
    parser.add_argument("--max-side", type=int, default=384)
    parser.add_argument("--fps", type=int, default=16)
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--case", default=None, help="Render only one case id (prefix match)")
    args = parser.parse_args(argv)
    if not (256 <= args.max_side <= 1024):
        print("--max-side must be within 256..1024 for mobile verification", file=sys.stderr)
        return 2
    if not (12 <= args.fps <= 24):
        print("--fps must be within 12..24 for mobile verification", file=sys.stderr)
        return 2
    report = run(Path(args.out), args.max_side, args.fps, args.duration, args.case)
    print(json.dumps(report["totals"], indent=2))
    return 0 if report["totals"]["fail"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
