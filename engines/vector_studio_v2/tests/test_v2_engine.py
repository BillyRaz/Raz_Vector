"""Comprehensive V2 Capability & Backward-Compatibility Regression Test Suite."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parent.parent
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

from core.color_system import BUILTIN_STYLE_PALETTES, contrast_ratio, ensure_contrast, generate_harmony, validate_ui_contrast
from core.composition import CompositionGrid
from core.gradients import metallic_gold_gradient, render_gradient_preview, sample_gradient
from core.lighting import LightingRig, add_bevel_and_rim, add_drop_shadow, add_specular_glint
from core.materials import get_material, list_materials
from core.profiles import list_profiles
from core.scene import Scene
from core.style import Style
from core.textures_vfx import generate_seamless_stone_texture_set
from core.visual_qa import evaluate_visual_quality
from exporters.eps import export_eps
from exporters.raster import render_svg_to_png
from exporters.svg import export_svg
from exporters.unity import export_unity_package_folder


class TestV2ArtProductionEngine(unittest.TestCase):
    def test_color_contrast_and_harmonies(self):
        self.assertGreaterEqual(contrast_ratio("#FFFFFF", "#000000"), 20.9)
        fixed = ensure_contrast("#555555", "#444444", min_ratio=4.5)
        self.assertGreaterEqual(contrast_ratio(fixed, "#444444"), 4.5)
        self.assertEqual(len(generate_harmony("#2266AA", "triadic")), 3)
        self.assertTrue(validate_ui_contrast("#F7F2E4", "#0B1F19")["wcag_aaa_normal"])

    def test_15_materials_and_6_profiles(self):
        mats = list_materials()
        self.assertEqual(len(mats), 15)
        for m in ("gold", "silver", "copper", "glass", "neon", "holographic", "stone"):
            preset = get_material(m)
            self.assertEqual(preset.appearance_kind, "stylized_2d_procedural_appearance")
        self.assertEqual(len(list_profiles()), 6)

    def test_native_svg_and_eps_vector_band_gradient(self):
        sc = Scene(width=1200, height=900, background="#0B1F19", title="Gradient Test")
        g_id = sc.add_gradient(metallic_gold_gradient("gold_test", 35.0))
        grid = CompositionGrid(1200, 900)
        layers = grid.setup_depth_layers(sc)
        rig = LightingRig()
        cmds = [("M", 200, 200), ("L", 1000, 200), ("L", 1000, 700), ("L", 200, 700), ("Z",)]
        add_drop_shadow(layers["midground"], cmds, rig)
        layers["foreground"].add_path(cmds, Style(fill=g_id, stroke="#FFF0B8", stroke_width=8))
        add_bevel_and_rim(layers["foreground"], cmds, "#D4AF5A", rig)
        add_specular_glint(layers["lighting"], 220, 220, 32, rig)

        # JSON roundtrip preserves gradients
        reloaded = Scene.from_dict(sc.to_dict())
        self.assertIn("gold_test", reloaded.gradients)

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            svg_p = export_svg(reloaded, t / "grad.svg")
            eps_r = export_eps(reloaded, t / "grad.eps")
            self.assertIn("<linearGradient", svg_p.read_text(encoding="utf-8"))
            self.assertTrue(any("vector-band gradient approximation" in u for u in eps_r.unsupported_effects))
            png_p = render_svg_to_png(svg_p, t / "grad.png", width=600, height=450)
            vqa = evaluate_visual_quality(png_p)
            self.assertFalse(vqa["automated_metrics_replace_human_inspection"])
            sw = render_gradient_preview(reloaded.gradients["gold_test"], t / "swatch.png")
            self.assertTrue(sw.is_file() and sw.stat().st_size > 200)

    def test_seamless_stone_textures_and_temp_unity_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            tex = generate_seamless_stone_texture_set(t / "tex", "test_stone", size=128, cells=4, seed=7)
            for k in ("albedo", "height", "normal", "roughness", "mask_packed"):
                self.assertTrue(Path(tex["files"][k]).is_file())
            vqa = evaluate_visual_quality(tex["files"]["albedo"], expect_seamless=True)
            self.assertEqual(vqa["status"], "PASS")

            # Verify headless Unity export into an isolated temporary Unity project
            unity_proj = t / "TempUnityProject" / "Assets" / "RAZ_Art_Export"
            res = export_unity_package_folder(
                unity_proj,
                [
                    {"source_path": tex["files"]["albedo"], "purpose": "albedo"},
                    {"source_path": tex["files"]["normal"], "purpose": "normal"},
                ],
                palette=BUILTIN_STYLE_PALETTES["dark_fantasy_rpg"],
            )
            self.assertEqual(res["asset_count"], 2)
            self.assertTrue((unity_proj / "Editor" / "RazAssetImporter.cs").is_file())
            self.assertTrue((unity_proj / "UI" / "raz_theme.uss").is_file())
            manifest = json.loads((unity_proj / "unity_asset_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(len(manifest["assets"]), 2)
            self.assertFalse(manifest["assets"][1]["srgb"])  # Normal map must be linear


if __name__ == "__main__":
    unittest.main(verbosity=2)
