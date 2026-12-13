"""Lightweight procedural vector animation engine using canonical Scene + Cairo + FFmpeg.

Supports:
- Independent layer rotation
- Path reveal (progressive stroke reveal)
- Pulsing scale
- Smooth color transitions
- Sequential symbol activation
- Radial progress sweep
- Seamless periodic looping (t in [0, 1))
- PNG frame sequences, 1080p / optional 4K MP4, and transparent WebM (VP9 alpha)
"""

from __future__ import annotations

import math
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import cairo

from core.color import Color, parse_color
from core.scene import Group, PathNode, Scene
from core.transform import Transform


@dataclass
class LayerAnimSpec:
    rotate_turns: float = 0.0  # full 360-deg turns per loop (integer for seamless loop)
    pulse_amp: float = 0.0  # sinusoidal scale amplitude (e.g. 0.04 = +/-4%)
    pulse_freq: int = 1  # integer cycles per loop
    color_shift_hex: str | None = None  # optional target accent color to blend toward/back
    sequential_children: bool = False  # sequentially activate/highlight child groups
    path_reveal: bool = False  # animate stroke dashoffset / reveal


def _apply_matrix(ctx: cairo.Context, tf: Transform) -> None:
    if not tf.is_identity():
        ctx.transform(cairo.Matrix(tf.a, tf.b, tf.c, tf.d, tf.e, tf.f))


def _trace_commands(ctx: cairo.Context, cmds: list, reveal_fraction: float | None = None) -> None:
    ctx.new_path()
    limit = len(cmds)
    if reveal_fraction is not None:
        limit = max(2, int(math.ceil(len(cmds) * max(0.05, min(1.0, reveal_fraction)))))
    for cmd in cmds[:limit]:
        op = cmd[0]
        if op == "M":
            ctx.move_to(cmd[1], cmd[2])
        elif op == "L":
            ctx.line_to(cmd[1], cmd[2])
        elif op == "C":
            ctx.curve_to(cmd[1], cmd[2], cmd[3], cmd[4], cmd[5], cmd[6])
        elif op == "Z":
            ctx.close_path()


def _render_group_cairo(
    ctx: cairo.Context,
    scene: Scene,
    group: Group,
    t: float,
    layer_specs: dict[str, LayerAnimSpec],
    parent_alpha: float = 1.0,
    highlight_color: Color | None = None,
    reveal_frac: float | None = None,
) -> None:
    spec = layer_specs.get(group.name or "")
    cx, cy = scene.width / 2.0, scene.height / 2.0

    ctx.save()
    _apply_matrix(ctx, group.transform)

    if spec is not None:
        if spec.rotate_turns != 0.0:
            ang = 2.0 * math.pi * spec.rotate_turns * t
            ctx.translate(cx, cy)
            ctx.rotate(ang)
            ctx.translate(-cx, -cy)
        if spec.pulse_amp != 0.0:
            sc = 1.0 + spec.pulse_amp * math.sin(2.0 * math.pi * spec.pulse_freq * t)
            ctx.translate(cx, cy)
            ctx.scale(sc, sc)
            ctx.translate(-cx, -cy)
        if spec.color_shift_hex:
            blend_amt = 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
            if blend_amt > 0.01:
                highlight_color = parse_color(spec.color_shift_hex)
        if spec.path_reveal:
            # Smooth seamless reveal & retract across loop
            reveal_frac = 0.25 + 0.75 * (0.5 - 0.5 * math.cos(2.0 * math.pi * t))

    if group.clip_id and group.clip_id in scene.clips:
        clip_node = PathNode(commands=scene.clips[group.clip_id].commands)
        _trace_commands(ctx, clip_node.to_cubic_commands())
        ctx.clip()

    n_children = max(1, len(group.children))
    for idx, child in enumerate(group.children):
        child_alpha = parent_alpha * group.opacity
        if spec and spec.sequential_children:
            # Smooth travelling activation wave across sequential children (e.g. runes/nodes)
            phase = ((idx / n_children) - t) % 1.0
            dist = min(phase, 1.0 - phase)
            wave = max(0.28, math.exp(-((dist * 6.5) ** 2)))
            child_alpha *= wave

        if isinstance(child, Group):
            _render_group_cairo(ctx, scene, child, t, layer_specs, child_alpha, highlight_color, reveal_frac)
        else:
            _render_path_cairo(ctx, child, t, child_alpha, highlight_color, reveal_frac)

    ctx.restore()


def _render_path_cairo(
    ctx: cairo.Context,
    node: PathNode,
    t: float,
    alpha: float,
    shift_color: Color | None,
    reveal_frac: float | None,
) -> None:
    cmds = node.to_cubic_commands()
    if not cmds:
        return
    st = node.style
    if not st.has_fill() and not st.has_stroke():
        return

    ctx.save()
    _apply_matrix(ctx, node.transform)
    _trace_commands(ctx, cmds, reveal_fraction=reveal_frac)

    blend_t = 0.45 * (0.5 - 0.5 * math.cos(2.0 * math.pi * t))

    if st.has_fill():
        col = parse_color(st.fill)
        if col is not None:
            if shift_color is not None:
                col = col.blend(shift_color, blend_t)
            ctx.set_source_rgba(col.r, col.g, col.b, col.a * st.fill_opacity * alpha)
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if st.fill_rule == "evenodd" else cairo.FILL_RULE_WINDING)
            if st.has_stroke():
                ctx.fill_preserve()
            else:
                ctx.fill()

    if st.has_stroke():
        col = parse_color(st.stroke)
        if col is not None:
            if shift_color is not None:
                col = col.blend(shift_color, blend_t)
            ctx.set_source_rgba(col.r, col.g, col.b, col.a * st.stroke_opacity * alpha)
            ctx.set_line_width(st.stroke_width)
            cap = {"butt": cairo.LINE_CAP_BUTT, "round": cairo.LINE_CAP_ROUND, "square": cairo.LINE_CAP_SQUARE}.get(st.stroke_linecap, cairo.LINE_CAP_ROUND)
            join = {"miter": cairo.LINE_JOIN_MITER, "round": cairo.LINE_JOIN_ROUND, "bevel": cairo.LINE_JOIN_BEVEL}.get(st.stroke_linejoin, cairo.LINE_JOIN_ROUND)
            ctx.set_line_cap(cap)
            ctx.set_line_join(join)
            if st.stroke_dasharray:
                ctx.set_dash(st.stroke_dasharray, st.stroke_dashoffset)
            else:
                ctx.set_dash([])
            ctx.stroke()

    ctx.restore()


def _draw_radial_progress_overlay(ctx: cairo.Context, scene: Scene, t: float, accent_hex: str) -> None:
    """Seamless radial progress ring sweep overlay."""
    cx, cy = scene.width / 2.0, scene.height / 2.0
    r = min(scene.width, scene.height) * 0.465
    col = parse_color(accent_hex) or Color(0.0, 0.9, 1.0, 1.0)
    start = -math.pi / 2.0
    sweep = 2.0 * math.pi * t
    ctx.save()
    ctx.set_source_rgba(col.r, col.g, col.b, 0.72)
    ctx.set_line_width(14.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(cx, cy, r, start, start + sweep)
    ctx.stroke()
    ctx.restore()


def render_animation(
    scene: Scene,
    out_dir: str | Path,
    name: str,
    layer_specs: dict[str, LayerAnimSpec],
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    duration_sec: float = 4.0,
    transparent: bool = False,
    radial_progress_color: str | None = None,
) -> dict[str, Any]:
    """Render seamless looping PNG frame sequence + MP4 (and optional transparent WebM)."""
    out = Path(out_dir) / name
    frames_dir = out / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    total_frames = max(2, int(round(fps * duration_sec)))
    bg_col = parse_color(scene.background) if (not transparent and scene.background) else None

    scale = min(width / scene.width, height / scene.height)
    ox = (width - scene.width * scale) / 2.0
    oy = (height - scene.height * scale) / 2.0

    for fi in range(total_frames):
        t = fi / float(total_frames)  # exact seamless loop [0, 1)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        ctx = cairo.Context(surf)

        if bg_col is not None:
            ctx.set_source_rgb(bg_col.r, bg_col.g, bg_col.b)
            ctx.paint()

        ctx.translate(ox, oy)
        ctx.scale(scale, scale)

        for layer in scene.layers:
            _render_group_cairo(ctx, scene, layer, t, layer_specs)

        if radial_progress_color:
            _draw_radial_progress_overlay(ctx, scene, t, radial_progress_color)

        surf.write_to_png(str(frames_dir / f"frame_{fi:04d}.png"))

    result: dict[str, Any] = {
        "name": name,
        "frames_dir": str(frames_dir),
        "frame_count": total_frames,
        "resolution": f"{width}x{height}",
        "fps": fps,
        "transparent": transparent,
    }

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        pattern = str(frames_dir / "frame_%04d.png")
        if not transparent:
            mp4_path = out / f"{name}_{width}x{height}.mp4"
            proc = subprocess.run(
                [
                    ffmpeg, "-y", "-loglevel", "error",
                    "-framerate", str(fps),
                    "-i", pattern,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    str(mp4_path),
                ],
                capture_output=True, text=True,
            )
            if proc.returncode == 0 and mp4_path.is_file():
                result["mp4"] = str(mp4_path)
            else:
                result["mp4_error"] = proc.stderr.strip()
        else:
            webm_path = out / f"{name}_{width}x{height}_alpha.webm"
            proc = subprocess.run(
                [
                    ffmpeg, "-y", "-loglevel", "error",
                    "-framerate", str(fps),
                    "-i", pattern,
                    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24",
                    str(webm_path),
                ],
                capture_output=True, text=True,
            )
            if proc.returncode == 0 and webm_path.is_file():
                result["webm_alpha"] = str(webm_path)
            else:
                result["webm_error"] = proc.stderr.strip()
    return result


# Preconfigured animation choreography recipes
ANIMATION_RECIPES: dict[str, dict[str, Any]] = {
    "arcane_circle": {
        "collection": "fantasy_scifi_hud",
        "preset": "arcane_circle",
        "radial_progress_color": "#38BDF8",
        "layer_specs": {
            "Outer Astrolabe Ring": LayerAnimSpec(rotate_turns=1.0),
            "Runic Band": LayerAnimSpec(rotate_turns=1.0, sequential_children=True),
            "Sacred Geometry": LayerAnimSpec(rotate_turns=-1.0, path_reveal=True),
            "Cardinal Medallions": LayerAnimSpec(pulse_amp=0.035, pulse_freq=2),
            "Arcane Core": LayerAnimSpec(rotate_turns=2.0, pulse_amp=0.06, pulse_freq=2, color_shift_hex="#38BDF8"),
        },
    },
    "cyber_shield_core": {
        "collection": "technology_cybersecurity",
        "preset": "cyber_shield_core",
        "radial_progress_color": "#00E5FF",
        "layer_specs": {
            "PCB Circuit Topology": LayerAnimSpec(path_reveal=True),
            "Network Nodes": LayerAnimSpec(pulse_amp=0.02, pulse_freq=2),
            "Telemetry Rings": LayerAnimSpec(rotate_turns=1.0),
            "Cyber Shield Core": LayerAnimSpec(pulse_amp=0.045, pulse_freq=2, color_shift_hex="#FF2A85"),
        },
    },
}
