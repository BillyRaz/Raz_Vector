"""Phase 3–5 EffectCraft Motion Graphics Collections Builder & Packager.

Produces 6 distinct multi-layer animated motion-graphics compositions and
commercial release candidates under `releases/motion/`, using isolated pure-vector
SVG layers from the 5 RAZ Vector Studio collections + native EffectCraft VFX.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.controls import DesignControls
from core.effectcraft_bridge import EffectCraftProjectBuilder, LayerMotionSpec
from core.registry import get_preset
from core.release_builder import CUSTOMER_LICENSE


def build_six_motion_collections(root_dir: str | Path, width: int = 1280, height: int = 720, fps: int = 30, duration: float = 5.0) -> dict[str, Any]:
    root = Path(root_dir).resolve()
    motion_rel = root / "releases" / "motion"
    motion_rel.mkdir(parents=True, exist_ok=True)
    builder = EffectCraftProjectBuilder()

    # Exact 5.0-second seamless loop angular frequency: 2*pi / 5.0 = 1.256637 rad/s
    w1 = 2.0 * 3.14159265 / duration
    w2 = 2.0 * w1
    deg_per_sec = 360.0 / duration

    def _sc(scene_w: int, scene_h: int) -> float:
        return round(min(width / scene_w, height / scene_h) * 100.0, 2)

    specs: list[dict[str, Any]] = [
        {
            "pack_name": "RAZ_Animated_Arcane_Circles",
            "collection": "fantasy_scifi_hud",
            "preset": "arcane_circle",
            "comp_name": "RAZ_Celestial_Magic_Circle",
            "formats": ("h264", "webm", "prores", "gif", "png_seq", "lottie"),
            "transparent_preview": True,
            "layer_specs_fn": lambda sc: {
                "Outer Astrolabe Ring": LayerMotionSpec("Outer Astrolabe Ring", rotation_expr=f"time * {deg_per_sec:.4f}"),
                "Runic Band": LayerMotionSpec("Runic Band", rotation_expr=f"time * {deg_per_sec:.4f}", opacity_expr=f"76 + 24 * Math.sin(time * {w2:.4f})"),
                "Sacred Geometry": LayerMotionSpec("Sacred Geometry", rotation_expr=f"-time * {deg_per_sec:.4f}", effects=["Glow"]),
                "Cardinal Medallions": LayerMotionSpec("Cardinal Medallions", scale_expr=f"var s = {sc} + 1.4 * Math.sin(time * {w2:.4f}); [s, s, 100]"),
                "Arcane Core": LayerMotionSpec("Arcane Core", rotation_expr=f"time * {deg_per_sec * 2:.4f}", scale_expr=f"var s = {sc} + 2.2 * Math.sin(time * {w2:.4f}); [s, s, 100]", effects=["Glow"]),
            },
        },
        {
            "pack_name": "RAZ_Animated_SciFi_HUD",
            "collection": "fantasy_scifi_hud",
            "preset": "reticle_02",
            "comp_name": "RAZ_Futuristic_Targeting_HUD",
            "formats": ("h264", "gif"),
            "transparent_preview": True,
            "layer_specs_fn": lambda sc: {
                "Outer Housing": LayerMotionSpec("Outer Housing", rotation_expr=f"Math.sin(time * {w1:.4f}) * 30", scale_expr=f"var s = {sc} + 1.8 * Math.sin(time * {w2:.4f}); [s, s, 100]"),
                "Reticle Crosshairs": LayerMotionSpec("Reticle Crosshairs", rotation_expr=f"-time * {deg_per_sec:.4f}", effects=["Glow"]),
                "Center Lock": LayerMotionSpec("Center Lock", opacity_expr=f"60 + 40 * Math.sin(time * {w2 * 2:.4f})", scale_expr=f"var s = {sc} + 3.0 * Math.sin(time * {w2:.4f}); [s, s, 100]", effects=["Glow"]),
            },
        },
        {
            "pack_name": "RAZ_Cybersecurity_Motion_Graphics",
            "collection": "technology_cybersecurity",
            "preset": "cyber_shield_core",
            "comp_name": "RAZ_Cybersecurity_Network",
            "formats": ("h264", "gif"),
            "transparent_preview": True,
            "layer_specs_fn": lambda sc: {
                "PCB Circuit Topology": LayerMotionSpec("PCB Circuit Topology", opacity_expr=f"80 + 20 * Math.sin(time * {w2:.4f})"),
                "Network Nodes": LayerMotionSpec("Network Nodes", scale_expr=f"var s = {sc} + 0.9 * Math.sin(time * {w2:.4f}); [s, s, 100]"),
                "Telemetry Rings": LayerMotionSpec("Telemetry Rings", rotation_expr=f"time * {deg_per_sec:.4f}", effects=["Glow"]),
                "Cyber Shield Core": LayerMotionSpec(
                    "Cyber Shield Core",
                    scale_expr=f"var s = {sc} + 2.0 * Math.sin(time * {w2:.4f}); [s, s, 100]",
                    effects=["Glow"],
                ),
            },
        },
        {
            "pack_name": "RAZ_Business_Infographic_Animations",
            "collection": "business_finance",
            "preset": "executive_analytics_suite",
            "comp_name": "RAZ_Financial_Infographic",
            "formats": ("h264", "gif"),
            "transparent_preview": False,
            "layer_specs_fn": lambda sc: {
                "Hero Financial Dashboard": LayerMotionSpec(
                    "Hero Financial Dashboard",
                    keyframes=[
                        ("transform/opacity", 0.0, "0"),
                        ("transform/opacity", 0.65, "100"),
                        ("transform/position", 0.0, json.dumps([width / 2.0, height / 2.0 + 45.0, 0.0])),
                        ("transform/position", 0.75, json.dumps([width / 2.0, height / 2.0, 0.0])),
                    ],
                ),
                "Business Icon Suite": LayerMotionSpec(
                    "Business Icon Suite",
                    keyframes=[
                        ("transform/opacity", 0.0, "0"),
                        ("transform/opacity", 0.35, "0"),
                        ("transform/opacity", 1.1, "100"),
                    ],
                    position_expr=f"[{width / 2.0}, {height / 2.0} + Math.sin(time * {w1:.4f}) * 7, 0]",
                ),
                "Connector Lines": LayerMotionSpec("Connector Lines", opacity_expr=f"58 + 42 * Math.sin(time * {w2:.4f})"),
            },
        },
        {
            "pack_name": "RAZ_Luxury_Motion_Backgrounds",
            "collection": "decorative_patterns",
            "preset": "art_deco_rosette",
            "comp_name": "RAZ_Luxury_Ornamental_Loop",
            "formats": ("h264", "gif"),
            "transparent_preview": False,
            "layer_specs_fn": lambda sc: {
                "Diamond Trellis": LayerMotionSpec("Diamond Trellis", scale_expr=f"var s = {sc * 1.18:.2f}; [s, s, 100]", position_expr=f"[{width / 2.0} + Math.sin(time * {w1:.4f}) * 16, {height / 2.0} + Math.cos(time * {w1:.4f}) * 16, 0]"),
                "Botanical Rosettes": LayerMotionSpec("Botanical Rosettes", scale_expr=f"var s = {sc * 1.18:.2f} + 1.2 * Math.sin(time * {w2:.4f}); [s, s, 100]", position_expr=f"[{width / 2.0} - Math.sin(time * {w1:.4f}) * 12, {height / 2.0} - Math.cos(time * {w1:.4f}) * 12, 0]", effects=["Glow"]),
                "Gold Filigree Accents": LayerMotionSpec("Gold Filigree Accents", scale_expr=f"var s = {sc * 1.18:.2f}; [s, s, 100]", opacity_expr=f"72 + 28 * Math.sin(time * {w2:.4f})"),
            },
        },
        {
            "pack_name": "RAZ_Abstract_Motion_Backgrounds",
            "collection": "abstract_backgrounds",
            "preset": "waves",
            "comp_name": "RAZ_Abstract_Flowing_Waves",
            "formats": ("h264", "gif"),
            "transparent_preview": False,
            "layer_specs_fn": lambda sc: {
                "Atmospheric Sky": LayerMotionSpec("Atmospheric Sky", scale_expr=f"var s = {sc * 1.08:.2f} + 1.0 * Math.sin(time * {w1:.4f}); [s, s, 100]", effects=["Glow"]),
                "Layered Bézier Waves": LayerMotionSpec("Layered Bézier Waves", scale_expr=f"var s = {sc * 1.08:.2f}; [s, s, 100]", position_expr=f"[{width / 2.0} + Math.sin(time * {w1:.4f}) * 24, {height / 2.0} + Math.cos(time * {w1:.4f}) * 12, 0]"),
            },
        },
    ]

    summary: dict[str, Any] = {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "packs": {}}

    for item in specs:
        canonical, preset_spec = get_preset(item["collection"], item["preset"])
        controls = DesignControls(
            width=preset_spec["default_width"],
            height=preset_spec["default_height"],
            palette=preset_spec["default_palette"],
            seed=101,
            seamless=bool(preset_spec.get("seamless", False)),
        )
        scene = preset_spec["builder"](controls)
        sc = _sc(scene.width, scene.height)

        rc_dir = motion_rel / f"{item['pack_name']}_RC"
        proj_info = builder.build_layered_motion_project(
            scene=scene,
            project_dir=rc_dir / "project",
            comp_name=item["comp_name"],
            layer_specs=item["layer_specs_fn"](sc),
            width=width,
            height=height,
            fps=fps,
            duration=duration,
        )
        render_info = builder.render_outputs(
            proj_path=proj_info["project_ecproj"],
            comp_name=item["comp_name"],
            out_dir=rc_dir / "renders",
            formats=item["formats"],
            fps=fps,
            preview_times=(0.0, duration * 0.35, duration * 0.70),
            transparent=item["transparent_preview"],
        )

        # Write customer docs, license, and provenance disclosure for each motion pack
        (rc_dir / "LICENSE.txt").write_text(CUSTOMER_LICENSE, encoding="utf-8")
        (rc_dir / "README.md").write_text(
            f"# {item['pack_name'].replace('_', ' ')} (Motion Graphics Release Candidate)\n\n"
            f"- **Editable Project:** `project/{item['comp_name']}.ecproj` (EffectCraft native)\n"
            f"- **Separated Vector Layers:** `project/vector_layers/` ({proj_info['layer_count']} pure-vector SVG layers)\n"
            f"- **Resolution / Loop:** {width}×{height} @ {fps}fps ({duration:.0f}s seamless loop)\n"
            f"- **Target Channels:** itch.io, Gumroad, and suitable Fab motion/game-UI categories\n"
            f"- **Stock Eligibility:** Separated from technical validation; not pre-cleared for stock contributor marketplaces.\n",
            encoding="utf-8",
        )
        (rc_dir / "PROVENANCE_AND_BENCHMARK.json").write_text(
            json.dumps({"project": proj_info, "renders": render_info, "source_scene": scene.provenance.to_dict() if scene.provenance else None}, indent=2),
            encoding="utf-8",
        )

        summary["packs"][item["pack_name"]] = {
            "rc_dir": str(rc_dir),
            "project": proj_info,
            "renders": render_info,
        }
        print(f"Completed motion RC: {item['pack_name']} ({proj_info['layer_count']} layers, {render_info['perf']['render_seconds']}s, peak RSS {render_info['perf']['peak_child_rss_mb']} MB)")

    manifest_path = motion_rel / "MOTION_RELEASE_MANIFEST_V1.json"
    manifest_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
