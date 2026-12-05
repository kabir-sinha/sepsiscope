# AI assistance

SepsiScope was developed with AI assistance from **Claude Code** (Anthropic), used as a
pair programmer: proposing plans, drafting code, tests and documentation, and checking
versions and sources.

All decisions were approved by the maintainer, and **every component was reviewed, tested
and understood by the maintainer** before being committed. Commits are authored by the
maintainer alone; no AI co-author trailer is used.

| Release | Dates | What the assistant did | How it was verified |
|---|---|---|---|
| Pre-1.0 | 2026-10-10 to 2026-11-14 | Project setup, data pipeline, features, models, evaluation, trust layer, demo, privacy and security tooling | Full test suite, ruff, mypy (strict), byte-identical result files |
| 1.0.0 to 1.1.1 | 2026-11-14 to 2026-11-16 | Pre-registered robustness checks (ADR 0024), alert-quality analysis, licences, citation, README | Criteria fixed before results, byte check (91 files), API probe |
| 1.2.0 | 2026-11-17 to 2026-11-30 | Dependency updates, demo fixes, CI and guard upgrades | Full test suite, gitleaks, byte check |
| Unreleased | from 2026-12-01 | Community files, fast-forward landing (ADR 0030), dependency updates, repository hygiene (ADR 0031) | Full test suite, gitleaks, byte check |
