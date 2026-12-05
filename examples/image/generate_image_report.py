"""Generate traceable image and matched mono-audio benchmark evidence."""

import argparse
import json
import os
import platform
from importlib.metadata import version
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.benchmarks.matched_comparison import compare_grayscale_image, compare_mono_audio
from qseb.image import build_frqi_circuit, build_neqr_circuit


def validate_and_draw(image, bits, output):
    result = {}
    for builder in (build_frqi_circuit, build_neqr_circuit):
        circuit, spec = builder(image, intensity_bits=bits)
        reference = np.zeros(2**spec.total_qubits, dtype=complex)
        for address, value in enumerate(value for row in image for value in row):
            base = address << spec.color_qubits
            if spec.method == "frqi":
                angle = pi * value / (2 * spec.max_intensity)
                reference[base] = cos(angle) / spec.side
                reference[base + 1] = sin(angle) / spec.side
            else:
                reference[base + value] = 1 / spec.side
        state = Statevector.from_instruction(circuit)
        fidelity = float(state_fidelity(state, Statevector(reference)))
        if abs(1 - fidelity) > 1e-10:
            raise RuntimeError("independent image state validation failed")
        (output / f"{spec.method}_circuit.txt").write_text(
            str(circuit.draw(output="text")), encoding="utf-8"
        )
        result[spec.method] = {"fidelity": fidelity, "qubits": spec.total_qubits}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("image-evidence"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    image = [[0, 85], [170, 255]]
    report = {
        "commit": os.environ.get("GITHUB_SHA", "not supplied"),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "versions": {name: version(name) for name in ("qiskit", "qiskit-aer", "numpy")},
        "basis": ["rz", "sx", "x", "cx"],
        "optimization_level": 1,
        "seed_transpiler": 42,
        "noise": {"cx_depolarizing": 0.01, "symmetric_readout_error": 0.01},
        "state_validation": validate_and_draw(image, 8, args.output_dir),
        "image_comparison": compare_grayscale_image(image),
        "audio_comparison": compare_mono_audio(),
        "scope": "Small synthetic simulator cases; no hardware or quantum-advantage claims.",
    }
    (args.output_dir / "matched_validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
