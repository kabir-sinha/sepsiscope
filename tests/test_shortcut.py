"""Post-hoc time-in-ICU analysis (ADR 0032): hand-checked synthetic cohorts and the files."""

from __future__ import annotations

import json

import numpy as np
import pytest

from sepsiscope.config import REPO_ROOT, load_config
from sepsiscope.evaluation import metrics as m
from sepsiscope.evaluation.run import Cohort
from sepsiscope.evaluation.shortcut import (
    calibration_intercept_slope,
    clock_threshold,
    cooldown_table,
    first_alert_summary,
    lgbm_point_metrics,
    notifications,
    onset_band,
    onset_hours,
    stay_length,
)

RESULTS = REPO_ROOT / "reports" / "results"


def _cohort(lengths: list[int]) -> np.ndarray:
    return np.repeat(np.arange(len(lengths)), lengths)


def test_clock_threshold_keeps_the_budget_and_never_splits_ties() -> None:
    hours = np.tile(np.arange(10), 2)  # two patients, hours 0..9
    assert clock_threshold(hours, 0.2) == (8.0, 0.2)  # t >= 8: 4 of 20 rows
    # t >= 8 would be 20 % (> 15 %) and the two t = 8 rows cannot be split: t >= 9.
    assert clock_threshold(hours, 0.15) == (9.0, 0.1)


def test_onset_hours_and_bands() -> None:
    patient = _cohort([30, 30])
    labels = np.zeros(60, dtype=np.int64)
    labels[18:30] = 1  # first label row 18, onset 24
    onset = onset_hours(labels, patient, 2)
    assert onset[0] == 24 and np.isinf(onset[1])
    got = onset_band(np.array([5, 24, 47.9, 48, 95, 96, 200, np.inf]))
    assert got.tolist() == [0, 1, 1, 2, 2, 3, 3, -1]


def _first_alert_cohort() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # Five patients of 40 hours. P0-P3 septic from row 20 (onset 26, window [14, 26]).
    patient = _cohort([40] * 5)
    labels = np.zeros(200, dtype=np.int64)
    alerts = np.zeros(200, dtype=bool)
    for p in range(4):
        labels[40 * p + 20 : 40 * p + 40] = 1
    alerts[[5, 20]] = True  # P0: first alert early; new episode at 20
    alerts[[40 + 15, 40 + 16]] = True  # P1: first alert inside the window
    alerts[80 + 10 : 80 + 27] = True  # P2: one long episode from hour 10 through onset
    alerts[120 + 26] = True  # P3: first alert exactly at onset
    alerts[160 + 3] = True  # P4: never septic
    return labels, alerts, patient


def test_first_ever_in_window_and_new_episode() -> None:
    s = first_alert_summary(*_first_alert_cohort())
    assert s["timely_detections"] == 4
    assert s["first_alert_before_window"] == 2  # P0, P2
    assert s["first_alert_before_window_share"] == pytest.approx(0.5)
    assert s["first_alert_in_window"] == 1  # P1
    assert s["first_alert_at_onset"] == 1  # P3
    assert s["new_episode_in_window"] == 2  # P0 (hour 20), P1 (hour 15)
    assert s["median_first_alert_lead_hours"] == pytest.approx(13.5)  # 21, 11, 16, 0


def test_cooldown_zero_is_every_alerting_hour() -> None:
    labels, alerts, patient = _first_alert_cohort()
    assert np.array_equal(notifications(alerts, patient, 0), alerts)
    rows = cooldown_table(labels, alerts, patient, np.ones((3, 5), dtype=np.int32))
    k0 = rows[0]
    assert k0["k_hours"] == 0 and k0["notifications"] == int(alerts.sum())
    ev = m.patient_events(labels, alerts, patient)
    assert k0["false_notifications_per_100_patient_days"] == pytest.approx(
        m.event_metrics(ev)["false_alerts_per_100_patient_days"]
    )
    # Window [onset - 12, onset - 1]: P3's only alert is at onset, so 3 of 4 detected.
    assert k0["timely_detections"] == 3 and k0["sensitivity"] == pytest.approx(0.75)


def test_cooldown_six_hours_by_hand() -> None:
    patient = _cohort([30, 30])
    alerts = np.zeros(60, dtype=bool)
    alerts[[0, 1, 2, 7, 8, 14, 20]] = True  # patient 0
    alerts[30] = True  # patient 1: a new patient starts without a cooldown
    got = np.flatnonzero(notifications(alerts, patient, 6)).tolist()
    # 1, 2 within 6 h of 0; 7 is 7 h after 0; 8 within; 14 is 7 h after 7; 20 is only
    # 6 h after 14 (14 lies in the previous 6 hours 14..19), so it is suppressed.
    assert got == [0, 7, 14, 30]


def test_intercept_zero_and_slope_one_when_perfectly_calibrated() -> None:
    probs, labels = [], []
    for p in np.arange(1, 10) / 10:
        positives = round(p * 1000)
        probs.append(np.full(1000, p))
        labels.append(np.r_[np.ones(positives), np.zeros(1000 - positives)])
    intercept, slope = calibration_intercept_slope(np.concatenate(probs), np.concatenate(labels))
    assert intercept == pytest.approx(0.0, abs=1e-9)
    assert slope == pytest.approx(1.0, abs=1e-9)


def test_stay_length_counts() -> None:
    import pandas as pd

    frame = pd.DataFrame(
        {
            "pid": np.repeat(["a", "b", "c"], [50, 100, 61]),
            "SepsisLabel": np.r_[np.zeros(50), np.zeros(99), [1], np.zeros(61)].astype(int),
        }
    )
    out = stay_length(Cohort.of(frame))
    assert out["non_septic"] == {
        "patients": 2,
        "at_least_48_hours": 2,
        "at_least_60_hours": 1,
        "at_least_72_hours": 0,
        "at_least_96_hours": 0,
    }
    assert out["septic"]["patients"] == 1 and out["septic"]["at_least_96_hours"] == 1


@pytest.mark.parametrize("direction", ["A2B", "B2A"])
def test_committed_file_matches_the_headline(direction: str) -> None:
    doc = json.loads((RESULTS / f"shortcut_{direction}.json").read_text("utf-8"))
    head = json.loads((RESULTS / f"lgbm_{direction}.json").read_text("utf-8"))
    strict = head["strict_external"]
    lgbm = doc["time_only_control"]["lgbm"]
    assert doc["bootstrap_resamples"] == 1000 and doc["seed"] == 42
    assert lgbm["threshold"] == strict["threshold"]
    assert lgbm["point"] == pytest.approx(strict["point"], abs=1e-9)
    clock = doc["time_only_control"]["clock"]
    assert clock["source_validation_alert_rate"] <= doc["alarm_budget"]
    assert doc["cooldown"][0]["notifications"] > doc["cooldown"][-1]["notifications"]


@pytest.mark.data
@pytest.mark.parametrize("direction", ["A2B", "B2A"])
def test_real_data_lgbm_block_equals_the_committed_headline(direction: str) -> None:
    """Runs only when the feature tables and models are present (never in CI)."""
    cfg = load_config()
    data_dir, models_dir = REPO_ROOT / cfg.paths.data_dir, REPO_ROOT / cfg.paths.models_dir
    if not (models_dir / f"lgbm_{direction}" / "model.txt").is_file():
        pytest.skip("trained models not present")
    if not any((data_dir / "processed").glob("features*")):
        pytest.skip("feature tables not present")
    got = lgbm_point_metrics(direction, cfg, data_dir, REPO_ROOT / cfg.paths.splits_dir, models_dir)
    head = json.loads((RESULTS / f"lgbm_{direction}.json").read_text("utf-8"))
    strict = head["strict_external"]
    assert got["threshold"] == strict["threshold"]
    for key, value in strict["point"].items():
        assert got[key] == pytest.approx(value, abs=1e-9), key
