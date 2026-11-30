# 0029 — One-time history clean-up before the first public release

**Date:** 2026-11-30 · **Status:** Accepted · **Amends** ADR 0023 ("history is not
rewritten") · **Does not change** `docs/protocol.md`

## Context
Before its first public release the repository's history still held files that were never
meant for readers of the project: day-to-day working notes, AI-assistant session notes and
rules, internal planning documents, an early `CODEOWNERS` file and the unused Vite starter
assets. All of them had already been removed from the tree, but every old version stayed
readable in the history. Seven sentences in four ADRs and two other files described an
early, superseded licence situation in wording that no longer applied, and many commit
messages used internal plan labels and task codes.

## Decision
The history was cleaned up **once**, before publication, with `git-filter-repo` 2.47.0:

- **20 paths removed from every commit:** `CLAUDE.md`, `docs/internal/**`,
  `docs/handoff.md`, `docs/ops.md`, `docs/plan/*`, `docs/learning/phase0.md`,
  `.github/CODEOWNERS`, `web/src/Timeline.tsx`, `web/public/icons.svg` and
  `web/src/assets/*`. Commits that only touched these paths became empty and were dropped
  (188 → 147 commits).
- **Seven sentences reworded in every historical version** (ADRs 0003, 0011 and 0026, the
  ADR index, `docs/tripod_ai.md` and `scripts/measure.py`). The decisions they record are
  unchanged.
- **Commit messages:** internal plan labels and task codes were removed from 33 messages;
  the change each commit makes is described as before.
- **Unchanged:** every author and committer name and email, every date (all `+0000`), and
  the content of every kept file apart from the seven sentences.
- **Tags** were re-created on the rewritten commits with their original dates;
  `v1.0.0-m5` is now `v1.0.0`.
- **Second pass, same day:** one privacy rule was renamed to "ID-number shape" and its
  test sample replaced by an obviously synthetic value that resembles no real ID format;
  the rule's pattern is unchanged. No commits were dropped.
- The result is published to a **new, empty repository**, so no pull-request reference or
  cached view of the old history remains. The maintainer keeps a private backup.

References to old commit IDs were updated in the same change: the changelog, ADRs 0023
and 0026, and the audit's `OLD_NAMES_UNTIL`. The CI commit check now checks every commit
reachable from the pushed tip when the previous tip is not in the checkout, instead of
failing.

## Alternatives
- **Keep the history as it was:** rejected; the removed notes are not useful to readers of
  the project and the old wording described a situation that no longer applies.
- **Squash everything into one commit:** rejected; it would lose the dated record that the
  protocol and the pre-registered criteria were written before the results.
- **Force-push into the existing repository:** rejected; GitHub keeps pull-request
  references to the old commits, so the old history would remain fetchable.

## Consequences
- Commit IDs differ from any copy made before 2026-11-30.
- This is a one-time step. From the first public release on, history is never rewritten
  (ADR 0023 applies again in full).
