# Changelog

Notable changes per release. Dates are ISO 8601. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Community health files: `CODE_OF_CONDUCT.md` (adapted from the Contributor Covenant
  2.1), `CONTRIBUTING.md`, `ACCESSIBILITY.md`, issue forms with a privacy confirmation, a
  pull-request template, and a security contact link in place of blank issues.
- README links to the demonstration video and the presentation attached to the v1.2.0
  release.
- ADR 0030: changes land on `main` by fast-forward only; GitHub's merge buttons are not
  used. `CONTRIBUTING.md` describes the steps.

### Changed
- New tagline, "See sepsis coming." with the sub-line "Hour-by-hour ICU sepsis risk that
  holds up at hospitals it has never seen, with a reason behind every alert.", in the
  README, the demo header and meta description, `pyproject.toml`, `CITATION.cff` and the
  model card. The README's "research prototype, not for clinical use" notice moved into
  the limitations paragraph.
- README quick start: uv 0.13.

### Fixed
- CI tests the pull request's head commit instead of GitHub's synthetic merge commit,
  which carried a local time zone and failed the commit-offset test.
- The network-guard test skips its IPv6 case on machines that cannot create IPv6 sockets
  (`EAFNOSUPPORT`); the IPv4 case stays strict.
- CI's privacy check of pull-request text skips the body of Dependabot pull requests,
  which quotes upstream release notes (PR #3 failed on a word in pandera's notes); the
  branch name and title are still checked. Covered by `tests/test_ci_workflow.py`.
- `reports/features/feature_schema.json` now records the `unit_columns` switch, like the
  model schemas; it had been written before that switch existed. The byte-check manifest
  is updated to match; the other 90 files re-create byte-identically with the updated
  numpy, pandas, shap and optuna.

## [1.2.0] – 2026-11-30

### Added
- ADR 0029: one-time history clean-up before the first public release.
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
  `93565c4`).
- Dependencies: ruff 0.17.5, typer 0.29.1, fastapi 0.162.6, types-pyyaml
  6.0.12.20261113, hypothesis 6.170.15 and vite 8.3.8 (`c53ed53`, `43dfbe4`, `932cd7b`,
  `55c2c06`, `635f2be`).
- Documentation is organised per release; internal planning labels were removed.
- `SECURITY.md` covers supported versions, scope and what to include in a report.
- Package version aligned with the release tags (was `0.1.0` in `pyproject.toml`).

### Fixed
- Demo: singular wording for counts of one ("1 hour", "1 false alarm"; `0ffb0ed`).
- Demo: the selected patient and hour are kept when switching tabs (`2e4d65b`).
- CI commit check: when the previous tip is not in the checkout, every commit reachable
  from the pushed tip is checked instead of failing (`b3a2cc7`).

### Removed
- `sepsiscope report`, a placeholder command that did nothing.

## [1.1.1] – 2026-11-16

### Changed
- Results section renamed "Stress tests" (`4832915`); README in a plainer, factual tone
  (`189cfa8`).
- Dependency updates from Dependabot, applied and tested locally: fastapi 0.162.2, typer
  0.29.0, ruff 0.17.4 and the web dependencies (`77f88d4`, `f6b75d2`, `3c77300`,
  `6499fb6`).
- Dependabot holds major updates of pyarrow and duckdb (ADR 0027, `57fcee1`).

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
- Internal working notes (handoff, operations, plans, learning notes) and the AI-assistant
  rules are kept out of the public repository.
- Doc fixes: `privacy.md` states the ADR 0025 byline exception; repo map and handoff
  heading updated.

### Removed
- Dead code (`report_as_dict`, `relative_source`, `stepDecimals`) and the Vite starter
  assets.

## [1.0.1] – 2026-11-16 — demo polish

### Added
- One exact "Built by" + first-name byline on the demo header, allowed by the privacy
  rules in that file only (ADR 0025, `c5ff427`).
- Results tab section "Robustness checks" (now "Stress tests"), built from the committed
  band, deferral and budget files (`aac2c42`).

### Fixed
- Verdict for alerts before and after the early-warning window but not in it
  (`early_and_late`; `17d0dc8`).
- In-chart labels placed clear of lines, alert dots and each other on every chart
  (`6dbfb4f`, `f8a28a3`).
- Phone layout at 375 px and a meta description (`577d2dd`); verdict badges wrap inside
  the patient cards (`7054d1b`).

## [1.0.0] – 2026-11-15 — robustness checks and reporting

### Added
- ADR 0024 with pass/fail criteria fixed before any result (`dde30a4`).
- `sepsiscope analyses bands`: metrics within ICU-stay bands (`ddc9a33`, `f006de4`;
  results `f4916f9`).
- `sepsiscope analyses deferral`: class-conditional conformal deferral (`2be5261`,
  `7840b03`; results `99db7b1`).
- `sepsiscope analyses budgets`: 2/5/10 % alert budgets, lead-time distribution and
  subgroup CIs (`25806cd`, `98b5d88`; results `0f7e53c`).
- `sepsiscope reproduce`: every result from the verified dataset in one command
  (`1a9fa39`); byte-identical re-run check (`4303b3a`) with a committed manifest
  (`974df78`).
- Model card, datasheet and TRIPOD+AI checklist (`6b81158`, `8999351`, `9d07012`).
- In-repository privacy scan helpers and their positive control (`87149f4`).

### Fixed
- Demo: threshold label clear of the onset and selected-hour lines; LightGBM headline cards
  match the others (`d26f621`, `85ad73b`).

## Pre-1.0 development

### Model, trust layer and demo (2026-11-13 to 2026-11-14)

#### Added
- ADR 0022 (`28207fd`).
- LightGBM model and `sepsiscope train` (`adaf2d3`); Optuna tuning per ADR 0021 with the
  tuned parameters committed (`fa80252`, `17693a0`).
- Calibration (Platt headline, isotonic sensitivity) and per-alert explanations
  (`8aa1efa`, `fd11d65`).
- LightGBM in `sepsiscope evaluate` with paired difference CIs; results and explanation
  summaries (`5b19d94`, `885cafd`).
- Ablation feature sets, ablation runner and hospital drift summary (`89b4cf3`,
  `4aee807`); post-hoc exploratory analysis (`0ae5993`).
- MLflow tracking without personal paths (`268ed78`).
- Local demo: data, API on 127.0.0.1 with security headers, verdict rules, what-if
  budgets, and the React dashboard with replay, reasons panel, results, dark mode and
  self-hosted IBM Plex fonts (`dd309c1` to `a8df413`); WCAG 2.2 contrast check
  (`71bfa1d`).

#### Changed
- No personal name in tracked files (ADR 0023, `53af03d`); commit-name rule (`5ee8e50`);
  guard blocks `models/` and `data/demo/` (`35721cf`).

#### Fixed
- opentelemetry-api/sdk 1.45.2 and semantic-conventions 0.66b2 (CVE-2026-126360,
  `a4c7efa`); 500 errors keep the security headers (`503be85`); independent scan fixes
  (`0f75ed5`, `8ab0604`).

### Features, baselines and evaluation (2026-11-13)

#### Added
- ADRs 0018-0021: NEWS2 oxygen item, strict external validation as the headline,
  deferral metrics, tuning protocol (`4e083ba`).
- Causal hourly features with a tracked feature schema (`6b0b659`).
- Baselines: modified NEWS2 (max 17), SIRS, modified qSOFA (max 2) and logistic regression
  (`4eab545`, `feb25ea`).
- Metrics library with hand-computed fixtures (`e49ac67`).
- `sepsiscope evaluate`: strict external validation, deployment adaptation and result
  files (`3bd5a43`).
- Traceability from the protocol to code, tests and results (`c8414e6`).

### Security lockdown (2026-11-13)

#### Changed
- Toolchain minimums: uv 0.13.4, Python 3.13.18, Node 26.13.1; CI prints and enforces them
  (ADR 0017).
- Security upgrades: pillow 13.0.0, mlflow 3.18.0, certifi 2026.10.23, virtualenv 21.15.6,
  filelock 4.2.10, gitpython 3.2.1, pyasn1 0.6.5, soupsieve 4.1, tornado 6.6.1; web:
  react and react-dom 19.3.1, vite 8.3.5, oxlint 1.89.0, @types/node 26.6.5; setup-uv
  v10.3.3; `uv_build <0.14`. EDA figures are byte-identical after the upgrade.
- `sepsiscope doctor` prints only the OS family and CPU architecture.
- `privacy-audit` is strict by default (`--no-strict` for the lenient view; `acbc9ac`).

#### Added
- gitleaks: pre-commit hook and a checksum-verified CI job over the full history.
- ADR 0017.

### Privacy hardening (2026-10-22)

#### Added
- `src/sepsiscope/audit/`: one set of privacy rules for the pre-commit guard, the git
  hooks, CI and the new `sepsiscope privacy-audit` command (masked output) (ADR 0016).
- New rules: Linux and Windows home paths, ID-like number patterns, notebook outputs and
  metadata, and an optional gitignored local denylist.
- `commit-msg` hook (no AI trailers, nothing personal) and `pre-push` hook (`+0000`
  offsets, allowed identities); CI checks every pushed commit the same way.
- ADR 0016.

#### Changed
- All commits are made with `TZ=UTC` from 2026-10-22 on.
- `CLAUDE.md` holds project-neutral rules only; local notes kept out of the repository.
- Docs reworded to be neutral and OS-neutral; other-project references and
  machine-specific notes removed. ADRs 0001, 0003, 0006 and 0008 amended
  (privacy wording only; decisions unchanged).
- CI runs the privacy guard after installing the package and checks out full history.
- `.gitignore` covers local-only files, MLflow artifacts, SQLite stores, logs and web coverage.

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
- Commit `a9e3027` ("add cleaning rules table and pandera schemas") also contains
  `src/sepsiscope/data/build.py`; its title under-describes it. History was not rewritten.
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
