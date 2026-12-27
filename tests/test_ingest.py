import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import ingest


class IngestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "wiki"
        config = self.root.parent / "config.yaml"
        config.write_text(f"wiki_root: {self.root.as_posix()}\n", encoding="utf-8")
        with patch.dict(os.environ, {"WIKI_AGENT_CONFIG": str(config)}):
            self.config = ingest.load_config()
        self.assertEqual(ingest.wiki_root(self.config), self.root)

    def test_slugify(self):
        self.assertEqual(ingest.slugify("서울 여행 🌏"), "서울-여행")
        self.assertEqual(ingest.slugify("🌏"), "note")
        self.assertEqual(ingest.slugify("가" * 41), "가" * 40)

    def test_save_note(self):
        source = self.root.parent / "서울 여행.md"
        source.write_text("첫날\n", encoding="utf-8")
        saved = ingest.save_note(self.config, source, language="ko")
        self.assertEqual(saved.parent, self.root / "knowledge" / "inbox")
        self.assertRegex(saved.name, r"^\d{4}-\d{2}-\d{2}-서울-여행\.md$")
        self.assertEqual(saved.read_text(encoding="utf-8"), "---\nlanguage: ko\n---\n\n첫날\n")
        self.assertEqual(source.read_text(encoding="utf-8"), "첫날\n")

    def test_clear_prints_and_archives_notifications(self):
        with redirect_stdout(io.StringIO()):
            ingest.notify(self.config, "first")
            ingest.notify(self.config, "second", category="wiki")
        queue = self.root / "alerts" / "notifications.md"
        original = queue.read_text(encoding="utf-8")
        with redirect_stdout(io.StringIO()) as output:
            ingest.alerts(self.config, clear=True)
        self.assertIn("(general) first", output.getvalue())
        self.assertIn("(wiki) second", output.getvalue())
        self.assertFalse(queue.exists())
        archive, = (queue.parent / "archive").glob("notifications-*.md")
        self.assertEqual(archive.read_text(encoding="utf-8"), original)
