# Capy Korean Repo Kit

> **Disclosure: I'm a Capy Ambassador and get Capy Max free.**
> This is a personal community project, not official Capy documentation. Views are my own.

A reusable kit that makes [Capy](https://capy.ai) follow the same Korean wording and project rules in
every thread: a root `AGENTS.md`, glob-scoped `.capy/rules/*.mdc`, repository skills in
`.agents/skills/<name>/SKILL.md`, a stdlib-only validator, and real Capy thread/PR evidence under `runs/`.

- License: MIT
- Checks: `python3 scripts/validate_kit.py .` (0 errors), `python3 -m unittest discover -s tests`
- Glossary check: `python3 scripts/validate_kit.py --glossary examples/sample-python-app/docs/glossary.md examples/sample-python-app` (reports warnings, exit code 0)

## Copy into your repository

```bash
git clone https://github.com/lsszz210/capy-korean-repo-kit.git /tmp/capy-kit
cp -r /tmp/capy-kit/AGENTS.md /tmp/capy-kit/.capy /tmp/capy-kit/.agents /tmp/capy-kit/docs /tmp/capy-kit/scripts "$MY_REPO"/
cd "$MY_REPO" && python3 scripts/validate_kit.py .
```

Then, in a Capy thread on that repository:

```
$korean-release-check run the pre-release check
```

## What is inside

| Layer | File | When Capy loads it | Contents |
| --- | --- | --- | --- |
| Root instructions | `AGENTS.md` | Thread start | language rules, secret/PII ban, commit and PR rules, tests, docs sync |
| Glob rules | `.capy/rules/*.mdc` | start if `alwaysApply: true`, otherwise on first matching file touch | `korean-copy.mdc`, `secrets-pii.mdc`, `pr-style.mdc` |
| Skills | `.agents/skills/<name>/SKILL.md` | name + description first; body on demand | `korean-release-check`, `korean-docs-sync`, `korean-pr-summary` |

See [docs/how-capy-loads-rules.md](docs/how-capy-loads-rules.md) for the quoted Capy documentation,
[docs/measured-results.md](docs/measured-results.md) for the before/after numbers, and
[docs/known-limits.md](docs/known-limits.md) for what this kit does not do.

The Korean README is [README.ko.md](README.ko.md).

## License

MIT © 2026 Sangseon Lee (Human API Lab)
