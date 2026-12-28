"""Tests for scripts/validate_kit.py (standard library unittest only)."""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "scripts" / "validate_kit.py"

_spec = importlib.util.spec_from_file_location("validate_kit", MODULE_PATH)
validate_kit = importlib.util.module_from_spec(_spec)
assert _spec and _spec.loader
sys.modules[_spec.name] = validate_kit
_spec.loader.exec_module(validate_kit)

VALID_AGENTS = (
    "# AGENTS.md\n\n"
    "- 한국어 사용자 문구는 한국어로 쓴다. 코드 식별자는 영어로 둔다.\n"
    "- 비밀값과 개인정보를 커밋하지 않는다. 검사는 make check 로 실행한다.\n"
)
VALID_RULE = (
    "---\n"
    "description: 테스트 규칙\n"
    "globs:\n"
    '  - "**/*.md"\n'
    "alwaysApply: false\n"
    "---\n\n"
    "- 문장은 짧게 쓴다.\n"
)
VALID_SKILL = (
    "---\n"
    "name: sample-skill\n"
    "description: Use when asked to sample a skill in tests. Does a small check and reports the result.\n"
    "---\n\n"
    "# Sample skill\n\n"
    "1. Read AGENTS.md.\n"
    "2. Report the result.\n"
)


def make_kit(base: Path) -> Path:
    (base / "AGENTS.md").write_text(VALID_AGENTS, encoding="utf-8")
    (base / ".capy" / "rules").mkdir(parents=True)
    (base / ".capy" / "rules" / "sample-rule.mdc").write_text(VALID_RULE, encoding="utf-8")
    (base / ".agents" / "skills" / "sample-skill").mkdir(parents=True)
    (base / ".agents" / "skills" / "sample-skill" / "SKILL.md").write_text(VALID_SKILL, encoding="utf-8")
    (base / "README.ko.md").write_text("# 샘플\n\n설명 문장.\n", encoding="utf-8")
    (base / "README.md").write_text("# Sample\n\nDescription.\n", encoding="utf-8")
    (base / "LICENSE").write_text("MIT\n", encoding="utf-8")
    return base


def codes(report) -> set[str]:
    return {f.code for f in report.findings}


class ValidateKitTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_valid_kit_has_no_errors(self) -> None:
        make_kit(self.root)
        report, scanned = validate_kit.validate(self.root)
        self.assertEqual([f.message for f in report.errors], [])
        self.assertGreaterEqual(scanned, 5)

    def test_repository_root_is_valid(self) -> None:
        report, _ = validate_kit.validate(REPO_ROOT)
        self.assertEqual([f"{f.where}: {f.message}" for f in report.errors], [])

    def test_missing_agents_md_is_error(self) -> None:
        make_kit(self.root)
        (self.root / "AGENTS.md").unlink()
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E001", codes(report))

    def test_skill_name_mismatch_is_error(self) -> None:
        make_kit(self.root)
        path = self.root / ".agents" / "skills" / "sample-skill" / "SKILL.md"
        path.write_text(VALID_SKILL.replace("name: sample-skill", "name: other-skill"), encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E023", codes(report))

    def test_skill_uppercase_name_is_error(self) -> None:
        make_kit(self.root)
        path = self.root / ".agents" / "skills" / "sample-skill" / "SKILL.md"
        path.write_text(VALID_SKILL.replace("name: sample-skill", "name: Sample_Skill"), encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E024", codes(report))

    def test_skill_without_frontmatter_is_error(self) -> None:
        make_kit(self.root)
        path = self.root / ".agents" / "skills" / "sample-skill" / "SKILL.md"
        path.write_text("# Sample skill\n\nNo frontmatter here.\n", encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E021", codes(report))

    def test_description_without_use_when_warns(self) -> None:
        make_kit(self.root)
        path = self.root / ".agents" / "skills" / "sample-skill" / "SKILL.md"
        path.write_text(
            VALID_SKILL.replace(
                "Use when asked to sample a skill in tests. Does a small check and reports the result.",
                "Samples a skill in tests.",
            ),
            encoding="utf-8",
        )
        report, _ = validate_kit.validate(self.root)
        self.assertIn("W022", codes(report))
        self.assertEqual(report.errors, [])

    def test_rule_without_always_apply_or_globs_is_error(self) -> None:
        make_kit(self.root)
        path = self.root / ".capy" / "rules" / "sample-rule.mdc"
        path.write_text("---\ndescription: 규칙만 있음\n---\n\n- 내용\n", encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E011", codes(report))

    def test_rule_always_apply_true_is_accepted(self) -> None:
        make_kit(self.root)
        path = self.root / ".capy" / "rules" / "sample-rule.mdc"
        path.write_text("---\ndescription: 항상 적용\nalwaysApply: true\n---\n\n- 내용\n", encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertEqual(report.errors, [])

    def test_secret_pattern_in_file_is_error(self) -> None:
        make_kit(self.root)
        fake_key = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2"
        (self.root / "notes.md").write_text(f"key: {fake_key}\n", encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E100", codes(report))

    def test_korean_mobile_is_error_unless_marked_synthetic(self) -> None:
        make_kit(self.root)
        mobile = "010" + "-" + "1234" + "-" + "5678"
        (self.root / "plain.md").write_text(f"연락처 {mobile}\n", encoding="utf-8")
        report, _ = validate_kit.validate(self.root)
        self.assertIn("E101", codes(report))

        (self.root / "plain.md").write_text(f"연락처 {mobile} # 합성 예시\n", encoding="utf-8")
        report2, _ = validate_kit.validate(self.root)
        self.assertIn("W100", codes(report2))
        self.assertNotIn("E101", codes(report2))

    def test_masked_value_never_contains_full_secret(self) -> None:
        fake_key = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2"
        masked = validate_kit.mask_value(fake_key, "key")
        self.assertNotIn(fake_key, masked)
        self.assertIn("****", masked)

    def test_parse_frontmatter_reads_lists(self) -> None:
        fm, body = validate_kit.parse_frontmatter(VALID_RULE)
        self.assertEqual(fm["description"], "테스트 규칙")
        self.assertEqual(fm["globs"], ["**/*.md"])
        self.assertEqual(fm["alwaysApply"], "false")
        self.assertIn("문장은 짧게", body)

    def _write_glossary(self) -> Path:
        glossary = self.root / "glossary.md"
        glossary.write_text(
            "# 용어집\n\n"
            "| 쓰지 않음 | 쓸 말 | 예 |\n"
            "| --- | --- | --- |\n"
            "| 리포지토리, 레포 | 저장소 | 저장소를 내려받습니다. |\n"
            "| 유저 | 사용자 | 사용자가 할 일을 추가합니다. |\n"
            "| ~해주세요 | ~하세요 / ~합니다 | 확인하세요. |\n",
            encoding="utf-8",
        )
        return glossary

    def test_glossary_detects_one_violation(self) -> None:
        glossary = self._write_glossary()
        target = self.root / "doc.md"
        target.write_text("이 리포지토리는 예제입니다.\n", encoding="utf-8")
        report, scanned, hits = validate_kit.check_glossary_with_report(glossary, [target])
        self.assertEqual(scanned, 1)
        self.assertEqual(hits, 1)
        self.assertEqual(len(report.warnings), 1)
        finding = report.warnings[0]
        self.assertEqual(finding.code, "W300")
        self.assertEqual(finding.message, "'리포지토리' -> '저장소'")
        self.assertTrue(finding.where.endswith("doc.md:1"))

    def test_glossary_clean_sentence_has_no_hits(self) -> None:
        glossary = self._write_glossary()
        target = self.root / "doc.md"
        target.write_text("저장소를 내려받은 뒤 확인하세요.\n", encoding="utf-8")
        report, _scanned, hits = validate_kit.check_glossary_with_report(glossary, [target])
        self.assertEqual(hits, 0)
        self.assertEqual(report.warnings, [])

    def test_glossary_scans_example_readme_and_finds_eight(self) -> None:
        glossary = REPO_ROOT / "examples" / "sample-python-app" / "docs" / "glossary.md"
        target = REPO_ROOT / "examples" / "sample-python-app" / "README.ko.md"
        report, scanned, hits = validate_kit.check_glossary_with_report(glossary, [target])
        self.assertEqual(scanned, 1)
        self.assertEqual(hits, 8)
        self.assertEqual(len(report.warnings), 8)
        self.assertTrue(all(f.code == "W300" for f in report.warnings))

    def test_scan_only_skips_structure_checks(self) -> None:
        self.root.joinpath("only.md").write_text("hello\n", encoding="utf-8")
        report, scanned = validate_kit.validate(self.root, scan_only=True)
        self.assertEqual(scanned, 1)
        self.assertEqual(report.errors, [])


if __name__ == "__main__":
    unittest.main()
