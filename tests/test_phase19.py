"""Offline checks for the spatial comparison."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase19

    return phase19


def test_separation(phase):
    phase.check_plan()
    points = phase.read("phase19-plan.json")
    assert len(points) == 6 and sum(map(len, points.values())) == 33
    for f, origins in points.items():
        boxes = list(phase.boxes(f))
        for r, c in origins:
            assert phase.clear(r, c, boxes)
            boxes.append((r, c, 706, 706))


def test_matched_tiles(phase):
    calls = []
    volume = np.indices((1, 512, 512))[2].astype(float)

    def infer(tile):
        calls.append(tile[0, 0, 0])
        return np.full((256, 256), calls[-1])

    dense, sparse, weight = phase.combine(volume, infer)
    assert len(calls) == 9
    assert (weight > 0).all()
    assert np.all(sparse[:, :256] == 0) and np.all(sparse[:, 256:] == 256)
    assert 0 < dense[200, 200] < 128
    assert np.allclose(dense[:, :128], 0)


def test_auc_ties(phase):
    pos = np.array([True, True, False, False])
    assert phase.auc(np.array([1.0, 0.5, 0.5, 0.0]), pos, ~pos) == 0.875


def test_balanced_fragments(phase):
    def row(value):
        return dict(out128=value, in128=0.5, out256=0.5, in256=0.5)

    assert (
        phase.results([phase.results([row(1.0)] * 4), phase.results([row(0.0)])])["order128"] == 0
    )
