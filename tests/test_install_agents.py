import json
import os
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from scripts import install_agents


class InstallAgentsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.wiki = self.home / "wiki"
        cfg = self.home / "config.yaml"
        cfg.write_text(f"wiki_root: {self.wiki.as_posix()}\n", encoding="utf-8")
        patches = [unittest.mock.patch.object(install_agents.pathlib.Path, "home", return_value=self.home),
                   unittest.mock.patch.dict(os.environ, {"WIKI_AGENT_CONFIG": str(cfg)})]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        for d in (".claude", ".codex", ".cursor", ".gemini"):
            (self.home / d).mkdir()
        self.quiet = lambda *a: None

    def test_detects_and_installs_all_four(self):
        self.assertEqual(install_agents.detected(), ["claude", "codex", "cursor", "antigravity"])
        install_agents.run(install_agents.detected(), out=self.quiet, hooks=True)
        claude = json.loads((self.home / ".claude/settings.json").read_text())
        self.assertIn("--hook claude", claude["hooks"]["Stop"][0]["hooks"][0]["command"])
        codex = json.loads((self.home / ".codex/hooks.json").read_text())
        self.assertIn("--hook codex", codex["hooks"]["Stop"][0]["hooks"][0]["command"])
        cursor = json.loads((self.home / ".cursor/hooks.json").read_text())
        self.assertEqual(cursor["version"], 1)
        self.assertIn("--hook cursor", cursor["hooks"]["stop"][0]["command"])
        agy = json.loads((self.home / ".gemini/config/hooks.json").read_text())
        self.assertIn("--hook antigravity", agy["ywiky-project-docs"]["Stop"][0]["command"])
        for rule in (".claude/CLAUDE.md", ".codex/AGENTS.md", ".gemini/GEMINI.md"):
            text = (self.home / rule).read_text()
            self.assertIn(install_agents.START, text)
            self.assertIn(self.wiki.as_posix() + "/projects/<project>.md", text)
        self.assertTrue((self.wiki / "projects").is_dir())
        self.assertIn("project_docs: all", (self.home / "config.yaml").read_text())

    def test_keeps_user_content_and_is_idempotent(self):
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\nkeep me\n")
        (self.home / ".claude/settings.json").write_text(json.dumps(
            {"model": "x", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "say done"}]}]}}))
        install_agents.run(["claude"], out=self.quiet, hooks=True)
        self.assertEqual(install_agents.run(["claude"], out=self.quiet, hooks=True), [])
        settings = json.loads((self.home / ".claude/settings.json").read_text())
        self.assertEqual(settings["model"], "x")
        self.assertEqual(len(settings["hooks"]["Stop"]), 2)
        md = (self.home / ".claude/CLAUDE.md").read_text()
        self.assertTrue(md.startswith("# Mine\nkeep me\n"))
        self.assertEqual(md.count(install_agents.START), 1)
        self.assertTrue((self.home / ".claude/settings.json.ywiky-backup").exists())

    def test_uninstall_restores(self):
        (self.home / ".claude/CLAUDE.md").write_text("# Mine\n")
        install_agents.run(["claude", "cursor"], out=self.quiet, hooks=True)
        install_agents.run(["claude", "cursor"], install=False, out=self.quiet)
        self.assertEqual((self.home / ".claude/CLAUDE.md").read_text(), "# Mine\n")
        self.assertNotIn("hooks", json.loads((self.home / ".claude/settings.json").read_text()))
        self.assertEqual(json.loads((self.home / ".cursor/hooks.json").read_text())["hooks"], {})

    def test_bad_json_is_skipped_not_overwritten(self):
        (self.home / ".codex/hooks.json").write_text("{not json")
        install_agents.run(["codex"], out=self.quiet, hooks=True)
        self.assertEqual((self.home / ".codex/hooks.json").read_text(), "{not json")

    def test_default_is_rule_only(self):
        install_agents.run(["claude", "cursor"], out=self.quiet)
        self.assertIn(install_agents.START, (self.home / ".claude/CLAUDE.md").read_text())
        self.assertFalse((self.home / ".claude/settings.json").exists())
        self.assertFalse((self.home / ".cursor/hooks.json").exists())

    def test_dry_run_writes_nothing(self):
        install_agents.run(["antigravity"], dry=True, out=self.quiet)
        self.assertFalse((self.home / ".gemini/GEMINI.md").exists())


if __name__ == "__main__":
    unittest.main()
