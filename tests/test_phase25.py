"""Diagnostic tests on synthetic signals only."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase25

    return phase25


def test_protocol_and_factorial(phase):
    phase.frozen()
    prep = {"w2_mean_u16": 8, "w2_std_u16": 2}
    assert phase.settings(prep, 10, 3) == dict(
        W2=(8, 2), center=(10, 2), scale=(8, 3), both=(10, 3)
    )
    with pytest.raises(ValueError):
        phase.settings(prep, 10, 0)


def test_ties_and_average_precision(phase):
    x = np.array([0.5, 0.5, 0.75, 0.2])
    truth = np.array([1, 0, 1, 0], bool)
    roc, ap = phase.ranking(x, truth)
    assert roc == pytest.approx(0.875)
    assert ap == pytest.approx((1 + 2 / 3) / 2)
    assert phase.ranking(x, truth & False) == (None, None)


def test_known_image_shift(phase):
    rng = np.random.default_rng(42)
    truth = rng.random((180, 180)) > 0.8
    ct = np.where(truth, 10, 200).astype("u1")
    ir = np.roll(ct, (8, -16), (0, 1))
    result = phase.alignment(truth, ir, ct, np.ones_like(truth))
    assert len(result["shifts"]) == 81
    for mode in ("ir_auc", "gradient_r"):
        best = result[mode + "_best"]
        assert (best["dy"], best["dx"]) == (8, -16)
        assert best[mode] == pytest.approx(1)


def test_uninformative_image(phase):
    mask = np.ones((96, 96), bool)
    img = np.ones(mask.shape, "u1")
    result = phase.alignment(mask, img, img, mask)
    assert result["ir_auc_best"] is None
    assert result["gradient_r_best"] is None
    with pytest.raises(ValueError):
        phase.alignment(mask, img[1:], img, mask)


def test_more_detections_is_not_enough(phase):
    ref = phase.prev.metrics([100, 0, 10, 0])
    assert phase.useful(ref, phase.prev.metrics([97, 3, 7, 3]))
    assert not phase.useful(ref, phase.prev.metrics([96, 4, 0, 10]))
    assert not phase.useful(ref, phase.prev.metrics([97, 3, 9, 1]))
    assert not phase.useful(ref, ref)
