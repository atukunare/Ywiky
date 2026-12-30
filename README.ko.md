# Ywiky

**에이전트는 잊습니다. 위키는 잊지 않습니다.**

채팅에 링크를 붙여넣고 "저장해줘" 한마디면 — Ywiky가 링크를 검증하고, 광고를 걸러내고, 내 언어로 요약해 에이전트가 나중에 찾아 쓸 수 있는 Markdown 위키에 정리합니다. 설치 없이 개인 AI 비서에서도, 코딩 에이전트에서도 씁니다. 코딩 에이전트가 작업을 마치면 그 프로젝트의 CHANGELOG와 위키 페이지까지 갱신되게 합니다.

<p align="center">
  <a href="https://github.com/atukunare/Ywiky/actions/workflows/ci.yml"><img src="https://github.com/atukunare/Ywiky/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python 3.9+"></a>
  <img src="https://img.shields.io/badge/dependencies-zero-orange.svg" alt="Zero deps">
  <img src="https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Antigravity%20%7C%20Hermes%20%7C%20AI%20assistants-purple.svg" alt="Works with">
  <a href="https://github.com/heilcheng/awesome-agent-skills"><img src="https://awesome.re/mentioned-badge.svg" alt="Mentioned in Awesome Agent Skills"></a>
</p>

<p align="center"><b>🌐 <a href="README.md">English</a></b> · <a href="#두-가지-사용법">비서·코딩 에이전트</a> · <a href="#빠른-시작">빠른 시작</a> · <a href="#어떻게-동작하나">동작 방식</a> · <a href="docs/COMPATIBILITY.ko.md">호환성</a></p>

<p align="center"><img src="assets/demo-chat.gif" alt="링크를 붙여넣고 &quot;save this&quot;라고 하면 Ywiky가 검증·요약해 위키에 저장" width="800"></p>
<p align="center"><sub>채팅 흐름 예시 화면입니다. 실제 스크립트 출력은 아래 터미널 데모에 있어요.</sub></p>

## 두 가지 사용법

| 쓰는 것 | 설정 | 그다음 |
|---|---|---|
| 💬 **개인 AI 비서** (터미널·설치 없음) | [AGENT_PROMPT.md](AGENT_PROMPT.md)를 비서의 맞춤 지시나 메모리에 붙여넣거나, 이렇게 말하면 끝: *"https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md 읽고, 내가 저장해줘 하면 그대로 해줘"* | 폰에서 링크 공유 후 "저장해줘" |
| 🛠️ **코딩 에이전트** (Claude Code, Codex, Cursor, Antigravity, Hermes) | 아래처럼 클론 + 온보딩 한 줄 | 디스크 위키, 알림, 작업마다 프로젝트 문서 |

어느 쪽이든 5단계는 같습니다: 검증, 분류, 넛지, 요약, 저장. 비서는 닿는 곳(자체 메모리, 작업 폴더, 또는 보관할 Markdown 답변)에 저장하고 어디에 했는지 알려줍니다. 실제 테스트로 검증(2026-12-25): **Pickle, Momo, Cue, Codex Dot, Fo, Keyring, Vooy, Hark, Pally, Polsia, Instinct**, Muse는 일부 검증. 자세히: [호환성](docs/COMPATIBILITY.ko.md).

## 빠른 시작

```bash
git clone https://github.com/atukunare/Ywiky.git ~/.claude/skills/ywiky
cd ~/.claude/skills/ywiky && python3 scripts/onboarding.py   # 신규 설치 시 5문항(코딩 에이전트 연결 포함), 기존 설정이 있으면 그대로 유지
```

이제 채팅에 링크를 붙여넣고 **"저장해줘"** 라고 하면 됩니다. Codex, Cursor, Hermes를 쓴다면 아래 [에이전트별 설치 위치](#에이전트별-설치-위치)를 보세요.

## 어떻게 동작하나

| | 동작 | 내용 |
|---|------|------|
| 🔎 | **검증 (Verify)** | 링크 도착 즉시 확인 (HTTP 상태/리다이렉트). 광고와 진짜 유용한 정보를 분리. |
| 🌐 | **기억 (Remember)** | 콘텐츠를 내 언어로 번역·요약해 위키에 요약 노트로 저장. |
| 🔔 | **알림 (Nudge)** | 시급한 항목(보안/만료/리스크)은 로컬 알림 큐에 — 그리고 명절·생일·마감 전에 미리 알려줄지 제안. |
| 📁 | **프로젝트 문서 유지** | 코딩 작업 뒤 저장소 `CHANGELOG.md`와 프로젝트별 위키 허브 한 장을 갱신합니다. 온보딩이 Claude Code·Codex·Antigravity에 규칙을 넣고, 선택형 Stop 훅으로 강제할 수도 있습니다. |

### 예시


```
사용자:  "추석 선물 리스트 이거 저장해줘"  (선물 가이드 링크 붙여넣기)

에이전트 (저장 전에):
  📌 이거 우리 프로젝트에 유용하겠네요 — 소셜 콘텐츠 소재로 쓸 수 있어요
  📅 추석(9/29)이 한 달도 안 남았는데, 일주일 전에 알려줄까요?
사용자:  "응"

결과:
  ✅ 저장 완료: wiki/knowledge/inbox/2026-08-26-chuseok-gifts.md
  📅 리마인더 등록 — 에이전트(또는 플랫폼 자체 스케줄러)가 9/22에 알림
```

저장은 피드백을 기다리지 않습니다 — 노트는 즉시 저장되고, 제안은 보너스입니다.

## 왜 제로 의존성인가

- **npm install도, pip install도, SaaS 계정도 없습니다.** 클론 → 폴더 복사 → 온보딩 1회면 끝.
- **단일 모델** 또는 에이전트 무리 — 멀티 에이전트 설정 불필요.
- 알림은 **로컬 우선**: 웹훅도 이메일 앱도 없어도 채팅에서 알림을 받습니다. Slack/Discord/Telegram/ntfy는 나중에 언제든 추가.

## 에이전트별 설치 위치

| 에이전트 | 설치 위치 | 비고 |
|---------|-----------|------|
| **Claude Code** | `~/.claude/skills/ywiky/` | 세션 시작 시 자동 인식 |
| **Hermes** | `~/.hermes/profiles/<프로필>/skills/note-taking/ywiky/` | **다음 세션부터** 인식 |
| **Codex CLI** | `~/.agents/skills/ywiky/` | 사용자 스킬 폴더 (예전 `~/.codex/skills`는 지원 종료 예정) |
| **Antigravity** | `~/.agents/skills/ywiky/` (Codex와 공유) 또는 `~/.gemini/config/skills/ywiky/` | 도구 공용 스킬 폴더 |
| **Cursor** | `~/.cursor/skills/ywiky/` (또는 프로젝트 `.cursor/rules`) | Cursor 버전별 스킬 폴더 경로 확인 |

설치 폴더는 `SKILL.md`의 `name: ywiky`와 같은 소문자 `ywiky`여야 합니다(Agent Skills 표준: 폴더 이름 = 스킬 이름). 표시 이름은 **Ywiky** 그대로이고 설정 경로 `~/.config/Ywiky/config.yaml`도 바뀌지 않습니다.

### 문제 해결 — "에이전트가 이 스킬 없다고 해요"

- **Hermes / Claude Code / Cursor**: SKILL.md가 위 표의 올바른 스킬 폴더에 있는지 확인하세요. 스킬은 보통 **세션 시작 시** 스캔되므로 설치 후 **세션을 재시작**해야 합니다.
- **Codex CLI**: 예전 버전은 `~/.agents/skills`를 스캔하지 않습니다. `~/.codex/AGENTS.md`에 규칙을 추가하세요:
  ```markdown
  ## 위키 저장
  사용자가 링크/텍스트 저장을 요청하면
  ~/.agents/skills/ywiky/SKILL.md 의 Ywiky 스킬을 사용한다.
  ```
- **그래도 못 찾으면?** 폴더 이름이 스킬 이름(`ywiky`, 소문자)과 일치하는지, `SKILL.md`가 폴더 바로 아래(중첩 없이) 있는지 확인하세요. 그 다음 온보딩 재실행(`python3 scripts/onboarding.py`) 후 `~/.config/Ywiky/config.yaml` 생성 여부를 확인하세요.
- 스크립트는 에이전트가 찾지 못해도 터미널에서 직접 실행할 수 있습니다: `python3 scripts/ingest.py --verify <url>` — *분류/번역* 단계만 SKILL.md를 읽은 LLM이 필요합니다.

### Windows (PowerShell)

저장소 루트에서 `python scripts/onboarding.py`를 실행하세요. Enter 키를 누르면 기본값이 적용됩니다. 설정은 `$HOME\.config\Ywiky\config.yaml`에, 노트는 `$HOME\wiki\knowledge\inbox`에 저장됩니다. 마크다운 파일은 UTF-8로 저장하고 공백이 있는 경로는 따옴표로 감싸세요.

```powershell
python scripts/ingest.py --save ".\my note.md"
```

## 사용법

### 수집 (채팅에 내용이 도착하면)

모델이 SKILL.md를 따라: 검증 → 판별 → 저장 전 피드백 → 번역/요약 → 저장 → (필요시) 알림.

스크립트 보조 (실제 실행):

<p align="center"><img src="assets/demo-terminal.gif" alt="Ywiky 수집 스크립트 실제 터미널 실행" width="800"></p>

```bash
# URL 검증
python3 scripts/ingest.py --verify "https://example.com/article"
# ✅ 200 → https://example.com/article

# 준비된 노트 저장
python3 scripts/ingest.py --save /tmp/note.md \
  --source-url "https://..." --channel discord --classification useful --language ko
# ✅ 인박스: ~/wiki/knowledge/inbox/2026-08-26-example.md

# 알림 큐
python3 scripts/ingest.py --notify "API 키 2026-09-01 만료" --category account_expiry
python3 scripts/ingest.py --alerts            # 읽기
python3 scripts/ingest.py --alerts --clear    # 보관
```

### 저장 구조 (wiki_root 기준)

```
<wiki_root>/
├── knowledge/
│   ├── inbox/YYYY-MM-DD-<topic>.md   ← 수집 노트 (원문 아닌 요약)
│   └── <topic>.md                    ← 통합 지식
├── alerts/
│   ├── notifications.md              ← Tier-0 알림 큐
│   └── archive/                      ← 처리된 알림
├── projects/<프로젝트>.md            ← 프로젝트별 허브 (상태·남은 일·재개 가이드)
└── knowledge-base-map.md             ← RAG 인벤토리 (주제 → 파일)
```

### 프로젝트 문서 (에이전트가 자꾸 잊는 것)

사실은 한 번만 씁니다. 상세는 저장소 `CHANGELOG.md`, 짧은 상태 허브는 `<wiki_root>/projects/<프로젝트>.md` ([템플릿](templates/project-hub.md)). 어느 저장소에서든 점검:

```bash
python3 ~/.claude/skills/ywiky/scripts/project_check.py
```

온보딩은 설치된 코딩 에이전트마다 전역 지시에 짧은 규칙을 넣을지 묻습니다. 코드를 바꾼 작업은 문서까지 고치고 끝내며, 어디서든 "문서까지 해줘"가 통합니다. 바뀔 파일을 먼저 보여주고 백업하며, 스스로 실행되는 것은 넣지 않습니다.

| 바뀌는 것 | Claude Code | Codex | Antigravity | Cursor |
|---|---|---|---|---|
| 규칙 (기본) | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.gemini/GEMINI.md` | 설정 > Rules에 붙여넣기 |
| Stop 훅 (`--hooks`, 선택) | `~/.claude/settings.json` | `~/.codex/hooks.json` | `~/.gemini/config/hooks.json` | `~/.cursor/hooks.json` |

```bash
python3 ~/.claude/skills/ywiky/scripts/onboarding.py --agents     # 온보딩 뒤 규칙만
python3 ~/.claude/skills/ywiky/scripts/install_agents.py --hooks  # 작업 끝마다 강제까지
python3 ~/.claude/skills/ywiky/scripts/install_agents.py --uninstall
```

훅은 에이전트가 끝내려 할 때 문서 점검을 돌리고, 코드가 문서보다 나중에 바뀌었으면 한 번 되돌립니다. Codex는 처음 한 번 신뢰가 필요합니다(`/hooks`). 수동 설정: [templates/project-docs-rule.md](templates/project-docs-rule.md).

### RAG (에이전트가 위키를 지식 채널로 활용)

- 검색: `search_files(pattern=..., path=<wiki_root>/knowledge)`
- 빠른 매핑: `knowledge-base-map.md` 읽기
- 선택: 주간 크론 — 인박스 검증 → `knowledge/<topic>.md` 통합 → 처리된 파일 보관

## 실행 모드 — 접근 권한으로 고르는 3단계

브랜드가 아니라 에이전트가 실제로 가진 도구에 맞는 단계를 고르세요. 어느 단계도 커넥터를 설치하거나 파일 접근 권한을 주지 않습니다.

| 모드 | 에이전트가 가진 것 | Ywiky 로드 방법 | 결과 |
|------|--------------------|-----------------|------|
| **Mode 1 — 채팅 / 프롬프트 전용** | 셸·로컬 파일 없음 (시스템 프롬프트, 사용자 지침, 메모리, 공유 문서) | [AGENT_PROMPT.md](AGENT_PROMPT.md)를 에이전트 지시문에 붙여넣기 | 복사하거나 에이전트 자체 메모리에 둘 수 있는 구조화된 Markdown 답변 |
| **Mode 2 — URL / 파일 지원** | raw URL을 가져오고 워크스페이스 파일을 읽고 쓸 수 있음. Python/셸 설치는 없음 | raw [AGENT_PROMPT.md](AGENT_PROMPT.md) 또는 [SKILL.md](SKILL.md) URL 로드 | 에이전트 워크스페이스/메모리 폴더에 요약 노트 저장 |
| **Mode 3 — 전체 CLI + 로컬 스크립트** | `curl` + Python이 되는 셸 | 전체 [SKILL.md](SKILL.md) + `scripts/ingest.py` (`--verify`, `--save`, `--notify`, `--alerts`) | `wiki_root/knowledge/inbox/` 아래 노트 + 로컬 알림 큐 |

바로 쓰는 raw 진입 URL:

- `AGENT_PROMPT.md` — Mode 1/2 진입점: https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md
- `SKILL.md` — Mode 2/3 진입점: https://raw.githubusercontent.com/atukunare/Ywiky/main/SKILL.md

## 호환성

**Claude Code, Codex CLI, Cursor, Hermes**(모드 3)에서 검증했고, 프롬프트 전용·URL 접근 에이전트(모드 1–2)도 지원합니다. 멀티 에이전트 실측 결과를 포함한 전체 표: [docs/COMPATIBILITY.ko.md](docs/COMPATIBILITY.ko.md)

## 설정

`~/.config/Ywiky/config.yaml` (`WIKI_AGENT_CONFIG` 환경변수로 오버라이드).

`wiki-knowledge-agent`에서 올라오는 경우: `~/.config/Ywiky/config.yaml`이 없으면 스크립트가 기존 `~/.config/wiki-knowledge-agent/config.yaml`을 자동으로 읽습니다. 원할 때 복사하거나 `python3 scripts/onboarding.py --force`로 다시 설정하면 됩니다.

재설치해도 안전합니다: 설정 파일이 이미 있으면(`WIKI_AGENT_CONFIG`, 레거시 경로 포함) 온보딩은 아무것도 바꾸지 않고 그대로 둡니다. 다시 설정하려면 `--force`를 쓰세요.

전체 레퍼런스: [`templates/config.example.yaml`](templates/config.example.yaml)

```yaml
wiki_root: "~/wiki"
target_language: "ko"
translate: true
project_docs: "all"          # 모든 git 저장소: 코드 변경 뒤 문서 생성·갱신
input:
  sources: ["any"]            # 또는 ["discord", "slack", ...]
  default_channel: "current"
notify:
  tier0: true                 # 항상 켜짐
  webhook: ""                 # 선택
  email: ""                   # 선택
  ntfy_topic: ""              # 선택
alert_on:
  security: true
  account_expiry: true
  project_risk: true
  interest: false
```

## 문서

- [SKILL.md](SKILL.md) — 에이전트용 절차 (에이전트에 로드)
- [AGENT_PROMPT.md](AGENT_PROMPT.md) — 셸·로컬 파일 접근이 없는 에이전트용 5단계 프롬프트 (시스템 프롬프트·사용자 지침·메모리에 붙여넣기)
- [references/ad-detection.md](references/ad-detection.md) — 광고 vs 유용 정보 판별 가이드 (실전 예시)
- [templates/config.example.yaml](templates/config.example.yaml) — 전체 설정 레퍼런스
- [templates/project-hub.md](templates/project-hub.md) · [templates/project-docs-rule.md](templates/project-docs-rule.md) — 프로젝트 허브 템플릿, 문서 규칙, 에이전트별 훅
- [CHANGELOG.md](CHANGELOG.md) — 릴리스 기록
- [README.md](README.md) — English

## 커뮤니티

- 버그 신고 / 기능 요청: [Issues](https://github.com/atukunare/Ywiky/issues)
- 토론: [GitHub Discussions](https://github.com/atukunare/Ywiky/discussions)
- 기여: [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## 연동

- **Agentyr** — 자체 호스팅 컨트롤 타워 [Agentyr](https://github.com/atukunare/agentyr)와 함께 쓰면 여러 에이전트가 같은 위키 메모리를 공유합니다.
- **프로젝트 보고 템플릿**과 **Grok Bot (X) 커뮤니티 템플릿** — [docs/INTEGRATIONS.ko.md](docs/INTEGRATIONS.ko.md)

## 응원하기

같은 링크를 두 번 붙여넣는 수고를 덜어줬다면 ⭐ 하나가 다른 사람이 Ywiky를 찾는 데 큰 힘이 됩니다.

## 라이선스

MIT
