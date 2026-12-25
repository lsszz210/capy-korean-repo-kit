---
name: korean-release-check
description: Use when asked to run a pre-release check, cut a release, or tag a version in a Korean project. Checks secrets, Korean personal data, license, CHANGELOG, and Korean/English docs sync, then reports PASS, HOLD, or BLOCK without printing any secret value.
---

# Korean release check (릴리스 전 점검)

한국어 프로젝트를 태그하거나 배포하기 전에 이 순서로 확인한다. 결과는 **PASS / HOLD / BLOCK** 하나로 끝낸다.

## 규칙

- 로컬 파일만 읽는다. 네트워크로 무엇도 보내지 않는다.
- 비밀값·개인정보를 찾아도 **원문을 인쇄하지 않는다**. 위치와 마스킹된 일부(`010-****-5678`)만 쓴다.
- 실제로 보지 않은 파일을 "확인함"이라고 하지 않는다. 읽지 못한 파일은 "확인 못 함"에 적는다.
- 프로젝트 파일을 고치지 않는다. 이 점검은 읽기만 한다.

## 절차

1. `AGENTS.md`와 `.capy/rules/secrets-pii.mdc`를 읽어 이 저장소의 금지 목록을 확인한다.
2. 작업 트리 상태를 본다: `git status --short`, `git diff --stat`. 커밋 안 된 변경이 있으면 "커밋되지 않은 변경 있음"으로 기록한다(그 자체로 막지는 않는다).
3. 검사 도구가 있으면 실행한다: `python3 scripts/validate_kit.py .` (오류 0이어야 한다).
4. 비밀·개인정보 스캔: `git ls-files`의 텍스트 파일에서 아래 모양을 찾는다.
   - API 키·토큰: `sk-`, `ghp_`, `github_pat_`, `AKIA`, `xoxb-` 뒤에 긴 무작위 문자열
   - 개인키 머리말: `BEGIN ... PRIVATE KEY`
   - 주민등록번호 꼴(생년월일 6자리-7자리), 휴대전화번호 꼴(01로 시작하는 10~11자리), 사업자등록번호 꼴, 이메일 주소
   - 히트가 나오면 파일:줄과 마스킹 값만 적는다. 테스트의 합성 예시가 맞으면 그 파일의 "합성 예시" 주석을 근거로 예외 처리한다.
5. 라이선스 파일(`LICENSE`)이 있고 배포 라이선스와 일치하는지 확인한다. 라이선스가 없으면 BLOCK.
6. `CHANGELOG.md`의 맨 위 항목에 이번 버전과 날짜(`YYYY-MM-DD`)가 있는지 본다. 없으면 HOLD.
7. `README.ko.md`와 `README.md`의 절 구성·링크 목록이 같은지 본다. 어긋나면 HOLD(`$korean-docs-sync` 실행을 제안).
8. 테스트 명령(`make check` 또는 저장소 지침에 적힌 명령)을 실행하고 결과를 그대로 적는다. 실패하면 BLOCK.

## 판정

- **BLOCK**: 비밀값·개인정보 히트, 라이선스 없음, 테스트 실패
- **HOLD**: CHANGELOG 항목 없음, 문서 동기화 어긋남, 커밋 안 된 변경 있음
- **PASS**: 위 항목 모두 통과

## 보고 형식

```markdown
## 릴리스 전 점검 — <판정>
- 비밀·개인정보: 히트 0 / 히트 N (파일:줄, 마스킹 값만)
- 라이선스: LICENSE 확인
- CHANGELOG: vX.Y.Z (YYYY-MM-DD) 항목 있음
- 문서 동기화: README.ko.md ↔ README.md 절 목록 일치
- 테스트: make check 통과
- 확인 못 함: <없음 또는 파일 목록>
```
