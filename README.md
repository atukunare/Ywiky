# Ywiky

**Your AI forgets. A wiki doesn't.**

Paste a link into chat, say "save this" — Ywiky verifies it, filters ads, summarizes it in your language, and files it into a searchable Markdown wiki your agents can read later. Works in a personal AI assistant with nothing to install, or in your coding agent. When your coding agents finish a task, it makes sure the project's CHANGELOG and wiki page are updated too.

<p align="center">
  <a href="https://github.com/atukunare/Ywiky/actions/workflows/ci.yml"><img src="https://github.com/atukunare/Ywiky/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python 3.9+"></a>
  <img src="https://img.shields.io/badge/dependencies-zero-orange.svg" alt="Zero deps">
  <img src="https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Antigravity%20%7C%20Hermes%20%7C%20AI%20assistants-purple.svg" alt="Works with">
  <a href="https://github.com/heilcheng/awesome-agent-skills"><img src="https://awesome.re/mentioned-badge.svg" alt="Mentioned in Awesome Agent Skills"></a>
</p>

<p align="center"><b>🌐 <a href="README.ko.md">한국어</a></b> · <a href="#two-ways-to-use-it">Assistant or coding agent</a> · <a href="#quickstart-coding-agents">Quickstart</a> · <a href="#how-it-works">How it works</a> · <a href="docs/COMPATIBILITY.md">Compatibility</a></p>

<p align="center"><img src="assets/demo-chat.gif" alt="Paste a link, say &quot;save this&quot;, and Ywiky verifies, summarizes and files it into your wiki" width="800"></p>
<p align="center"><sub>Illustration of the chat flow. The terminal run below shows the real script output.</sub></p>

## Two ways to use it

| You use | Setup | Then |
|---|---|---|
| 💬 **A personal AI assistant** (no terminal, no install) | Paste [AGENT_PROMPT.md](AGENT_PROMPT.md) into its custom instructions or memory, or just tell it: *"Read https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md and follow it when I say save this."* | Share a link from your phone, say "save this" |
| 🛠️ **A coding agent** (Claude Code, Codex, Cursor, Antigravity, Hermes) | Clone + one onboarding command, below | Full wiki on disk, alerts, project docs after every task |

Same 5 steps either way: verify, classify, nudge, distill, save. The assistant saves into whatever it can reach (its memory, a workspace folder, or a Markdown reply you keep) and says which. Verified in live tests (2026-12-25): **Pickle, Momo, Cue, Codex Dot, Fo, Keyring, Vooy, Hark, Pally, Polsia, Instinct**, with Muse partly verified. Details: [Compatibility](docs/COMPATIBILITY.md).

## Quickstart (coding agents)

```bash
git clone https://github.com/atukunare/Ywiky.git ~/.claude/skills/ywiky
cd ~/.claude/skills/ywiky && python3 scripts/onboarding.py   # 5 questions on a fresh install (incl. connecting coding agents); an existing config is kept
```

Then paste any link into chat and say **"save this"**. Using Codex, Cursor, Antigravity or Hermes? See [install per agent](#install-per-agent).

## How it works

| | Move | What happens |
|---|------|--------------|
| 🔎 | **Verify** | Links are checked on arrival (HTTP status, redirects). Ads are separated from genuinely useful content. |
| 🌐 | **Remember** | Content is translated & summarized into your language, then saved to your wiki as a distilled note. |
| 🔔 | **Nudge** | Time-sensitive items (security, expiry, project risk) land in a local alert queue — plus it offers to remind you before holidays, birthdays, and deadlines. |
| 📁 | **Keep projects current** | After a coding task, the agent updates the repo's `CHANGELOG.md` and a one-page wiki hub per project. Onboarding adds the rule to Claude Code, Codex and Antigravity; an opt-in Stop hook can enforce it. |


### Example

```
You:  "save this Chuseok gift list for me"  (paste a gift-guide link)

Agent (before saving):
  📌 This looks useful for our project — you can use it as material for social content.
  📅 Chuseok (9/29) is less than a month away, would you like me to remind you a week before?
You:  "sure"

Result:
  ✅ Saved to wiki/knowledge/inbox/2026-08-26-chuseok-gifts.md
  📅 Reminder registered — your agent (or its native scheduler) nudges you on 9/22
```

The save never waits on the feedback — the note is stored instantly, the offer is a bonus.


## Why zero dependencies

- **No npm install, no pip install, no SaaS account.** Just clone, copy the folder, and run one onboarding command.
- Works with a **single model** or a fleet of agents — no multi-agent setup required.
- Alerts are **local-first**: no webhook, no email app? You still get the alert in your chat. Add Slack/Discord/Telegram/ntfy later, anytime.

## Install per agent

| Agent | Install location | Notes |
|-------|------------------|-------|
| **Claude Code** | `~/.claude/skills/ywiky/` | Auto-detected on session start |
| **Hermes** | `~/.hermes/profiles/<profile>/skills/note-taking/ywiky/` | Recognized from the *next* session |
| **Codex CLI** | `~/.agents/skills/ywiky/` | User skills folder (the older `~/.codex/skills` is deprecated) |
| **Antigravity** | `~/.agents/skills/ywiky/` (shared with Codex) or `~/.gemini/config/skills/ywiky/` | Cross-tool skills folder |
| **Cursor** | `~/.cursor/skills/ywiky/` (or project `.cursor/rules`) | Check your Cursor version's skill folder path |

The install folder must be lowercase `ywiky`, matching `name: ywiky` in `SKILL.md` (Agent Skills spec: the folder name must equal the skill name). **Ywiky** stays the display name, and the config path `~/.config/Ywiky/config.yaml` is unchanged.

### Troubleshooting — "the agent says it doesn't have this skill"

- **Hermes / Claude Code / Cursor**: verify the SKILL.md is inside the correct skills folder (paths above). Skills are usually scanned at session start — **restart the session** after installing.
- **Codex CLI**: older versions don't scan `~/.agents/skills`. Add a line to `~/.codex/AGENTS.md`:
  ```markdown
  ## Wiki saves
  Use the Ywiky skill at ~/.agents/skills/ywiky/SKILL.md
  when the user asks to save/archive a link or text.
  ```
- **Still not found?** Check the folder name matches the skill name (`ywiky`, lowercase), and that `SKILL.md` sits directly in that folder (not nested). Then re-run onboarding (`python3 scripts/onboarding.py`) and confirm `~/.config/Ywiky/config.yaml` exists.
- The scripts themselves don't need the agent to find them — you can also call `python3 scripts/ingest.py --verify <url>` directly from a terminal; only the *classification/translation* step requires an LLM that has read SKILL.md.

### Windows (PowerShell)

From the repository root, run `python scripts/onboarding.py`. Press Enter to accept the defaults. Your settings go in `$HOME\.config\Ywiky\config.yaml` and notes go in `$HOME\wiki\knowledge\inbox`. Save your Markdown file as UTF-8 and quote paths containing spaces:

```powershell
python scripts/ingest.py --save ".\my note.md"
```

## Usage

### Ingest (when content arrives in chat)

The model follows SKILL.md: verify → classify → pre-save feedback → translate/summarize → save → maybe alert.

Script helpers (real run):

<p align="center"><img src="assets/demo-terminal.gif" alt="Real terminal run of the Ywiky ingest scripts" width="800"></p>

```bash
# Verify a URL
python3 scripts/ingest.py --verify "https://example.com/article"
# ✅ 200 → https://example.com/article

# Save a prepared note
python3 scripts/ingest.py --save /tmp/note.md \
  --source-url "https://..." --channel discord --classification useful --language ko
# ✅ 인박스: ~/wiki/knowledge/inbox/2026-08-26-example.md

# Alert queue
python3 scripts/ingest.py --notify "API key expiring 2026-09-01" --category account_expiry
python3 scripts/ingest.py --alerts            # read
python3 scripts/ingest.py --alerts --clear    # archive
```

### Storage layout (under wiki_root)

```
<wiki_root>/
├── knowledge/
│   ├── inbox/YYYY-MM-DD-<topic>.md   ← collected notes (distilled, not verbatim)
│   └── <topic>.md                    ← integrated knowledge
├── alerts/
│   ├── notifications.md              ← Tier-0 alert queue
│   └── archive/                      ← cleared alerts
├── projects/<project>.md            ← one hub per project (status, remaining, resume guide)
└── knowledge-base-map.md             ← RAG inventory (topic → file)
```

### Project docs (agents forget them)

Each fact is written once: detail in the repo's `CHANGELOG.md`, a short status hub in `<wiki_root>/projects/<project>.md` ([template](templates/project-hub.md)). Check from any repo:

```bash
python3 ~/.claude/skills/ywiky/scripts/project_check.py
```

Onboarding offers one step for the coding agents it finds: a short rule in each one's global instructions, so a task that changed code ends with the docs updated and "update the docs" works anywhere. It shows the files first, backs them up, and adds nothing that runs on its own.

| What it changes | Claude Code | Codex | Antigravity | Cursor |
|---|---|---|---|---|
| Rule (default) | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.gemini/GEMINI.md` | paste into Settings > Rules |
| Stop hook (`--hooks`, opt-in) | `~/.claude/settings.json` | `~/.codex/hooks.json` | `~/.gemini/config/hooks.json` | `~/.cursor/hooks.json` |

```bash
python3 ~/.claude/skills/ywiky/scripts/onboarding.py --agents     # rule only, after onboarding
python3 ~/.claude/skills/ywiky/scripts/install_agents.py --hooks  # also enforce at the end of each task
python3 ~/.claude/skills/ywiky/scripts/install_agents.py --uninstall
```

The hook runs the docs check when the agent is about to finish and, if code changed after the docs, sends it back once. Codex asks you to trust it once (`/hooks`). Manual setup: [templates/project-docs-rule.md](templates/project-docs-rule.md).

### RAG (agents using the wiki as a knowledge channel)

- Search: `search_files(pattern=..., path=<wiki_root>/knowledge)`
- Fast mapping: read `knowledge-base-map.md`
- Optional weekly cron: verify inbox → merge into `knowledge/<topic>.md` → archive processed files

## Execution modes — 3 tiers, chosen by access

Pick the tier that matches the tools the agent actually has — not the brand name. None of these tiers installs a connector or grants file access.

| Mode | Agent has | How to load Ywiky | Result |
|------|-----------|-------------------|--------|
| **Mode 1 — Chat / Prompt-only** | No shell, no local files (system prompt, custom instructions, memory, shared doc) | Paste [AGENT_PROMPT.md](AGENT_PROMPT.md) into the agent's instructions | Structured Markdown reply you can copy or store in the agent's own memory |
| **Mode 2 — URL / File-capable** | Can fetch raw URLs and read/write workspace files; no Python/shell install | Load the raw [AGENT_PROMPT.md](AGENT_PROMPT.md) or [SKILL.md](SKILL.md) URL | Distilled note saved in the agent's workspace or memory folder |
| **Mode 3 — Full CLI + Local scripts** | Shell with `curl` + Python | Full [SKILL.md](SKILL.md) + `scripts/ingest.py` (`--verify`, `--save`, `--notify`, `--alerts`) | Note under `wiki_root/knowledge/inbox/` + local alert queue |

Direct raw entry URLs:

- `AGENT_PROMPT.md` — Mode 1/2 entry: https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md
- `SKILL.md` — Mode 2/3 entry: https://raw.githubusercontent.com/atukunare/Ywiky/main/SKILL.md

## Compatibility

Verified on **Claude Code, Codex CLI, Cursor and Hermes** (Mode 3), plus prompt-only and URL-capable agents (Modes 1–2). Full matrix, including multi-agent test results: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Configuration

`~/.config/Ywiky/config.yaml` (override with `WIKI_AGENT_CONFIG`).

Upgrading from `wiki-knowledge-agent`? Nothing breaks: while `~/.config/Ywiky/config.yaml` does not exist, the scripts read the legacy `~/.config/wiki-knowledge-agent/config.yaml` automatically. Copy it over (or run `python3 scripts/onboarding.py --force`) whenever you like.

Reinstalling is safe: if a config already exists (including at `WIKI_AGENT_CONFIG` or the legacy path), onboarding keeps it and changes nothing. Use `--force` to reconfigure.

Full reference: [`templates/config.example.yaml`](templates/config.example.yaml)

```yaml
wiki_root: "~/wiki"
target_language: "ko"
translate: true
project_docs: "all"          # every git repo gets docs after code changes
input:
  sources: ["any"]            # or ["discord", "slack", ...]
  default_channel: "current"
notify:
  tier0: true                 # always on
  webhook: ""                 # optional
  email: ""                   # optional
  ntfy_topic: ""              # optional
alert_on:
  security: true
  account_expiry: true
  project_risk: true
  interest: false
```

## Docs

- [SKILL.md](SKILL.md) — the agent-facing procedure (load this into your agent)
- [AGENT_PROMPT.md](AGENT_PROMPT.md) — portable 5-step prompt for agents without shell or local file access (paste into system prompt / custom instructions / memory)
- [references/ad-detection.md](references/ad-detection.md) — ad-vs-useful classification guide with worked examples
- [templates/config.example.yaml](templates/config.example.yaml) — full config reference
- [templates/project-hub.md](templates/project-hub.md) · [templates/project-docs-rule.md](templates/project-docs-rule.md) — project hub template, docs rule and per-agent hooks
- [CHANGELOG.md](CHANGELOG.md) — release history

## Community

- Report bugs / request features: [Issues](https://github.com/atukunare/Ywiky/issues)
- Discussions: [GitHub Discussions](https://github.com/atukunare/Ywiky/discussions)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Integrations

- **Agentyr** — pair Ywiky with [Agentyr](https://github.com/atukunare/agentyr), a self-hostable control tower, for shared multi-agent memory.
- **Project reports** and a **Grok Bot (X) community template** — see [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Support

If Ywiky saves you from re-pasting the same link twice, a ⭐ helps others find it.

## License

MIT
