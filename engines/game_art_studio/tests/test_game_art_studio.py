"""Unit & Integration Test Suite for RAZ Game Art Studio."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.atlas import AtlasSpriteInput, pack_sprite_atlas
from engine.renderer import RenderConfig, export_multi_resolution_sprite, render_scene_sprite
from engine.rendering_profiles import BUILTIN_PROFILES, PROFILE_IDS, get_profile
from engine.themes import BUILTIN_THEMES, get_theme, load_theme_json
from engine.unity_export import export_unity_game_package
from engine.v2_bridge import compute_v2_baseline, verify_v2_baseline
from engine.validator import validate_game_sprite
from generators.abilities import ABILITY_TYPES, build_ability_icon, build_cooldown_overlay, build_locked_overlay
from generators.bars import BAR_TYPES, build_modular_bar
from generators.items import ITEM_CATEGORIES, build_item_icon
from generators.shop import SHOP_TYPES, build_shop_icon
from generators.ui_components import INTERACTION_STATES, UI_COMPONENT_SPECS, build_ui_component


class TestRAZGameArtStudio(unittest.TestCase):
    def test_v2_bridge_baseline_ok(self) -> None:
        base = compute_v2_baseline()
        self.assertEqual(base["status"], "OK")
        self.assertEqual(base["missing_modules"], [])
        self.assertTrue(base["v1_checkpoint_exists"])
        saved = ROOT / "docs" / "v2_integration_baseline.json"
        if saved.is_file():
            self.assertEqual(verify_v2_baseline(saved)["status"], "OK")

    def test_all_themes_and_roundtrip(self) -> None:
        self.assertGreaterEqual(len(BUILTIN_THEMES), 7)
        with tempfile.TemporaryDirectory() as tmp:
            for tid, th in BUILTIN_THEMES.items():
                acc = th.accessibility_report()
                self.assertTrue(acc["meets_min_text_contrast"], f"Theme {tid} failed contrast: {acc}")
                p = th.save_json(Path(tmp) / f"{tid}.json")
                loaded = load_theme_json(p)
                self.assertEqual(loaded.id, th.id)
                self.assertEqual(loaded.corner_treatment, th.corner_treatment)

    def test_item_multires_and_alpha_safety(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sc = build_item_icon("sword", "dark_fantasy_gothic", material="steel", accent="crimson", rarity="epic")
            paths = export_multi_resolution_sprite(sc, tmp, "test_sword", sizes=(128, 64, 32), supersample=2)
            for sz in ("128", "64", "32"):
                self.assertTrue(paths[sz].is_file())
                qa = validate_game_sprite(paths[sz], expect_transparent=True, min_padding_px=1)
                self.assertNotEqual(qa["status"], "FAIL", qa)

    def test_all_item_ability_shop_generators_build_scenes(self) -> None:
        for it in ITEM_CATEGORIES:
            sc = build_item_icon(it, "dark_fantasy_gothic")
            self.assertEqual(sc.width, 512)
        for ab in ABILITY_TYPES:
            sc = build_ability_icon(ab, "dark_fantasy_gothic")
            self.assertEqual(sc.width, 512)
        self.assertEqual(build_cooldown_overlay().width, 512)
        self.assertEqual(build_locked_overlay().width, 512)
        for sh in SHOP_TYPES:
            sc = build_shop_icon(sh, "dark_fantasy_gothic")
            self.assertEqual(sc.width, 512)

    def test_modular_bars_all_orientations(self) -> None:
        for ori in ("horizontal", "vertical", "circular"):
            bundle = build_modular_bar("health", "dark_fantasy_gothic", orientation=ori)
            self.assertIn("track", bundle.layers)
            self.assertIn("fill", bundle.layers)
            self.assertIn("composite_preview", bundle.layers)
        boss = build_modular_bar("boss_health", "dark_fantasy_gothic", orientation="horizontal")
        for req in ("track", "fill", "mask", "left_cap", "right_cap", "frame", "delayed_damage", "segments", "ornament", "glow"):
            self.assertIn(req, boss.layers)

    def test_ui_components_states_and_nine_slice(self) -> None:
        for st in INTERACTION_STATES:
            res = build_ui_component("primary_button", "scifi_tactical", state=st)
            self.assertEqual(len(res.nine_slice_border), 4)
            self.assertTrue(any(res.nine_slice_border))
        panel = build_ui_component("dialog_panel", "cyberpunk_neon")
        self.assertEqual(panel.width, 512)
        self.assertGreater(panel.nine_slice_border[0], 0)

    def test_atlas_and_unity_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            p1 = render_scene_sprite(build_item_icon("gem", "dark_fantasy_gothic"), t / "gem.png", RenderConfig(width=128, height=128))
            p2 = render_scene_sprite(build_ability_icon("fire", "dark_fantasy_gothic"), t / "fire.png", RenderConfig(width=128, height=128))
            meta = pack_sprite_atlas(
                [AtlasSpriteInput("gem", p1), AtlasSpriteInput("fire", p2)],
                t / "atlas.png", t / "atlas.json",
            )
            self.assertEqual(meta["sprite_count"], 2)
            self.assertTrue((t / "atlas.png").is_file())
            u_res = export_unity_game_package(
                t / "unity_out",
                get_theme("dark_fantasy_gothic"),
                [{"id": "gem", "source_png": str(p1), "category": "Items", "purpose": "icon"}],
                atlas_files=[t / "atlas.png", t / "atlas.json"],
            )
            self.assertEqual(u_res["sprite_count"], 1)
            self.assertTrue((t / "unity_out" / "Editor" / "RazGameArtImporter.cs").is_file())
            self.assertTrue((t / "unity_out" / "Runtime" / "RazModularBarController.cs").is_file())
            self.assertTrue((t / "unity_out" / "UI" / "raz_theme.uss").is_file())

    def test_cli_doctor_and_list_commands(self) -> None:
        for sub in (["doctor"], ["capabilities"], ["list-themes"], ["list-profiles"], ["list-generators"]):
            proc = subprocess.run([sys.executable, str(ROOT / "raz_game_art.py"), *sub], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            parsed = json.loads(proc.stdout)
            self.assertIsInstance(parsed, dict)

    def test_v1_1_rendering_profiles_and_upgraded_generators(self) -> None:
        self.assertEqual(set(PROFILE_IDS), {"stylized_casual", "premium_painted", "gothic_premium", "tactical_precision", "anime_fantasy"})
        self.assertFalse(get_profile("stylized_casual").is_upgraded())
        for pid in ("premium_painted", "gothic_premium", "tactical_precision", "anime_fantasy"):
            prof = get_profile(pid)
            self.assertTrue(prof.is_upgraded())
            # Profile independence: any theme + any profile works cleanly
            sc_item = build_item_icon("sword", "scifi_tactical", profile=prof)
            self.assertEqual(sc_item.width, 512)
            res_btn = build_ui_component("menu_button", "high_fantasy_gold", state="hover", profile=prof)
            self.assertEqual(res_btn.nine_slice_border, (56, 36, 56, 36))

        # Outline-free override works cleanly
        no_ol = get_profile("premium_painted", outline_mode="none")
        self.assertIsNone(no_ol.outline_color("#C79B4B"))
        self.assertEqual(no_ol.stroke_w(8.0), 0.0)

        # All 8 upgraded action abilities & upgraded shop/bar/panel build cleanly
        for ab in ("fire", "ice", "lightning", "physical", "healing", "dark", "shielding", "poison"):
            self.assertEqual(build_ability_icon(ab, "dark_fantasy_gothic", profile="premium_painted").width, 512)
        for sh in ("currency_pile", "treasure_chest_ornate", "treasure_chest_wood"):
            self.assertEqual(build_shop_icon(sh, "dark_fantasy_gothic", profile="premium_painted").width, 512)
        bar = build_modular_bar("health", "dark_fantasy_gothic", profile="gothic_premium")
        for req in ("track", "fill", "mask", "left_cap", "right_cap", "frame", "delayed_damage", "segments", "ornament", "glow", "composite_preview"):
            self.assertIn(req, bar.layers)
        pnl = build_ui_component("dialog_panel", "dark_fantasy_gothic", profile="gothic_premium")
        self.assertEqual(pnl.nine_slice_border, (72, 72, 72, 72))


if __name__ == "__main__":
    unittest.main()
