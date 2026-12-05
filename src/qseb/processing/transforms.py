"""Small amplitude-encoded transform baselines, not basis-word signal transforms."""

from math import sqrt

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate, StatePreparation, UnitaryGate

MAX_LENGTH = 16


def _length(length: int) -> int:
    if (
        not isinstance(length, int)
        or isinstance(length, bool)
        or length < 2
        or length > MAX_LENGTH
        or length & (length - 1)
    ):
        raise ValueError("use a power-of-two length from 2 to 16")
    return length


def prepare_amplitude_signal(values):
    """Return a circuit and the classical norm needed to recover scale.

    StatePreparation is a generic loader; no efficient data-loading assumption.
    This is amplitude encoding, distinct from QRDA/FRQA/QRDS and NEQR.
    """
    array = np.asarray(values, dtype=complex)
    if array.ndim != 1:
        raise ValueError("expected a one-dimensional signal")
    length = _length(len(array))
    norm = float(np.linalg.norm(array))
    if not np.all(np.isfinite(array)) or not np.isfinite(norm) or norm == 0:
        raise ValueError("expected a finite nonzero signal with finite norm")
    circuit = QuantumCircuit(length.bit_length() - 1, name="amplitude_signal")
    circuit.append(StatePreparation(array / norm), circuit.qubits)
    return circuit, norm


def haar_matrix(length: int) -> np.ndarray:
    """Orthonormal Haar rows: scaling, then coarse-to-fine detail coefficients."""
    length = _length(length)
    rows = [np.ones(length) / sqrt(length)]
    block = length
    while block >= 2:
        for start in range(0, length, block):
            row = np.zeros(length)
            middle = start + block // 2
            row[start:middle] = 1 / sqrt(block)
            row[middle : start + block] = -1 / sqrt(block)
            rows.append(row)
        block //= 2
    return np.asarray(rows)


def transform_gate(length: int, method: str, *, inverse: bool = False):
    """Build the unitary only; Haar is dense and limited to tiny examples."""
    length = _length(length)
    if method == "qft":
        gate = QFTGate(length.bit_length() - 1)
    elif method == "haar":
        gate = UnitaryGate(haar_matrix(length), label="Haar")
    else:
        raise ValueError("method must be qft or haar")
    return gate.inverse() if inverse else gate


def apply_amplitude_transform(circuit: QuantumCircuit, method: str, *, inverse: bool = False):
    """Append a transform to all wires of an unmeasured amplitude-state circuit.

    Caller must provide the intended amplitude encoding. This function does not
    inspect or reinterpret a basis-encoded audio or image signal.
    """
    if circuit.num_clbits or any(
        item.operation.name in ("measure", "reset", "initialize") for item in circuit.data
    ):
        raise ValueError("expected a unitary unmeasured input")
    gate = transform_gate(2**circuit.num_qubits, method, inverse=inverse)
    result = circuit.copy()
    result.append(gate, result.qubits)
    return result
