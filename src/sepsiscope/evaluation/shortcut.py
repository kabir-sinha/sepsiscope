"""POST-HOC, EXPLORATORY analysis (not pre-specified; the headline model, threshold and
results are unchanged).

Question: how much of the headline model's skill is time in the ICU? The cumulative
"measurements so far" counts dominate the explanations and grow with every recorded hour,
and the pre-specified band check (ADR 0024) already showed performance collapsing after
96 hours. This module reuses the saved LightGBM models, their Platt calibrators and the
committed headline thresholds exactly as ``alert_quality`` does (no retraining, no
tuning), on every patient of the unseen hospital, with the protocol's patient-level
bootstrap (1,000 resamples, headline seed). Per direction it records (ADR 0032):

a) ``time_only_control``: a "clock" whose score is the recorded hour index ``t``,
   thresholded on the source validation patients by the headline budget rule, next to
   LightGBM (checked against ``lgbm_{direction}.json``), and the paired utility difference;
b) ``onset_bands``: timely detection by onset time ([0, 24), [24, 48), [48, 96), [96, inf)
   recorded hours) for LightGBM and the clock;
c) ``first_alert``: whether a timely detection's first-ever alert came early, inside the
   12 hours before onset, or as a new alert episode in that window;
d) ``calibration``: Brier score, calibration intercept and slope, and predicted versus
   observed risk over the alerting hours;
e) ``cooldown``: notifications under a repeat-suppression policy (k = 0, 6, 12, 24 hours);
f) ``stay_length``: how many patients of each hospital stay at least 48 to 96 hours.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from sepsiscope.config import Config
from sepsiscope.evaluation import metrics as m
from sepsiscope.evaluation.run import (
    DIRECTIONS,
    RESAMPLES,
    Cohort,
    _metrics_block,
    _split_pids,
    prepare_models,
    target_context,
    write_json,
)
from sepsiscope.features.pipeline import read_features

NAME = "shortcut"
LABEL_TEXT = "POST-HOC, EXPLORATORY: how much of the skill is time in the ICU (ADR 0032)"
BANDS: tuple[tuple[float, float], ...] = ((0, 24), (24, 48), (48, 96), (96, np.inf))
COOLDOWNS: tuple[int, ...] = (0, 6, 12, 24)
STAY_HOURS: tuple[int, ...] = (48, 60, 72, 96)
EARLY = m.TIMELY_WINDOW_HOURS  # 12 hours before onset
TOLERANCE = 1e-9
DEFINITIONS: dict[str, str] = {
    "clock": "score = recorded hour index t (0-based row within the patient); threshold = "
    "metrics.budget_threshold on the source validation patients at the alarm budget",
    "event_metric_patients": "septic patients not positive from row 0 (as event_metrics)",
    "onset": "first label-1 row + 6, in recorded hours",
    "timely_detection": "protocol event metric: >= 1 alert in [onset - 12, onset]",
    "first_alert_before_window": "timely detections whose first-ever alert is before onset - 12",
    "first_alert_in_window": "timely detections whose first-ever alert is in [onset - 12, "
    "onset - 1]",
    "first_alert_at_onset": "timely detections whose first-ever alert is at onset",
    "new_episode_in_window": "timely detections with an alert episode (alert at h, none at "
    "h - 1 or h = 0) starting in [onset - 12, onset - 1]",
    "first_alert_lead_hours": "onset - first-ever alert hour, over timely detections",
    "brier": "mean squared difference between the Platt probability and the hourly label",
    "calibration_intercept": "a in logit P(y) = a + logit(p) (slope fixed at 1)",
    "calibration_slope": "b in logit P(y) = a + b logit(p) (joint Newton fit)",
    "alerting_hours_gap": "mean predicted probability minus observed label rate over "
    "alerting hours",
    "cooldown": "an alerting hour notifies only if no notification in the previous k hours; "
    "k = 0 notifies every alerting hour",
    "cooldown_timely": "event-metric patients with >= 1 notification in [onset - 12, onset - 1]",
    "false_notifications_per_100_patient_days": "notifications in never-septic patients "
    "per 100 of their patient-days",
}


# --- per-patient helpers ------------------------------------------------------------------


def _starts(patient: np.ndarray) -> np.ndarray:
    return np.flatnonzero(np.r_[True, patient[1:] != patient[:-1]])


def hour_index(patient: np.ndarray) -> np.ndarray:
    """0-based row within each patient (rows of a patient are contiguous and in order)."""
    if len(patient) == 0:
        return np.zeros(0, dtype=np.int64)
    out: np.ndarray = np.arange(len(patient)) - _starts(patient)[patient]
    return out


def onset_hours(labels: np.ndarray, patient: np.ndarray, n_patients: int) -> np.ndarray:
    """First label-1 row + 6 per patient (inf if never septic)."""
    hour = hour_index(patient)
    first = np.full(n_patients, np.inf)
    pos = labels == 1
    np.minimum.at(first, patient[pos], hour[pos])
    return first + m.ONSET_OFFSET_HOURS


def onset_band(onset: np.ndarray) -> np.ndarray:
    """Index into BANDS per patient; -1 for never-septic patients (onset = inf)."""
    out = np.full(len(onset), -1, dtype=np.int64)
    for i, (lo, hi) in enumerate(BANDS):
        out[(onset >= lo) & (onset < hi) & np.isfinite(onset)] = i
    return out


def event_patients(labels: np.ndarray, patient: np.ndarray) -> np.ndarray:
    """Septic patients not positive from row 0 (the event-metric population)."""
    ev = m.patient_events(labels, np.zeros(len(labels), dtype=bool), patient)
    out: np.ndarray = ev.septic & ~ev.from_row_zero
    return out


def clock_threshold(val_hours: np.ndarray, budget: float) -> tuple[float, float]:
    """The headline budget rule applied to the hour index (tie-safe, from the source)."""
    return m.budget_threshold(np.asarray(val_hours, dtype=np.float64), budget)


def _window_any(
    flags: np.ndarray, patient: np.ndarray, onset: np.ndarray, lo: float, hi: float
) -> np.ndarray:
    """Per patient: any flagged row with onset + lo <= hour <= onset + hi."""
    hour = hour_index(patient)
    keep = flags & (hour >= onset[patient] + lo) & (hour <= onset[patient] + hi)
    return np.bincount(patient[keep], minlength=len(onset)) > 0


def _wshare(x: np.ndarray, w: np.ndarray, mask: np.ndarray) -> float:
    total = float(w[mask].sum())
    return float(np.dot(w[mask], x[mask])) / total if total > 0 else float("nan")


# --- b) onset bands -----------------------------------------------------------------------


def onset_band_table(
    timely: dict[str, np.ndarray],
    band: np.ndarray,
    eligible: np.ndarray,
    weights: np.ndarray,
) -> list[dict[str, object]]:
    """n, timely detections and sensitivity (bootstrap CI) per onset band and model."""

    def stat(w: np.ndarray) -> dict[str, float]:
        return {
            f"{name}_{i}": _wshare(t, w, eligible & (band == i))
            for name, t in timely.items()
            for i in range(len(BANDS))
        }

    samples = m.bootstrap_samples(stat, weights)
    rows: list[dict[str, object]] = []
    for i, (lo, hi) in enumerate(BANDS):
        mask = eligible & (band == i)
        row: dict[str, object] = {"onset_hours": [lo, hi], "patients": int(mask.sum())}
        for name, t in timely.items():
            row[name] = {
                "timely_detections": int((t & mask).sum()),
                "sensitivity": _wshare(t, np.ones(len(t)), mask),
                "ci95": list(m.percentile_ci(samples[f"{name}_{i}"])),
            }
        rows.append(row)
    return rows


# --- c) first alert -----------------------------------------------------------------------


def first_alert_summary(
    labels: np.ndarray, alerts: np.ndarray, patient: np.ndarray
) -> dict[str, object]:
    """Where the first-ever alert of each timely detection falls relative to onset."""
    ev = m.patient_events(labels, alerts, patient)
    n = len(ev.septic)
    onset = onset_hours(labels, patient, n)
    hour = hour_index(patient)
    al = alerts.astype(bool)
    first = np.full(n, np.inf)
    np.minimum.at(first, patient[al], hour[al])
    detected = ev.timely & ev.septic & ~ev.from_row_zero
    before = detected & (first < onset - EARLY)
    within = detected & (first >= onset - EARLY) & (first <= onset - 1)
    at_onset = detected & (first == onset)
    prev = np.r_[False, al[:-1]] & (hour > 0)
    episode = al & ~prev
    new_episode = detected & _window_any(episode, patient, onset, -EARLY, -1)
    total = int(detected.sum())
    lead = onset[detected] - first[detected]
    return {
        "timely_detections": total,
        "first_alert_before_window": int(before.sum()),
        "first_alert_before_window_share": int(before.sum()) / total if total else float("nan"),
        "first_alert_in_window": int(within.sum()),
        "first_alert_at_onset": int(at_onset.sum()),
        "new_episode_in_window": int(new_episode.sum()),
        "median_first_alert_lead_hours": float(np.median(lead)) if total else float("nan"),
    }


# --- d) calibration -----------------------------------------------------------------------


def _logit(p: np.ndarray) -> np.ndarray:
    q = np.clip(np.asarray(p, dtype=np.float64), 1e-12, 1 - 1e-12)
    out: np.ndarray = np.log(q / (1 - q))
    return out


def logistic_newton(
    x: np.ndarray, y: np.ndarray, offset: np.ndarray, iterations: int = 100
) -> np.ndarray:
    """Logistic regression of y on the columns of x plus a fixed offset (Newton/IRLS)."""
    beta = np.zeros(x.shape[1])
    for _ in range(iterations):
        eta = offset + x @ beta
        mu = 1.0 / (1.0 + np.exp(-eta))
        grad = x.T @ (y - mu)
        hess = (x * (mu * (1 - mu))[:, None]).T @ x
        step = np.linalg.solve(hess, grad)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-12:
            break
    return beta


def calibration_intercept_slope(p: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Calibration intercept (slope fixed at 1) and slope (joint fit), logit scale."""
    lp = _logit(p)
    yy = np.asarray(y, dtype=np.float64)
    ones = np.ones((len(lp), 1))
    intercept = float(logistic_newton(ones, yy, lp)[0])
    slope = float(logistic_newton(np.c_[ones, lp], yy, np.zeros(len(lp)))[1])
    return intercept, slope


def calibration_summary(
    probs: np.ndarray,
    labels: np.ndarray,
    alerts: np.ndarray,
    patient: np.ndarray,
    weights: np.ndarray,
) -> dict[str, object]:
    n = int(patient.max()) + 1 if len(patient) else 0
    al = alerts.astype(bool)
    p_sum = np.bincount(patient[al], probs[al], minlength=n)
    y_sum = np.bincount(patient[al], labels[al].astype(np.float64), minlength=n)
    a_sum = np.bincount(patient[al], minlength=n).astype(np.float64)

    def gap(w: np.ndarray) -> dict[str, float]:
        hours = float(w @ a_sum)
        if hours == 0:
            return {"gap": float("nan")}
        return {"gap": float(w @ p_sum) / hours - float(w @ y_sum) / hours}

    intercept, slope = calibration_intercept_slope(probs, labels)
    ones = np.ones(n)
    hours = float(a_sum.sum())
    return {
        "brier": float(np.mean((probs - labels) ** 2)),
        "calibration_intercept": intercept,
        "calibration_slope": slope,
        "alerting_hours": int(hours),
        "alerting_mean_predicted": float(ones @ p_sum) / hours if hours else float("nan"),
        "alerting_observed_rate": float(ones @ y_sum) / hours if hours else float("nan"),
        "alerting_gap": gap(ones)["gap"],
        "alerting_gap_ci95": list(m.percentile_ci(m.bootstrap_samples(gap, weights)["gap"])),
    }


# --- e) cooldown --------------------------------------------------------------------------


def notifications(alerts: np.ndarray, patient: np.ndarray, k: int) -> np.ndarray:
    """An alerting hour notifies only if no notification in the previous k hours."""
    al = np.asarray(alerts, dtype=bool)
    if k == 0:
        return al.copy()
    hour = hour_index(patient)
    out = np.zeros(len(al), dtype=bool)
    last_patient, last_hour = -1, -np.inf
    for i in np.flatnonzero(al):
        if patient[i] != last_patient:
            last_patient, last_hour = int(patient[i]), -np.inf
        if hour[i] - last_hour > k:
            out[i] = True
            last_hour = float(hour[i])
    return out


def cooldown_table(
    labels: np.ndarray, alerts: np.ndarray, patient: np.ndarray, weights: np.ndarray
) -> list[dict[str, object]]:
    ev = m.patient_events(labels, alerts, patient)
    n = len(ev.septic)
    onset = onset_hours(labels, patient, n)
    eligible = ev.septic & ~ev.from_row_zero
    clean = ~ev.septic
    rows: list[dict[str, object]] = []
    for k in COOLDOWNS:
        note = notifications(alerts, patient, k)
        per_patient = np.bincount(patient, note.astype(np.float64), minlength=n)
        timely = eligible & _window_any(note, patient, onset, -EARLY, -1)

        def stat(
            w: np.ndarray, per: np.ndarray = per_patient, tim: np.ndarray = timely
        ) -> dict[str, float]:
            days = float(w[clean] @ ev.hours[clean]) / 24.0
            false = float(w[clean] @ per[clean])
            return {
                "false_per_100_days": 100.0 * false / days if days > 0 else float("nan"),
                "sensitivity": _wshare(tim, w, eligible),
            }

        point = stat(np.ones(n))
        samples = m.bootstrap_samples(stat, weights)
        rows.append(
            {
                "k_hours": k,
                "notifications": int(note.sum()),
                "false_notifications": int(per_patient[clean].sum()),
                "false_notifications_per_100_patient_days": point["false_per_100_days"],
                "false_notifications_per_100_patient_days_ci95": list(
                    m.percentile_ci(samples["false_per_100_days"])
                ),
                "event_metric_patients": int(eligible.sum()),
                "timely_detections": int(timely.sum()),
                "sensitivity": point["sensitivity"],
                "sensitivity_ci95": list(m.percentile_ci(samples["sensitivity"])),
            }
        )
    return rows


# --- f) stay length -----------------------------------------------------------------------


def stay_length(cohort: Cohort) -> dict[str, object]:
    hours = np.bincount(cohort.patient, minlength=cohort.n_patients)
    septic = np.bincount(cohort.patient, cohort.labels, minlength=cohort.n_patients) > 0
    out: dict[str, object] = {}
    for name, group in (("non_septic", ~septic), ("septic", septic)):
        row: dict[str, int] = {"patients": int(group.sum())}
        for h in STAY_HOURS:
            row[f"at_least_{h}_hours"] = int((group & (hours >= h)).sum())
        out[name] = row
    return out


# --- a) time-only control and the direction document --------------------------------------


@dataclass(frozen=True)
class Committed:
    threshold: float
    point: dict[str, float]
    ci95: dict[str, list[float]]


def _committed(results_dir: Path, direction: str) -> Committed:
    doc = json.loads((results_dir / f"lgbm_{direction}.json").read_text(encoding="utf-8"))
    s = doc["strict_external"]
    return Committed(float(s["threshold"]), s["point"], s["ci95"])


def _close(a: float | None, b: float | None) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if np.isnan(a) and np.isnan(b):
        return True
    return abs(a - b) <= TOLERANCE


def check_against_committed(block: dict[str, object], committed: Committed) -> None:
    """LightGBM must reproduce the committed headline numbers (tolerance 1e-9)."""
    point = block["point"]
    ci95 = block["ci95"]
    assert isinstance(point, dict) and isinstance(ci95, dict)
    for key, value in committed.point.items():
        if not _close(point[key], value):
            raise ValueError(f"lgbm {key}: {point[key]} differs from the committed {value}")
    for key, pair in committed.ci95.items():
        if not all(_close(x, y) for x, y in zip(ci95[key], pair, strict=True)):
            raise ValueError(f"lgbm ci95 {key} differs from the committed headline")


def direction_document(
    direction: str,
    cfg: Config,
    data_dir: Path,
    splits_dir: Path,
    results_dir: Path,
    models_dir: Path,
) -> dict[str, object]:
    source_h, target_h = DIRECTIONS[direction]
    committed = _committed(results_dir, direction)
    source = read_features(data_dir, source_h)
    splits = _split_pids(splits_dir, source_h)
    (lgbm,) = prepare_models(["lgbm"], direction, cfg, source, splits, models_dir)
    if lgbm.threshold != committed.threshold:
        raise ValueError(f"lgbm {direction}: threshold differs from the headline")
    val = source[source["pid"].isin(splits["val"])]
    clock_thr, clock_val_rate = clock_threshold(val["t"].to_numpy(), cfg.alarm_budget)
    stays = {source_h: stay_length(Cohort.of(source[["pid", "SepsisLabel"]]))}
    del source, val  # one hospital in memory at a time

    target = target_context(
        read_features(data_dir, target_h), _split_pids(splits_dir, target_h), cfg.seed
    )
    full = target.full
    stays[target_h] = stay_length(full)
    weights = target.full_weights
    lgbm_scores = lgbm.scorer.score(full.frame)
    clock_scores = full.frame["t"].to_numpy(dtype=np.float64)

    lgbm_samples: dict[str, np.ndarray] = {}
    clock_samples: dict[str, np.ndarray] = {}
    lgbm_block = _metrics_block(
        full, lgbm_scores, lgbm.threshold, weights, target.full_reference, lgbm_samples
    )
    check_against_committed(lgbm_block, committed)
    clock_block = _metrics_block(
        full, clock_scores, clock_thr, weights, target.full_reference, clock_samples
    )
    diff = lgbm_samples["utility"] - clock_samples["utility"]
    lgbm_point = lgbm_block["point"]
    clock_point = clock_block["point"]
    assert isinstance(lgbm_point, dict) and isinstance(clock_point, dict)

    lgbm_alerts = lgbm_scores >= lgbm.threshold
    clock_alerts = clock_scores >= clock_thr
    n = full.n_patients
    onset = onset_hours(full.labels, full.patient, n)
    eligible = event_patients(full.labels, full.patient)
    timely = {
        "lgbm": m.patient_events(full.labels, lgbm_alerts, full.patient).timely,
        "clock": m.patient_events(full.labels, clock_alerts, full.patient).timely,
    }
    return {
        "direction": direction,
        "source": source_h,
        "target": target_h,
        "analysis": LABEL_TEXT,
        "status": "post-hoc, exploratory; the protocol, headline model, threshold and "
        "results are unchanged and remain primary",
        "alarm_budget": cfg.alarm_budget,
        "seed": cfg.seed,
        "bootstrap_resamples": RESAMPLES,
        "definitions": DEFINITIONS,
        "time_only_control": {
            "clock": {
                "threshold_hour": clock_thr,
                "source_validation_alert_rate": clock_val_rate,
                **_target_metrics(clock_block),
            },
            "lgbm": {
                "threshold": lgbm.threshold,
                "source_validation_alert_rate": lgbm.val_rate,
                "matches_committed_headline": True,
                **_target_metrics(lgbm_block),
            },
            "utility_difference_lgbm_minus_clock": {
                "point": float(lgbm_point["utility"] - clock_point["utility"]),
                "ci95": list(m.percentile_ci(diff)),
                "share_of_resamples_above_0": float(np.mean(diff > 0)),
            },
        },
        "onset_bands": onset_band_table(timely, onset_band(onset), eligible, weights),
        "first_alert": first_alert_summary(full.labels, lgbm_alerts, full.patient),
        "calibration": calibration_summary(
            lgbm.scorer.score(full.frame), full.labels, lgbm_alerts, full.patient, weights
        ),
        "cooldown": cooldown_table(full.labels, lgbm_alerts, full.patient, weights),
        "stay_length": {h: stays[h] for h in sorted(stays)},
    }


def _target_metrics(block: dict[str, object]) -> dict[str, object]:
    keys = ("patients", "septic_patients", "septic_from_row_zero", "rows", "point", "ci95")
    return {k: block[k] for k in keys}


def lgbm_point_metrics(
    direction: str,
    cfg: Config,
    data_dir: Path,
    splits_dir: Path,
    models_dir: Path,
) -> dict[str, float]:
    """LightGBM point metrics on the target, recomputed without a bootstrap (for tests)."""
    source_h, target_h = DIRECTIONS[direction]
    source = read_features(data_dir, source_h)
    (lgbm,) = prepare_models(
        ["lgbm"], direction, cfg, source, _split_pids(splits_dir, source_h), models_dir
    )
    del source
    full = Cohort.of(read_features(data_dir, target_h))
    ref = m.reference_utilities(full.labels, full.patient)
    block = _metrics_block(full, lgbm.scorer.score(full.frame), lgbm.threshold, None, ref)
    point = block["point"]
    assert isinstance(point, dict)
    return {"threshold": lgbm.threshold, **point}


def run(
    cfg: Config,
    data_dir: Path,
    splits_dir: Path,
    results_dir: Path,
    models_dir: Path,
) -> list[Path]:
    written: list[Path] = []
    for direction in DIRECTIONS:
        doc = direction_document(direction, cfg, data_dir, splits_dir, results_dir, models_dir)
        path = results_dir / f"{NAME}_{direction}.json"
        write_json(path, doc)
        written.append(path)
    return written
