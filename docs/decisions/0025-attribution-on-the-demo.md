# 0025 — Attribution on the demo

**Date:** 2026-11-15 · **Status:** Accepted · **Narrows** ADR 0031 (one exception) ·
**Does not change** `docs/protocol.md`

## Context
The demo header carries a short author credit. ADR 0031 denies personal names in every
tracked file, so the credit needs one narrow, checked exception.

## Decision
- Exactly one byline is allowed: the text `Built by` followed by a first name, as small,
  muted text under the title in the demo header (`web/src/App.tsx`). Nothing else may
  follow the name on that line.
- The rules never contain the name. The hooks and `privacy-audit` build the allowed text
  at run time from the gitignored local file and accept it only in `web/src/App.tsx`, as
  the whole, exact text. Any other occurrence of the name, or the same text in any other
  file, is still a finding.
- `tests/test_attribution.py` reads the name from that one header line and fails if it
  appears in any other tracked file, or more than once in that file. It needs no local
  file, so it also runs in CI.
- Full names stay denied in every tracked file; commit metadata is unchanged (ADR 0031).

## Consequences
- The demo carries its credit; the rest of the repository stays name-free.
- Moving the header to another file needs a new ADR and a change of `ATTRIBUTION_FILE` in
  `src/sepsiscope/audit/denylist.py`.
