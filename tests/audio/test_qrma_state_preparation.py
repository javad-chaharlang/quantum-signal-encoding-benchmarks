import numpy as np
import pytest
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.audio import (
    apply_qrma_sample_xor,
    build_qrma_circuit,
    decode_qrma_counts,
    exact_qrma_probabilities,
    reconstruct_qrma_signal,
    simulate_qrma_counts,
)

AUDIO = [[1, -2, 3, 0], [-1, 2, -3, 1]]


def _independent_state(audio, spec):
    vector = np.zeros(2**spec.total_qubits, dtype=complex)
    for time in range(2**spec.time_bits):
        for channel in range(2**spec.channel_bits):
            value = (
                audio[channel][time]
                if channel < len(audio) and time < len(audio[0])
                else 0
            )
            word = value % (2**spec.amplitude_bits)
            index = (
                (time << (spec.channel_bits + spec.amplitude_bits))
                | (channel << spec.amplitude_bits)
                | word
            )
            vector[index] = 1 / np.sqrt(spec.box_size)
    return Statevector(vector)


@pytest.mark.parametrize("audio", [AUDIO, [[-4]], [[1, 2, 3], [0, -1, -2], [3, 0, -4]]])
def test_state_and_quantum_round_trip(audio):
    circuit, spec = build_qrma_circuit(audio)
    reference = _independent_state(audio, spec)
    assert state_fidelity(Statevector.from_instruction(circuit), reference) == pytest.approx(1.0)
    probabilities = exact_qrma_probabilities(circuit, spec)
    assert len(probabilities) == spec.box_size
    assert sum(probabilities.values()) == pytest.approx(1.0)
    assert all(
        value == 0
        for c, t, value in probabilities
        if c >= spec.channels or t >= spec.samples_per_channel
    )
    counts = simulate_qrma_counts(circuit, shots=4096)
    assert reconstruct_qrma_signal(counts, spec) == audio


def test_local_xor_is_quantum_operation_and_self_inverse():
    circuit, spec = build_qrma_circuit(AUDIO)
    edited = apply_qrma_sample_xor(circuit, spec, 1, 2, 0b100)
    expected = [[1, -2, 3, 0], [-1, 2, 1, 1]]
    assert state_fidelity(
        Statevector.from_instruction(edited), _independent_state(expected, spec)
    ) == pytest.approx(1.0)
    restored = apply_qrma_sample_xor(edited, spec, 1, 2, 0b100)
    assert state_fidelity(
        Statevector.from_instruction(restored), Statevector.from_instruction(circuit)
    ) == pytest.approx(1.0)
    assert reconstruct_qrma_signal(simulate_qrma_counts(edited), spec) == expected


def test_missing_address_is_not_silently_filled():
    _, spec = build_qrma_circuit(AUDIO)
    with pytest.raises(ValueError, match="no measurement"):
        reconstruct_qrma_signal({"000001": 1}, spec)
    assert decode_qrma_counts({"000001": 0}, spec) == {}
