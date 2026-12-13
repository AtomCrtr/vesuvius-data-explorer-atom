"""Offline checks for phase 22 review maps."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase22

    return phase22


def test_holdout(phase):
    phase.frozen()
    planned = phase.a.read("phase22-plan.json")
    assert len(planned) == 6 and sum(map(len, planned.values())) == 26
    for f, points in planned.items():
        old = list(phase.a.boxes(f))
        for i in (19, 21):
            old.extend((r, c, 706, 706) for r, c in phase.a.read(f"phase{i}-plan.json")[f])
        for r, c in points:
            assert phase.a.clear(r, c, old)
            old.append((r, c, 706, 706))


def test_flip_alignment(phase):
    vol = np.random.default_rng(42).random((1, 512, 512)).astype("f4")
    x, y, w = phase.paired(vol, lambda tile: tile[0].astype(float))
    np.testing.assert_array_equal(x, vol[0])
    np.testing.assert_array_equal(x, y)
    assert (w > 0).all()


def test_masked_smoothing(phase):
    a = np.full((64, 64), 0.25)
    b = a + 0.125
    b[:4] = np.nan
    valid = np.ones_like(a, bool)
    valid[:, 0] = False
    d = phase.review_maps(a, b, valid)
    assert d["valid"].sum() == 60 * 63
    assert np.isnan(d["mirror"][:4]).all()
    for k, target in (("mirror", 0.125), ("margin", 0.5)):
        np.testing.assert_allclose(d[k][d["valid"]], target)
        assert not (d[k + "_top"] & ~d["valid"]).any()
        assert d[k + "_top"].sum() == 60 * 63 // 5


def test_ties(phase):
    valid = np.ones((5, 5), bool)
    valid[0, 1] = False
    picks = phase.top_fifth(np.ones((5, 5)), valid)
    assert np.flatnonzero(picks).tolist() == [0, 2, 3, 4]


def test_error_types_and_threshold(phase):
    truth = np.zeros(2000, bool)
    truth[:1000] = True
    pred = np.full(2000, 0.5)
    pred[:400] = 0.4
    picks = np.arange(2000) < 400
    maps = dict(
        original=pred,
        valid=np.ones_like(truth),
        mirror_top=picks,
        margin_top=~np.roll(~picks, 1000),
    )
    r = phase.captures(maps, truth, np.zeros_like(truth))
    assert r["all"] == dict(count=1400, mirror=400, margin=400)
    assert r["fn"] == r["far"] == dict(count=400, mirror=400, margin=0)
    assert r["fp"] == dict(count=1000, mirror=0, margin=400)
    assert r["both"] == r["all"]


def test_balanced_recall(phase):
    groups = {
        "A": {i: dict(all=dict(count=1000, mirror=400, margin=100)) for i in range(3)},
        "B": {0: dict(all=dict(count=100, mirror=0, margin=20))},
    }
    r = phase.summary(groups, "all")
    assert r["mirror"] == pytest.approx(0.2)
    assert r["margin"] == pytest.approx(0.15)
    assert r["over_margin"]["without"]["A"] == pytest.approx(-0.2)
    assert phase.summary(groups, "fn")["regions"] == 0
