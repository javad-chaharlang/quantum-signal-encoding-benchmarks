"""FRQI target certificate under calibrated, independent color readout flips."""

from collections.abc import Sequence
from numbers import Integral

from scipy.special import betaincinv

from qseb.benchmarks.frqi_certificate import _intensity, certify


def _bounds(success, total, tail):
    lo = float(betaincinv(success, total - success + 1, tail)) if success else 0.0
    hi = 1 - float(betaincinv(total - success, success + 1, tail)) if success < total else 1.0
    if not 0 <= lo <= hi <= 1:
        raise ArithmeticError("invalid binomial endpoints")
    return lo, hi


def calibrated_certificate(
    zeros: Sequence[int],
    ones: Sequence[int],
    *,
    calibration_zero: tuple[int, int],
    calibration_one: tuple[int, int],
    checkpoints: Sequence[int],
    maximum: int,
    delta: float = 0.05,
    tolerance: float = 0.5,
    calibration_checkpoints: Sequence[int] | None = None,
) -> dict:
    """Bound ideal target intensity with independent asymmetric color flips.

    Each calibration tuple is (wrong color outcomes, total shots) for a
    known prepared color bit. Address readout and state preparation are
    assumed ideal. Calibration and target batches share one fixed channel.
    Half the familywise error budget covers both calibration intervals;
    the remaining half covers all target addresses and fixed checkpoints.
    """
    base = certify(
        zeros, ones, checkpoints=checkpoints, maximum=maximum, delta=delta, tolerance=tolerance
    )
    for wrong, total in (calibration_zero, calibration_one):
        if (
            not isinstance(wrong, Integral)
            or not isinstance(total, Integral)
            or total <= 0
            or not 0 <= wrong <= total
        ):
            raise ValueError("invalid calibration counts")
    if calibration_checkpoints is not None:
        if (
            not calibration_checkpoints
            or any(not isinstance(s, Integral) or s <= 0 for s in calibration_checkpoints)
            or any(
                a >= b
                for a, b in zip(
                    calibration_checkpoints[:-1], calibration_checkpoints[1:], strict=True
                )
            )
            or any(
                total not in calibration_checkpoints
                for _, total in (calibration_zero, calibration_one)
            )
        ):
            raise ValueError("invalid calibration checkpoints or cumulative total")
    cal_looks = 1 if calibration_checkpoints is None else len(calibration_checkpoints)
    cal_tail = delta / (8 * cal_looks)
    data_tail = delta / (4 * len(zeros) * len(checkpoints))
    if min(cal_tail, data_tail) <= 0:
        raise ValueError("tail probability underflow")
    a_lo, a_hi = _bounds(*calibration_zero, cal_tail)
    b_lo, b_hi = _bounds(*calibration_one, cal_tail)
    a = calibration_zero[0] / calibration_zero[1]
    b = calibration_one[0] / calibration_one[1]
    identified = a_hi + b_hi < 1
    rows = []
    certified = identified
    for z, o in zip(zeros, ones, strict=True):
        n = z + o
        if n == 0 or not identified:
            rows.append({"estimate": None, "lower": 0.0, "upper": float(maximum), "radius": None})
            certified = False
            continue
        q_lo, q_hi = _bounds(o, n, data_tail)
        raw_lo = (q_lo - a_hi) / (1 - b_lo - a_hi)
        raw_hi = (q_hi - a_lo) / (1 - b_hi - a_lo)
        lo, hi = max(0.0, raw_lo), min(1.0, raw_hi)
        if lo > hi:
            rows.append({"estimate": None, "lower": 0.0, "upper": float(maximum), "radius": None})
            certified = False
            continue
        point = min(hi, max(lo, (o / n - a) / (1 - a - b)))
        lower, upper = _intensity(lo, maximum), _intensity(hi, maximum)
        estimate = _intensity(point, maximum)
        radius = max(estimate - lower, upper - estimate)
        rows.append({"estimate": estimate, "lower": lower, "upper": upper, "radius": radius})
        certified = certified and radius <= tolerance
    return {
        "shots": base["shots"],
        "calibration_shots": int(calibration_zero[1] + calibration_one[1]),
        "certified": certified,
        "channel_identified": identified,
        "color_flip_zero_interval": [a_lo, a_hi],
        "color_flip_one_interval": [b_lo, b_hi],
        "intervals": rows,
    }
