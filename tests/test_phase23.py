"""Offline checks for decision thresholds and calibration."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase23

    return phase23


def test_holdout(phase):
    phase.frozen()
    assert phase.get_fit()["threshold"] == 0.235
    planned = phase.a.read("phase23-plan.json")
    assert len(planned) == 6 and sum(map(len, planned.values())) == 22
    for f, points in planned.items():
        old = list(phase.a.boxes(f))
        for i in (19, 21, 22):
            old.extend((r, c, 706, 706) for r, c in phase.a.read(f"phase{i}-plan.json")[f])
        for r, c in points:
            assert phase.a.clear(r, c, old)
            old.append((r, c, 706, 706))


def test_inclusive_threshold(phase):
    y = np.array([0, 1, 1, 0, 1], bool)
    s = np.array([0, 0.235, 0.234, 0.235, 0.5])
    assert phase.classify(s, y, 0.235).tolist() == [1, 1, 1, 2]
    assert phase.metrics([1, 0, 0, 0])["precision"] is None
    assert phase.metrics([1, 0, 0, 0])["recall"] is None


def test_limits_ties_and_fallback(phase):
    curve = [
        phase.metrics(r)
        for r in [[95, 5, 0, 4], [97, 3, 1, 3], [98, 2, 1, 3], [98, 2, 1, 3], [99, 1, 2, 2]]
    ]
    assert phase.select(curve) == 3
    assert phase.acceptable(phase.metrics([194, 6, 0, 3]))
    assert not phase.acceptable(phase.metrics([194, 6, 1, 2]))
    assert phase.select([curve[0], phase.metrics([100, 0, 4, 0])]) == 1


def test_paired_resampling(phase):
    groups = {"a": [[4, 0, 0, 0], [4, 0, 0, 0]], "b": [[4, 0, 2, 2], [4, 0, 1, 3]]}
    g = phase.gains(groups)
    assert g["gain"] == 0.25 and g["ci"] == [0.25, 0.25]
    assert g["defined_draws"] < 9999 and g["without"]["b"] is None
    assert g["macro_recall"] == [0.5, 0.75]


def test_brier_and_calibration(phase):
    y = np.array([False, True, True, False])
    s = np.array([0.0, 1.0, 0.5, 0.5])
    result = phase.calibration_report(phase.calibration_bins(s, y))
    assert result["ece"] == 0 and result["brier"] == 0.125
    assert result["bins"][9]["count"] == 1
    assert result["bins"][5]["observed"] == 0.5


def test_monotonic_fit(phase):
    x = phase.logits(np.array([0.25, 0.75]))
    pars = phase.logistic(np.array([[100, 100], [25, 75], 100 * x]))
    assert pars["intercept"] == pytest.approx(0, abs=1e-6)
    assert pars["slope"] == pytest.approx(1)
    reverse = phase.logistic(np.array([[100, 100], [75, 25], 100 * x]))
    assert reverse["slope"] == pytest.approx(0, abs=1e-6)
