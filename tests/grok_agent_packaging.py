"""Packaging checks for the Grok medical research agent."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from skill_catalog import build_catalog, search_catalog  # noqa: E402


class GrokAgentPackagingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = build_catalog(ROOT)

    def test_catalog_covers_library(self) -> None:
        self.assertGreaterEqual(self.catalog["skill_count"], 600)
        ids = [skill["id"] for skill in self.catalog["skills"]]
        self.assertEqual(len(ids), len(set(ids)))
        for skill in self.catalog["skills"]:
            self.assertTrue((ROOT / skill["skill_md"]).is_file(), skill["skill_md"])
            self.assertRegex(skill["id"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    def test_search_finds_pubmed_skill(self) -> None:
        matches = search_catalog(self.catalog, "pubmed search", limit=8)
        self.assertTrue(matches)
        blob = " ".join(skill["id"] + " " + skill["description"] for skill in matches).lower()
        self.assertIn("pubmed", blob)

    def test_committed_catalog_matches_library(self) -> None:
        path = ROOT / "plugins/medical-research-agent/catalog/skills.json"
        committed = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(committed["skill_count"], self.catalog["skill_count"])
        self.assertEqual(
            [skill["id"] for skill in committed["skills"]],
            [skill["id"] for skill in self.catalog["skills"]],
        )

    def test_plugin_manifest_and_components(self) -> None:
        plugin = ROOT / "plugins/medical-research-agent"
        manifest = json.loads((plugin / ".cursor-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "medical-research-agent")
        for relative in (
            "agents/medical-research-agent.md",
            "skills/medical-research-catalog/SKILL.md",
            "skills/medical-research-router/SKILL.md",
            "skills/medical-research-workflow/SKILL.md",
            "rules/research-integrity.mdc",
            "commands/medical-literature-review.md",
            "assets/logo.svg",
        ):
            self.assertTrue((plugin / relative).is_file(), relative)
        marketplace = json.loads((ROOT / ".cursor-plugin/marketplace.json").read_text(encoding="utf-8"))
        source = marketplace["plugins"][0]["source"]
        plugin_root = marketplace["metadata"]["pluginRoot"]
        self.assertTrue((ROOT / plugin_root / source / ".cursor-plugin/plugin.json").is_file())

    def test_grok_chat_exports_fit_instruction_limits(self) -> None:
        agent = (ROOT / "grok/chat/AGENT.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(agent), 4000)
        skills = list((ROOT / "grok/chat/skills").glob("*.md"))
        self.assertGreaterEqual(len(skills), 5)
        for skill in skills:
            self.assertLessEqual(len(skill.read_text(encoding="utf-8")), 4000, skill.name)

    def test_search_script_and_installer_dry_run(self) -> None:
        script = ROOT / "plugins/medical-research-agent/skills/medical-research-catalog/scripts/search_catalog.py"
        result = subprocess.run(
            [sys.executable, str(script), "kaplan meier survival", "--limit", "3"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("survival", result.stdout.lower())

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/install_grok.py"),
                    "--target",
                    "grok-build",
                    "--home",
                    str(home),
                    "--skip-library-skills",
                    "--dry-run",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/install_grok.py"),
                    "--target",
                    "grok",
                    "--home",
                    str(home),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue((home / "medical-research-agent/grok-chat/AGENT.md").is_file())

    def test_dry_run_does_not_rewrite_catalog(self) -> None:
        catalog = ROOT / "plugins/medical-research-agent/catalog/skills.json"
        before = catalog.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/install_grok.py"),
                    "--target",
                    "grok-build",
                    "--home",
                    tmp,
                    "--skip-library-skills",
                    "--dry-run",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        self.assertEqual(catalog.read_bytes(), before)

    def test_library_copy_refuses_unrelated_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            unrelated = home / "medical-research-skills"
            unrelated.mkdir()
            kept = unrelated / "notes.txt"
            kept.write_text("keep me\n", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/install_grok.py"),
                    "--target",
                    "grok-bot",
                    "--home",
                    str(home),
                    "--skip-library-skills",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(kept.is_file())
            self.assertIn("Refusing to delete", result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
