"""Independent checks for calibrated FRQI target confidence intervals."""

import math

import pytest

from qseb.benchmarks.frqi_calibrated_certificate import calibrated_certificate


def test_known_asymmetric_channel():
    # q = 0.02 + (1 - 0.02 - 0.08) * 0.25 = 0.245
    result = calibrated_certificate(
        [75500],
        [24500],
        calibration_zero=(2000, 100000),
        calibration_one=(8000, 100000),
        checkpoints=[100000],
        maximum=15,
    )
    row = result["intervals"][0]
    assert result["certified"]
    assert row["estimate"] == pytest.approx(5)
    assert row["lower"] <= 5 <= row["upper"]
    assert result["calibration_shots"] == 200000


def test_boundary_target():
    result = calibrated_certificate(
        [98000],
        [2000],
        calibration_zero=(2000, 100000),
        calibration_one=(8000, 100000),
        checkpoints=[100000],
        maximum=15,
    )
    row = result["intervals"][0]
    assert row["lower"] == 0
    assert row["estimate"] == pytest.approx(0)
    assert math.isfinite(row["radius"])


def test_unidentified_and_missing_and_invalid():
    kw = {"checkpoints": [1000], "maximum": 15}
    result = calibrated_certificate(
        [500],
        [500],
        calibration_zero=(500, 1000),
        calibration_one=(500, 1000),
        **kw,
    )
    assert not result["channel_identified"]
    assert not result["certified"]
    kw.update(calibration_zero=(20, 1000), calibration_one=(30, 1000))
    missing = calibrated_certificate([500, 0], [500, 0], **kw)
    assert not missing["certified"]
    assert missing["intervals"][1]["estimate"] is None
    with pytest.raises(ValueError):
        calibrated_certificate(
            [500],
            [500],
            calibration_zero=(1001, 1000),
            calibration_one=(30, 1000),
            checkpoints=[1000],
            maximum=15,
        )
