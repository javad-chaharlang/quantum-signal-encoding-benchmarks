from fractions import Fraction

import numpy as np
import pytest
from qiskit.quantum_info import Statevector

from qseb.audio import build_qrds_circuit, simulate_qrds_counts
from qseb.hiding import (
    embed_neqr,
    embed_qrds,
    extract_lsb,
    payload_metrics,
    reverse_embedding,
    watermark_decision,
)
from qseb.image import build_neqr_circuit, simulate_image_counts


def assert_state(left, right):
    np.testing.assert_allclose(
        Statevector.from_instruction(left).data,
        Statevector.from_instruction(right).data,
        atol=1e-10,
    )


def test_qrds_eligible_range_and_inverse():
    result = embed_qrds([-0.75, 0, 0.25, 0.5], [1, 0, 1], integer_bits=0, fractional_bits=2)
    assert result.addresses == (1, 2, 3)
    assert result.eligible_count == 3
    assert result.stego == (Fraction(-3, 4), Fraction(1, 4), Fraction(0), Fraction(3, 4))
    target, _ = build_qrds_circuit(result.stego, integer_bits=0, fractional_bits=2)
    assert_state(result.circuit, target)
    assert_state(reverse_embedding(result), result.preparation)
    counts = simulate_qrds_counts(result.circuit, shots=4096)
    assert extract_lsb(counts, result.spec, result.addresses)["bits"] == result.payload


def test_neqr_embedding_and_inverse():
    result = embed_neqr([[0, 1], [2, 3]], [1, 0], intensity_bits=2, addresses=[0, 3])
    assert result.stego == (1, 1, 2, 2)
    target, _ = build_neqr_circuit([[1, 1], [2, 2]], intensity_bits=2)
    assert_state(result.circuit, target)
    assert_state(reverse_embedding(result), result.preparation)
    counts = simulate_image_counts(result.circuit, shots=4096)
    assert extract_lsb(counts, result.spec, result.addresses)["bits"] == result.payload


def test_qrds_blocked_pair_cannot_count_as_capacity():
    with pytest.raises(ValueError):
        embed_qrds([-0.75, 0], [1], integer_bits=0, fractional_bits=2, addresses=[0])
    with pytest.raises(ValueError):
        embed_qrds([-0.75, 0], [1, 0], integer_bits=0, fractional_bits=2)
    with pytest.raises(ValueError):
        embed_qrds([0, 1], [1], integer_bits=2, fractional_bits=0)


@pytest.mark.parametrize("addresses", [[0, 0], [0, 4], [True, 1], [0]])
def test_invalid_addresses(addresses):
    with pytest.raises(ValueError):
        embed_neqr([[0, 1], [2, 3]], [0, 1], intensity_bits=2, addresses=addresses)


def test_ties_missing_invalid_and_decision():
    result = embed_qrds([0, 0.25], [0, 1], integer_bits=0, fractional_bits=2)
    counts = {"0000": 2, "0001": 2, "1100": 5}
    output = extract_lsb(counts, result.spec, [0, 1])
    assert output["bits"] == (None, None)
    assert output["invalid_code_shots"] == 5
    assert output["invalid_code_shots_selected"] == 5
    metrics = payload_metrics([0, 1, 1], [0, 0, None])
    assert metrics["conditional_ber"] == Fraction(1, 2)
    assert metrics["erasure_rate"] == Fraction(1, 3)
    assert metrics["failure_fraction"] == Fraction(2, 3)
    assert watermark_decision([0, 1], [0, 1]) == "accept"
    assert watermark_decision([0, 1], [0, None]) == "inconclusive"
    assert watermark_decision([0, 1], [1, None]) == "reject"
