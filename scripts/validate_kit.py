#!/usr/bin/env python3
"""Validate a Capy Korean repo kit.

Checks three layers of instructions that Capy reads from a repository
(docs.capy.ai/instructions, docs.capy.ai/skills):

  1. root AGENTS.md
  2. .capy/rules/*.mdc   (Cursor-style frontmatter: alwaysApply or globs)
  3. .agents/skills/<name>/SKILL.md  (frontmatter with name and description)

and scans every text file for secret and Korean personal-data patterns.
Matched values are never printed in full; only a masked form is shown.

Usage:
    python3 scripts/validate_kit.py [ROOT] [--json] [--scan-only]
    python3 scripts/validate_kit.py --glossary GLOSSARY TARGET [TARGET ...]

Exit code 0 when there are no errors (warnings are allowed), 1 otherwise.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}
BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".woff", ".woff2", ".ttf", ".otf", ".mp3", ".mp4", ".wav", ".bin",
    ".so", ".dll", ".exe", ".class", ".jar", ".pyc",
}

# (code, label, pattern, mask_kind)
SECRET_PATTERNS = [
    (
        "E100",
        "secret.api_key",
        re.compile(
            r"(?<![A-Za-z0-9])(?:sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}"
            r"|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,})"
        ),
        "key",
    ),
    ("E100", "secret.private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "none"),
    ("E101", "pii.resident_number", re.compile(r"(?<!\d)\d{6}[- ]?[1-4]\d{6}(?!\d)"), "number"),
    ("E101", "pii.mobile", re.compile(r"(?<!\d)01[016789][-. ]?\d{3,4}[-. ]?\d{4}(?!\d)"), "number"),
    ("E101", "pii.business_number", re.compile(r"(?<!\d)\d{3}-\d{2}-\d{5}(?!\d)"), "number"),
    ("E101", "pii.email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"), "email"),
]

SYNTHETIC_MARKERS = ("합성", "synthetic", "fake", "example fixture")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_AGENTS_CHARS = 8000
WARN_AGENTS_CHARS = 6000
MAX_DESCRIPTION_CHARS = 1024
MAX_RULE_CHARS = 6000
MAX_SKILL_CHARS = 8000


@dataclass
class Finding:
    level: str  # error | warning | info
    code: str
    where: str
    message: str


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def add(self, level: str, code: str, where: str, message: str) -> None:
        self.findings.append(Finding(level, code, where, message))

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.level == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.level == "warning"]


def mask_value(value: str, kind: str) -> str:
    """Return a masked form of a matched value. Never returns the full value."""
    value = value.strip()
    if kind == "email":
        local, _, domain = value.partition("@")
        return f"{local[:1]}***@{domain}"
    if kind == "none":
        return "****"
    if len(value) <= 4:
        return "****"
    if kind == "key":
        return f"{value[:4]}****{value[-2:]}"
    # number: keep the leading 3 digits and the last 2 digits
    return f"{value[:3]}****{value[-2:]}"


def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    """Parse the small YAML subset used by .mdc and SKILL.md frontmatter.

    Supports ``key: value`` scalars and block lists (``key:`` then ``  - item``).
    Returns (None, text) when the text does not start with a frontmatter block.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text

    data: dict = {}
    current_list_key: str | None = None
    for raw in lines[1:end]:
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        if stripped.startswith("- ") and current_list_key is not None:
            data[current_list_key].append(_unquote(stripped[2:].strip()))
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            if value == "":
                data[key] = []
                current_list_key = key
            elif value.startswith("[") and value.endswith("]"):
                inner = value[1:-1].strip()
                data[key] = [_unquote(v.strip()) for v in inner.split(",") if v.strip()]
                current_list_key = None
            else:
                data[key] = _unquote(value)
                current_list_key = None
            continue
    body = "\n".join(lines[end + 1:])
    return data, body


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _is_truthy(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "on"}
    return False


def _as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    if isinstance(value, str):
        return [value] if value.strip() else []
    return []


def iter_text_files(root: Path):
    """Yield every text file under root, skipping VCS/build/binary files."""
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        yield path, text


def check_agents_md(root: Path, report: Report) -> None:
    path = root / "AGENTS.md"
    if not path.exists():
        report.add("error", "E001", "AGENTS.md", "root AGENTS.md is missing")
        return
    text = path.read_text(encoding="utf-8")
    length = len(text)
    if length > MAX_AGENTS_CHARS:
        report.add("error", "E002", "AGENTS.md", f"AGENTS.md is {length} chars (max {MAX_AGENTS_CHARS}); move detail to skills or nested AGENTS.md")
    elif length > WARN_AGENTS_CHARS:
        report.add("warning", "W002", "AGENTS.md", f"AGENTS.md is {length} chars (keep it under {WARN_AGENTS_CHARS} to save context budget)")
    if length < 40:
        report.add("warning", "W001", "AGENTS.md", "AGENTS.md is nearly empty")


def check_rules(root: Path, report: Report) -> None:
    rules_dir = root / ".capy" / "rules"
    rule_files = []
    if rules_dir.is_dir():
        rule_files = sorted(
            p for p in rules_dir.iterdir() if p.is_file() and p.suffix.lower() in {".md", ".mdc"}
        )
    if not rule_files:
        report.add("warning", "W010", ".capy/rules", "no .capy/rules/*.mdc files found")
        return
    for path in rule_files:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        fm, _body = parse_frontmatter(text)
        if fm is None:
            report.add("error", "E010", rel, "missing frontmatter; add alwaysApply: true or globs")
            continue
        always = _is_truthy(fm.get("alwaysApply", False))
        globs = _as_list(fm.get("globs"))
        if not always and not globs:
            report.add("error", "E011", rel, "frontmatter needs alwaysApply: true or at least one globs entry")
        if not str(fm.get("description", "")).strip():
            report.add("warning", "W011", rel, "frontmatter has no description")
        if len(text) > MAX_RULE_CHARS:
            report.add("warning", "W012", rel, f"rule is {len(text)} chars (keep under {MAX_RULE_CHARS})")


def check_skills(root: Path, report: Report) -> None:
    skills_dir = root / ".agents" / "skills"
    if not skills_dir.is_dir():
        report.add("warning", "W020", ".agents/skills", "no .agents/skills/<name>/SKILL.md found")
        return
    skill_dirs = [p for p in sorted(skills_dir.iterdir()) if p.is_dir() and not p.name.startswith(".")]
    if not skill_dirs:
        report.add("warning", "W021", ".agents/skills", "skills directory is empty")
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        rel = skill_file.relative_to(root).as_posix()
        if not skill_file.is_file():
            report.add("error", "E020", rel, "skill folder has no SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        if fm is None:
            report.add("error", "E021", rel, "missing frontmatter; Capy skips a skill without name and description")
            continue
        name = str(fm.get("name", "")).strip()
        description = str(fm.get("description", "")).strip()
        if not name:
            report.add("error", "E022", rel, "frontmatter is missing name")
        else:
            if name != skill_dir.name:
                report.add("error", "E023", rel, f"name '{name}' does not match folder '{skill_dir.name}'")
            if not NAME_RE.match(name):
                report.add("error", "E024", rel, f"name '{name}' must be lowercase letters, digits and single hyphens")
        if not description:
            report.add("error", "E025", rel, "frontmatter is missing description")
        else:
            if not description.lower().startswith("use when"):
                report.add("warning", "W022", rel, "description should start with 'Use when ...' so the agent knows when to load it")
            if len(description) > MAX_DESCRIPTION_CHARS:
                report.add("error", "E026", rel, f"description is {len(description)} chars (max {MAX_DESCRIPTION_CHARS})")
        if len(body.strip()) < 20:
            report.add("warning", "W023", rel, "skill body is nearly empty")
        if len(text) > MAX_SKILL_CHARS:
            report.add("warning", "W024", rel, f"SKILL.md is {len(text)} chars; move long reference to references/")


def scan_secrets(root: Path, report: Report) -> int:
    """Scan every text file. Returns the number of scanned files."""
    scanned = 0
    for path, text in iter_text_files(root):
        scanned += 1
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue
            lowered = line.lower()
            synthetic = any(marker in lowered for marker in SYNTHETIC_MARKERS)
            for code, label, pattern, mask_kind in SECRET_PATTERNS:
                for match in pattern.finditer(line):
                    masked = mask_value(match.group(0), mask_kind)
                    where = f"{rel}:{lineno}"
                    if synthetic:
                        report.add("warning", "W100", where, f"{label} match marked synthetic ({masked})")
                    else:
                        report.add("error", code, where, f"{label} match ({masked})")
    return scanned


def check_docs(root: Path, report: Report) -> None:
    if not (root / "README.ko.md").exists() and not (root / "README.md").exists():
        report.add("info", "I001", "README", "no README.ko.md or README.md found")
    elif (root / "README.ko.md").exists() and not (root / "README.md").exists():
        report.add("info", "I002", "README.md", "README.ko.md exists without README.md (English copy)")
    if not (root / "LICENSE").exists():
        report.add("info", "I003", "LICENSE", "no LICENSE file found")


def parse_glossary(glossary: Path) -> list[tuple[str, str]]:
    """Parse a Markdown glossary table into (banned phrase, preferred word) pairs."""
    text = glossary.read_text(encoding="utf-8")
    banned_col = None
    good_col = None
    entries: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            banned_col = None
            good_col = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if banned_col is None:
            if "쓰지 않음" in cells and "쓸 말" in cells:
                banned_col = cells.index("쓰지 않음")
                good_col = cells.index("쓸 말")
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if banned_col >= len(cells):
            continue
        banned_cell = cells[banned_col]
        good = cells[good_col] if good_col < len(cells) else ""
        for part in banned_cell.split(","):
            phrase = part.strip().lstrip("~").strip()
            if phrase:
                entries.append((phrase, good))
    return entries


def _display_path(path: Path) -> str:
    try:
        return Path(path).resolve().relative_to(Path.cwd()).as_posix()
    except ValueError:
        return Path(path).as_posix()


def check_glossary(glossary: Path, targets: list[Path], report: Report) -> tuple[int, int]:
    """Check targets against banned phrases. Returns (scanned files, hits)."""
    entries = parse_glossary(glossary)
    glossary_resolved = glossary.resolve()
    files: list[Path] = []
    for target in targets:
        if target.is_dir():
            for path in sorted(target.rglob("*.md")):
                if not path.is_file():
                    continue
                rel_parts = path.relative_to(target).parts
                if any(part in SKIP_DIRS for part in rel_parts):
                    continue
                if path.resolve() == glossary_resolved:
                    continue
                files.append(path)
        elif target.is_file():
            if target.resolve() == glossary_resolved:
                continue
            files.append(target)
    scanned = 0
    hits = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        display = _display_path(path)
        for lineno, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue
            for phrase, good in entries:
                if phrase in line:
                    where = f"{display}:{lineno}"
                    report.add("warning", "W300", where, f"'{phrase}' -> '{good}'")
                    hits += 1
                    break
    return scanned, hits


def check_glossary_with_report(glossary: Path, targets: list[Path]) -> tuple[Report, int, int]:
    report = Report()
    scanned, hits = check_glossary(glossary, targets, report)
    return report, scanned, hits


def validate(root: Path, scan_only: bool = False) -> tuple[Report, int]:
    report = Report()
    scanned = scan_secrets(root, report)
    if not scan_only:
        check_agents_md(root, report)
        check_rules(root, report)
        check_skills(root, report)
        check_docs(root, report)
    return report, scanned


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Capy Korean repo kit")
    parser.add_argument("root", nargs="?", default=".", help="repository root (default: current directory)")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    parser.add_argument("--scan-only", action="store_true", help="only run the secret/PII scan")
    parser.add_argument(
        "--glossary",
        nargs="+",
        metavar="PATH",
        help="check targets against a Markdown glossary table (glossary path, then file/folder paths)",
    )
    args = parser.parse_args(argv)

    if args.glossary:
        glossary = Path(args.glossary[0])
        if not glossary.is_file():
            print(f"error: glossary {glossary} is not a file", file=sys.stderr)
            return 2
        targets = [Path(p) for p in args.glossary[1:]]
        if not targets:
            print("error: --glossary needs at least one target file or folder", file=sys.stderr)
            return 2
        missing = [t for t in targets if not t.exists()]
        if missing:
            for t in missing:
                print(f"error: target {t} does not exist", file=sys.stderr)
            return 2
        report = Report()
        scanned, hits = check_glossary(glossary, targets, report)
        if args.json:
            payload = {
                "glossary": str(glossary),
                "scanned_files": scanned,
                "hits": hits,
                "warnings": len(report.warnings),
                "findings": [f.__dict__ for f in report.findings],
                "ok": True,
            }
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        for finding in report.findings:
            print(f"[{finding.level}] {finding.code} {finding.where}: {finding.message}")
        print(f"GLOSSARY: scanned {scanned} files, {hits} hits")
        return 0

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    report, scanned = validate(root, scan_only=args.scan_only)
    errors = report.errors
    warnings = report.warnings

    if args.json:
        payload = {
            "root": str(root),
            "scanned_files": scanned,
            "errors": len(errors),
            "warnings": len(warnings),
            "findings": [f.__dict__ for f in report.findings],
            "ok": not errors,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for finding in report.findings:
            print(f"[{finding.level}] {finding.code} {finding.where}: {finding.message}")
        verdict = "PASS" if not errors else "FAIL"
        print(f"{verdict}: scanned {scanned} files, {len(errors)} errors, {len(warnings)} warnings")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
