"""Width and matched logical/transpiled resource comparisons for QRMA."""

from collections.abc import Sequence

from qiskit import QuantumCircuit, transpile

from qseb.audio.frqa_encoding import build_frqa_circuit
from qseb.audio.qrma_encoding import QRMAEncodingSpec, build_qrma_circuit


def required_bits(value: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError("dimension must be a positive integer")
    return max(1, (value - 1).bit_length())


def qrma_qubit_cost(channels: int, samples: int, amplitude_bits: int) -> dict[str, int]:
    spec = QRMAEncodingSpec(channels, samples, amplitude_bits)
    return {
        "amplitude_qubits": spec.amplitude_bits,
        "channel_qubits": spec.channel_bits,
        "time_qubits": spec.time_bits,
        "total_qubits": spec.total_qubits,
    }


def frqa_multichannel_cost(channels: int, samples: int, amplitude_bits: int) -> int:
    spec = QRMAEncodingSpec(channels, samples, amplitude_bits)
    return channels * (amplitude_bits + spec.time_bits)


def _metrics(circuit: QuantumCircuit) -> dict[str, int]:
    compiled = transpile(
        circuit,
        basis_gates=["rz", "sx", "x", "cx"],
        optimization_level=1,
        seed_transpiler=42,
    )
    return {
        "qubits": circuit.num_qubits,
        "raw_size": circuit.size(),
        "raw_depth": circuit.depth(),
        "transpiled_size": compiled.size(),
        "transpiled_depth": compiled.depth(),
        "cx": int(compiled.count_ops().get("cx", 0)),
    }


def compare_qrma_frqa(audio: Sequence[Sequence[int]], amplitude_bits: int) -> dict:
    qrma, spec = build_qrma_circuit(audio, amplitude_bits)
    channels = [
        _metrics(build_frqa_circuit(row, amplitude_bits=amplitude_bits, add_barriers=False)[0])
        for row in audio
    ]
    return {
        "qrma": _metrics(qrma),
        "frqa_channels": channels,
        "frqa_sequential_peak_qubits": max(row["qubits"] for row in channels),
        "frqa_parallel_total_qubits": sum(row["qubits"] for row in channels),
        "frqa_sequential_total_cx": sum(row["cx"] for row in channels),
        "padding_addresses": spec.padding_count,
        "basis_gates": ["rz", "sx", "x", "cx"],
        "optimization_level": 1,
        "seed_transpiler": 42,
    }
