"""Check adaptive cost, prefix accounting and disjoint evaluation."""

import numpy as np
import pytest

from qseb.benchmarks.frqi_adaptive_budget import (
    CAPS,
    INITIAL,
    LOOKS,
    certificate,
    cost,
    feasible_states,
    forecast,
    run_policy,
)
from qseb.benchmarks.frqi_adaptive_campaign import evaluation_corpora, prefixes_for
from qseb.benchmarks.frqi_certificate_campaign import corpus
from qseb.benchmarks.frqi_exact_campaign import fresh_corpus
from qseb.benchmarks.frqi_noise_campaign import noise_corpus


def test_disjoint_corpus():
    development, test = evaluation_corpora()
    old = corpus() + fresh_corpus() + noise_corpus()
    used = {(g["side"], tuple(np.ravel(g["image"]))) for g in old}
    fresh = {(g["side"], tuple(np.ravel(g["image"]))) for g in test}
    assert len(development) == len(test) == len(fresh) == 12
    assert not used.intersection(fresh)


def test_forecast_does_not_change_observations():
    counts = np.array([[60, 4], [40, 24], [24, 40], [4, 60]])
    observed = ((10, 4096), (20, 4096), counts)
    predicted = forecast(observed, 2, 768)
    assert predicted[2].sum() == 1024
    assert np.all(predicted[2] >= counts)
    assert counts.sum() == 256
    assert predicted[:2] == observed[:2]
    calibrated = forecast(observed, 0, 12288)
    assert calibrated[0][1] == 16384
    assert calibrated[0][0] >= 10
    assert calibrated[1] == observed[1]


@pytest.mark.parametrize("policy", ["balanced", "width"])
@pytest.mark.parametrize("cap", CAPS)
def test_adaptive_path_accounting(policy, cap):
    group = evaluation_corpora()[1][0]
    prefixes, raw, _ = prefixes_for(group, 2, 0, "test")
    assert len(raw) == len({r["seed"] for r in raw}) == 15
    assert sum(r["shots"] for r in raw) == CAPS[-1]
    state, result, path, _ = run_policy(prefixes, cap, policy)
    assert path[0]["state"] == INITIAL
    assert path[-1]["state"] == state
    assert cost(state) <= cap
    assert all(r["cost"] <= cap for r in path)
    for previous, current in zip(path[:-1], path[1:], strict=True):
        difference = np.subtract(current["state"], previous["state"])
        assert sorted(difference) == [0, 0, 1]
        assert not previous["certified"]
    observed = tuple(prefixes[i][j] for i, j in enumerate(state))
    assert result == certificate(observed)
    if not result["certified"]:
        assert all(
            j + 1 == len(LOOKS[i]) or cost(state) + LOOKS[i][j + 1] - LOOKS[i][j] > cap
            for i, j in enumerate(state)
        )
    assert state in feasible_states(cap)
