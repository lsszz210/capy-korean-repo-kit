# Capy는 지침을 어떻게 읽는가

이 문서는 Capy 공식 문서에서 확인한 동작을 옮긴 것이며, 이 킷의 파일 배치가 그 동작에 맞는지 보이기 위한 것이다.

- 출처: <https://docs.capy.ai/instructions> (2026-12-26 확인)
- 출처: <https://docs.capy.ai/skills> (2026-12-26 확인)

## 1. 세 가지 지침 원천 (instructions 문서)

| 원천 | 파일 | 언제 로드되나 |
| --- | --- | --- |
| 루트 지침 | `AGENTS.md` (없으면 `CLAUDE.md`) | 스레드 시작 때 |
| 중첩 지침 | 하위 디렉터리의 `AGENTS.md` | 그 디렉터리 아래 파일을 처음 만질 때 |
| 글롭 규칙 | `.capy/rules/*.{md,mdc}`, `.cursor/rules/*.{md,mdc}` | `alwaysApply: true`면 스레드 시작 때, 아니면 첫 일치 파일을 만질 때 |

문서에 적힌 그대로:

> Every agent reads the repo root's `AGENTS.md`, falling back to `CLAUDE.md` when no `AGENTS.md` exists. Per-agent instruction files (`.capy/BUILD.md`, `.capy/CAPTAIN.md`, `.capy/REVIEW.md`) are deprecated and no longer read.

> A rule needs `alwaysApply: true` or at least one `globs` pattern to be injected.

> **Deeper wins.** When instructions conflict, a more deeply nested `AGENTS.md` takes precedence over shallower ones (and nested files add to, not replace, the root file).

> Discovery follows git: only tracked files are found, so anything gitignored never enters context.

## 2. 스킬 (skills 문서)

> Put a repository skill in `.agents/skills/<name>/` or `.claude/skills/<name>/` at the repository root. Capy prefers `.agents/skills/`.

> A repository skill needs both fields, or Capy skips it without an error.

> Before Capy opens the file, it sees only the name and the description.

> Capy doesn't read skills from other folders, such as `.capy/`, `.cursor/`, or `.devin/`, or from a skills folder below the repository root.

> Capy reads repository skills from the branch the thread starts from.

## 3. 이 킷이 그 규칙에 맞춘 방법

| Capy 동작 | 이 킷의 선택 |
| --- | --- |
| 루트 `AGENTS.md`는 스레드마다 매번 로드된다 | 60줄 안쪽의 짧은 규칙만 둔다. 긴 절차는 스킬로 내린다 |
| `globs` 규칙은 첫 일치 파일을 만질 때 로드 | `korean-copy.mdc`는 `**/*.md`, `**/*.{ts,tsx,js,jsx,py}`에만 건다 |
| `alwaysApply: true`는 매 스레드에 로드 | `pr-style.mdc` 하나만 `alwaysApply: true` |
| 스킬은 이름·설명만 먼저 보인다 | 설명을 `Use when ...`으로 시작하고, 본문은 절차만 적는다 |
| git 추적 파일만 읽힌다 | `.gitignore` 대상(`.env` 등)에 규칙을 두지 않는다 |
| 하위 폴더 스킬은 읽지 않는다 | 스킬은 저장소 루트의 `.agents/skills/`에만 둔다 |

## 4. 검증으로 확인하는 것

`scripts/validate_kit.py`는 위 문서의 실패 조건을 그대로 검사한다.

- 스킬 앞머리에 `name`·`description`이 없거나 `name`이 폴더 이름과 다르면 오류 (`E020`~`E025`)
- 규칙 앞머리에 `alwaysApply: true`도 `globs`도 없으면 오류 (`E011`)
- `description`이 `Use when`으로 시작하지 않으면 경고 (`W022`)
