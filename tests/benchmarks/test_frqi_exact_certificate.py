"""Independent coverage and boundary checks of exact-binomial intervals."""

import math

import pytest
from scipy.stats import binom

from qseb.benchmarks.frqi_certificate import certify
from qseb.benchmarks.frqi_exact_certificate import exact_certificate


@pytest.mark.parametrize("p", [0, 0.001, 0.01, 0.1, 0.5, 0.9, 0.99, 0.999, 1])
def test_enumerated_noncoverage(p):
    n = 100
    target = 30 / math.pi * math.asin(math.sqrt(p))
    fail = 0.0
    for o in range(n + 1):
        row = exact_certificate([n - o], [o], checkpoints=[n, 2 * n], maximum=15)["intervals"][0]
        if not row["lower"] - 1e-12 <= target <= row["upper"] + 1e-12:
            fail += binom.pmf(o, n, p)
    assert fail <= 0.025 + 1e-12


def test_boundary_improvement_and_missing():
    kwargs = {"checkpoints": [10000], "maximum": 15}
    exact = exact_certificate([10000], [0], **kwargs)
    old = certify([10000], [0], **kwargs)
    assert exact["certified"]
    assert exact["intervals"][0]["radius"] < old["intervals"][0]["radius"]
    assert exact["intervals"][0]["lower"] == 0
    assert not exact_certificate([10000, 0], [0, 0], **kwargs)["certified"]


def test_symmetry_and_error_budget():
    kw = {"checkpoints": [1000, 2000], "maximum": 15}
    a = exact_certificate([999], [1], **kw)["intervals"][0]
    b = exact_certificate([1], [999], **kw)["intervals"][0]
    assert a["lower"] == pytest.approx(15 - b["upper"])
    assert a["upper"] == pytest.approx(15 - b["lower"])
    single = exact_certificate([999], [1], checkpoints=[1000], maximum=15)["intervals"][0]
    assert a["radius"] > single["radius"]
