# 0030 — Changes land on `main` by fast-forward only

**Date:** 2026-12-04 · **Status:** Accepted · **Does not change** `docs/protocol.md`

## Context
Every commit on `main` must carry a `+0000` offset and an allowed identity (ADR 0016); the
CI commit check and `test_cli_on_this_repository_is_masked` enforce this. GitHub's web
buttons do not respect it: for pull request #5, GitHub's synthetic merge commit
(`refs/pull/5/merge`, `9ca4d70`) was stamped with the local time zone of the person who
opened the page (a non-UTC offset), and the `python` check failed on it. "Create a merge commit",
"Squash and merge" and "Rebase and merge" all write new commits on GitHub's side in the
same way, so any of them would put a non-UTC commit on `main`.

## Decision
- **Landing:** a change reaches `main` only as a fast-forward to the pull request's tested
  head commit, pushed from the maintainer's terminal after all required checks (`python`,
  `gitleaks`, `web`) are green:
  `TZ=UTC git push origin <sha>:refs/heads/main`. No new commit is created, so the commits
  on `main` are exactly the ones that were checked.
- **No web buttons:** GitHub's Merge, Squash and Rebase buttons are never used.
- **CI tests the branch tip:** for pull requests, the `python` job checks out
  `github.event.pull_request.head.sha` instead of the synthetic merge commit.
- **Behind branches:** a branch that is behind `main` is rebased locally (with `TZ=UTC`)
  and pushed again; for a Dependabot pull request, comment `@dependabot rebase` first.

## Alternatives
- *Merge commits created locally and pushed:* possible, but a fast-forward keeps the
  history linear and adds no commit that CI has not seen.
- *Rely on GitHub to stamp UTC:* not under the project's control; #5 shows it does not.

## Consequences
The protect-main ruleset blocks direct pushes, so the maintainer needs a bypass for the
fast-forward push and uses it only once the pull request's checks are green. GitHub marks
the pull request as merged when its head commit reaches `main`; the commit IDs on `main`
and in the pull request are the same.
