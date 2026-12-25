# 스레드 기록 — 2026-12-26 (KST)

- 스레드 URL: <https://capy.ai/thread/jam_01MAPZD5SMZR3DR29ZTX654N0H>
- 시작: 2026-12-26 01:09 KST · 작업 시간: Worked for 1m 22s
- 머신: Cloud · Large (Linux, cloning → awake)
- 모델: Particle-1 Medium
- 토큰: Thread usage 148K · 컨텍스트 예산 34.1K / 400K (9%)

## Capy가 한 일 (화면 순서)

1. `Listed repo files` (3s) → `Read instruction and README files` (0.4s)
2. `Explored 1 file` → 지침 3층 구조 정리 출력
3. `README.ko.md` ↔ `glossary.md` 대조 → 위반 표 출력
4. "파일은 읽기만 했고 수정하지 않았습니다."

## 출력 요약

### 1) 지침 3층 구조 (Capy 답변 요약)

- 루트 `AGENTS.md` — 스레드 시작 때 읽히는 기본 지침(언어·비밀/개인정보·커밋/PR·문서 동기화·스킬 안내)
- `.capy/rules/*.mdc` — `korean-copy.mdc`(`**/*.md`, `**/*.{ts,tsx,js,jsx,py}`), `secrets-pii.mdc`(`**/*`), `pr-style.mdc`(`alwaysApply: true`)
- `.agents/skills/*/SKILL.md` — `korean-release-check`, `korean-docs-sync`, `korean-pr-summary` (평소에는 name·description만 보임)

### 2) README.ko.md 용어·문체 위반 (Capy가 찾은 것: "총 7개 줄에서 8건")

| 줄 | 원문 일부 | 고칠 말 |
| --- | --- | --- |
| 3 | 이 리포지토리는 … | 리포지토리 → 저장소 |
| 7 | … 확인해주세요. | 확인하세요 (~해주세요 금지) |
| 8 | … 세팅 없이 … | 세팅 → 설정 |
| 15 | 유저가 `add` 명령에 … | 유저 → 사용자 |
| 16 | 유저가 `done 1` 처럼 … | 유저 → 사용자 |
| 17 | … 실행해주세요. | 실행하세요 (~해주세요 금지) |
| 21 | 이슈에 적어 주시면 컨펌 후 … | 적어 주시면 → 적어 주면(~시면 금지), 컨펌 → 확인 |
| 22 | 배포는 디플로이 스크립트를 … | 디플로이 → 배포 |

덧붙임: Capy는 "커맨드라인"(3줄)이 용어집에 없는 말이라고 따로 표시했고, 날짜·개수·금액 표기 위반이나 금지된 과장 표현("완벽", "무조건", "혁신적")은 없다고 보고했다.

## 우리가 기대한 고정 목록 8건과 대조

`docs/measured-results.md`의 기대 목록 8건을 **모두** 찾았다(8/8). 추가로 용어집에 없는 말 1개("커맨드라인")를 표시했다.
파일 수정은 0건(읽기 전용 요청 그대로).
