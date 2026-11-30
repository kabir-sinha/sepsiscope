# 0017 — Security lockdown: patched toolchain, package fixes, gitleaks

**Date:** 2026-11-13 · **Status:** Accepted · **Does not change** `docs/protocol.md`

## Context
Security advisories published after the data stage affected the toolchain (uv trusting a
compromised root certificate, CPython, Node and git security releases) and several
locked Python packages (pillow, mlflow, certifi, virtualenv and others). Server-side
secret scanning is not relied on for this repository, so secrets must be caught locally
and in CI. Older commits still held personal wording and local timezone offsets
(ADR 0016 recorded them as known).

## Decision
- **Toolchain minimums.** uv `>=0.13.4,<0.14` (`[tool.uv] required-version`), Python
  `>=3.13.18,<3.14` (`requires-python`), Node `>=26.13.1`. The project stays on Python 3.13
  even though uv 0.13 defaults to 3.15. CI prints the resolved versions and fails below
  these minimums. Local tools are upgraded one Homebrew formula at a time, without a
  global upgrade, cleanup or dependent upgrades.
- **Package fixes** come only from official releases, through `uv lock
  --upgrade-package` for the flagged packages (no unrelated upgrades). Dependabot pull
  requests are applied locally with `TZ=UTC` and then closed. `pip-audit` and `npm audit`
  must both report zero.
- **gitleaks.** A pre-commit hook runs the system binary on staged changes (redacted). A
  CI job downloads the official release at a pinned version and verifies both the tarball
  and the release's checksums file against SHA-256 values written in the workflow, then
  scans the full history. No third-party action is used.

## Amendment (2026-11-13): security floors
The Dependabot alert list was cross-checked against `uv.lock`: every alerted package is at
or above its patched release; `nbconvert` was the only one below (7.17.1 < 7.17.2) and was
upgraded on its own. Every package upgraded for security in this batch now has a floor in
`[tool.uv] constraint-dependencies` at the version locked today (certifi, filelock,
gitpython, mlflow, mlflow-skinny, mlflow-tracing, nbconvert, pillow, pyasn1, soupsieve,
tornado, virtualenv). Constraints only restrict versions and never add packages, so a
later `uv lock` cannot silently fall back below a patched release; uv records them in
`uv.lock`. ([uv settings: constraint-dependencies](https://docs.astral.sh/uv/reference/settings/#constraint-dependencies))

## Alternatives
- A third-party gitleaks action: rejected in favour of a pinned, checksum-verified binary.

## Consequences
- Every clone needs uv 0.13.4 or newer, Python 3.13.18 or newer and, for the web app,
  Node 26.13.1 or newer.
- gitleaks must be installed locally for the pre-commit hook.

## Sources
[uv required-version](https://docs.astral.sh/uv/reference/settings/#required-version) ·
[astral-sh/setup-uv README](https://github.com/astral-sh/setup-uv) ·
[gitleaks releases](https://github.com/gitleaks/gitleaks/releases) ·
[Pillow 13.0.0 release notes](https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html)
