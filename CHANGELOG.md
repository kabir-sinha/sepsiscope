# Changelog

Notable changes per release. Dates are ISO 8601. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed
- README links to the presentation attached to the v1.3.0 release; note on how the EDA
  figures are made.

## [1.3.0] – 2026-12-21

### Added
- Time-in-ICU analysis: a time-only control, onset-time bands, first alerts, calibration
  among alerting hours and notification cooldowns (`sepsiscope analyses shortcut`,
  ADR 0032).

### Changed
- Documentation wording and structure.
- Dependencies: setup-uv 10.4.2, setup-node 7.2.0; web: vite 8.4.1, oxlint 1.96.0,
  @vitejs/plugin-react 6.3.1.
- README and model card: new tagline, a 'What the model learned' section, 'pre-specified'
  wording; the 2019 Challenge comparison is removed.

### Fixed
- Demo: no stale patient after quick switching; API responses are not cached; keyboard
  access to explanation values; chart semantics; clearer patient and axis labels.

## [1.2.1] – 2026-12-06

### Added
- Community files: code of conduct (Contributor Covenant 2.1), contributing guide,
  accessibility notes, issue forms and a pull-request template.
- README links to the demonstration video and the presentation attached to the v1.2.0
  release.
- ADR 0030: changes land on `main` by fast-forward only.
- ADR 0031: repository hygiene in one decision.

### Changed
- New tagline, "See sepsis coming.", in the README, the demo, the package metadata,
  `CITATION.cff` and the model card.
- Dependencies: numpy 2.5.5, pandas 3.1.1, shap 0.54.1, optuna 5.1.0, fastapi 0.165.0,
  httpx 0.29.0, pandera 0.36.0 and other minor and patch updates; web: vite 8.4.0,
  oxlint 1.95.0; setup-uv v10.4.0. All 91 result files re-create byte-identically.
- Message checks can read extra patterns from an optional local file; CI keeps the generic
  co-author and attribution-line checks.
- The byte-check manifest is now `reports/manifest.json`.
- README quick start: uv 0.13.

### Fixed
- `docs/data_manifest.md`: file and byte counts are in their own cells again.
- `reports/features/feature_schema.json` records the `unit_columns` switch, like the
  model schemas.
- CI tests the pull request's head commit instead of GitHub's synthetic merge commit.
- The network-guard test skips its IPv6 case on machines without IPv6 sockets; the IPv4
  case stays strict.
- CI's privacy check of pull-request text skips the body of Dependabot pull requests,
  which quotes upstream release notes; the branch name and title are still checked.

### Security
- filelock 4.3.0 (transitive dependency).

## [1.2.0] – 2026-11-30

### Added
- Privacy guard for pull-request titles, bodies and branch names in CI.
- Screenshot guard: images only under `reports/figures/`, `web/public/` and the README
  image `docs/img/hero.png`; screenshot file names and image metadata (PNG text, EXIF,
  XMP, C2PA content credentials) are blocked.
- Commit subjects follow Conventional Commits (at most 72 characters), checked by the
  `commit-msg` hook and, from 2026-12-01, by the CI commit check (bots exempt).
- Test-count floor in CI (`SEPSISCOPE_MIN_TESTS`).
- README: CI badge and a screenshot of the demo.

### Changed
- Dependabot checks monthly and opens one grouped minor + patch PR per ecosystem (ADR 0028,
  `fc62385`).
- Dependencies: ruff 0.17.5, typer 0.29.1, fastapi 0.162.6, types-pyyaml
  6.0.12.20261113, hypothesis 6.170.15 and vite 8.3.8 (`bb1fba8`, `f46c7fd`, `5a7ffab`,
  `1e2ceff`, `f77b423`).
- Documentation is organised per release.
- `SECURITY.md` covers supported versions, scope and what to include in a report.
- Package version aligned with the release tags (was `0.1.0` in `pyproject.toml`).

### Fixed
- Demo: singular wording for counts of one ("1 hour", "1 false alarm"; `fd0620c`).
- Demo: the selected patient and hour are kept when switching tabs (`773ded5`).
- CI commit check: when the previous tip is not in the checkout, every commit reachable
  from the pushed tip is checked instead of failing (`d68d3b0`).

### Removed
- `sepsiscope report`, a placeholder command that did nothing.

## [1.1.1] – 2026-11-16

### Changed
- Results section renamed "Stress tests" (`cf7fc15`); README in a plainer, factual tone
  (`53c426d`).
- Dependency updates from Dependabot, applied and tested locally: fastapi 0.162.2, typer
  0.29.0, ruff 0.17.4 and the web dependencies (`c640bbc`, `c95741f`, `c74ba68`,
  `511c415`).
- Dependabot holds major updates of pyarrow and duckdb (ADR 0027, `f5ebea9`).

## [1.1.0] – 2026-11-16 — public release

### Added
- `LICENSE` (Apache-2.0, official text) and `NOTICE` for the code, CC BY 4.0 for
  documentation, figures and results, and `CITATION.cff` (ADR 0026, supersedes ADR 0003).
- `sepsiscope analyses alert-quality`: alert precision (PPV), NPV, lift and per-patient
  numbers at the 5 % budget for LightGBM, LR and NEWS2 (`alert_quality_*.json`; a
  reproduce step; byte-check manifest now 91 files).
- "Start here" index of the eight key ADRs.

### Changed
- README rewritten as a project showcase (results table, Mermaid diagram, quick start,
  reproduce, citation, licence).
- Doc fix: `privacy.md` states the ADR 0025 byline exception.

### Removed
- Dead code (`report_as_dict`, `relative_source`, `stepDecimals`) and the Vite starter
  assets.

## [1.0.1] – 2026-11-16 — demo polish

### Added
- One exact "Built by" + first-name byline on the demo header, allowed by the privacy
  rules in that file only (ADR 0025, `94337d0`).
- Results tab section "Robustness checks" (now "Stress tests"), built from the committed
  band, deferral and budget files (`ce9a97b`).

### Fixed
- Verdict for alerts before and after the early-warning window but not in it
  (`early_and_late`; `56a4e9b`).
- In-chart labels placed clear of lines, alert dots and each other on every chart
  (`7fa0b27`, `26b5e06`).
- Phone layout at 375 px and a meta description (`4231706`); verdict badges wrap inside
  the patient cards (`2c26c69`).

## [1.0.0] – 2026-11-15 — robustness checks and reporting

### Added
- ADR 0024 with pass/fail criteria fixed before any result (`ed3a141`).
- `sepsiscope analyses bands`: metrics within ICU-stay bands (`e2b211f`, `4bb316a`;
  results `6949e07`).
- `sepsiscope analyses deferral`: class-conditional conformal deferral (`9a79f15`,
  `4a58f32`; results `85a73cd`).
- `sepsiscope analyses budgets`: 2/5/10 % alert budgets, lead-time distribution and
  subgroup CIs (`6d9d0c0`, `ce8f8ec`; results `37e90ba`).
- `sepsiscope reproduce`: every result from the verified dataset in one command
  (`5706800`); byte-identical re-run check (`b7d9a10`) with a committed manifest
  (`a1ffa83`).
- Model card, datasheet and TRIPOD+AI checklist (`41aff47`, `355b446`, `2a528e9`).

### Fixed
- Demo: threshold label clear of the onset and selected-hour lines; LightGBM headline cards
  match the others (`707d8cc`, `7488320`).

## Pre-1.0 development

### Model, trust layer and demo (2026-11-13 to 2026-11-14)

#### Added
- ADR 0022 (`3b675d0`).
- LightGBM model and `sepsiscope train` (`e8a48cc`); Optuna tuning per ADR 0021 with the
  tuned parameters committed (`a4ed0f3`, `f458936`).
- Calibration (Platt headline, isotonic sensitivity) and per-alert explanations
  (`ba05d49`, `62227c1`).
- LightGBM in `sepsiscope evaluate` with paired difference CIs; results and explanation
  summaries (`1481111`, `c2377d9`).
- Ablation feature sets, ablation runner and hospital drift summary (`a5dba2c`,
  `c096b57`); post-hoc exploratory analysis (`b724bb3`).
- MLflow tracking without personal paths (`65f861f`).
- Local demo: data, API on 127.0.0.1 with security headers, verdict rules, what-if
  budgets, and the React dashboard with replay, reasons panel, results, dark mode and
  self-hosted IBM Plex fonts (`1c0f6b7` to `b35b858`); WCAG 2.2 contrast check
  (`b976b72`).

#### Changed
- Copyright held by "SepsiScope contributors" (`49bee5a`); guard blocks `models/` and
  `data/demo/` (`64d683b`).

#### Fixed
- opentelemetry-api/sdk 1.45.2 and semantic-conventions 0.66b2 (CVE-2026-126360,
  `74e2084`); 500 errors keep the security headers (`9742250`).

### Features, baselines and evaluation (2026-11-13)

#### Added
- ADRs 0018-0021: NEWS2 oxygen item, strict external validation as the headline,
  deferral metrics, tuning protocol (`a0fd448`).
- Causal hourly features with a tracked feature schema (`fa347e5`).
- Baselines: modified NEWS2 (max 17), SIRS, modified qSOFA (max 2) and logistic regression
  (`8c9f650`, `0cf4f9b`).
- Metrics library with hand-computed fixtures (`cf4026b`).
- `sepsiscope evaluate`: strict external validation, deployment adaptation and result
  files (`3ed3ce4`).
- Traceability from the protocol to code, tests and results (`2034969`).

### Security baseline (2026-11-13)

#### Changed
- Toolchain minimums: uv 0.13.4, Python 3.13.18, Node 26.13.1; CI prints and enforces them
  (ADR 0017).
- Security upgrades: pillow 13.0.0, mlflow 3.18.0, certifi 2026.10.23, virtualenv 21.15.6,
  filelock 4.2.10, gitpython 3.2.1, pyasn1 0.6.5, soupsieve 4.1, tornado 6.6.1; web:
  react and react-dom 19.3.1, vite 8.3.5, oxlint 1.89.0, @types/node 26.6.5; setup-uv
  v10.3.3; `uv_build <0.14`. EDA figures are byte-identical after the upgrade.
- `sepsiscope doctor` prints only the OS family and CPU architecture.

#### Added
- gitleaks: pre-commit hook and a checksum-verified CI job over the full history.
- ADR 0017.

### Repository hygiene (2026-10-22)

#### Added
- `src/sepsiscope/audit/`: one set of privacy rules for the pre-commit guard, the git
  hooks, CI and the new `sepsiscope privacy-audit` command (masked output).
- New rules: Linux and Windows home paths, notebook outputs and metadata, and an optional
  gitignored local denylist.
- `commit-msg` hook (no co-author trailers, nothing personal) and `pre-push` hook (`+0000`
  offsets, allowed identities); CI checks every pushed commit the same way.

#### Changed
- All commits are made with `TZ=UTC` from 2026-10-22 on.
- CI runs the privacy guard after installing the package and checks out full history.
- `.gitignore` covers MLflow artifacts, SQLite stores, logs and web coverage.

### Data (2026-10-10)

#### Added
- `sepsiscope data download`: hardened, resumable downloader for the official PhysioNet S3
  bucket (single allowed host, HTTPS only, no redirects or credentials, `defusedxml`
  parsing, 1 MB response cap, path-containment check, size and MD5-vs-ETag verification,
  atomic writes). All 40,336 files downloaded and verified; summary in `docs/data_manifest.md`.
- `sepsiscope data verify`: recomputes the dataset fingerprint (28 checks); all match.
- `sepsiscope data build`: raw and clean Parquet tables, both validated by pandera schemas,
  plus `reports/data/cleaning_report.json` (counts only).
- Cleaning rules table with conservative plausibility bounds (ADR 0014): 504 values set to
  missing, raw values never overwritten.
- `sepsiscope data splits`: stratified 60/20/20 patient-level splits, seed 42, committed in
  `splits/` (ADR 0013).
- EDA functions, six reproducible metadata-free figures, `notebooks/01_eda.ipynb`,
  `docs/eda_findings.md` and `docs/data_card.md`.
- The official challenge scorer vendored unmodified in `third_party/physionet_eval/`
  (BSD-2-Clause) with a hash check and its documented example as a test.
- Test safety net: no test can resolve a hostname or open a network connection.
- Privacy hook: blocks PNG files that carry text, EXIF or time metadata.
- Dependencies: `defusedxml` (runtime, already locked transitively), `types-defusedxml` and
  `pandas-stubs` (dev).

#### Changed
- `docs/protocol.md`: citations made precise (Sepsis-3 Box 1 and Box 4, manuscript Table 2;
  ADRs 0011 and 0012). No method changed.
- Config: new `paths.splits_dir`.

#### Notes
- Commit `84ad6cc` ("add cleaning rules table and pandera schemas") also contains
  `src/sepsiscope/data/build.py`; its title under-describes it.
- ADR 0015 records the measured hospital-marker strength (unit columns 58.1 %, `ICULOS`
  start 65.0 %, baseline 50.4 %) and schedules a unit-columns-only ablation for the model stage.

#### Fixed
- Cleaning bounds are compared in the column's own float type, so room-air FiO2 values
  (0.21 stored as float32) are kept.

### Project setup (2026-10-10)

#### Added
- Project skeleton with uv, exact pins and a hashed lockfile; telemetry opt-outs; typed
  config; CLI with `doctor`; OpenMP smoke test; pre-commit hooks with a privacy guard;
  CI on pinned actions and runner; Vite scaffold with a research banner; frozen evaluation
  protocol; ADRs 0001 to 0010; private GitHub repository with Dependabot.
