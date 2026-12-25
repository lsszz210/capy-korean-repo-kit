---
name: korean-pr-summary
description: Use when asked to write a Korean pull request summary, review summary, or release notes from a diff or commit range. Produces the three-section Korean template (무엇을, 왜, 확인) and notes what it could not verify.
---

# Korean PR summary (한국어 PR 요약·릴리스 노트)

변경 내용(diff, 커밋 목록)을 `pr-style.mdc` 템플릿의 한국어 PR 본문으로 바꾼다.

## 절차

1. 범위를 정한다: 아직 커밋하지 않았으면 `git diff --stat`와 `git diff`, 커밋했으면 `git log --oneline <base>..HEAD`와 `git diff <base>..HEAD`.
2. 바뀐 파일을 기능·문서·테스트·설정으로 묶는다. 파일 이름을 나열하지 말고 "무엇이 달라졌는지"를 쓴다.
3. 제목: `type(scope): 한국어 요약` — 50자 이내, 마침표 없음.
4. 본문: `## 무엇을`, `## 왜`, `## 확인` 세 절을 순서대로. 확인 절에는 실제로 돌린 검사 명령과 결과만 적는다. 돌리지 않은 검사는 "돌리지 않음"이라고 적는다.
5. `pr-style.mdc`의 금지 표현(과장, "완벽", "무조건")이 없는지 본다.
6. 이슈 번호를 알면 `Refs #번호`로 적는다. 모르면 지어내지 않는다.
7. 릴리스 노트를 요청받으면 `CHANGELOG.md` 맨 위에 `## [버전] - YYYY-MM-DD` 절로 같은 내용을 정리한다.

## 출력

```markdown
type(scope): 한국어 요약

## 무엇을
- ...

## 왜
- ... Refs #12

## 확인
- make check 통과
- 돌리지 않음: 실제 배포
```

규칙: diff에 없는 내용을 쓰지 않는다. 추정은 "(추정)"을 붙인다.
