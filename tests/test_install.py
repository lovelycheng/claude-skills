import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "custom skills"

    def install(self, *args):
        subprocess.run(
            [sys.executable, str(ROOT / "tools/install.py"), "--dest", str(self.dest), *args],
            cwd=self.dest.parent, check=True, stdout=subprocess.PIPE,
        )

    def test_preview_writes_nothing(self):
        self.install("auto-commit")
        self.assertFalse(self.dest.exists())

    def test_review_installs_its_reference(self):
        self.install("--apply", "code-review")
        self.assertTrue((self.dest / "code-review/SKILL.md").is_file())
        self.assertTrue((self.dest / "to-business-scenarios/development-testing.md").is_file())
        self.assertFalse((self.dest / "auto-commit").exists())

    def test_existing_skill_is_preserved(self):
        self.install("--apply", "auto-commit")
        entry = self.dest / "auto-commit/SKILL.md"
        entry.write_text("local edits", encoding="utf8")
        self.install("--apply", "auto-commit")
        self.assertEqual(entry.read_text(encoding="utf8"), "local edits")

    def test_marketplace_resolves_plugin_and_skills(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_bytes())
        for plugin in market["plugins"]:
            folder = (ROOT / plugin["source"]).resolve()
            self.assertTrue(folder.is_relative_to(ROOT))
            manifest = json.loads((folder / ".claude-plugin/plugin.json").read_bytes())
            self.assertEqual(plugin["name"], manifest["name"])
            self.assertTrue(list(folder.glob("skills/*/SKILL.md")))
