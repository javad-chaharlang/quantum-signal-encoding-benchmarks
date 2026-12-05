"""Independent mathematical and simulator checks for the FRQI certificate."""

import math

import pytest
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from qseb.benchmarks.frqi_certificate import certify


def test_unseen_address_and_schedule():
    result = certify([100, 0], [0, 0], checkpoints=[100, 200], maximum=15)
    assert not result["certified"]
    assert result["intervals"][1]["estimate"] is None
    with pytest.raises(ValueError):
        certify([99], [0], checkpoints=[100, 200], maximum=15)
    with pytest.raises(ValueError):
        certify([-1], [101], checkpoints=[100], maximum=15)


def test_larger_checkpoint_family_widens_interval():
    single = certify([5000], [5000], checkpoints=[10000], maximum=15)
    multiple = certify([5000], [5000], checkpoints=[10000, 20000], maximum=15)
    assert multiple["intervals"][0]["radius"] > single["intervals"][0]["radius"]
    assert single["intervals"][0]["estimate"] == pytest.approx(7.5)


@pytest.mark.parametrize("p", [0.0, 0.01, 0.2, 0.5, 0.8, 0.99, 1.0])
def test_exact_binomial_noncoverage(p):
    n = 120
    true_intensity = 30 / math.pi * math.asin(math.sqrt(p))
    failure = 0.0
    for o in range(n + 1):
        result = certify([n - o], [o], checkpoints=[n, 2 * n], maximum=15)
        interval = result["intervals"][0]
        if not interval["lower"] - 1e-12 <= true_intensity <= interval["upper"] + 1e-12:
            failure += math.comb(n, o) * p**o * (1 - p) ** (n - o)
    assert failure <= 0.025 + 1e-12


def test_aer_two_address_frqi():
    # Address is q0, color is q1. Prepare angles pi/6 and pi/3.
    circuit = QuantumCircuit(2)
    circuit.h(0)
    circuit.ry(math.pi / 3, 1)
    circuit.cry(math.pi / 3, 0, 1)
    circuit.measure_all()
    counts = AerSimulator().run(circuit, shots=65536, seed_simulator=42).result().get_counts()
    zeros = [counts.get("00", 0), counts.get("01", 0)]
    ones = [counts.get("10", 0), counts.get("11", 0)]
    result = certify(zeros, ones, checkpoints=[16384, 65536], maximum=15)
    assert result["certified"]
    for interval, expected in zip(result["intervals"], [5.0, 10.0], strict=True):
        assert interval["lower"] <= expected <= interval["upper"]
        assert abs(interval["estimate"] - expected) <= 0.5
