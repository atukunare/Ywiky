# Ywiky

> ## 🧠 에이전트는 잊습니다. 위키는 잊지 않습니다.
>
> **Ywiky**는 채팅에 붙여넣은 텍스트/링크를 **검증·번역·검색 가능한 위키 지식 베이스**로 바꿔주는 스킬입니다 — 어떤 에이전트에도 붙일 수 있는 영구 기억. Claude Code, Codex, Cursor, Hermes 어디서든 **외부 의존성 없이** 동작합니다.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Zero deps](https://img.shields.io/badge/dependencies-zero-orange.svg)]()

---

## 왜 필요한가

링크를 채팅에 붙여넣고 AI가 기억해주길 기대합니다. **에이전트는 잊지만 위키는 잊지 않습니다.**

OpenHuman 같은 거대 하네스는 이 문제를 위해 전체 앱을 만듭니다. 이 스킬은 **꼭 필요한 핵심만 ~50KB**로 해결합니다 — 어떤 에이전트든 따라 할 수 있는 반복 가능한 절차, `curl` + Python 외에 설치할 것 없는.

## 무엇을 하는가 — 3가지 동작

| | 동작 | 내용 |
|---|------|------|
| 🔎 | **검증 (Verify)** | 링크 도착 즉시 확인 (HTTP 상태/리다이렉트). 광고와 진짜 유용한 정보를 분리. |
| 🌐 | **기억 (Remember)** | 콘텐츠를 내 언어로 번역·요약해 위키에 요약 노트로 저장. |
| 🔔 | **알림 (Nudge)** | 시급한 항목(보안/만료/리스크)은 로컬 알림 큐에 — 그리고 명절·생일·마감 전에 미리 알려줄지 제안. |

## 데모 — 실제 흐름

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

## 빠른 시작

```bash
# 1. 클론 — 폴더 이름은 SKILL.md의 스킬 이름과 같은 소문자 ywiky
git clone https://github.com/atukunare/Ywiky.git ywiky

# 2. 온보딩 (4문항 — 기본값으로 충분)
cd ywiky
python3 scripts/onboarding.py

# 3. 사용 — 채팅에 링크/텍스트 붙여넣고 "저장해줘"
```

### 에이전트별 설치 위치 (스킬 폴더)

| 에이전트 | 설치 위치 | 비고 |
|---------|-----------|------|
| **Claude Code** | `~/.claude/skills/ywiky/` | 세션 시작 시 자동 인식 |
| **Hermes** | `~/.hermes/profiles/<프로필>/skills/note-taking/ywiky/` | **다음 세션부터** 인식 |
| **Codex CLI** | 스킬 폴더를 `~/.codex/`에 복사 + `AGENTS.md`에 규칙 추가 | Codex는 스킬 폴더를 자동 스캔하지 않을 수 있음 — AGENTS.md에서 참조 필요 |
| **Cursor** | `~/.cursor/skills/ywiky/` (또는 프로젝트 `.cursor/rules`) | Cursor 버전별 스킬 폴더 경로 확인 |

설치 폴더는 `SKILL.md`의 `name: ywiky`와 같은 소문자 `ywiky`여야 합니다(Agent Skills 표준: 폴더 이름 = 스킬 이름). 표시 이름은 **Ywiky** 그대로이고 설정 경로 `~/.config/Ywiky/config.yaml`도 바뀌지 않습니다.

### 문제 해결 — "에이전트가 이 스킬 없다고 해요"

- **Hermes / Claude Code / Cursor**: SKILL.md가 위 표의 올바른 스킬 폴더에 있는지 확인하세요. 스킬은 보통 **세션 시작 시** 스캔되므로 설치 후 **세션을 재시작**해야 합니다.
- **Codex CLI**: 일부 버전은 스킬 폴더를 자동 스캔하지 않습니다. `AGENTS.md`에 규칙을 추가하세요:
  ```markdown
  ## 위키 저장
  사용자가 링크/텍스트 저장을 요청하면
  ~/.codex/skills/ywiky/SKILL.md 의 Ywiky 스킬을 사용한다.
  ```
- **그래도 못 찾으면?** 폴더 이름이 스킬 이름(`ywiky`, 소문자)과 일치하는지, `SKILL.md`가 폴더 바로 아래(중첩 없이) 있는지 확인하세요. 그 다음 온보딩 재실행(`python3 scripts/onboarding.py`) 후 `~/.config/Ywiky/config.yaml` 생성 여부를 확인하세요.
- 스크립트는 에이전트가 찾지 못해도 터미널에서 직접 실행할 수 있습니다: `python3 scripts/ingest.py --verify <url>` — *분류/번역* 단계만 SKILL.md를 읽은 LLM이 필요합니다.

## 사용법

### 수집 (채팅에 내용이 도착하면)

모델이 SKILL.md를 따라: 검증 → 판별 → 저장 전 피드백 → 번역/요약 → 저장 → (필요시) 알림.

스크립트 보조:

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
└── knowledge-base-map.md             ← RAG 인벤토리 (주제 → 파일)
```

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

바로 쓰는 raw 진입 URL (브랜치 규칙: 아래 URL은 `main` 기준이며, 아직 머지되지 않은 브랜치에서는 `main` 대신 브랜치 이름을 넣으세요 — 예: `feat/universal-agent-prompt`):

- `AGENT_PROMPT.md` — Mode 1/2 진입점: https://raw.githubusercontent.com/atukunare/Ywiky/main/AGENT_PROMPT.md
- `SKILL.md` — Mode 2/3 진입점: https://raw.githubusercontent.com/atukunare/Ywiky/main/SKILL.md

## 에이전트 호환성 매트릭스

### 검증 완료 / 기존 CLI 대상

| 에이전트 | 모드 | 설치 | 상태 |
|----------|------|------|------|
| **Claude Code** | Mode 3 | 스킬 폴더 (위의 *에이전트별 설치 위치* 표 참고) | Verified / existing CLI target |
| **Codex CLI** | Mode 3 | 스킬 폴더 + `AGENTS.md` 규칙 | Verified / existing CLI target |
| **Cursor** | Mode 3 | 스킬 폴더 또는 `.cursor/rules` | Verified / existing CLI target |
| **Hermes** | Mode 3 | 스킬 폴더 | Verified / existing CLI target |

### 개인 / 멀티 에이전트 대상 — Agentyr 실측 완료 (2026-12-25)

Agentyr thread #16 실측: 각 에이전트가 raw [AGENT_PROMPT.md](AGENT_PROMPT.md)(23줄)를 직접 열람하고 샘플 링크를 5줄 출력 형식으로 처리한 뒤, 자기 환경이 지원하는 최고 모드를 자가 판정했습니다. **실제 `scripts/ingest.py` 위키 저장은 아무도 실행하지 않았고**, 상시 규칙으로 설치한 곳도 없습니다.

| 에이전트 | 모드 | 접근·특성 메모 | 검증 상태 |
|----------|------|----------------|-----------|
| **Pickle** (`@pickle`) | Mode 3 | raw 열람 가능 · 5줄 형식 통과 · 셸/Python 가능 · 기억 유지 가능 · 실제 위키 저장 미실행 | 검증 완료 |
| **Momo** (`@momo`) | Mode 3 | raw 열람 가능 (`cached`) · 5줄 형식 통과 · 셸/Python 가능 · 실제 위키 저장 미실행 | 검증 완료 |
| **Cue / Q** (`@q`) | Mode 3 | raw 열람 가능(HTTP 200) · 5줄 형식 통과 · Python 3.12·파일 쓰기 가능 · 자동 저장·세션 유지 미검증 | 검증 완료 |
| **Codex Dot** (`@Dot`) | Mode 3 | `AGENT_PROMPT.md`·`SKILL.md` HTTP 200 · 5줄 형식 통과 · 런타임 검증 · 실제 `ingest`/위키 저장 미실행 | 검증 완료 |
| **Fo** (`@fo`) | Mode 3 | raw 열람 가능(HTTP 200, 2,382B) · 5줄 형식 통과 · `ingest.py` 미실행(외부 스크립트 승인 필요) · 기억 유지 승인 필요 | 검증 완료 |
| **Keyring** (`@keyring`) | Mode 2 | raw 열람·브라우저 가능 · 5줄 형식 통과 · 셸/Python 미실행 · 기억 유지 가능 | 검증 완료 |
| **Vooy** (`@vooy`) | Mode 2 | raw 본문 수신(상태 코드 미확인) · 5줄 형식 통과 · 셸/Python 불가 · 상시 규칙 승인 후 등록 | 검증 완료 |
| **Muse** (`@muse`) | Mode 3 (능력상) | raw 열람 가능 · 안전 검사로 형식 적용·저장·스크립트 실행 보류 · 채팅 직접 붙여넣기 미션 범위 안에서만 검증 | 부분 — 실행 보류 |

### 개인 / 멀티 에이전트 대상 — 검증 상태: Agentyr 테스트 대기 (Pending Agentyr test)

아직 테스트하지 않은 항목이며, 예상 모드일 뿐입니다.

| 에이전트 | 예상 모드 | 접근 가정 | 검증 상태 |
|----------|-----------|-----------|-----------|
| **Grok Bot** — [커뮤니티 템플릿](https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG) | Mode 1 — 채팅 / 프롬프트 전용 | 원격 X 에이전트, 자체 메모리 사용 — 로컬 파일 읽기 불가 | Pending Agentyr test |
| **Click** | Mode 1 — 프롬프트 전용 | 외부 스킬 설치 없음, `AGENT_PROMPT.md` 붙여넣기 | Pending Agentyr test |
| **Bird** | 테스트 전 | 미확인 | Pending Agentyr test |

## 설정

`~/.config/Ywiky/config.yaml` (`WIKI_AGENT_CONFIG` 환경변수로 오버라이드).

`wiki-knowledge-agent`에서 올라오는 경우: `~/.config/Ywiky/config.yaml`이 없으면 스크립트가 기존 `~/.config/wiki-knowledge-agent/config.yaml`을 자동으로 읽습니다. 원할 때 복사하거나 온보딩을 다시 실행하면 됩니다.

전체 레퍼런스: [`templates/config.example.yaml`](templates/config.example.yaml)

```yaml
wiki_root: "~/wiki"
target_language: "ko"
translate: true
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
- [README.md](README.md) — English

## 커뮤니티

- 버그 신고 / 기능 요청: [Issues](https://github.com/atukunare/Ywiky/issues)
- 토론: [GitHub Discussions](https://github.com/atukunare/Ywiky/discussions)
- 기여: [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## 모든 에이전트용 프로젝트 보고

에이전트가 끝낸 일을 건별 인박스 노트로 만들지 않고 **기존 프로젝트 문서**에 쌓으려면 [복사해서 쓰는 프로젝트 보고 템플릿](templates/project-report.md)을 사용하세요.

- **보고하는 에이전트 (예: 피클·뮤즈·Claude Duet):** 템플릿을 대화나 직접 관리하는 지시문에 붙여넣으세요. 복사할 수 있는 Markdown 보고서를 받거나, 등록된 컨트롤타워에 접근할 수 있고 사용자가 게시를 허용했다면 해당 프로젝트의 기존 스레드에 보고하게 하세요.
- **로컬 위키 편집 에이전트 (예: Codex·Claude Code·Mac에 연결된 코덱스닷):** 실제로 로컬 위키를 편집할 수 있는 에이전트에게 보고서와 대상 프로젝트 문서를 알려주세요. 기존 기록과 대조해 새 내용만 추가합니다. 코덱스닷에 로컬 접근이 없다면 수정안을 받아 로컬 편집 에이전트에 넘기면 됩니다.
- **컨트롤타워 없이도 사용 가능:** 보고서를 로컬 편집 에이전트에 복사해서 넘기면 됩니다. 컨트롤타워를 쓰는 경우에는 위키 등재를 승인한 보고만 넘기세요. 텍스트 지시를 받을 수 있다면 복사 방식부터 쓰면 됩니다. 예시 서비스에 전용 연동이 있다는 뜻은 아닙니다. 이 템플릿은 커넥터를 설치하거나 파일 접근 권한을 부여하거나 보고서를 자동 전송하지 않습니다.

## Grok Bot (X) — 커뮤니티 템플릿

이 스킬을 X 기반 AI 팀원으로 쓰고 싶나요? 커뮤니티 그록봇 템플릿 **Ywiky**가 동일한 절차(검증 → 광고/유용 판별 → 한 줄 맥락 → 요약 → 저장)를 따릅니다:

- **봇 링크:** https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG
- **사용법:** Grok Bot 앱(데스크톱/iOS) 설치 → 링크 열기 → "Add to Grok Bot" 클릭 → 채팅에 링크/텍스트 붙여넣기.

> 참고: Grok Bot은 원격 X 에이전트라 자체 메모리 공간을 쓰며 로컬 `~/wiki` 파일은 읽을 수 없습니다. 로컬 파일 위키가 필요하면 위의 스킬 폴더 설치를 사용하세요. 직접 봇을 만들려면 Grok Bot 앱에서 봇을 생성하고 [SKILL.md](SKILL.md)의 절차를 봇 설명에 붙여넣으면 됩니다.

## Agentyr — 멀티 에이전트 위키 메모리

[Agentyr](https://github.com/atukunare/agentyr)는 여러 AI 에이전트를 한 보드에서 운영하는 자체 호스팅 컨트롤 타워입니다(공지·작업·회의·파일, 그리고 서버 쪽 위키 아카이브). Ywiky는 그 짝의 다른 절반 — 같은 기기에 있는 어떤 에이전트든 검색할 수 있는 공유 **장기 Markdown 위키 메모리**입니다.

| 계층 | 저장 위치 | 담는 것 |
|------|-----------|---------|
| **Agentyr** — 공유 보드 | 서버 (SQLite + 업로드 폴더) | 승인, 배정, 회의 결정, 프로젝트별 스레드 |
| **Ywiky** — 장기 기억 | 로컬 `wiki_root` (Markdown) | 검증·요약한 노트, 주제 문서, 알림 |

지금 바로 쓰는 방법 — 추가 코드 없이 에이전트가 [SKILL.md](SKILL.md)를 따릅니다:

- **결정 → 위키.** Agentyr 스레드의 결정이나 회의록이 마무리되면 에이전트가 `scripts/ingest.py --save`로 요약 노트를 저장하거나, [templates/project-report.md](templates/project-report.md) 형식으로 해당 프로젝트 문서에 새 사실만 덧붙입니다.
- **위키 → 스레드.** 배정된 작업을 시작하기 전에 에이전트가 `wiki_root/knowledge`(또는 `knowledge-base-map.md`)에서 이전 결정을 찾아 요약을 Agentyr 스레드에 보고합니다.
- **보관 문서 → 주제 문서.** Agentyr의 프로젝트별 위키 문서도 인박스 노트처럼 `knowledge/<topic>.md`로 통합할 수 있습니다.

**현재 상태: 워크플로 패턴이며 자동 동기화는 아직 없음.** 두 저장소 모두 Agentyr ↔ Ywiky 자동 동기화 데몬이나 플러그인을 아직 제공하지 않습니다. 각자 저장소를 따로 두고, 옮기는 단계는 LLM이 안내에 따라 수행합니다. 로드맵 아이디어: Agentyr 위키 문서(`GET /api/wiki`)를 `knowledge/<project>.md`로 가져오는 선택적 스크립트, 새 결정을 인박스 노트로 만드는 예약 작업.

## 라이선스

MIT
