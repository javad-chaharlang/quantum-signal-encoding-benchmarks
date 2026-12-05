"""Validate campaign bookkeeping and the independent analytic sampling oracle."""

import numpy as np

from qseb.benchmarks.frqi_certificate_campaign import (
    CHECKPOINTS,
    REPEATS,
    _analytic_sampler,
    batch_seed,
    corpus,
    decisions,
    probabilities,
    trial,
)


def test_corpus_and_independent_seed_blocks():
    groups = corpus()
    assert len(groups) == 48
    assert sum(g["split"] == "validation" for g in groups) == 16
    assert sum(g["split"] == "test" for g in groups) == 32
    assert len({(g["side"], tuple(np.ravel(g["image"]))) for g in groups}) == 48
    seeds = {
        batch_seed(g["group"], r, look)
        for g in groups
        for r in range(REPEATS)
        for look in range(len(CHECKPOINTS))
    }
    assert len(seeds) == 5760
    np.testing.assert_allclose(probabilities([[0, 15]]), [0.5, 0, 0, 0.5], atol=1e-12)


def test_prefix_and_stopping_accounting():
    group = corpus()[0]
    sample, _, _ = _analytic_sampler(group["image"])
    row = trial(group, 0, sample)
    cumulative = np.zeros((4, 2), dtype=int)
    for look, expected in zip(row["looks"], CHECKPOINTS, strict=True):
        cumulative += np.array(look["batch_counts"])
        np.testing.assert_array_equal(cumulative, look["cumulative_counts"])
        assert cumulative.sum() == expected
    result = decisions(row, 65536)
    qualifying = [r["shots"] for r in row["looks"] if r["adaptive_family"]["certified"]]
    assert result["adaptive"]["shots"] == (min(qualifying) if qualifying else CHECKPOINTS[-1])
    assert result["fixed_cap"]["shots"] == CHECKPOINTS[-1]
    assert result["fixed_validation"]["shots"] == 65536
    for metrics in result.values():
        assert metrics["coverage"] == 1
        assert metrics["false_certificate"] == (
            metrics["certified"] and metrics["max_error"] > 0.5
        )
