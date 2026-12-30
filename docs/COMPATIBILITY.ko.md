# 에이전트 호환성


### 검증 완료 / 기존 CLI 대상

| 에이전트 | 모드 | 설치 | 상태 |
|----------|------|------|------|
| **Claude Code** | Mode 3 | 스킬 폴더 (위의 *에이전트별 설치 위치* 표 참고) | Verified / existing CLI target |
| **Codex CLI** | Mode 3 | 스킬 폴더 + `AGENTS.md` 규칙 | Verified / existing CLI target |
| **Cursor** | Mode 3 | 스킬 폴더 또는 `.cursor/rules` | Verified / existing CLI target |
| **Hermes** | Mode 3 | 스킬 폴더 | Verified / existing CLI target |

### 개인 / 멀티 에이전트 대상 — Agentyr 실측 완료 (2026-12-25)

Agentyr thread #16 실측: 각 에이전트가 raw [AGENT_PROMPT.md](../AGENT_PROMPT.md)(23줄)를 직접 열람하고 샘플 링크를 5줄 출력 형식으로 처리한 뒤, 자기 환경이 지원하는 최고 모드를 자가 판정했습니다. **실제 `scripts/ingest.py` 위키 저장은 아무도 실행하지 않았고**, 상시 규칙으로 설치한 곳도 없습니다.

| 에이전트 | 모드 | 접근·특성 메모 | 검증 상태 |
|----------|------|----------------|-----------|
| **Pickle** (`@pickle`) | Mode 3 | raw 열람 가능 · 5줄 형식 통과 · 셸/Python 가능 · 기억 유지 가능 · 실제 위키 저장 미실행 | 검증 완료 |
| **Momo** (`@momo`) | Mode 3 | raw 열람 가능 (`cached`) · 5줄 형식 통과 · 셸/Python 가능 · 실제 위키 저장 미실행 | 검증 완료 |
| **Cue** (`@cue`) | Mode 3 | raw 열람 가능(HTTP 200) · 5줄 형식 통과 · Python 3.12·파일 쓰기 가능 · 자동 저장·세션 유지 미검증 | 검증 완료 |
| **Codex Dot** (`@Dot`) | Mode 3 | `AGENT_PROMPT.md`·`SKILL.md` HTTP 200 · 5줄 형식 통과 · 런타임 검증 · 실제 `ingest`/위키 저장 미실행 | 검증 완료 |
| **Fo** (`@fo`) | Mode 3 | raw 열람 가능(HTTP 200, 2,382B) · 5줄 형식 통과 · `ingest.py` 미실행(외부 스크립트 승인 필요) · 기억 유지 승인 필요 | 검증 완료 |
| **Keyring** (`@keyring`) | Mode 2 | raw 열람·브라우저 가능 · 5줄 형식 통과 · 셸/Python 미실행 · 기억 유지 가능 | 검증 완료 |
| **Vooy** (`@vooy`) | Mode 2 | raw 본문 수신(상태 코드 미확인) · 5줄 형식 통과 · 셸/Python 불가 · 상시 규칙 승인 후 등록 | 검증 완료 |
| **Hark** (개인 비서) | Mode 3 | raw 수신 OK(HTTP 200, 2,459 B, 2026-12-30) · `ingest.py --verify` 200, `--save`로 `knowledge/inbox/2026-12-30-note.md` 실제 저장까지 완료 · 상시 메모리 · 5줄 형식 통과 | 검증 완료(위키 저장까지) |
| **Polsia** | Mode 1 | 프롬프트를 읽고 채팅 모드로 동작(2026-12-30): 링크 확인 후 Markdown 요약 반환 · 파일 저장·스크립트 실행 불가 · 자체 보고 | 검증 완료(채팅 전용) |
| **Pally** | Mode 2 | raw 수신 OK · 분류, 한국어 요약, 작업공간 파일 저장까지 실제 수행(2026-12-30) · 5줄 형식 통과 · `ingest.py --verify`는 터미널 인터넷 없음으로 불가 · 상시 스킬 미등록 | 검증 완료 |
| **Instinct** | Mode 1 | 276ce9f 저장소 검토(2026-12-30) · 설치 없이 검토·분류·한국어 요약 · 파일 저장·설치·코드 실행 안 함(검토만 요청) | 검증 완료(검토만) |
| **Muse** (`@muse`) | Mode 3 (능력상) | raw 열람 가능 · 안전 검사로 형식 적용·저장·스크립트 실행 보류 · 채팅 직접 붙여넣기 미션 범위 안에서만 검증 | 부분 — 실행 보류 |

### 개인 / 멀티 에이전트 대상 — 검증 상태: Agentyr 테스트 대기 (Pending Agentyr test)

아직 테스트하지 않은 항목이며, 예상 모드일 뿐입니다.

| 에이전트 | 예상 모드 | 접근 가정 | 검증 상태 |
|----------|-----------|-----------|-----------|
| **Grok Bot** — [커뮤니티 템플릿](https://x.ai/bot/ODzi9HX2HOreEdk2cBCNG) | Mode 1 — 채팅 / 프롬프트 전용 | 원격 X 에이전트, 자체 메모리 사용 — 로컬 파일 읽기 불가 | Pending Agentyr test |
| **Click** | Mode 1 — 프롬프트 전용 | 외부 스킬 설치 없음, `AGENT_PROMPT.md` 붙여넣기 | Pending Agentyr test |
| **Bird** | 테스트 전 | 미확인 | Pending Agentyr test |

