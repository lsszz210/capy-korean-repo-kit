---
name: korean-docs-sync
description: Use when README.ko.md or README.md changed, or when asked to sync Korean and English documentation or find broken links. Compares section structure and link targets, then lists what is missing on either side.
---

# Korean docs sync (한국어·영문 문서 동기화)

`README.ko.md`(한국어)와 `README.md`(영문)가 같은 내용을 말하는지 본다. 한쪽만 고친 상태로 커밋하지 않게 한다.

## 절차

1. 두 파일의 제목(heading) 목록을 위에서부터 비교한다. 절 개수와 순서가 같은지 확인한다.
2. 각 절의 목록 항목 수와 링크(`[...](...)`) 목록이 같은지 본다. 한쪽에만 있는 링크는 어느 쪽이 기준인지 적는다.
3. 상대 링크가 가리키는 파일·앵커가 있는지 확인한다. 깨진 링크는 `파일 → 링크 → 이유` 형식으로 적는다.
4. 숫자·버전·라이선스·명령 같은 사실 값이 양쪽에서 같은지 확인한다.
5. 어긋난 곳은 `docs-sync` 표로 정리하고, 사용자가 고쳐 달라고 하면 양쪽에 같은 커밋으로 반영한다.

## 출력

```markdown
## 문서 동기화 결과 — 일치 / 어긋남 N곳
| 절 | 한국어 | 영문 | 할 일 |
| --- | --- | --- | --- |
| Quick start | 있음 | 있음 | 링크 1개 영문 누락 |
```

규칙: 한쪽 문서에만 있는 내용은 지우기 전에 어느 쪽이 원본인지 사용자에게 묻는다.
