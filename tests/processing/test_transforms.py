import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

from qseb.processing.transforms import (
    apply_amplitude_transform,
    haar_matrix,
    prepare_amplitude_signal,
    transform_gate,
)


def classical_haar(values):
    """Independent pairwise pyramid, coarse-to-fine ordering."""
    current = np.asarray(values, dtype=complex)
    details = []
    while len(current) > 1:
        details.append((current[::2] - current[1::2]) / np.sqrt(2))
        current = (current[::2] + current[1::2]) / np.sqrt(2)
    return np.concatenate([current, *reversed(details)])


@pytest.mark.parametrize("length", [2, 4, 8, 16])
def test_transform_operator_and_inverse(length):
    qft = Operator(transform_gate(length, "qft")).data
    index = np.arange(length)
    reference = np.exp(2j * np.pi * np.outer(index, index) / length) / np.sqrt(length)
    np.testing.assert_allclose(qft, reference, atol=1e-10)
    haar = haar_matrix(length)
    np.testing.assert_allclose(haar @ haar.T, np.eye(length), atol=1e-10)
    for method in ("qft", "haar"):
        forward = Operator(transform_gate(length, method)).data
        inverse = Operator(transform_gate(length, method, inverse=True)).data
        np.testing.assert_allclose(inverse @ forward, np.eye(length), atol=1e-10)


@pytest.mark.parametrize("length", [2, 4, 8, 16])
@pytest.mark.parametrize("method", ["qft", "haar"])
def test_transform_matches_independent_reference(length, method):
    x = np.arange(length) - 2 + 0.3j * np.arange(length)[::-1]
    circuit, norm = prepare_amplitude_signal(x)
    before = len(circuit.data)
    transformed = apply_amplitude_transform(circuit, method)
    expected = np.fft.ifft(x) * np.sqrt(length) if method == "qft" else classical_haar(x)
    np.testing.assert_allclose(
        Statevector.from_instruction(transformed).data * norm, expected, atol=1e-10
    )
    recovered = apply_amplitude_transform(transformed, method, inverse=True)
    np.testing.assert_allclose(Statevector.from_instruction(recovered).data * norm, x, atol=1e-10)
    assert len(circuit.data) == before


@pytest.mark.parametrize("bad", [[], [0, 0], [1, 2, 3], [1, float("nan")], [[1, 2]]])
def test_invalid_signals(bad):
    with pytest.raises(ValueError):
        prepare_amplitude_signal(bad)


def test_invalid_transforms():
    with pytest.raises(ValueError):
        transform_gate(32, "haar")
    with pytest.raises(ValueError):
        transform_gate(4, "unknown")
    circuit = QuantumCircuit(2, 2)
    circuit.measure(0, 0)
    with pytest.raises(ValueError):
        apply_amplitude_transform(circuit, "qft")
