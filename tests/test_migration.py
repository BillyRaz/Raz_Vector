"""Cross-engine migration tests for the Raz_Vector repository.

These tests assert the *migration contract*: the three engines are present and
importable, the repository is portable (no hardcoded user paths in code), the
docs and skills exist, and the safety files are in place.

Deliberately excluded here: heavy artwork generation. That lives in
``scripts/smoke_art.py`` so the unit suite stays fast.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / "engines" / "vector_studio_v1"
V2 = ROOT / "engines" / "vector_studio_v2"
GA = ROOT / "engines" / "game_art_studio"

ENGINES = {"vector_studio_v1": V1, "vector_studio_v2": V2, "game_art_studio": GA}


def run_engine(engine: Path, script: str, *args: str, timeout: int = 180) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, script, *args],
        cwd=engine,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


class TestRepositoryLayout(unittest.TestCase):
    def test_engines_present(self):
        for name, path in ENGINES.items():
            self.assertTrue(path.is_dir(), f"missing engine directory: {name}")
            self.assertTrue((path / "AGENTS.md").is_file(), f"{name} has no AGENTS.md")

    def test_entry_points_present(self):
        self.assertTrue((V1 / "raz_vector.py").is_file())
        self.assertTrue((V2 / "raz_art.py").is_file())
        self.assertTrue((GA / "raz_game_art.py").is_file())

    def test_core_packages_present(self):
        for engine in (V1, V2):
            self.assertTrue((engine / "core").is_dir(), f"{engine.name} missing core/")
            self.assertTrue((engine / "exporters").is_dir(), f"{engine.name} missing exporters/")
        self.assertTrue((GA / "engine").is_dir(), "game_art_studio missing engine/")
        self.assertTrue((GA / "generators").is_dir(), "game_art_studio missing generators/")
        for engine in ENGINES.values():
            self.assertTrue((engine / "tests").is_dir(), f"{engine.name} missing tests/")

    def test_shared_standards_present(self):
        standards = ROOT / "docs" / "standards"
        for doc in (
            "COMMERCIAL_ART_STANDARD.md",
            "MARKETPLACE_EXPORT_STANDARD.md",
            "EPS_COMPATIBILITY_GUIDE.md",
            "ARTISTIC_ACCEPTANCE_GATE.md",
        ):
            self.assertTrue((standards / doc).is_file(), f"missing standard: {doc}")

    def test_gallery_is_populated(self):
        gallery = ROOT / "examples" / "gallery"
        raster = list(gallery.rglob("*.png"))
        vector = list(gallery.rglob("*.svg"))
        self.assertGreaterEqual(len(raster), 8, "example gallery has too few PNGs")
        self.assertGreaterEqual(len(vector), 2, "example gallery has too few SVGs")


class TestPortability(unittest.TestCase):
    # Absolute paths that must not appear in shipped code.
    FORBIDDEN = re.compile(r"/home/[a-zA-Z0-9_.-]+/")

    def test_no_hardcoded_home_paths_in_engine_code(self):
        offenders: list[str] = []
        for engine in ENGINES.values():
            for py in engine.rglob("*.py"):
                if "__pycache__" in py.parts:
                    continue
                for i, line in enumerate(py.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if self.FORBIDDEN.search(line) and "example" not in line.lower():
                        offenders.append(f"{py.relative_to(ROOT)}:{i}: {line.strip()}")
        self.assertEqual(offenders, [], "hardcoded absolute home paths found:\n" + "\n".join(offenders))

    def test_engines_are_siblings_resolved_relative(self):
        bridge = (GA / "engine" / "v2_bridge.py").read_text(encoding="utf-8")
        self.assertIn("Path(__file__)", bridge)
        self.assertIn("vector_studio_v2", bridge)

    def test_requirements_manifest(self):
        base = (ROOT / "requirements" / "base.txt").read_text(encoding="utf-8")
        self.assertIn("pycairo", base)

    def test_gitignore_covers_generated_output(self):
        text = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in ("output/", "__pycache__/", "runtime/", "*.appimage"):
            self.assertIn(pattern, text)


class TestSkillPackaging(unittest.TestCase):
    def test_skills_have_frontmatter(self):
        for name in ("raz-art-production", "raz-game-art-production"):
            skill = ROOT / "skills" / name / "SKILL.md"
            self.assertTrue(skill.is_file(), f"missing skill {name}")
            body = skill.read_text(encoding="utf-8")
            self.assertTrue(body.startswith("---"), f"{name} missing YAML frontmatter")
            self.assertIn(f"name: {name}", body)

    def test_skill_references_resolve(self):
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            text = skill.read_text(encoding="utf-8")
            for rel in re.findall(r"\]\((references/[^)]+)\)", text):
                self.assertTrue(
                    (skill.parent / rel).is_file(),
                    f"{skill.parent.name}: broken reference {rel}",
                )


class TestEngineHealth(unittest.TestCase):
    def test_v1_doctor(self):
        proc = run_engine(V1, "raz_vector.py", "doctor")
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        data = json.loads(proc.stdout)
        self.assertIn("tools", data)

    def test_v2_doctor(self):
        proc = run_engine(V2, "raz_art.py", "doctor")
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        data = json.loads(proc.stdout)
        self.assertEqual(data["profiles_count"], 6)
        self.assertEqual(data["materials_count"], 15)

    def test_game_art_doctor(self):
        proc = run_engine(GA, "raz_game_art.py", "doctor")
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["v2_integration"]["status"], "OK")
        self.assertEqual(data["v2_integration"]["missing_modules"], [])


class TestDeclaredCapabilities(unittest.TestCase):
    def test_v1_collections_are_five(self):
        proc = run_engine(V1, "raz_vector.py", "collections")
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(proc.stdout.count("Presets:"), 5)

    def test_game_art_generator_counts(self):
        proc = run_engine(GA, "raz_game_art.py", "list-generators")
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        data = json.loads(proc.stdout)
        self.assertEqual(len(data["items"]), 25)
        self.assertEqual(len(data["abilities"]), 18)
        self.assertEqual(len(data["shop"]), 15)
        self.assertEqual(len(data["bars"]), 10)

    def test_v2_capabilities_claim_no_paid_api(self):
        proc = run_engine(V2, "raz_art.py", "capabilities")
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        data = json.loads(proc.stdout)
        self.assertFalse(data["features"]["external_ai_api_required"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
