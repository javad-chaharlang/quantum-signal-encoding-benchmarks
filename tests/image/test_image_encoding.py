from math import cos, pi, sin, sqrt

import numpy as np
import pytest
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.image import (
    apply_pixel_operation,
    build_frqi_circuit,
    build_neqr_circuit,
    decode_image_counts,
    exact_image_probabilities,
    reconstruct_image,
    simulate_image_counts,
)

IMAGE = [[0, 1], [2, 3]]
BUILDERS = [build_frqi_circuit, build_neqr_circuit]


def _reference(image, spec):
    vector = np.zeros(2**spec.total_qubits, dtype=complex)
    for address, value in enumerate(value for row in image for value in row):
        base = address << spec.color_qubits
        scale = 1 / spec.side
        if spec.method == "frqi":
            angle = pi * value / (2 * spec.max_intensity)
            vector[base] = cos(angle) * scale
            vector[base + 1] = sin(angle) * scale
        else:
            vector[base + value] = scale
    return Statevector(vector)


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("image", [IMAGE, [[0, 3], [3, 0]], [[i % 4 for i in range(4)]] * 4])
def test_independent_complex_state(builder, image):
    circuit, spec = builder(image, intensity_bits=2)
    assert state_fidelity(Statevector.from_instruction(circuit), _reference(image, spec)) == (
        pytest.approx(1.0, abs=1e-10)
    )
    probabilities = exact_image_probabilities(circuit, spec)
    for address in range(spec.side**2):
        marginal = sum(p for (index, _), p in probabilities.items() if index == address)
        assert marginal == pytest.approx(1 / spec.side**2)


@pytest.mark.parametrize("builder", BUILDERS)
def test_local_operation_and_inverse(builder):
    circuit, spec = builder(IMAGE, intensity_bits=2)
    operation = pi / 3 if spec.method == "frqi" else 1
    modified = apply_pixel_operation(circuit, spec, 0, 0, operation)
    expected = [[1, 1], [2, 3]]
    assert state_fidelity(Statevector.from_instruction(modified), _reference(expected, spec)) == (
        pytest.approx(1.0, abs=1e-10)
    )
    inverse = -operation if spec.method == "frqi" else operation
    restored = apply_pixel_operation(modified, spec, 0, 0, inverse)
    assert state_fidelity(Statevector.from_instruction(restored), _reference(IMAGE, spec)) == (
        pytest.approx(1.0, abs=1e-10)
    )


def test_neqr_shot_reconstruction():
    circuit, spec = build_neqr_circuit(IMAGE, intensity_bits=2)
    assert reconstruct_image(simulate_image_counts(circuit), spec) == IMAGE


def test_frqi_conditional_probability_inverse():
    _, spec = build_frqi_circuit(IMAGE, intensity_bits=2)
    counts = {"000": 4, "010": 3, "011": 1, "100": 1, "101": 3, "111": 4}
    assert reconstruct_image(counts, spec) == IMAGE


def test_frqi_shot_reconstruction_low_bit_depth():
    circuit, spec = build_frqi_circuit(IMAGE, intensity_bits=2)
    result = reconstruct_image(simulate_image_counts(circuit, shots=8192), spec)
    assert result == IMAGE


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("image", [[], [[0]], [[0, 1], [2]], [[0, 4], [2, 3]], [[True, 1], [2, 3]]])
def test_invalid_image(builder, image):
    with pytest.raises((ValueError, TypeError)):
        builder(image, intensity_bits=2)


@pytest.mark.parametrize("builder", BUILDERS)
def test_missing_address_and_invalid_counts(builder):
    _, spec = builder(IMAGE, intensity_bits=2)
    key = "0" * spec.total_qubits
    assert decode_image_counts({key: 0}, spec) == {}
    with pytest.raises(ValueError, match="no measurement"):
        reconstruct_image({key: 1}, spec)
    with pytest.raises(TypeError):
        decode_image_counts({key: 1.5}, spec)


def test_frqi_conditional_intensity_estimator_has_sampling_error():
    _, spec = build_frqi_circuit([[0, 85], [170, 255]])
    counts = {"000": 100, "010": 74, "011": 26, "100": 25, "101": 75, "111": 100}
    estimate = reconstruct_image(counts, spec)
    assert abs(estimate[0][1] - 85) <= 3
    assert estimate[1] == [170, 255]
    assert sqrt(0.25) == 0.5
