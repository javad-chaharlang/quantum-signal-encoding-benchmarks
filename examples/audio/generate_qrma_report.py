"""Generate independent simulator evidence and a readable logical circuit."""

from __future__ import annotations

import argparse
import json
import os
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.audio import (
    apply_qrma_sample_xor,
    build_qrma_circuit,
    reconstruct_qrma_signal,
    simulate_qrma_counts,
)
from qseb.audio.qrma_benchmark import compare_qrma_frqa
from qseb.benchmarks.address_coverage import minimum_address_shots


def reference_state(audio, spec):
    vector = np.zeros(2**spec.total_qubits, dtype=complex)
    for time in range(2**spec.time_bits):
        for channel in range(2**spec.channel_bits):
            value = audio[channel][time] if channel < len(audio) and time < len(audio[0]) else 0
            index = (
                (time << (spec.channel_bits + spec.amplitude_bits))
                | (channel << spec.amplitude_bits)
                | (value % (2**spec.amplitude_bits))
            )
            vector[index] = 1 / np.sqrt(spec.box_size)
    return Statevector(vector)


def evaluate(audio, output_dir, name):
    circuit, spec = build_qrma_circuit(audio)
    reference = reference_state(audio, spec)
    fidelity = float(state_fidelity(Statevector.from_instruction(circuit), reference))
    counts = simulate_qrma_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
    reconstructed = reconstruct_qrma_signal(counts, spec)
    assert abs(fidelity - 1) < 1e-10
    assert reconstructed == audio
    edited = apply_qrma_sample_xor(circuit, spec, 0, 0, 1)
    restored = apply_qrma_sample_xor(edited, spec, 0, 0, 1)
    inverse_fidelity = float(state_fidelity(Statevector.from_instruction(restored), reference))
    assert abs(inverse_fidelity - 1) < 1e-10
    (output_dir / f"{name}_circuit.txt").write_text(
        str(circuit.draw(output="text")), encoding="utf-8"
    )
    return {
        "input": audio,
        "reconstructed": reconstructed,
        "fidelity": fidelity,
        "inverse_fidelity": inverse_fidelity,
        "padding": spec.padding_count,
        "qubits": spec.total_qubits,
        "counts": counts,
        "ideal_minimum_shots_99_percent_coverage": minimum_address_shots(
            spec.channels * spec.samples_per_channel, spec.box_size, 0.99
        ),
        "resources": compare_qrma_frqa(audio, spec.amplitude_bits),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("qrma-evidence"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "scope": "Independent synthetic QRMA-inspired ideal simulator baseline",
        "commit": os.environ.get("GITHUB_SHA", "not supplied"),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "versions": {
            name: version(name)
            for name in ("quantum-signal-encoding-benchmarks", "qiskit", "qiskit-aer", "numpy")
        },
        "shots": 4096,
        "seed_simulator": 42,
        "seed_transpiler": 42,
        "optimization_level": 1,
        "cases": {
            "stereo": evaluate([[1, -2, 3, 0], [-1, 2, -3, 1]], args.output_dir, "stereo"),
            "padded": evaluate([[1, 2, 3], [0, -1, -2], [3, 0, -4]], args.output_dir, "padded"),
        },
    }
    (args.output_dir / "qrma_validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
