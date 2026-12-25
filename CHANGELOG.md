# 변경 기록

이 파일의 형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고, 버전은 [Semantic Versioning](https://semver.org/lang/ko/)을 따릅니다.

## [0.1.0] - 2026-12-26

### 추가
- 루트 `AGENTS.md`: 한국어 문구 규칙, 비밀·개인정보 금지, 커밋·PR 규칙, 테스트, 문서 동기화
- `.capy/rules/`: `korean-copy.mdc`(globs), `secrets-pii.mdc`(globs), `pr-style.mdc`(alwaysApply)
- `.agents/skills/`: `korean-release-check`, `korean-docs-sync`, `korean-pr-summary`
- `scripts/validate_kit.py`: 지침 파일 검증 + 비밀·한국 개인정보 스캔 (표준 라이브러리)
- `tests/test_validate_kit.py`: 단위 테스트 14개
- `examples/sample-python-app/`: 전/후 비교용 예제 프로그램
- `docs/`: 지침 로드 방식, 실측 결과(미측정), 공시, 한계, 보안 점검 기록
- `.github/workflows/ci.yml`: 읽기 전용 권한 CI
