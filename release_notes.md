## Ywiky v1.0.0 — first stable release

**Your AI forgets. A wiki doesn't.** Paste a link into chat, say "save this", and Ywiky verifies it, filters ads, summarizes it in your language, and files it into a searchable Markdown wiki your agents can read later.

### Highlights
- 🔎 **Verify** — links checked on arrival (HTTP status, redirects); ads separated from useful content
- 🌐 **Remember** — translated & summarized into your language, saved as a distilled wiki note
- 🔔 **Nudge** — local alert queue for time-sensitive items, plus pre-save reminders for holidays and deadlines
- 🧩 **Zero dependencies** — `curl` + Python 3.9 stdlib, nothing else
- 🤝 **Works everywhere** — Claude Code, Codex CLI, Cursor, Hermes (Mode 3), plus prompt-only and URL-capable agents via `AGENT_PROMPT.md` (Modes 1–2)

### What's in 1.0
- Agent Skills–standard `SKILL.md` (folder name `ywiky`)
- `AGENT_PROMPT.md` — portable 5-step prompt for agents without shell access
- 3-tier execution modes and an agent compatibility matrix (`docs/COMPATIBILITY.md`)
- Cross-agent project report template and Agentyr companion workflow (`docs/INTEGRATIONS.md`)
- Onboarding fixes (respects `WIKI_AGENT_CONFIG`), legacy `wiki-knowledge-agent` config auto-read
- English + Korean READMEs, CoC, contributing guide, issue/PR templates

### Install
```bash
git clone https://github.com/atukunare/Ywiky.git ~/.claude/skills/ywiky
cd ~/.claude/skills/ywiky && python3 scripts/onboarding.py
```

If Ywiky saves you a re-paste, a ⭐ helps others find it.
