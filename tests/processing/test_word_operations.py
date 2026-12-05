from fractions import Fraction

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector, state_fidelity

from qseb.audio import (
    build_frqa_circuit,
    build_qrda_circuit,
    build_qrds_circuit,
    build_qrma_circuit,
    reconstruct_qrds_signal,
    simulate_qrds_counts,
)
from qseb.image import build_frqi_circuit, build_neqr_circuit
from qseb.processing import (
    apply_addressed_word_swap,
    apply_addressed_xor,
    apply_qrds_fractional_toggle,
)


def _assert_same_state(left, right):
    assert state_fidelity(
        Statevector.from_instruction(left), Statevector.from_instruction(right)
    ) == pytest.approx(1.0, abs=1e-10)


@pytest.mark.parametrize(
    ("builder", "values", "expected"),
    [
        (build_qrda_circuit, [0, 3, 2], [0, 2, 2]),
        (build_frqa_circuit, [-3, -1, 2], [-3, -2, 2]),
    ],
)
def test_mono_xor_preserves_other_addresses_and_padding(builder, values, expected):
    circuit, spec = builder(values, amplitude_bits=3)
    target, _ = builder(expected, amplitude_bits=3)
    before = len(circuit.data)
    edited = apply_addressed_xor(circuit, spec, 1, 1)
    assert len(circuit.data) == before
    _assert_same_state(edited, target)
    _assert_same_state(apply_addressed_xor(edited, spec, 1, 1), circuit)


def test_qrma_and_neqr_coordinate_conventions():
    circuit, spec = build_qrma_circuit([[1, 2, 3], [0, -1, -2]])
    expected, _ = build_qrma_circuit([[1, 2, 3], [0, -2, -2]])
    _assert_same_state(apply_addressed_xor(circuit, spec, (1, 1), 1), expected)
    circuit, spec = build_neqr_circuit([[0, 1], [2, 3]], intensity_bits=2)
    expected, _ = build_neqr_circuit([[0, 1], [3, 3]], intensity_bits=2)
    _assert_same_state(apply_addressed_xor(circuit, spec, (1, 0), 1), expected)


def _permutation(circuit, spec, operation, expected):
    blank = QuantumCircuit(*circuit.qregs)
    matrix = Operator(operation(blank, spec)).data
    dimension = 2**spec.total_qubits
    reference = np.zeros((dimension, dimension), dtype=complex)
    for basis in range(dimension):
        reference[expected(basis), basis] = 1
    np.testing.assert_allclose(matrix, reference, atol=1e-10)
    np.testing.assert_allclose(matrix @ matrix, np.eye(dimension), atol=1e-10)


@pytest.mark.parametrize(("first", "second"), [(0, 7), (3, 5), (2, 2)])
def test_gray_path_swaps_only_endpoints_full_operator(first, second):
    circuit, spec = build_qrda_circuit([0, 1, 2], amplitude_bits=3)

    def expected(basis):
        address, word = divmod(basis, 8)
        if address == 1:
            if word == first:
                word = second
            elif word == second:
                word = first
        return address * 8 + word

    _permutation(
        circuit,
        spec,
        lambda blank, s: apply_addressed_word_swap(blank, s, 1, first, second),
        expected,
    )


@pytest.mark.parametrize("bit", [0, 1])
def test_guarded_qrds_toggle_full_operator(bit):
    circuit, spec = build_qrds_circuit([0, 0.25, -0.5], integer_bits=0, fractional_bits=2)

    def expected(basis):
        address, word = divmod(basis, 8)
        if address == 1 and word not in (4, 4 ^ (1 << bit)):
            word ^= 1 << bit
        return address * 8 + word

    _permutation(
        circuit, spec, lambda blank, s: apply_qrds_fractional_toggle(blank, s, 1, bit), expected
    )


def test_qrds_guard_blocks_excluded_value_and_reconstructs_real_counts():
    values = [-0.75, 0.25, 0.5]
    circuit, spec = build_qrds_circuit(values, integer_bits=0, fractional_bits=2)
    blocked = apply_qrds_fractional_toggle(circuit, spec, 0, 0)
    _assert_same_state(blocked, circuit)
    edited = apply_qrds_fractional_toggle(blocked, spec, 1, 0)
    expected, _ = build_qrds_circuit([-0.75, 0, 0.5], integer_bits=0, fractional_bits=2)
    _assert_same_state(edited, expected)
    assert reconstruct_qrds_signal(simulate_qrds_counts(edited), spec) == [
        Fraction(-3, 4),
        Fraction(0),
        Fraction(1, 2),
    ]


def test_qrds_valid_swap_preserves_excluded_code():
    circuit, spec = build_qrds_circuit([0, 0.25], integer_bits=0, fractional_bits=2)
    edited = apply_addressed_word_swap(circuit, spec, 1, 1, 7)
    expected, _ = build_qrds_circuit([0, -0.25], integer_bits=0, fractional_bits=2)
    _assert_same_state(edited, expected)
    with pytest.raises(ValueError, match="forbidden"):
        apply_addressed_word_swap(circuit, spec, 1, 1, 4)
    with pytest.raises(ValueError, match="range-preserving"):
        apply_addressed_xor(circuit, spec, 1, 1)


@pytest.mark.parametrize("address", [-1, 3, True, (0, 0)])
def test_reject_invalid_effective_addresses(address):
    circuit, spec = build_frqa_circuit([0, 1, 2], amplitude_bits=3)
    with pytest.raises(ValueError):
        apply_addressed_xor(circuit, spec, address, 1)


def test_reject_wrong_layout_measured_and_angle_circuits():
    circuit, spec = build_qrda_circuit([0, 1], amplitude_bits=3)
    with pytest.raises(ValueError, match="layout"):
        apply_addressed_xor(QuantumCircuit(spec.total_qubits), spec, 0, 1)
    with pytest.raises(ValueError, match="layout"):
        apply_addressed_xor(circuit.measure_all(inplace=False), spec, 0, 1)
    image, image_spec = build_frqi_circuit([[0, 1], [2, 3]], intensity_bits=2)
    with pytest.raises(ValueError, match="angle"):
        apply_addressed_xor(image, image_spec, (0, 0), 1)
