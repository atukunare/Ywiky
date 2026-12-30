import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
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

    def hook(self, fmt, payload):
        env = dict(os.environ, WIKI_AGENT_CONFIG=str(self.config_file))
        return subprocess.run([sys.executable, str(SCRIPT), "--hook", fmt], input=json.dumps(payload),
                              capture_output=True, text=True, env=env)

    def test_codex_hook_continues_once(self):
        first = self.hook("codex", {"cwd": str(self.repo), "stop_hook_active": False})
        self.assertEqual(first.returncode, 0)
        self.assertEqual(json.loads(first.stdout)["decision"], "block")
        again = self.hook("codex", {"cwd": str(self.repo), "stop_hook_active": True})
        self.assertEqual(again.stdout.strip(), "")

    def test_cursor_hook_uses_workspace_root_and_loop_count(self):
        first = self.hook("cursor", {"status": "completed", "loop_count": 0, "workspace_roots": [str(self.repo)]})
        self.assertIn("MoodApp", json.loads(first.stdout)["followup_message"])
        again = self.hook("cursor", {"status": "completed", "loop_count": 1, "workspace_roots": [str(self.repo)]})
        self.assertEqual(json.loads(again.stdout), {})

    def test_antigravity_hook_continues_once(self):
        base = {"cwd": str(self.repo), "fullyIdle": True, "terminationReason": "NO_TOOL_CALL"}
        first = self.hook("antigravity", dict(base, continuationActive=False))
        self.assertEqual(json.loads(first.stdout)["decision"], "continue")
        again = self.hook("antigravity", dict(base, continuationActive=True))
        self.assertEqual(json.loads(again.stdout)["decision"], "stop")

    def test_current_docs_let_every_agent_stop(self):
        self.hub()
        self.assertEqual(self.hook("codex", {"cwd": str(self.repo)}).stdout.strip(), "")
        self.assertEqual(json.loads(self.hook("cursor", {"workspace_roots": [str(self.repo)]}).stdout), {})

    def test_all_mode_flags_new_repo_with_fresh_code(self):
        (self.repo / "CHANGELOG.md").unlink()
        git(self.repo, "commit", "-qam", "drop changelog")
        config = dict(self.config, project_docs="all")
        problems = project_check.check(self.repo, config=config)
        self.assertTrue(any("CHANGELOG.md not found" in p for p in problems))
        self.assertTrue(any("not found" in p and "hub" in p for p in problems))

    def test_all_mode_ignores_stale_repo_without_changes(self):
        (self.repo / "CHANGELOG.md").unlink()
        git(self.repo, "commit", "-qam", "drop changelog")
        config = dict(self.config, project_docs="all")
        old = time.time() - 7 * 3600
        with unittest.mock.patch.object(project_check.time, "time", return_value=time.time() + 7 * 3600):
            self.assertEqual(project_check.check(self.repo, config=config), [])
        self.assertTrue(old)


if __name__ == "__main__":
    unittest.main()
