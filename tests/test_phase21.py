"""Offline local alignment checks with synthetic CT profiles."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase21

    return phase21


def test_holdout(phase):
    phase.frozen()
    planned = phase.a.read("phase21-plan.json")
    assert len(planned) == 6 and sum(map(len, planned.values())) == 28
    for f, points in planned.items():
        old = list(phase.a.boxes(f)) + [
            (r, c, 706, 706) for r, c in phase.a.read("phase19-plan.json")[f]
        ]
        for r, c in points:
            assert phase.a.clear(r, c, old)
            old.append((r, c, 706, 706))


def test_sloping_interface(phase):
    y, x = np.indices((96, 384))
    target = (x - 191.5) / 96
    z = np.arange(24, 41)[:, None, None]
    profile = 20000 + 10000 / (1 + np.exp((z - 32 - target) / 0.8))
    field, median, valid = phase.registration(profile, np.ones_like(x, bool))
    assert valid.all()
    assert median == pytest.approx(32, abs=0.01)
    assert np.abs(field[:, 48:-48] - target[:, 48:-48]).max() < 0.05


def test_no_texture_or_boundary(phase):
    mask = np.ones((32, 32), bool)
    for profile in (
        np.ones((17, 32, 32)),
        np.broadcast_to((np.arange(24, 41) < 26)[:, None, None], (17, 32, 32)),
    ):
        field, median, valid = phase.registration(profile, mask)
        assert not valid.any() and not field.any() and median is None


def test_clipping_and_mask(phase):
    mask = np.ones((80, 512), bool)
    mask[:10] = False
    z = np.arange(24, 41)[:, None, None]
    surface = np.where(np.indices(mask.shape)[1] < 256, 28, 36)
    field, _, _ = phase.registration(1 / (1 + np.exp(z - surface)), mask)
    assert (field[~mask] == 0).all()
    assert field.min() == -3 and field.max() == 3


def test_resampling(phase):
    from phase11_window import moments_u8

    z, y, x = np.indices((49, 12, 12))
    block = (1000 + 80 * (z + 8) + 20 * y + 4 * x).astype("u2")
    grid = np.array(np.meshgrid([1.5, 4.25], [3.25, 8.5], indexing="ij"))
    prep = dict(w2_mean_u16=3000, w2_std_u16=500)
    for offset in (0, -2.5, 2.5):
        actual = phase.resample(block, [32.25], grid, np.full((12, 12), offset, dtype=float), prep)
        expected = moments_u8(1000 + 80 * (32.25 + offset) + 20 * grid[0] + 4 * grid[1], 3000, 500)
        np.testing.assert_array_equal(actual[0], expected)


def test_paired_statistics(phase):
    stats = phase.summarize({"x": (0.6, 0.5), "y": (0.4, 0.7)})
    assert stats["gain"] == pytest.approx(0.1)
    assert stats["without"]["x"] == pytest.approx(0.3)
    assert stats["ci"] == pytest.approx([-0.1, 0.3])
