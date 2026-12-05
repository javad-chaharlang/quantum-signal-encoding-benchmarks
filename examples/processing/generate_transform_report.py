"""Generate actual amplitude-transform validation and resource evidence."""

import argparse
import json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.benchmarks.matched_comparison import compile_case
from qseb.processing.transforms import (
    apply_amplitude_transform,
    prepare_amplitude_signal,
    transform_gate,
)


def classical_haar(x):
    current = np.asarray(x, dtype=complex)
    details = []
    while len(current) > 1:
        details.append((current[::2] - current[1::2]) / np.sqrt(2))
        current = (current[::2] + current[1::2]) / np.sqrt(2)
    return np.concatenate([current, *reversed(details)])


def report():
    rows = []
    for length in (2, 4, 8, 16):
        x = np.cos(2 * np.pi * np.arange(length) / length) + 0.25
        prep, norm = prepare_amplitude_signal(x)
        _, prep_cost = compile_case(prep)
        for method in ("qft", "haar"):
            edited = apply_amplitude_transform(prep, method)
            actual = Statevector.from_instruction(edited)
            expected = np.fft.ifft(x) * np.sqrt(length) if method == "qft" else classical_haar(x)
            reference = Statevector(expected / norm)
            recovered = apply_amplitude_transform(edited, method, inverse=True)
            inverse_error = float(
                np.max(np.abs(Statevector.from_instruction(recovered).data * norm - x))
            )
            fidelity = float(state_fidelity(actual, reference))
            assert fidelity > 1 - 1e-10 and inverse_error < 1e-10
            standalone = QuantumCircuit(prep.num_qubits)
            standalone.append(transform_gate(length, method), standalone.qubits)
            _, transform_cost = compile_case(standalone)
            _, combined_cost = compile_case(edited)
            rows.append(
                {
                    "length": length,
                    "method": method,
                    "state_fidelity": fidelity,
                    "inverse_max_error": inverse_error,
                    "preparation": prep_cost,
                    "standalone": transform_cost,
                    "combined": combined_cost,
                    "coefficients": [[float(v.real), float(v.imag)] for v in actual.data * norm],
                }
            )
    return {
        "scope": "small amplitude-state simulator validation; no efficient loading assumption",
        "basis": ["rz", "sx", "x", "cx"],
        "optimization_level": 1,
        "seed_transpiler": 42,
        "runs": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report(), indent=2), encoding="utf-8")
