# Changelog

## Unreleased — 2026-12-30
- Onboarding connects coding agents in one step: new `scripts/install_agents.py` writes a global project-docs rule (Claude Code `~/.claude/CLAUDE.md`, Codex `~/.codex/AGENTS.md`, Antigravity `~/.gemini/GEMINI.md`) and a Stop hook (Claude Code, Codex, Cursor, Antigravity). Backups, idempotent, `--uninstall`, `--dry-run`. `onboarding.py --agents` runs it alone.
- `project_check.py --hook <agent>` answers each agent's Stop event in its own format and never asks twice in a row.
- `project_docs: all`: every git repo is tracked; a repo without docs is flagged after fresh code work so the agent creates them.
- Verified: 20 unit tests (hook formats, installer merge/uninstall/backup, all-mode).

## 2026-12-29
- Project docs hub (`templates/project-hub.md`), docs rule, `project_check.py` with a Claude Code Stop hook (#17).
- macOS CI moved to a best-effort workflow.
