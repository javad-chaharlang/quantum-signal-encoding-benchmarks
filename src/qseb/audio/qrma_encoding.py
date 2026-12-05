"""QRMA-inspired signed, channel-addressed computational-basis encoding.

Reference: Sahin and Yilmaz (2019), doi:10.1007/s11128-019-2317-3.
This implementation uses explicit rectangular zero padding and little-endian
registers. It is an independent baseline, not a gate-for-gate paper reproduction.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from numbers import Integral

from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

from qseb.audio.frqa_encoding import signed_to_twos_complement, twos_complement_to_signed


@dataclass(frozen=True, slots=True)
class QRMAEncodingSpec:
    channels: int
    samples_per_channel: int
    amplitude_bits: int

    def __post_init__(self) -> None:
        for value in (self.channels, self.samples_per_channel, self.amplitude_bits):
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise ValueError("register dimensions must be positive integers")

    @property
    def channel_bits(self) -> int:
        return max(1, (self.channels - 1).bit_length())

    @property
    def time_bits(self) -> int:
        return max(1, (self.samples_per_channel - 1).bit_length())

    @property
    def total_qubits(self) -> int:
        return self.amplitude_bits + self.channel_bits + self.time_bits

    @property
    def box_size(self) -> int:
        return 1 << (self.channel_bits + self.time_bits)

    @property
    def padding_count(self) -> int:
        return self.box_size - self.channels * self.samples_per_channel


def encode_twos(value: int, bits: int) -> int:
    return signed_to_twos_complement(value, bits)


def decode_twos(code: int, bits: int) -> int:
    return twos_complement_to_signed(code, bits)


def _mapping(
    audio: Sequence[Sequence[int]], amplitude_bits: int
) -> tuple[QRMAEncodingSpec, dict[tuple[int, int], int]]:
    rows = tuple(tuple(row) for row in audio)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("audio must be a nonempty rectangular channels-by-time matrix")
    spec = QRMAEncodingSpec(len(rows), len(rows[0]), amplitude_bits)
    encoded = {
        (c, t): encode_twos(value, amplitude_bits)
        for c, row in enumerate(rows)
        for t, value in enumerate(row)
    }
    return spec, encoded


def _xor_at_address(
    circuit: QuantumCircuit, spec: QRMAEncodingSpec, channel: int, time: int, mask: int
) -> None:
    address = channel | (time << spec.channel_bits)
    controls = list(circuit.qubits[spec.amplitude_bits :])
    zeros = [qubit for i, qubit in enumerate(controls) if not address & (1 << i)]
    if not mask:
        return
    for qubit in zeros:
        circuit.x(qubit)
    for bit in range(spec.amplitude_bits):
        if mask & (1 << bit):
            circuit.mcx(controls, circuit.qubits[bit])
    for qubit in reversed(zeros):
        circuit.x(qubit)


def prepare_qrma_state(
    audio: Sequence[Sequence[int]], amplitude_bits: int = 3
) -> tuple[QuantumCircuit, QRMAEncodingSpec, dict[tuple[int, int], int]]:
    """Prepare actual quantum amplitudes; return a separate classical reference map."""
    spec, encoded = _mapping(audio, amplitude_bits)
    amplitude = QuantumRegister(spec.amplitude_bits, "amplitude")
    channel = QuantumRegister(spec.channel_bits, "channel")
    time = QuantumRegister(spec.time_bits, "time")
    circuit = QuantumCircuit(amplitude, channel, time, name="QRMA")
    circuit.h(channel)
    circuit.h(time)
    for (c, t), code in encoded.items():
        _xor_at_address(circuit, spec, c, t, code)
    return circuit, spec, encoded


def build_qrma_circuit(
    audio: Sequence[Sequence[int]], amplitude_bits: int = 3
) -> tuple[QuantumCircuit, QRMAEncodingSpec]:
    circuit, spec, _ = prepare_qrma_state(audio, amplitude_bits)
    return circuit, spec


def _check_circuit(circuit: QuantumCircuit, spec: QRMAEncodingSpec) -> None:
    if circuit.num_clbits or circuit.num_qubits != spec.total_qubits:
        raise ValueError("expected an unmeasured circuit matching the QRMA register layout")


def _unpack(index: int, spec: QRMAEncodingSpec) -> tuple[int, int, int]:
    code = index & ((1 << spec.amplitude_bits) - 1)
    address = index >> spec.amplitude_bits
    channel = address & ((1 << spec.channel_bits) - 1)
    time = address >> spec.channel_bits
    return channel, time, decode_twos(code, spec.amplitude_bits)


def exact_qrma_probabilities(
    circuit: QuantumCircuit, spec: QRMAEncodingSpec, *, atol: float = 1e-12
) -> dict[tuple[int, int, int], float]:
    """Return probabilities including padded addresses as (channel, time, value)."""
    _check_circuit(circuit, spec)
    probabilities = Statevector.from_instruction(circuit).probabilities()
    return {
        _unpack(index, spec): float(probability)
        for index, probability in enumerate(probabilities)
        if probability > atol
    }


def simulate_qrma_counts(
    circuit: QuantumCircuit,
    *,
    shots: int = 4096,
    seed_simulator: int = 42,
    seed_transpiler: int = 42,
    optimization_level: int = 1,
    simulator: AerSimulator | None = None,
) -> dict[str, int]:
    if not isinstance(shots, int) or isinstance(shots, bool) or shots < 1:
        raise ValueError("shots must be a positive integer")
    if circuit.num_clbits:
        raise ValueError("pass an unmeasured circuit")
    backend = simulator if simulator is not None else AerSimulator()
    compiled = transpile(
        circuit.measure_all(inplace=False),
        backend,
        optimization_level=optimization_level,
        seed_transpiler=seed_transpiler,
    )
    result = backend.run(compiled, shots=shots, seed_simulator=seed_simulator).result()
    return dict(result.get_counts())


def decode_qrma_counts(
    counts: Mapping[str, int], spec: QRMAEncodingSpec
) -> dict[tuple[int, int], Counter[int]]:
    decoded: dict[tuple[int, int], Counter[int]] = defaultdict(Counter)
    for raw, count in counts.items():
        compact = raw.replace(" ", "")
        if len(compact) != spec.total_qubits or set(compact) - {"0", "1"}:
            raise ValueError("invalid QRMA measurement bitstring")
        if not isinstance(count, Integral) or isinstance(count, bool):
            raise TypeError("measurement counts must be integers")
        if count < 0:
            raise ValueError("measurement counts cannot be negative")
        if count:
            channel, time, value = _unpack(int(compact, 2), spec)
            decoded[(channel, time)][value] += int(count)
    return dict(decoded)


def reconstruct_qrma_signal(counts: Mapping[str, int], spec: QRMAEncodingSpec) -> list[list[int]]:
    """Reconstruct only effective addresses using modal signed amplitudes."""
    decoded = decode_qrma_counts(counts, spec)
    result = []
    for c in range(spec.channels):
        row = []
        for t in range(spec.samples_per_channel):
            frequencies = decoded.get((c, t))
            if not frequencies:
                raise ValueError(f"no measurement for channel {c}, time {t}")
            row.append(min(frequencies, key=lambda value: (-frequencies[value], value)))
        result.append(row)
    return result


def apply_qrma_sample_xor(
    circuit: QuantumCircuit,
    spec: QRMAEncodingSpec,
    channel: int,
    time: int,
    mask: int,
) -> QuantumCircuit:
    """Append a reversible address-controlled XOR to an already prepared state.

    This is not an arbitrary overwrite: to change a known old word to a known
    new word, use their XOR as the mask. Reapplying the mask restores the state.
    """
    _check_circuit(circuit, spec)
    if not 0 <= channel < spec.channels or not 0 <= time < spec.samples_per_channel:
        raise ValueError("address outside effective signal")
    if (
        not isinstance(mask, int)
        or isinstance(mask, bool)
        or not 0 <= mask < (1 << spec.amplitude_bits)
    ):
        raise ValueError("mask outside amplitude word")
    edited = circuit.copy()
    _xor_at_address(edited, spec, channel, time, mask)
    return edited


def decode_qrma_samples(
    audio_map: Mapping[tuple[int, int], int], spec: QRMAEncodingSpec
) -> list[list[int]]:
    """Legacy classical reference-map helper, not quantum measurement decoding."""
    return [
        [
            decode_twos(audio_map[(c, t)], spec.amplitude_bits)
            for t in range(spec.samples_per_channel)
        ]
        for c in range(spec.channels)
    ]


def modify_qrma_sample(
    audio_map: Mapping[tuple[int, int], int], channel: int, time: int, value: int, bits: int = 3
) -> dict[tuple[int, int], int]:
    """Legacy classical map edit; does not modify a quantum state."""
    updated = dict(audio_map)
    updated[(channel, time)] = encode_twos(value, bits)
    return updated


def validate_state(circuit: QuantumCircuit) -> Statevector:
    return Statevector.from_instruction(circuit)
