# Capy 실제 실행 기록 (runs)

이 폴더에는 이 저장소에서 **Capy가 실제로 일한** 스레드·PR 기록이 들어갑니다.
Capy 앰배서더의 "Real Capy use" 증빙이자 `docs/measured-results.md` 수치의 원자료입니다.

## 폴더 형식

```text
runs/<YYYY-MM-DD>_<제목>/
├─ prompts.md        # 스레드에 넣은 프롬프트 원문
├─ timeline.md       # 스레드·PR 링크, 시각(KST), 결과 요약
├─ diff.patch        # PR이 바꾼 내용 (또는 PR 링크)
├─ results.json      # 비교 수치 (용어 위반 건수 등)
└─ notes.md          # 콘솔 출력·스크린샷 경로 (스크린샷에 개인정보·키가 없을 때만)
```

## 공시

모든 기록에는 `Disclosure: I'm a Capy Ambassador and get Capy Max free.` 문장을 넣습니다.

## 현재 상태

- `2026-12-26_capy-smoke-ko-rules/` — 킷 적용 상태에서 Capy가 지침을 읽고 README.ko.md 위반 8건을 모두 찾은 **스모크 스레드**(읽기 전용).
  스레드: <https://capy.ai/thread/jam_01MAPZD5SMZR3DR29ZTX654N0H>
- 다음 단계: T1 기준선(킷 없음) → T2 킷 적용 → T3 스킬(`$korean-release-check`) 순서로 스레드를 만들고 결과를 이 폴더에 기록합니다.
