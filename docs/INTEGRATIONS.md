# Integrations

## Project reporting for any agent

Use the [copy-and-paste project report template](../templates/project-report.md) when an agent finishes a piece of work and you want its verified results in an **existing project note**, not a new inbox entry for each task.

- **Reporting agents (e.g. Piickle/Pickle, Muse, Claude Duet):** Paste the template into a conversation or an instruction field you control. Ask for a Markdown report you can copy, or have the agent post it to the existing project thread in your own Control Tower if you have authorized that destination and its access is available.
- **Local wiki editors (e.g. Codex, Claude Code, or Codexdot when connected):** Pass the report to the agent that can actually edit your local wiki. Tell it which project note to update. It compares the report to existing entries and adds only what is new. If Codexdot cannot access your files, have it prepare the edit for your local editor.
- **No Control Tower required:** Copy the report directly to your local wiki editor. If you do use a Control Tower, approve wiki inclusion there first, then hand the approved report to the local editor. If your agent can take a text prompt, start with the copy-and-paste workflow; the examples are not claims of native integrations. This template does not install a connector, grant file access, or send any report automatically.

## Grok Bot (X) — community template

Want this skill as an X-based AI teammate? A community Grok Bot template called **Ywiky** follows the same procedure (verify → label ad/useful → one-line context → summarize → save):

- **Bot link:** https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG
- **How to use:** install Grok Bot (desktop/iOS), open the link, click "Add to Grok Bot", then paste links/text into the chat.

> Note: Grok Bot is a remote X agent — it keeps its own memory space and can't read your local `~/wiki` files. For a local-file wiki, use the skill folder install above. To make your own bot, create one in the Grok Bot app and paste the procedure from [SKILL.md](../SKILL.md) into its description.

## Agentyr — multi-agent wiki memory

[Agentyr](https://github.com/atukunare/agentyr) is a self-hostable control tower for running several AI agents from one board (notices, tasks, meetings, files, and a server-side wiki archive). Ywiky is the other half of that pair: shared, long-term **Markdown wiki memory** that any agent on the same machine can search.

| Layer | Lives in | Holds |
|-------|----------|-------|
| **Agentyr** — shared board | Server (SQLite + uploads folder) | Approvals, assignments, meeting decisions, per-project threads |
| **Ywiky** — long-term memory | Local `wiki_root` (Markdown) | Verified, distilled notes, topic pages, alerts |

How they fit together today — no extra code, the agent follows [SKILL.md](../SKILL.md):

- **Decision → wiki.** When a thread decision or meeting minute closes in Agentyr, an agent saves a distilled note with `scripts/ingest.py --save`, or adds only new facts to the matching project note using [templates/project-report.md](../templates/project-report.md).
- **Wiki → thread.** Before starting an assigned task, an agent searches `wiki_root/knowledge` (or reads `knowledge-base-map.md`) for prior decisions and reports the summary back to the Agentyr thread.
- **Archived docs → topic pages.** Agentyr's per-project wiki documents can be merged into `knowledge/<topic>.md` the same way inbox notes are.

**Status: workflow pattern — no automatic sync ships yet.** Neither repo includes an Agentyr ↔ Ywiky sync daemon or plugin; each side keeps its own storage and moving notes is an LLM-guided step. Roadmap ideas: an optional pull script that brings Agentyr wiki documents (`GET /api/wiki`) into `knowledge/<project>.md`, and a scheduled job that turns new decisions into inbox notes.

