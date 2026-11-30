# AI assistance

SepsiScope was developed with AI assistance from **Claude Code** (Anthropic), used as a
pair programmer: proposing plans, drafting code, tests and documentation, and checking
versions and sources.

All decisions were approved by the maintainer, and **every component was reviewed, tested
and understood by the maintainer** before being committed. Commits are authored by the
maintainer alone; no AI co-author trailer is used.

| Release | Dates | What the assistant did | How it was verified |
|---|---|---|---|
| Pre-1.0: project setup | 2026-10-10 | Inventory, environment setup, repo skeleton, tests, hooks, CI, docs | Tests run 3× green, pre-commit clean, privacy hook demo, link check |
| Pre-1.0: data | 2026-10-10 | Downloader, fingerprint check, Parquet build, cleaning rules, schemas, splits, EDA code and figures, data card, vendored scorer, tests | Fingerprint matches on all 28 checks, 136 tests plus a real-data test, byte-identical rebuilds, schema validation, cleaning bounds checked against observed values (ADR 0014) |
| Pre-1.0: privacy hardening | 2026-10-22 | Read-only audit (tree, history, GitHub settings and logs), neutral rewording, `sepsiscope.audit` rules, git hooks, `privacy-audit` command, CI commit check, ADR 0016, tests | 203 tests pass three times, ruff, mypy, pre-commit and web build clean; `privacy-audit` and a full-history scan run twice; every new commit `+0000` |
| Pre-1.0: features, model, trust layer and demo | 2026-11-13 to 2026-11-14 | Causal features, baselines, metrics library, evaluation, LightGBM training, tuning and calibration, per-alert explanations, ablations, local demo API and web app | Full test suite with hand-computed metric fixtures, ruff, mypy (strict), byte-identical result files |
| 1.0.0 and 1.0.1 | 2026-11-14 to 2026-11-16 | Robustness checks pre-registered in ADR 0024 (ICU-stay bands, deferral, alarm budgets), demo polish | Criteria fixed before any result, byte-check manifest, API probe |
| 1.1.0 and 1.1.1 | 2026-11-16 | Licence files and citation metadata, README, alert-quality analysis, dependency updates | Privacy pass twice, gitleaks, byte check (91 files, 0 differences) |
| Unreleased | 2026-11-17 to 2026-11-30 | Grouped Dependabot updates, dependency updates, demo fixes, one-time history clean-up (ADR 0029), CI and guard upgrades | Full test suite, privacy pass twice, gitleaks over all history, byte check |
