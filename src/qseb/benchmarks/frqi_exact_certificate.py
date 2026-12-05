"""Exact-binomial finite-look FRQI certificate with simultaneous coverage."""

import math
from collections.abc import Sequence

from scipy.special import betaincinv

from qseb.benchmarks.frqi_certificate import _intensity, certify


def exact_certificate(
    zeros: Sequence[int],
    ones: Sequence[int],
    *,
    checkpoints: Sequence[int],
    maximum: int,
    delta: float = 0.05,
    tolerance: float = 0.5,
) -> dict:
    """Replace Hoeffding intervals with equal-tail Clopper–Pearson intervals.

    The same predeclared familywise error budget applies to all looks and
    addresses. Assumes independent copies of one fixed measured distribution.
    """
    result = certify(
        zeros, ones, checkpoints=checkpoints, maximum=maximum, delta=delta, tolerance=tolerance
    )
    tail = delta / (2 * len(zeros) * len(checkpoints))
    if tail == 0:
        raise ValueError("tail probability underflow")
    result["certified"] = True
    for z, o, row in zip(zeros, ones, result["intervals"], strict=True):
        if z + o == 0:
            result["certified"] = False
            continue
        lo = float(betaincinv(o, z + 1, tail)) if o else 0.0
        # Complementary quantile avoids loss of precision in 1 - tail.
        hi = 1 - float(betaincinv(z, o + 1, tail)) if z else 1.0
        if not (math.isfinite(lo) and math.isfinite(hi) and 0 <= lo <= hi <= 1):
            raise ArithmeticError("invalid beta quantile")
        lower = _intensity(lo, maximum)
        upper = _intensity(hi, maximum)
        radius = max(row["estimate"] - lower, upper - row["estimate"])
        row.update(lower=lower, upper=upper, radius=radius)
        result["certified"] = result["certified"] and radius <= tolerance
    return result
