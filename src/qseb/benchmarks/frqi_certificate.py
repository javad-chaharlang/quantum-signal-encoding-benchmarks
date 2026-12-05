"""Finite-checkpoint simultaneous FRQI readout bounds for ideal IID shots."""

import math
from collections.abc import Sequence
from numbers import Integral


def _intensity(p: float, maximum: int) -> float:
    return maximum * (2 / math.pi) * math.asin(math.sqrt(p))


def certify(
    zeros: Sequence[int],
    ones: Sequence[int],
    *,
    checkpoints: Sequence[int],
    maximum: int,
    delta: float = 0.05,
    tolerance: float = 0.5,
) -> dict:
    """Certify max absolute intensity error at a predeclared cumulative checkpoint.

    The counts must come from the same IID FRQI state at all checkpoints.
    Bounds concern the measured distribution; they do not correct device bias.
    Unseen addresses never certify. All checkpoints and delta are fixed in advance.
    """
    if (
        len(zeros) == 0
        or len(zeros) != len(ones)
        or not isinstance(maximum, Integral)
        or maximum <= 0
        or not 0 < delta < 1
        or not math.isfinite(tolerance)
        or tolerance < 0
    ):
        raise ValueError("invalid address counts or confidence parameters")
    if (
        not checkpoints
        or any(not isinstance(s, Integral) or s <= 0 for s in checkpoints)
        or any(a >= b for a, b in zip(checkpoints[:-1], checkpoints[1:], strict=True))
    ):
        raise ValueError("checkpoints must be positive, strictly increasing integers")
    if any(not isinstance(c, Integral) or c < 0 for c in (*zeros, *ones)):
        raise ValueError("counts must be nonnegative integers")
    shots = sum(zeros) + sum(ones)
    if shots not in checkpoints:
        raise ValueError("cumulative total is not a predeclared checkpoint")
    log_factor = math.log(2 * len(zeros) * len(checkpoints)) - math.log(delta)
    intervals = []
    certified = True
    for z, o in zip(zeros, ones, strict=True):
        n = z + o
        if n == 0:
            intervals.append(
                {"estimate": None, "lower": 0.0, "upper": float(maximum), "radius": None}
            )
            certified = False
            continue
        p = o / n
        h = math.sqrt(log_factor / (2 * n))
        estimate = _intensity(p, maximum)
        lower = _intensity(max(0.0, p - h), maximum)
        upper = _intensity(min(1.0, p + h), maximum)
        radius = max(estimate - lower, upper - estimate)
        intervals.append(
            {"estimate": estimate, "lower": lower, "upper": upper, "radius": radius}
        )
        certified = certified and radius <= tolerance
    return {"shots": int(shots), "certified": certified, "intervals": intervals}
