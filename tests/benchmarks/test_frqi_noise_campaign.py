"""Independent checks for the paired calibrated readout campaign."""

import numpy as np
import pytest

from qseb.benchmarks.frqi_certificate_campaign import CHECKPOINTS, corpus
from qseb.benchmarks.frqi_exact_campaign import fresh_corpus
from qseb.benchmarks.frqi_noise_campaign import (
    CALIBRATION,
    CHANNELS,
    REPEATS,
    _aer,
    _analytic,
    channel_probabilities,
    noise_corpus,
    noise_trial,
)


def test_disjoint_corpus():
    old = {(g["side"], tuple(np.ravel(g["image"]))) for g in corpus() + fresh_corpus()}
    groups = noise_corpus()
    new = {(g["side"], tuple(np.ravel(g["image"]))) for g in groups}
    assert len(groups) == len(new) == 24
    assert not old.intersection(new)
    assert all(len(set(np.ravel(g["image"]))) > 1 for g in groups)


def test_channel_orientation_and_aer_calibration():
    image = [[0, 15], [0, 15]]
    channel = (0.02, 0.08)
    expected = np.array([0.98, 0.02, 0.08, 0.92] * 2) / 4
    np.testing.assert_allclose(channel_probabilities(image, channel), expected, atol=1e-12)
    sample, calibrate, _ = _aer(image, channel)
    observed = sample(20000, 12345).ravel() / 20000
    np.testing.assert_allclose(observed, expected, atol=0.012, rtol=0)
    assert calibrate(0, 20000, 12346) / 20000 == pytest.approx(0.02, abs=0.006)
    assert calibrate(1, 20000, 12347) / 20000 == pytest.approx(0.08, abs=0.008)


def test_paired_trial_accounting():
    group = noise_corpus()[0]
    sample, calibrate, _ = _analytic(group["image"], CHANNELS[2])
    row = noise_trial(group, 2, 0, sample, calibrate)
    assert len(row["looks"]) == len(CHECKPOINTS) == 6
    assert REPEATS == 5
    assert sum(np.sum(r["batch_counts"]) for r in row["looks"]) == CHECKPOINTS[-1]
    seeds = [r["seed"] for r in row["looks"] + row["calibration"]]
    assert len(seeds) == len(set(seeds)) == 10
    for bit in (0, 1):
        assert sum(r["shots"] for r in row["calibration"] if r["bit"] == bit) == CALIBRATION[-1]
    for budget in CALIBRATION:
        for name in (f"calibrated_{budget}", f"plugin_{budget}", f"fixed_calibrated_{budget}"):
            result = row["decisions"][name]
            assert result["calibration_shots"] == 2 * budget
            assert result["total_shots"] == result["target_shots"] + 2 * budget
        assert row["decisions"][f"fixed_calibrated_{budget}"]["target_shots"] == CHECKPOINTS[-1]
