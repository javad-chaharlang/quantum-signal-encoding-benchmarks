"""Independent finite-prefix calibration contract checks."""

import math

import pytest
from scipy.stats import beta

from qseb.benchmarks.frqi_calibrated_certificate import calibrated_certificate


def test_unequal_prefixes_against_independent_beta_corners():
    result = calibrated_certificate(
        [700, 200],
        [100, 24],
        calibration_zero=(41, 4096),
        calibration_one=(492, 16384),
        checkpoints=(256, 1024, 4096),
        calibration_checkpoints=(4096, 16384, 65536, 262144),
        maximum=15,
    )
    tail = 0.05 / 32
    a = (beta.ppf(tail, 41, 4056), beta.ppf(1 - tail, 42, 4055))
    b = (beta.ppf(tail, 492, 15893), beta.ppf(1 - tail, 493, 15892))
    assert result["color_flip_zero_interval"] == pytest.approx(a)
    assert result["color_flip_one_interval"] == pytest.approx(b)
    assert result["calibration_shots"] == 20480
    qtail = 0.05 / (4 * 2 * 3)
    q = (beta.ppf(qtail, 100, 701), beta.ppf(1 - qtail, 101, 700))
    corners = [(x - y) / (1 - y - z) for x in q for y in a for z in b]
    lower = 30 / math.pi * math.asin(math.sqrt(max(0, min(corners))))
    upper = 30 / math.pi * math.asin(math.sqrt(min(1, max(corners))))
    assert result["intervals"][0]["lower"] == pytest.approx(lower)
    assert result["intervals"][0]["upper"] == pytest.approx(upper)


@pytest.mark.parametrize("looks", [(), (4096, 4096), (16384, 4096), (16384,), (0, 4096)])
def test_invalid_calibration_prefixes(looks):
    with pytest.raises(ValueError):
        calibrated_certificate(
            [256],
            [0],
            calibration_zero=(0, 4096),
            calibration_one=(0, 4096),
            checkpoints=(256,),
            calibration_checkpoints=looks,
            maximum=15,
        )


@pytest.mark.parametrize("wrong", [0, 2048])
def test_missing_address_or_unidentified_channel_abstains(wrong):
    result = calibrated_certificate(
        [256, 0],
        [0, 0],
        calibration_zero=(wrong, 4096),
        calibration_one=(wrong, 4096),
        checkpoints=(256,),
        calibration_checkpoints=(4096, 16384),
        maximum=15,
    )
    assert not result["certified"]
    assert result["intervals"][1]["estimate"] is None
    if wrong:
        assert not result["channel_identified"]


def test_single_look_matches_v3():
    kwargs = dict(
        calibration_zero=(41, 4096),
        calibration_one=(123, 4096),
        checkpoints=(1024,),
        maximum=15,
    )
    assert calibrated_certificate([900], [124], **kwargs) == calibrated_certificate(
        [900], [124], calibration_checkpoints=(4096,), **kwargs
    )
