"""Offline checks for grid agreement and fragment-balanced evaluation."""

import numpy as np
import pytest


@pytest.fixture
def phase(monkeypatch):
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "docs/validation"))
    import phase20

    return phase20


def test_registration_and_ranks(phase):
    x = np.arange(1024**2).reshape(1, 1024, 1024)
    shifted = phase.shifted(x, lambda v: v[0])
    assert np.array_equal(shifted, x[0, 128:896, 128:896])
    valid = np.ones_like(x[0], dtype=bool)
    assert phase.agreement(x[0], shifted, valid) == pytest.approx(1)
    assert phase.agreement(x[0], -shifted, valid) == pytest.approx(-1)
    assert phase.agreement(x[0], shifted * 0, valid) is None


def test_selector(phase):
    assert phase.choose([phase.margin(None, 0.9)]) == "out"
    assert phase.choose([0.1, -0.1]) == "out"
    assert phase.choose([-0.9, 0.2, 0.1]) == "in"


def test_equal_fragment_weight(phase):
    choices, base = {}, {}
    for f, n in [("Frag1", 3), ("Frag3", 1)]:
        choices[f] = dict(choice="in", regions={i: dict(choice="out") for i in range(n)})
        base[f] = dict(
            regions={i: dict(T301=dict(out128=0.5, in128=1 if n == 1 else 0)) for i in range(n)}
        )
    result = phase.compare(choices, base, "T301")
    assert result["gain"] == 0
    assert result["without"] == {"Frag1": 0.5, "Frag3": -0.5}
