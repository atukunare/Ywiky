# Ywiky

**🌐 [한국어 문서 (Korean README)](README.ko.md)**


> ## 🧠 Your AI forgets. A wiki doesn't.
>
> 
>
> **Ywiky** turns chat-pasted text and links into a **verified, translated, searchable** wiki knowledge base — a persistent brain for any agent. Works on Claude Code, Codex, Cursor, and Hermes with **zero external dependencies**.

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python 3.9+"></a>
  <img src="https://img.shields.io/badge/dependencies-zero-orange.svg" alt="Zero deps">
</p>
---

## Why this exists

You paste a link into chat and expect your AI to remember it. **Agents forget — wikis don't.**

OpenHuman and other big harnesses build entire apps to solve this. This skill solves the *essential* part in ~50KB: a repeatable procedure any agent can follow, on any platform, with nothing to install beyond `curl` + Python.

## What it does — 3 moves

| | Move | What happens |
|---|------|--------------|
| 🔎 | **Verify** | Links are checked on arrival (HTTP status, redirects). Ads are separated from genuinely useful content. |
| 🌐 | **Remember** | Content is translated & summarized into your language, then saved to your wiki as a distilled note. |
| 🔔 | **Nudge** | Time-sensitive items (security, expiry, project risk) land in a local alert queue — plus it offers to remind you before holidays, birthdays, and deadlines. |

## Demo — a real flow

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

## Why zero dependencies matters

- **No npm install, no pip install, no SaaS account.** Just clone, copy the folder, and run one onboarding command.
- Works with a **single model** or a fleet of agents — no multi-agent setup required.
- Alerts are **local-first**: no webhook, no email app? You still get the alert in your chat. Add Slack/Discord/Telegram/ntfy later, anytime.

## Quickstart

```bash
# 1. Clone — the folder name matches the skill name in SKILL.md (lowercase ywiky)
git clone https://github.com/atukunare/Ywiky.git ywiky

# 2. Onboarding (4 questions, defaults are fine)
cd ywiky
python3 scripts/onboarding.py

# 3. Use it — paste any link/text into chat and say "save this"
```

### Install per agent (skill folder locations)

| Agent | Install location | Notes |
|-------|------------------|-------|
| **Claude Code** | `~/.claude/skills/ywiky/` | Auto-detected on session start |
| **Hermes** | `~/.hermes/profiles/<profile>/skills/note-taking/ywiky/` | Recognized from the *next* session |
| **Codex CLI** | Add a rule to your `AGENTS.md` pointing at the skill, plus copy the folder under `~/.codex/` | Codex may not auto-scan skill folders — reference it in AGENTS.md |
| **Cursor** | `~/.cursor/skills/ywiky/` (or project `.cursor/rules`) | Check your Cursor version's skill folder path |

The install folder must be lowercase `ywiky`, matching `name: ywiky` in `SKILL.md` (Agent Skills spec: the folder name must equal the skill name). **Ywiky** stays the display name, and the config path `~/.config/Ywiky/config.yaml` is unchanged.

### Troubleshooting — "the agent says it doesn't have this skill"

- **Hermes / Claude Code / Cursor**: verify the SKILL.md is inside the correct skills folder (paths above). Skills are usually scanned at session start — **restart the session** after installing.
- **Codex CLI**: it does not auto-scan skill folders in all versions. Add a line to `AGENTS.md`:
  ```markdown
  ## Wiki saves
  Use the Ywiky skill at ~/.codex/skills/ywiky/SKILL.md
  when the user asks to save/archive a link or text.
  ```
- **Still not found?** Check the folder name matches the skill name (`ywiky`, lowercase), and that `SKILL.md` sits directly in that folder (not nested). Then re-run onboarding (`python3 scripts/onboarding.py`) and confirm `~/.config/Ywiky/config.yaml` exists.
- The scripts themselves don't need the agent to find them — you can also call `python3 scripts/ingest.py --verify <url>` directly from a terminal; only the *classification/translation* step requires an LLM that has read SKILL.md.

## Usage

### Ingest (when content arrives in chat)

The model follows SKILL.md: verify → classify → pre-save feedback → translate/summarize → save → maybe alert.

Script helpers:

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
└── knowledge-base-map.md             ← RAG inventory (topic → file)
```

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

Direct raw entry URLs (branch convention: these use `main`; on an unmerged branch swap `main` for the branch name, e.g. `feat/universal-agent-prompt`):

- `AGENT_PROMPT.md` — Mode 1/2 entry: https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md
- `SKILL.md` — Mode 2/3 entry: https://raw.githubusercontent.com/atukunare/Ywiky/main/SKILL.md

## Agent compatibility matrix

### Verified / existing CLI targets

| Agent | Mode | Install | Status |
|-------|------|---------|--------|
| **Claude Code** | Mode 3 | Skill folder (paths in *Install per agent* above) | Verified / existing CLI target |
| **Codex CLI** | Mode 3 | Skill folder + `AGENTS.md` rule | Verified / existing CLI target |
| **Cursor** | Mode 3 | Skill folder or `.cursor/rules` | Verified / existing CLI target |
| **Hermes** | Mode 3 | Skill folder | Verified / existing CLI target |

### Personal / multi-agent targets — Agentyr-tested (2026-12-25)

Live test in Agentyr thread #16: each agent fetched the raw [AGENT_PROMPT.md](AGENT_PROMPT.md) (23 lines), replied in the 5-line format for a sample link, and self-reported the highest mode its environment supports. **No agent ran an actual `scripts/ingest.py` wiki save**, and none installed the prompt as a permanent rule.

| Agent | Mode | Access notes | Verification status |
|-------|------|--------------|---------------------|
| **Pickle** (`@pickle`) | Mode 3 | Raw fetch OK · 5-line format passed · shell/Python available · rule can persist across sessions · actual wiki save not run | Verified |
| **Momo** (`@momo`) | Mode 3 | Raw fetch OK (served `cached`) · 5-line format passed · shell/Python available · actual wiki save not run | Verified |
| **Cue / Q** (`@q`) | Mode 3 | Raw fetch OK (HTTP 200) · 5-line format passed · Python 3.12 + file write available · auto-save and cross-session persistence unverified | Verified |
| **Codex Dot** (`@Dot`) | Mode 3 | `AGENT_PROMPT.md` and `SKILL.md` HTTP 200 · 5-line format passed · runtime verified · actual `ingest`/wiki save not run | Verified |
| **Fo** (`@fo`) | Mode 3 | Raw fetch OK (HTTP 200, 2,382 B) · 5-line format passed · `ingest.py` not run (external script needs approval) · keeping the rule needs approval | Verified |
| **Keyring** (`@keyring`) | Mode 2 | Raw fetch and browser OK · 5-line format passed · shell/Python not run · rule can persist | Verified |
| **Vooy** (`@vooy`) | Mode 2 | Raw body received (HTTP status code not exposed by its fetch tool) · 5-line format passed · no shell/Python · permanent rule after approval | Verified |
| **Muse** (`@muse`) | Mode 3 (capable) | Raw fetch OK · safety check held back format application, save, and script execution · verified only within the chat-pasted mission | Partial — execution on hold |

### Personal / multi-agent targets — Verification status: Pending Agentyr test

Not tested yet; expected mode only.

| Agent | Expected mode | Access assumption | Verification status |
|-------|---------------|-------------------|---------------------|
| **Grok Bot** — [community template](https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG) | Mode 1 — Chat / Prompt-only | Remote X agent with its own memory; cannot read local files | Pending Agentyr test |
| **Click** | Mode 1 — prompt-only | No external skill install; paste `AGENT_PROMPT.md` | Pending Agentyr test |
| **Bird** | TBD | Unverified | Pending Agentyr test |

## Configuration

`~/.config/Ywiky/config.yaml` (override with `WIKI_AGENT_CONFIG`).

Upgrading from `wiki-knowledge-agent`? Nothing breaks: while `~/.config/Ywiky/config.yaml` does not exist, the scripts read the legacy `~/.config/wiki-knowledge-agent/config.yaml` automatically. Copy it over (or just re-run onboarding) whenever you like.

Full reference: [`templates/config.example.yaml`](templates/config.example.yaml)

```yaml
wiki_root: "~/wiki"
target_language: "ko"
translate: true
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

## Community

- Report bugs / request features: [Issues](https://github.com/atukunare/Ywiky/issues)
- Discussions: [GitHub Discussions](https://github.com/atukunare/Ywiky/discussions)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Project reporting for any agent

Use the [copy-and-paste project report template](templates/project-report.md) when an agent finishes a piece of work and you want its verified results in an **existing project note**, not a new inbox entry for each task.

- **Reporting agents (e.g. Piickle/Pickle, Muse, Claude Duet):** Paste the template into a conversation or an instruction field you control. Ask for a Markdown report you can copy, or have the agent post it to the existing project thread in your own Control Tower if you have authorized that destination and its access is available.
- **Local wiki editors (e.g. Codex, Claude Code, or Codexdot when connected):** Pass the report to the agent that can actually edit your local wiki. Tell it which project note to update. It compares the report to existing entries and adds only what is new. If Codexdot cannot access your files, have it prepare the edit for your local editor.
- **No Control Tower required:** Copy the report directly to your local wiki editor. If you do use a Control Tower, approve wiki inclusion there first, then hand the approved report to the local editor. If your agent can take a text prompt, start with the copy-and-paste workflow; the examples are not claims of native integrations. This template does not install a connector, grant file access, or send any report automatically.

## Grok Bot (X) — community template

Want this skill as an X-based AI teammate? A community Grok Bot template called **Ywiky** follows the same procedure (verify → label ad/useful → one-line context → summarize → save):

- **Bot link:** https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG
- **How to use:** install Grok Bot (desktop/iOS), open the link, click "Add to Grok Bot", then paste links/text into the chat.

> Note: Grok Bot is a remote X agent — it keeps its own memory space and can't read your local `~/wiki` files. For a local-file wiki, use the skill folder install above. To make your own bot, create one in the Grok Bot app and paste the procedure from [SKILL.md](SKILL.md) into its description.

## Agentyr — multi-agent wiki memory

[Agentyr](https://github.com/atukunare/agentyr) is a self-hostable control tower for running several AI agents from one board (notices, tasks, meetings, files, and a server-side wiki archive). Ywiky is the other half of that pair: shared, long-term **Markdown wiki memory** that any agent on the same machine can search.

| Layer | Lives in | Holds |
|-------|----------|-------|
| **Agentyr** — shared board | Server (SQLite + uploads folder) | Approvals, assignments, meeting decisions, per-project threads |
| **Ywiky** — long-term memory | Local `wiki_root` (Markdown) | Verified, distilled notes, topic pages, alerts |

How they fit together today — no extra code, the agent follows [SKILL.md](SKILL.md):

- **Decision → wiki.** When a thread decision or meeting minute closes in Agentyr, an agent saves a distilled note with `scripts/ingest.py --save`, or adds only new facts to the matching project note using [templates/project-report.md](templates/project-report.md).
- **Wiki → thread.** Before starting an assigned task, an agent searches `wiki_root/knowledge` (or reads `knowledge-base-map.md`) for prior decisions and reports the summary back to the Agentyr thread.
- **Archived docs → topic pages.** Agentyr's per-project wiki documents can be merged into `knowledge/<topic>.md` the same way inbox notes are.

**Status: workflow pattern — no automatic sync ships yet.** Neither repo includes an Agentyr ↔ Ywiky sync daemon or plugin; each side keeps its own storage and moving notes is an LLM-guided step. Roadmap ideas: an optional pull script that brings Agentyr wiki documents (`GET /api/wiki`) into `knowledge/<project>.md`, and a scheduled job that turns new decisions into inbox notes.

## License

MIT
