# Changelog

## Unreleased
- Onboarding adds only the global rule now (shows the files first, backups kept); the Stop hook is opt-in via `install_agents.py --hooks`.
- Verified assistants: Hark (Mode 3), Pally (Mode 2), Polsia (Mode 1) added to the compatibility table.
- README: intro mentions project docs, install paths for Codex (`~/.agents/skills`) and Antigravity, config example and docs list updated.

## v1.1.0 — 2026-12-30
- Onboarding connects coding agents in one step: new `scripts/install_agents.py` writes a global project-docs rule (Claude Code `~/.claude/CLAUDE.md`, Codex `~/.codex/AGENTS.md`, Antigravity `~/.gemini/GEMINI.md`) and a Stop hook (Claude Code, Codex, Cursor, Antigravity). Backups, idempotent, `--uninstall`, `--dry-run`. `onboarding.py --agents` runs it alone.
- `project_check.py --hook <agent>` answers each agent's Stop event in its own format and never asks twice in a row.
- `project_docs: all`: every git repo is tracked; a repo without docs is flagged after fresh code work so the agent creates them.
- Verified: 20 unit tests (hook formats, installer merge/uninstall/backup, all-mode).

## Since v1.0.0 (2026-12-27 to 12-29)
- Onboarding keeps an existing config on reinstall; `--force` to reconfigure (#12).
- Windows onboarding and note saving with redirected output (#13, thanks @IrisBud).
- Offline ingest and alert tests (#11, thanks @leofratu). CI on Python 3.9–3.12 (#15), demo GIFs (#16).
- Project docs hub (`templates/project-hub.md`), docs rule, `project_check.py` with a Claude Code Stop hook (#17).
- macOS CI moved to a best-effort workflow.
