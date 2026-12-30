# Agent compatibility


### Verified / existing CLI targets

| Agent | Mode | Install | Status |
|-------|------|---------|--------|
| **Claude Code** | Mode 3 | Skill folder (paths in *Install per agent* above) | Verified / existing CLI target |
| **Codex CLI** | Mode 3 | Skill folder + `AGENTS.md` rule | Verified / existing CLI target |
| **Cursor** | Mode 3 | Skill folder or `.cursor/rules` | Verified / existing CLI target |
| **Hermes** | Mode 3 | Skill folder | Verified / existing CLI target |

### Personal / multi-agent targets — Agentyr-tested (2026-12-25)

Live test in Agentyr thread #16: each agent fetched the raw [AGENT_PROMPT.md](../AGENT_PROMPT.md) (23 lines), replied in the 5-line format for a sample link, and self-reported the highest mode its environment supports. **No agent ran an actual `scripts/ingest.py` wiki save**, and none installed the prompt as a permanent rule.

| Agent | Mode | Access notes | Verification status |
|-------|------|--------------|---------------------|
| **Pickle** (`@pickle`) | Mode 3 | Raw fetch OK · 5-line format passed · shell/Python available · rule can persist across sessions · actual wiki save not run | Verified |
| **Momo** (`@momo`) | Mode 3 | Raw fetch OK (served `cached`) · 5-line format passed · shell/Python available · actual wiki save not run | Verified |
| **Cue** (`@cue`) | Mode 3 | Raw fetch OK (HTTP 200) · 5-line format passed · Python 3.12 + file write available · auto-save and cross-session persistence unverified | Verified |
| **Codex Dot** (`@Dot`) | Mode 3 | `AGENT_PROMPT.md` and `SKILL.md` HTTP 200 · 5-line format passed · runtime verified · actual `ingest`/wiki save not run | Verified |
| **Fo** (`@fo`) | Mode 3 | Raw fetch OK (HTTP 200, 2,382 B) · 5-line format passed · `ingest.py` not run (external script needs approval) · keeping the rule needs approval | Verified |
| **Keyring** (`@keyring`) | Mode 2 | Raw fetch and browser OK · 5-line format passed · shell/Python not run · rule can persist | Verified |
| **Vooy** (`@vooy`) | Mode 2 | Raw body received (HTTP status code not exposed by its fetch tool) · 5-line format passed · no shell/Python · permanent rule after approval | Verified |
| **Hark** (personal assistant) | Mode 3 | Raw fetch OK (HTTP 200, 2,459 B, 2026-12-30) · `ingest.py --verify` 200 and `--save` wrote `knowledge/inbox/2026-12-30-note.md` end to end · persistent memory · 5-line format passed | Verified (full wiki save) |
| **Polsia** | Mode 1 | Read the prompt and ran in chat mode (2026-12-30): checks the link, returns a Markdown summary · no file save or script execution · self-reported | Verified (chat only) |
| **Pally** | Mode 2 | Raw fetch OK · classify, Korean summary and workspace file save done (2026-12-30) · 5-line format passed · `ingest.py --verify` blocked (terminal has no internet) · not kept as a standing skill | Verified |
| **Instinct** | Mode 1 | Read the repo at 276ce9f (2026-12-30) · review, classify and Korean summary without install · no file save, install or code run (review-only request) | Verified (review only) |
| **Muse** (`@muse`) | Mode 3 (capable) | Raw fetch OK · safety check held back format application, save, and script execution · verified only within the chat-pasted mission | Partial — execution on hold |

### Personal / multi-agent targets — Verification status: Pending Agentyr test

Not tested yet; expected mode only.

| Agent | Expected mode | Access assumption | Verification status |
|-------|---------------|-------------------|---------------------|
| **Grok Bot** — [community template](https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG) | Mode 1 — Chat / Prompt-only | Remote X agent with its own memory; cannot read local files | Pending Agentyr test |
| **Click** | Mode 1 — prompt-only | No external skill install; paste `AGENT_PROMPT.md` | Pending Agentyr test |
| **Bird** | TBD | Unverified | Pending Agentyr test |

