# Keep project docs current / 작업 끝나면 문서까지

Agents tend to finish the code and forget the docs. Ywiky fixes that in two layers.

에이전트는 코드만 끝내고 문서를 잊기 쉽습니다. Ywiky는 두 단계로 막습니다.

## 1. The rule (any agent) / 규칙 (모든 에이전트)

Paste into `AGENTS.md`, `CLAUDE.md`, or your agent's instructions:

```text
When a task changes code in a project, finish it by updating docs, in this order:
1. CHANGELOG.md in the repo: what changed, how it was verified, version/commit. This is the detail of record.
2. The wiki hub <wiki_root>/projects/<project>.md (Ywiky templates/project-hub.md): the status line, the Remaining list, and the last 3 Recent entries. Summary and links only; never copy CHANGELOG detail into the hub.
3. README.md only if setup, usage, or structure changed.
4. If you keep a working log: in <wiki_root>/reports/worklog-YYYY-MM.md, under today's `## YYYY-MM-DD` heading (newest date on top), add one bullet: **<Project> <version> <what changed>** in one or two lines, then links to the CHANGELOG and the wiki hub (../projects/<project>.md). No copied detail.
Then run: python3 ~/.claude/skills/ywiky/scripts/project_check.py
Do not say the task is done while it reports docs behind.
```

```text
프로젝트 코드를 바꾼 작업은 다음 순서로 문서까지 고친 뒤 끝내세요.
1. 저장소 CHANGELOG.md: 무엇을 바꿨는지, 어떻게 검증했는지, 버전·커밋. 상세의 정본입니다.
2. 위키 허브 <wiki_root>/projects/<프로젝트>.md (Ywiky templates/project-hub.md): 상태 한 줄, 남은 일, 최근 3건만. 요약과 링크만 쓰고 CHANGELOG 상세는 복제하지 마세요.
3. README.md는 설치·사용법·구조가 바뀐 경우에만.
4. 워킹로그를 쓰는 경우: <wiki_root>/reports/worklog-YYYY-MM.md 의 오늘 `## YYYY-MM-DD` 제목 아래(최신 날짜가 위)에 한 줄 추가. **<프로젝트> <버전> <무엇을 바꿨는지>** 를 한두 줄로 쓰고 CHANGELOG와 위키 허브(../projects/<프로젝트>.md) 링크만 붙입니다. 상세 복제 금지.
그다음 python3 ~/.claude/skills/ywiky/scripts/project_check.py 를 실행하고, 문서가 뒤처졌다고 나오면 완료라고 말하지 마세요.
```

## 2. The gate (Claude Code, Codex, Cursor, Antigravity) / 강제

Easiest: `python3 scripts/install_agents.py --hooks` writes the rule and the hook for every agent it finds, with backups; `--uninstall` removes them. Onboarding adds the rule only. 가장 쉬운 방법은 `install_agents.py --hooks` 한 줄이며, 온보딩은 규칙만 넣습니다.

A Stop hook runs the check when the agent is about to finish. If code changed after the docs, it sends the agent back once with what to update. It never asks twice in a row.

| Agent | Hook file | Entry |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` | `"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 <skill>/scripts/project_check.py --hook claude"}]}]}` |
| Codex | `~/.codex/hooks.json` | `{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 <skill>/scripts/project_check.py --hook codex"}]}]}}`, then trust it once in `/hooks` |
| Cursor | `~/.cursor/hooks.json` | `{"version": 1, "hooks": {"stop": [{"command": "python3 <skill>/scripts/project_check.py --hook cursor"}]}}` |
| Antigravity | `~/.gemini/config/hooks.json` | `{"ywiky-project-docs": {"Stop": [{"type": "command", "command": "python3 <skill>/scripts/project_check.py --hook antigravity"}]}}` |

Global rule files: `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md` (Antigravity). Cursor keeps global rules in Settings > Rules; its hook message carries the same instructions. Hermes and other agents: use the rule above.

## What the check compares / 점검 기준

- Code = any non-Markdown file. Docs = `.md` and other text docs.
- With `project_docs: all` (set by onboarding), a repo with neither file is flagged after fresh code work (uncommitted code, or a code commit in the last 6 hours), so the agent creates both. Without it, such repos are skipped.
- `CHANGELOG.md` is behind when code has uncommitted changes and it does not, or when the newest code commit is newer than the newest changelog commit.
- The wiki hub is behind when its file is older than the latest code change, or missing.
- The working log in `reports/` is not gated; it follows the rule only.
- The hub name defaults to the repo folder name (case-insensitive); pass `--project` to override. Set `project_hubs_dir` in config if your hubs are not in `<wiki_root>/projects`.
