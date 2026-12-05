# 0031 — Repository hygiene

**Date:** 2026-12-05 · **Status:** Accepted · **Replaces** ADRs 0016, 0023 and 0029 ·
**Does not change** `docs/protocol.md`

## Context
SepsiScope is built on clinical data. Its repository must never hold patient-level data,
trained models, credentials or personal information about contributors, and the record of
when the protocol and the pre-registered criteria were written must stay trustworthy.

## Decision
- **One rule set.** `src/sepsiscope/audit/` holds every rule; the pre-commit hook, the
  `commit-msg` and `pre-push` hooks, CI and `sepsiscope privacy-audit` all call it.
- **Files.** Blocked: patient data and derived tables, trained models and tracking stores,
  environment files, files over 1 MB, images outside `reports/figures/`, `web/public/`
  and `docs/img/hero.png`, image metadata, notebook outputs, absolute home paths, and email
  addresses other than the project's noreply address, `@example.*` placeholders and GitHub
  bot addresses.
- **Commits.** Author and committer use the noreply address (or a GitHub bot identity);
  dates carry a `+0000` offset; subjects follow Conventional Commits (at most 72
  characters); no AI co-author or tool trailers. Changes land by fast-forward (ADR 0030).
- **Local values.** Each contributor may keep personal values and patterns in a gitignored
  `.privacy-denylist.local`; the same hooks and the audit apply it, CI never sees it.
- **Names.** No personal name in tracked files; copyright is held by "SepsiScope
  contributors" (ADR 0026). One exception: the demo byline (ADR 0025).
- **Secrets.** gitleaks runs on staged changes and over the full history in CI.
- **History.** History is not rewritten. It was cleaned once before the first public
  release; commit IDs differ from copies made before 2026-11-30.

## Consequences
- `uv run pre-commit install` once per clone installs all hooks.
- `git commit --no-verify` or `git push --no-verify` still fails in CI.
- `uv run sepsiscope privacy-audit` checks the tree, every historical blob, messages,
  identities, offsets and ref names, with masked output.
