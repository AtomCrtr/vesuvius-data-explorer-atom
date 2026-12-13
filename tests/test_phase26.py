"""Offline geometry, rank and matching checks."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase26

    return phase26


def test_registration_all_shifts(phase):
    phase.frozen()
    x = np.random.default_rng(42).random((1, 1024, 1024)).astype("f4")
    for offset in [(0, 0), *phase.SHIFTS.values()]:
        got = phase.grid(x, lambda v: v[0].astype(float), offset)
        np.testing.assert_array_equal(got, x[0][phase.CORE])


def test_top_masks_ties(phase):
    valid = np.ones((20, 20), bool)
    valid[0, 0] = False
    np.testing.assert_array_equal(np.flatnonzero(phase.top(np.ones(valid.shape), valid)), [1, 2, 3])


def test_texture(phase):
    y, x = np.indices((128, 128))
    assert phase.texture(x)["coherence"][64, 64] == pytest.approx(1)
    assert not phase.texture(np.zeros_like(y))["gradient"].any()
    assert phase.largest(np.eye(8, dtype=bool)) == 1
    assert phase.largest(x < 0) is None


def test_common_score_bins(phase):
    s = np.repeat([0.24, 0.26, 0.38], 200)
    fp = np.arange(600) % 200 < 100
    tp = ~fp & (s < 0.3)
    result = phase.compare({"contrast": s}, fp, tp, s)
    assert result["strata"] == 2
    assert result["covered"] == [200, 200]
    assert result["contrast"] == pytest.approx([0.25, 0.25])
    assert phase.compare({"contrast": s}, fp, ~fp & (np.arange(600) < 149), s)["weight"] == 0


def test_vote_has_no_additions(phase):
    valid = np.ones((20, 20), bool)
    idx = np.arange(400).reshape(valid.shape)
    truth = idx < 100
    first = idx < 200
    features = phase.texture(idx)
    row = phase.analyse(
        [first, valid, idx < 150, idx >= 200], valid, truth, ~truth, features, idx / 400
    )
    assert row["before"] == [200, 100, 0, 100]
    assert row["after"] == [250, 50, 0, 100]
    assert row["fp_votes"] == [0, 50, 50, 0]
    assert phase.summary([row])["passes"]


def test_no_detection(phase):
    valid = np.ones((20, 20), bool)
    none = ~valid
    r = phase.analyse([none] * 4, valid, valid, none, phase.texture(none), none)
    result = phase.summary([r])
    assert result["kept_tp"] is None and not result["passes"]
