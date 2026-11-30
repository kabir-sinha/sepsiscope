# Changelog

Notable changes per release. Dates are ISO 8601. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
  `5e96c46`).
- Dependencies: ruff 0.17.5, typer 0.29.1, fastapi 0.162.6, types-pyyaml
  6.0.12.20261113, hypothesis 6.170.15 and vite 8.3.8 (`05bee1d`, `965ef59`, `b943ceb`,
  `2dd6023`, `0e84bc8`).
- Documentation is organised per release; internal planning labels were removed.
- `SECURITY.md` covers supported versions, scope and what to include in a report.
- Package version aligned with the release tags (was `0.1.0` in `pyproject.toml`).

### Fixed
- Demo: singular wording for counts of one ("1 hour", "1 false alarm"; `e209241`).
- Demo: the selected patient and hour are kept when switching tabs (`69f22e5`).
- CI commit check: when the previous tip is not in the checkout, every commit reachable
  from the pushed tip is checked instead of failing (`9db4b08`).

### Removed
- `sepsiscope report`, a placeholder command that did nothing.

## [1.1.1] – 2026-11-16

### Changed
- Results section renamed "Stress tests" (`236cc00`); README in a plainer, factual tone
  (`3c1f908`).
- Dependency updates from Dependabot, applied and tested locally: fastapi 0.162.2, typer
  0.29.0, ruff 0.17.4 and the web dependencies (`1bca308`, `e01db3f`, `1c4c612`,
  `4f70448`).
- Dependabot holds major updates of pyarrow and duckdb (ADR 0027, `09d7cc9`).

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
  rules in that file only (ADR 0025, `ca2c8ca`).
- Results tab section "Robustness checks" (now "Stress tests"), built from the committed
  band, deferral and budget files (`897a522`).

### Fixed
- Verdict for alerts before and after the early-warning window but not in it
  (`early_and_late`; `d326e36`).
- In-chart labels placed clear of lines, alert dots and each other on every chart
  (`161cbd0`, `922a8e7`).
- Phone layout at 375 px and a meta description (`b0c5f88`); verdict badges wrap inside
  the patient cards (`406394b`).

## [1.0.0] – 2026-11-15 — robustness checks and reporting

### Added
- ADR 0024 with pass/fail criteria fixed before any result (`2206f41`).
- `sepsiscope analyses bands`: metrics within ICU-stay bands (`5adb79f`, `2c5851f`;
  results `102c05e`).
- `sepsiscope analyses deferral`: class-conditional conformal deferral (`28d458e`,
  `0e1282a`; results `5505417`).
- `sepsiscope analyses budgets`: 2/5/10 % alert budgets, lead-time distribution and
  subgroup CIs (`e80a73f`, `2c75afd`; results `d31c268`).
- `sepsiscope reproduce`: every result from the verified dataset in one command
  (`b111f22`); byte-identical re-run check (`ceb9dbb`) with a committed manifest
  (`bbcc7c5`).
- Model card, datasheet and TRIPOD+AI checklist (`5550a70`, `78b5894`, `056d6c6`).
- In-repository privacy scan helpers and their positive control (`c889f2a`).

### Fixed
- Demo: threshold label clear of the onset and selected-hour lines; LightGBM headline cards
  match the others (`86d25e9`, `4c3afb9`).

## Pre-1.0 development

### Model, trust layer and demo (2026-11-13 to 2026-11-14)

#### Added
- ADR 0022 (`4d62fff`).
- LightGBM model and `sepsiscope train` (`75e3b4e`); Optuna tuning per ADR 0021 with the
  tuned parameters committed (`9b370e4`, `c53fd5c`).
- Calibration (Platt headline, isotonic sensitivity) and per-alert explanations
  (`5002aaf`, `a98e33a`).
- LightGBM in `sepsiscope evaluate` with paired difference CIs; results and explanation
  summaries (`052f782`, `43770cc`).
- Ablation feature sets, ablation runner and hospital drift summary (`d50c296`,
  `f6038d6`); post-hoc exploratory analysis (`dc071f1`).
- MLflow tracking without personal paths (`ab39c1c`).
- Local demo: data, API on 127.0.0.1 with security headers, verdict rules, what-if
  budgets, and the React dashboard with replay, reasons panel, results, dark mode and
  self-hosted IBM Plex fonts (`ec62c5a` to `5c7a3c2`); WCAG 2.2 contrast check
  (`e614afe`).

#### Changed
- No personal name in tracked files (ADR 0023, `7d3942d`); commit-name rule (`6d3f874`);
  guard blocks `models/` and `data/demo/` (`3eaa228`).

#### Fixed
- opentelemetry-api/sdk 1.45.2 and semantic-conventions 0.66b2 (CVE-2026-126360,
  `223e775`); 500 errors keep the security headers (`fcafd65`); independent scan fixes
  (`f29f18b`, `6f6846e`).

### Features, baselines and evaluation (2026-11-13)

#### Added
- ADRs 0018-0021: NEWS2 oxygen item, strict external validation as the headline,
  deferral metrics, tuning protocol (`e9b1953`).
- Causal hourly features with a tracked feature schema (`39e8e9e`).
- Baselines: modified NEWS2 (max 17), SIRS, modified qSOFA (max 2) and logistic regression
  (`5c6ac72`, `7f4a191`).
- Metrics library with hand-computed fixtures (`643af1b`).
- `sepsiscope evaluate`: strict external validation, deployment adaptation and result
  files (`eff58ec`).
- Traceability from the protocol to code, tests and results (`2ff05dd`).

### Security lockdown (2026-11-13)

#### Changed
- Toolchain minimums: uv 0.13.4, Python 3.13.18, Node 26.13.1; CI prints and enforces them
  (ADR 0017).
- Security upgrades: pillow 13.0.0, mlflow 3.18.0, certifi 2026.10.23, virtualenv 21.15.6,
  filelock 4.2.10, gitpython 3.2.1, pyasn1 0.6.5, soupsieve 4.1, tornado 6.6.1; web:
  react and react-dom 19.3.1, vite 8.3.5, oxlint 1.89.0, @types/node 26.6.5; setup-uv
  v10.3.3; `uv_build <0.14`. EDA figures are byte-identical after the upgrade.
- `sepsiscope doctor` prints only the OS family and CPU architecture.
- `privacy-audit` is strict by default (`--no-strict` for the lenient view; `a4e97dc`).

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
