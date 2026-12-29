import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from scripts import project_check

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "project_check.py"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class ProjectCheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.wiki = base / "wiki"
        self.repo = base / "MoodApp"
        self.repo.mkdir()
        self.config = {"wiki_root": str(self.wiki)}
        self.config_file = base / "config.yaml"
        self.config_file.write_text(f"wiki_root: {self.wiki.as_posix()}\n", encoding="utf-8")
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        (self.repo / "app.py").write_text("x = 1\n", encoding="utf-8")
        (self.repo / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "init")

    def hub(self):
        hub = self.wiki / "projects" / "moodapp.md"
        hub.parent.mkdir(parents=True, exist_ok=True)
        hub.write_text("# MoodApp\n", encoding="utf-8")
        future = time.time() + 5
        os.utime(hub, (future, future))
        return hub

    def test_untracked_repo_is_skipped(self):
        (self.repo / "CHANGELOG.md").unlink()
        git(self.repo, "commit", "-qam", "drop changelog")
        self.assertEqual(project_check.check(self.repo, config=self.config), [])

    def test_current_docs_pass(self):
        self.hub()
        self.assertEqual(project_check.check(self.repo, config=self.config), [])

    def test_missing_hub_is_reported(self):
        problems = project_check.check(self.repo, config=self.config)
        self.assertEqual(len(problems), 1)
        self.assertIn("not found", problems[0])

    def test_uncommitted_code_without_changelog(self):
        self.hub()
        (self.repo / "app.py").write_text("x = 2\n", encoding="utf-8")
        future = time.time() + 10
        os.utime(self.repo / "app.py", (future, future))
        problems = project_check.check(self.repo, config=self.config)
        self.assertTrue(any("CHANGELOG.md" in p for p in problems))
        self.assertTrue(any("older than" in p for p in problems))

    def test_hook_blocks_once_then_never_loops(self):
        env = dict(os.environ, WIKI_AGENT_CONFIG=str(self.config_file))
        run = lambda payload: subprocess.run(
            [sys.executable, str(SCRIPT), "--hook"], input=json.dumps(payload),
            capture_output=True, text=True, env=env)
        first = run({"cwd": str(self.repo)})
        self.assertEqual(first.returncode, 2)
        self.assertIn("docs for 'MoodApp' are behind", first.stderr)
        again = run({"cwd": str(self.repo), "stop_hook_active": True})
        self.assertEqual(again.returncode, 0)

    def test_hook_outside_git_is_silent(self):
        env = dict(os.environ, WIKI_AGENT_CONFIG=str(self.config_file))
        out = subprocess.run([sys.executable, str(SCRIPT), "--hook"],
                             input=json.dumps({"cwd": str(self.wiki.parent)}),
                             capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0)


if __name__ == "__main__":
    unittest.main()
