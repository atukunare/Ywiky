`scripts/ingest.py` has no automated tests yet. Good first step: add a small stdlib `unittest` suite (no new dependencies — Ywiky is zero-deps).

**Scope**
- `tests/test_ingest.py` covering `slugify()` (Korean/emoji/long titles), `save_note()` (writes into a temp `wiki_root/knowledge/inbox/`), and `notify()` / `alerts(clear=True)`
- Use `tempfile.TemporaryDirectory()` and set `WIKI_AGENT_CONFIG` to a temp config
- Run with `python3 -m unittest discover tests`

No network calls in tests — skip or mock `verify_url()`.
