# Capy 한국어 저장소 킷 (capy-korean-repo-kit)

> **Disclosure: I'm a Capy Ambassador and get Capy Max free.**
> 이 저장소는 개인 커뮤니티 프로젝트이며 Capy(회사)의 공식 문서가 아니다. 글쓴이의 의견이다.

한국어 프로젝트에서 **Capy가 매번 같은 말투·같은 규칙으로 일하게** 만드는 재사용 킷입니다.
루트 `AGENTS.md` + `.capy/rules/*.mdc` + `.agents/skills/<name>/SKILL.md` 세 겹으로 지침을 나누고,
같은 저장소에서 Capy가 실제로 연 스레드·PR 기록(`runs/`)을 함께 둡니다.

- 한 줄 요약: **복사해서 쓰는 한국어 저장소용 지침 3종 + 검증 스크립트 + 실제 Capy 실행 기록**
- 라이선스: MIT
- 검증: `python3 scripts/validate_kit.py .` (오류 0), `python3 -m unittest discover -s tests` (전체 통과)

## 왜 이 킷인가

| 문제 | 이 킷이 하는 일 |
| --- | --- |
| Capy가 README·PR·오류 문구를 번역투("유저", "리포지토리", "~해주세요")로 쓴다 | `.capy/rules/korean-copy.mdc`가 문서·코드의 한국어 문구를 용어집 기준으로 묶는다 |
| 비밀값·한국 개인정보(주민등록번호·휴대전화·계좌번호)가 문서·테스트에 섞여 들어간다 | `.capy/rules/secrets-pii.mdc` + `validate_kit.py` 스캔 |
| PR 제목·본문이 매번 다르다 | `.capy/rules/pr-style.mdc`(`alwaysApply: true`)가 템플릿을 고정 |
| 큰 절차(릴리스 전 점검·문서 동기화·PR 요약)를 루트 지침에 다 넣으면 컨텍스트가 무거워진다 | `.agents/skills/`에 두고 필요할 때만 `$korean-release-check` 등으로 호출 |
| SKILL.md 앞머리가 빠지면 Capy가 조용히 스킵한다 | `scripts/validate_kit.py`가 `name`·`description`·`globs`/`alwaysApply` 누락을 잡는다 |

## 빠른 시작 (복사 3줄)

이 저장소의 지침 파일을 내 저장소 루트에 그대로 복사합니다.

```bash
git clone https://github.com/lsszz210/capy-korean-repo-kit.git /tmp/capy-kit
cp /tmp/capy-kit/AGENTS.md /tmp/capy-kit/.capy /tmp/capy-kit/.agents /tmp/capy-kit/docs /tmp/capy-kit/scripts -r "$MY_REPO"/
cd "$MY_REPO" && python3 scripts/validate_kit.py .
```

그다음 Capy에서 이 저장소를 연 스레드를 시작하고 이렇게 요청합니다.

```
$korean-release-check 로 릴리스 전 점검해줘
```

또는 규칙만 먼저 확인하려면:

```
이 저장소의 .capy/rules 와 .agents/skills 를 읽고, 내 README.ko.md 에서 korean-copy 규칙 위반을 찾아줘.
```

## 무엇이 들어 있나 (3층 지침 구조)

Capy는 지침을 세 군데에서 읽습니다([docs.capy.ai/instructions](https://docs.capy.ai/instructions)).

| 층 | 파일 | 언제 로드되나 | 이 킷의 내용 |
| --- | --- | --- | --- |
| 루트 지침 | `AGENTS.md` | 스레드 시작 때 | 언어 규칙, 비밀·개인정보 금지, 커밋/PR 규칙, 테스트, 문서 동기화 |
| 글롭 규칙 | `.capy/rules/*.mdc` | `alwaysApply: true`면 시작 때, `globs`면 첫 일치 파일을 만질 때 | `korean-copy.mdc`(문서·코드 문구), `secrets-pii.mdc`(비밀·개인정보), `pr-style.mdc`(PR, 항상 적용) |
| 스킬 | `.agents/skills/<name>/SKILL.md` | 이름과 설명만 먼저 보이고, 필요할 때 본문 로드 | `korean-release-check`, `korean-docs-sync`, `korean-pr-summary` |

```text
capy-korean-repo-kit/
├─ AGENTS.md                     # 루트 지침 (항상)
├─ .capy/rules/
│   ├─ korean-copy.mdc           # globs: **/*.md, **/*.{ts,tsx,js,jsx,py}
│   ├─ secrets-pii.mdc           # globs: **/*
│   └─ pr-style.mdc              # alwaysApply: true
├─ .agents/skills/
│   ├─ korean-release-check/SKILL.md
│   ├─ korean-docs-sync/SKILL.md
│   └─ korean-pr-summary/SKILL.md
├─ examples/sample-python-app/   # 실험용 예제 (위반 문장 포함 → T1/T2 비교 대상)
├─ runs/                         # Capy 실제 스레드·PR 기록 (아래 '실측' 참고)
├─ docs/
│   ├─ how-capy-loads-rules.md
│   ├─ measured-results.md
│   ├─ disclosure.md
│   ├─ known-limits.md
│   └─ quality/01-security.md
├─ scripts/validate_kit.py
├─ tests/test_validate_kit.py
└─ .github/workflows/ci.yml      # permissions: contents: read
```

## 검증

```bash
make check      # validate + test
make validate   # python3 scripts/validate_kit.py .
make test       # python3 -m unittest discover -s tests -v

# 용어집 검사: "쓰지 않음" 표현이 나오면 warning 으로 보고 (종료 코드 0)
python3 scripts/validate_kit.py --glossary examples/sample-python-app/docs/glossary.md examples/sample-python-app
```

`validate_kit.py`가 확인하는 것:

- `AGENTS.md` 존재·길이(컨텍스트 예산)
- `.capy/rules/*.mdc`의 앞머리에 `alwaysApply: true` 또는 `globs`가 있는지
- `.agents/skills/*/SKILL.md`의 `name`(폴더 이름과 같고 소문자·하이픈), `description`(있고 "Use when"으로 시작)
- 모든 텍스트 파일에서 API 키·토큰·개인키·주민등록번호·휴대전화번호·사업자등록번호·이메일 모양 문자열 스캔

## 실측 결과

Capy에서의 전/후 비교 스레드(T1 기준선 → T2 킷 적용 → T3 스킬 호출)는 `runs/`에 기록하고
`docs/measured-results.md`에 표로 정리합니다. 실측 전에는 숫자를 적지 않습니다.

## 무엇이 아닌 것

- Capy 공식 제품·공식 문서가 아닙니다. `docs.capy.ai`의 동작 설명을 인용했을 뿐입니다.
- 완성된 번역기·맞춤법 검사기가 아닙니다. 규칙은 "무엇을 피할지"를 적은 짧은 지침입니다.
- 비밀값 탐지의 정확도를 보장하지 않습니다. 커밋 전 사람의 눈과 별도 비밀 스캔 도구를 함께 쓰세요.

## 라이선스

MIT © 2026 Sangseon Lee (Human API Lab)
