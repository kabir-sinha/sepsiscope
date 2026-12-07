# Contributing to SepsiScope

Thank you for helping. SepsiScope is a research prototype on public ICU data; it is not for
clinical use. Please read the [code of conduct](CODE_OF_CONDUCT.md) first.

## Security issues
Do **not** open an issue for a security problem. Report it privately through GitHub's
private vulnerability reporting, as described in [SECURITY.md](SECURITY.md).

## Setup
Prerequisites: Python 3.13, [uv](https://docs.astral.sh/uv/) 0.13 and Node 26. On macOS,
LightGBM also needs the OpenMP runtime `libomp` (for example `brew install libomp`).

```bash
uv sync --locked --all-extras
```

```bash
uv run pre-commit install
```

```bash
cd web && npm ci && cd ..
```

`pre-commit install` adds the pre-commit, commit-msg and pre-push hooks (privacy guard,
ruff, mypy, gitleaks, commit checks). The data is never needed for the tests.

## Checks to run before a pull request
```bash
uv run pytest
```

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy src
```

```bash
uv run pre-commit run --all-files
```

```bash
cd web && npm run lint && npm run build && cd ..
```

If you change anything that produces results, also run the byte check described in the
README ("Reproducibility").

## Workflow: branch and pull request
`main` is protected: every change goes through a pull request, and CI (`python`,
`gitleaks`, `web`) must pass before it can be merged.

1. Create a branch from `main` (for example `fix/verdict-wording` or `docs/model-card`).
2. Make small commits (see below).
3. Push the branch and open a pull request; fill in the template.
4. Large changes: open an issue first so the approach can be agreed before you write code.

### How changes land on `main`
`main` only moves by fast-forward (ADR 0030). Once a pull request's checks are green, the
maintainer pushes its tested head commit from a terminal:

```bash
TZ=UTC git push origin <sha>:refs/heads/main
```

GitHub's Merge, Squash and Rebase buttons are never used: they create new commits stamped
with a local time zone, which the commit check rejects. If a branch is behind `main`,
rebase it locally with `TZ=UTC` and push it again; for a Dependabot pull request, comment
`@dependabot rebase` first.

## Commit messages
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):
  `type(scope): summary`, with the type one of `feat`, `fix`, `docs`, `build`, `ci`,
  `chore`, `test`, `refactor`, `perf`, `style`, `revert`.
- Subject line at most 72 characters; explain the *why* in the body.
- No co-author trailers or tool attribution lines.
- Commit dates in UTC (`+0000`): commit with `TZ=UTC`, for example
  `TZ=UTC git commit`, or set `TZ=UTC` in the shell you use for git. The pre-push hook
  and CI reject other offsets.

## Privacy rules (enforced by the hooks and CI)
- **No data:** never commit the PhysioNet files, Parquet files, per-patient outputs,
  trained models or anything under `data/` or `models/`. Patient IDs must not appear in
  code, docs or results.
- **No screenshots:** images belong only in `reports/figures/`, `web/public/` and the README
  image; screenshot file names and image metadata are blocked.
- **No personal information:** no names, email addresses (other than GitHub's noreply
  address), home paths, hostnames, device details or account details in files, commit
  messages, pull-request titles, bodies or branch names.
- No pickle files; models are LightGBM text plus JSON.

## Project rules
- The evaluation protocol (`docs/protocol.md`) is frozen; a change needs a new ADR in
  `docs/decisions/`.
- Features at hour *t* use only hours up to *t*; splits are patient-level.
- Tests never use the network.

## Licence
By contributing you agree that your code is licensed under Apache-2.0 and your
documentation, figures and results under CC BY 4.0 (see the README, "Licence").

## Troubleshooting
- If a browser's HTTPS-only mode blocks the local demo on plain-HTTP localhost, open the
  address in a normal window.
