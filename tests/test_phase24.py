"""Offline checks for adaptive classification without evaluation labels."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase24

    return phase24


def test_separated_windows(phase):
    phase.frozen()
    planned = phase.a.read("phase24-plan.json")
    assert len(planned) == 6 and sum(map(len, planned.values())) == 20
    for f, points in planned.items():
        old = list(phase.a.boxes(f))
        for i in (19, 21, 22, 23):
            old.extend((r, c, 706, 706) for r, c in phase.a.read(f"phase{i}-plan.json")[f])
        for r, c in points:
            assert phase.a.clear(r, c, old)
            old.append((r, c, 706, 706))


def test_feature_mask_and_planes(phase):
    volume = np.zeros((62, 3, 4), dtype="u1")
    volume[30] = np.arange(12).reshape(3, 4)
    volume[31] = volume[30] * 3
    volume[32] = 255
    valid = volume[30] < 11
    np.testing.assert_allclose(phase.features(volume, volume[30] / 10, valid), [16, 0.95])


def test_inclusive_counts(phase):
    s = np.array([0, 0.001, 0.12, 0.235, 0.234999, 0.5, 0.9])
    y = np.array([0, 1, 1, 0, 1, 1, 0], bool)
    curve = phase.curve(s, y)
    for i in range(500):
        np.testing.assert_array_equal(curve[i], phase.prev.classify(s, y, (i + 1) / 1000))


def test_bounds_and_rounding(phase):
    x = np.array([[-10, 10], [10, -10], [0.5, 0]])
    model = dict(center=[0, 0], scale=[1, 1], params=[330, 60, -60])
    assert [phase.predict(v, model) for v in x] == [120, 500, 360]
    assert phase.thresholds(x[-1], [300, 15, 30]).item() == 308
    assert phase.thresholds(x[-1], [301, 15, 30]).item() == 308


def test_ties_and_fallback(phase):
    x = np.ones((2, 2))
    good = phase.train(x, np.tile([100, 0, 10, 5], (2, 500, 1)))
    assert good["params"] == (150, -15, -15) and good["fixed"] == 500
    assert good["scale"] == [1, 1]
    bad = phase.train(x, np.tile([70, 30, 10, 5], (2, 500, 1)))
    assert bad["params"] is None and phase.predict(x[0], bad) == bad["fixed"] == 235


def test_bootstrap_empty_fragment(phase):
    g = phase.gains({"x": [[1, 0, 0, 0], [1, 0, 0, 0]], "y": [[1, 0, 1, 1], [1, 0, 0, 2]]})
    assert g["ci"] == [0.5, 0.5] and g["without"]["y"] is None
    assert g["macro_recall"] == [0.5, 1.0]
