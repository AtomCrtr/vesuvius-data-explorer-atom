from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase28

    return phase28


def test_corner_and_repeated_pixels(phase):
    mask = np.zeros((13, 13), bool)
    mask[3, 3] = True
    y = np.array([5, 6, 6])
    x = np.array([6, 7])
    distance = phase.outside(mask, y, x, 3)
    np.testing.assert_array_equal(distance, [[3, 4]] * 3)
    for r in range(4):
        np.testing.assert_array_equal(phase.audit(mask, y, x, r), distance > r)


def test_empty_annotation(phase):
    axis = np.arange(4, 8)
    d = phase.outside(np.zeros((12, 12), bool), axis, axis, 4)
    assert np.isinf(d).all()


def test_no_truncated_search(phase):
    with pytest.raises(ValueError):
        phase.outside(np.zeros((12, 12), bool), np.arange(4), np.arange(4), 1)


def test_strict_votes_and_radius(phase):
    scores = np.ones((4, 2, 3))
    scores[1, 0, 1] = 0.22
    scores[0, 1, 1] = 0
    d = np.array([[32, 33, 33], [0, 40, 41]])
    valid = np.ones_like(d, dtype=bool)
    valid[1, 2] = False
    row = phase.measure(scores, valid, d, np.arange(2), np.arange(3))
    assert row["counts"]["0"] == [0, 0, 1, 2]
    assert row["counts"]["32"] == [0, 0, 1, 1]
    assert row["largest"] == 1 and not row["cases"]


def test_diagonal_and_tie(phase):
    mask = np.eye(3, dtype=bool)
    score = np.ones((3, 3))
    score[0, 0] = 0
    axis = np.arange(10, 13)
    row = phase.catalog(mask, score, axis, axis, minimum=3)
    assert row["components"] == 1
    assert row["cases"][0]["native_yx"] == [11, 11]
    assert row["cases"][0]["core_box"] == [0, 0, 3, 3]
