"""Check disjoint evaluation corpus and common-prefix comparison."""

import numpy as np

from qseb.benchmarks.frqi_certificate_campaign import CHECKPOINTS, _analytic_sampler, corpus
from qseb.benchmarks.frqi_exact_campaign import compare_trial, fresh_corpus


def test_fresh_corpus_disjoint():
    old = {(g["side"], tuple(np.ravel(g["image"]))) for g in corpus()}
    groups = fresh_corpus()
    new = {(g["side"], tuple(np.ravel(g["image"]))) for g in groups}
    assert len(groups) == len(new) == 48
    assert not old.intersection(new)


def test_paired_trial():
    group = fresh_corpus()[0]
    sample, _, _ = _analytic_sampler(group["image"])
    result = compare_trial(group, 0, sample)
    for method in ("hoeffding", "exact"):
        qualifying = (r["shots"] for r in result["looks"] if r[method]["certified"])
        first = next(qualifying, CHECKPOINTS[-1])
        assert result["decisions"][method]["shots"] == first
    assert sum(np.sum(r["batch_counts"]) for r in result["looks"]) == CHECKPOINTS[-1]
