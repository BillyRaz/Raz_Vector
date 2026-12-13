"""Automated unit and integration test suite for RAZ Vector Studio."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.color import Color
from core.controls import DesignControls
from core.registry import get_all_presets, get_preset
from core.scene import Scene
from core.style import Style
from core.transform import Transform
from core.validator import check_seamless_edge_continuity, validate_design_bundle, validate_eps_file, validate_svg_file
from exporters.eps import export_eps
from exporters.raster import render_svg_to_png
from exporters.svg import export_svg


class TestCoreEngine(unittest.TestCase):
    def test_color_and_flatten(self):
        c = Color.from_hex("#00E5FF", alpha=0.5)
        bg = Color.from_hex("#000000")
        flat = c.flatten_over(bg)
        self.assertEqual(flat.a, 1.0)
        self.assertAlmostEqual(flat.r, 0.0, places=3)
        self.assertGreater(flat.b, 0.45)

    def test_transform_compose(self):
        tf = Transform.translate(100, 50).compose(Transform.scale(2.0, 2.0))
        x, y = tf.apply(10, 20)
        self.assertAlmostEqual(x, 120.0)
        self.assertAlmostEqual(y, 90.0)

    def test_scene_json_roundtrip(self):
        sc = Scene(width=1000, height=800, background="#112233", title="Test")
        sc.add_clip_rect("clip_main", 50, 50, 900, 700, rx=20)
        layer = sc.add_layer("Main", clip_id="clip_main")
        layer.add_rect(100, 100, 300, 200, Style(fill="#FFAA00", stroke="#FFFFFF", stroke_width=8), rx=16)
        layer.add_circle(500, 400, 120, Style(fill="#00CCAA"))

        with tempfile.TemporaryDirectory() as tmp:
            p = sc.save_json(Path(tmp) / "scene.json")
            loaded = Scene.load_json(p)
            self.assertEqual(loaded.width, 1000)
            self.assertEqual(loaded.path_count(), 2)
            self.assertIn("clip_main", loaded.clips)

    def test_eps_handles_opacity_explicitly(self):
        sc = Scene(width=800, height=600, background="#000000", title="Opacity Test")
        layer = sc.add_layer("L1")
        layer.add_rect(100, 100, 200, 200, Style(fill="#FF0000", fill_opacity=0.5))
        with tempfile.TemporaryDirectory() as tmp:
            eps_p = Path(tmp) / "op.eps"
            res = export_eps(sc, eps_p)
            self.assertTrue(len(res.unsupported_effects) >= 1)
            rep = validate_eps_file(eps_p)
            self.assertEqual(rep["valid_eps_syntax"], "PASS")
            self.assertEqual(rep["ghostscript_rendering"], "PASS")
            self.assertEqual(rep["illustrator_compatibility"], "unverified")


class TestCollectionsAndExports(unittest.TestCase):
    def test_all_five_collections_registered(self):
        presets = get_all_presets()
        self.assertEqual(len(presets), 5)

    def test_existing_prototype_preserved(self):
        self.assertTrue((ROOT / "generate.py").is_file())
        v1_eps = ROOT.parent / "vector_studio_v1" / "output" / "Ocean_Waves_001.eps"
        if not (ROOT / "output" / "Ocean_Waves_001.eps").is_file() and not v1_eps.is_file():
            self.skipTest("legacy prototype EPS is not part of the source-only migration")

    def test_generated_reports_valid(self):
        rep_dir = ROOT / "output" / "reports"
        if not rep_dir.is_dir():
            rep_dir = ROOT.parent / "vector_studio_v1" / "output" / "reports"
        reports = sorted(rep_dir.glob("*_report.json")) if rep_dir.is_dir() else []
        if len(reports) < 5:
            self.skipTest("production validation reports are not part of the source-only migration")
        for rpt_file in reports:
            rpt = json.loads(rpt_file.read_text(encoding="utf-8"))
            st = rpt["statuses"]
            self.assertEqual(st["valid_eps_syntax"], "PASS", rpt_file.name)
            self.assertEqual(st["ghostscript_rendering"], "PASS", rpt_file.name)
            self.assertEqual(st["vector_geometry_integrity"], "PASS", rpt_file.name)
            self.assertEqual(st["illustrator_compatibility"], "unverified")
            self.assertEqual(st["marketplace_technical_compliance"], "unverified")
            if rpt.get("seamless_continuity", {}).get("status") != "NOT_APPLICABLE":
                self.assertEqual(rpt["seamless_continuity"]["status"], "PASS")

    def test_vectorcraft_direct_document_creation_and_eps(self):
        from core.vectorcraft import ensure_vectorcraft_cli
        from core.vectorcraft_backend import VectorCraftBatch

        if ensure_vectorcraft_cli() is None:
            self.skipTest("vectorcraft-cli unavailable")

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            svg_out = t / "direct.svg"
            eps_out = t / "direct.eps"
            png_out = t / "direct.png"
            res = (
                VectorCraftBatch()
                .new_document("DirectTest", width=1000, height=800)
                .add_rectangle(50, 50, 900, 700, corner_radius=24)
                .set_fill("#0F4C75")
                .add_ellipse(500, 400, 200, 200)
                .set_fill("#2CC5C0")
                .export_svg(svg_out)
                .export_eps(eps_out, level=2, preview_format="none", thumbnails=False, use_artboards=True)
                .export_png(png_out, width=400)
                .execute()
            )
            self.assertGreaterEqual(len(res), 6)
            self.assertTrue(svg_out.is_file() and svg_out.stat().st_size > 100)
            self.assertTrue(eps_out.is_file() and eps_out.stat().st_size > 100)
            self.assertTrue(png_out.is_file() and png_out.stat().st_size > 100)
            eps_rep = validate_eps_file(eps_out)
            self.assertEqual(eps_rep["valid_eps_syntax"], "PASS")
            self.assertEqual(eps_rep["ghostscript_rendering"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
