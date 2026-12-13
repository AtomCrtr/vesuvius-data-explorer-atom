import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase27

    return phase27


def test_masked_offset(phase):
    rng = np.random.default_rng(42)
    a = rng.normal(size=(64, 64))
    b = 3 * np.roll(a, (3, -4), axis=(0, 1)) + 10
    m = rng.random(a.shape) > 0.2
    s = phase.surface(a, b, m, (16, 16, 32), 6)
    p = phase.peak(s)
    assert (p["dy"], p["dx"]) == (3, -4)
    assert p["score"] == pytest.approx(1)
    box = np.s_[16:48, 16:48]
    assert p["zero"] == pytest.approx(np.corrcoef(a[box][m[box]], b[box][m[box]])[0, 1])


def test_no_texture(phase):
    a = np.ones((32, 32))
    with pytest.raises(ValueError):
        phase.surface(a, a, a, (8, 8, 16), 4)


def test_agreement(phase):
    p = dict(dx=0, dy=2, score=0.12)
    q = dict(p, dy=9)
    assert phase.consistent(p, p, [q, p, p, p])
    assert not phase.consistent(p, q, [p] * 4)
    assert not phase.consistent(p, p, [p, p, q, q])
    assert not phase.consistent(dict(p, score=0.09), p, [p] * 4)
    edge = dict(p, dy=32)
    assert not phase.consistent(edge, edge, [edge] * 4)


def test_weighted_changes(phase):
    labels = np.zeros((100, 100), bool)
    labels[50, 50] = True
    y = np.array([49, 49, 50])
    x = np.array([50, 50, 50])
    m = phase.changes(labels, y, x)
    assert phase.at(m, 1, 0) == dict(dy=1, dx=0, gain=2, loss=1, net=1)
    assert phase.at(m, 0, 0)["net"] == 0
    assert phase.bounds(m)["4"]["best"]["net"] == 1
    assert phase.bounds(m)["4"]["worst"]["net"] == -1


def test_zero_preferred_on_ties(phase):
    m = np.zeros((2, 65, 65), dtype=int)
    assert phase.bounds(m)["32"]["best"] == phase.at(m, 0, 0)
