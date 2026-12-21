# 0032 — Post-hoc time-in-ICU analysis

**Date:** 2026-12-21 · **Status:** Accepted · **Does not change** `docs/protocol.md`
(adds an exploratory analysis; the headline model, threshold and results are unchanged)

## Context
The cumulative "measurements so far" counts (`<var>__n`) dominate the model's explanations,
and a cumulative count grows with every recorded hour in the ICU. ICU length of stay is
excluded from the features (protocol section 3), but the counts can still carry it. The
pre-specified band check (ADR 0024) already showed the collapse rule triggering in the band
after 96 hours (AUROC 0.565 in A2B and 0.587 in B2A, both more than 0.1 below the overall
value). This analysis asks how much of the headline skill time in the ICU alone explains.
It was defined after the headline results were known, so it is exploratory.

## Decision
`sepsiscope analyses shortcut` (`src/sepsiscope/evaluation/shortcut.py`) writes
`reports/results/shortcut_{A2B,B2A}.json`. It uses the saved LightGBM models, the Platt
calibrators and the committed thresholds, with no retraining or tuning. It covers every
patient of the unseen hospital, with 1,000 patient-level bootstrap resamples (seed 42) and
paired CIs. Per direction:

- **Time-only control.** A "clock" scores each hour by its recorded hour index `t` (0-based
  row within the patient). Its threshold comes from `metrics.budget_threshold` on the
  source validation patients at the 5 % budget, the same split and rule as the headline
  threshold. On the target, the clock and LightGBM are compared on utility, AUROC, AUPRC,
  alert rate, timely sensitivity and median lead, using the protocol's metric functions.
  LightGBM must reproduce the committed `lgbm_{direction}.json` to within 1e-9, or the run
  fails. The file reports the paired utility difference LightGBM − clock with its 95 % CI.
- **Onset bands.** Event-metric patients (septic, excluding those positive from row 0),
  grouped by onset = first label row + 6 recorded hours: [0, 24), [24, 48), [48, 96),
  [96, ∞). For each band: n, timely detections and sensitivity with CI, for LightGBM and
  the clock.
- **First alert** (LightGBM). Among timely detections, it counts first-ever alerts:
  - before onset − 12, with their share;
  - in [onset − 12, onset − 1];
  - at onset.

  It also counts detections with a new alert episode (an alert at h and none at h − 1)
  starting in [onset − 12, onset − 1], and gives the median first-ever lead.
- **Calibration** (LightGBM, Platt):
  - the Brier score;
  - the calibration intercept (slope fixed at 1) and slope (joint fit), from a
    deterministic Newton fit on logit(p);
  - over the alerting hours: mean predicted probability against the observed label rate,
    with a bootstrap CI of the gap.
- **Cooldown** (LightGBM). An alerting hour notifies only if there was no notification in
  the previous k hours, for k = 0, 6, 12 and 24 (k = 0 notifies every alerting hour). For
  each k: notifications, false notifications per 100 never-septic patient-days, and
  event-metric patients with a notification in [onset − 12, onset − 1].
- **Stay length** (descriptive, both hospitals). Never-septic and septic patients with at
  least 48, 60, 72 and 96 recorded hours.

The analysis is a step of `sepsiscope reproduce` (after alert-quality), and both files are
in the byte-check manifest.

## Consequences
- The protocol, the headline model, its threshold and the headline results are unchanged
  and remain primary. These results are reported as exploratory and never replace them.
- Tests in `tests/test_shortcut.py` cover the definitions on hand-checked cohorts. A
  real-data test, which skips when the data is absent, checks the LightGBM block against
  the committed headline.
- Changing any definition needs a new ADR.
