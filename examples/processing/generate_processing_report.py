"""Generate traceable coherent-processing evidence for the release."""

import argparse
import json
import os
import platform
from importlib.metadata import version
from pathlib import Path

from qiskit import QuantumCircuit

from qseb.benchmarks.processing_comparison import (
    compare_processing_operations,
    processing_cases,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("processing-evidence"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "commit": os.environ.get("GITHUB_SHA", "not supplied"),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "versions": {name: version(name) for name in ("qiskit", "qiskit-aer", "numpy")},
        "basis": ["rz", "sx", "x", "cx"],
        "optimization_level": 1,
        "seed_transpiler": 42,
        "scope": "Small ideal coherent operations; not a security or hardware evaluation.",
        "cases": compare_processing_operations(),
    }
    (args.output_dir / "processing_validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    for name, circuit, spec, operation, _, _, _, _ in processing_cases():
        blank = QuantumCircuit(*circuit.qregs)
        edit = operation(blank, spec)
        (args.output_dir / f"{name}_circuit.txt").write_text(
            str(edit.draw(output="text")), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
