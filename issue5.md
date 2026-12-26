`onboarding.py` and `ingest.py` use `os.path.expanduser` and default to `~/wiki` and `~/.config/Ywiky/config.yaml`. Nobody has confirmed the flow on Windows yet.

**Scope**
- Run `python scripts/onboarding.py` and `python scripts/ingest.py --save ...` on Windows (PowerShell)
- Fix any path or encoding issues (e.g. open files with `encoding="utf-8"` for Korean notes)
- Add a short "Windows" note to the Install section of the README
