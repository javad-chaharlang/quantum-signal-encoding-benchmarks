"""Measure small, explicit reference-assisted embedding baselines."""

import argparse
import json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.audio import build_qrds_circuit
from qseb.benchmarks.matched_comparison import compile_case, simulator_for
from qseb.hiding import (
    embed_neqr,
    embed_qrds,
    extract_lsb,
    payload_metrics,
    reverse_embedding,
    watermark_decision,
)
from qseb.image import build_neqr_circuit
from qseb.processing import apply_addressed_xor, apply_qrds_fractional_toggle


def scenarios():
    qrds = embed_qrds([-0.75, 0, 0.25, 0.5], [1, 0, 1], integer_bits=0, fractional_bits=2)
    neqr = embed_neqr([[0, 1], [2, 3]], [1, 0, 1], intensity_bits=2)
    for name, result in (("qrds", qrds), ("neqr", neqr)):
        if name == "qrds":
            target, _ = build_qrds_circuit(result.stego, integer_bits=0, fractional_bits=2)
            tampered = apply_qrds_fractional_toggle(
                result.circuit, result.spec, result.addresses[0], 0
            )
        else:
            image = [list(result.stego[i : i + 2]) for i in (0, 2)]
            target, _ = build_neqr_circuit(image, intensity_bits=2)
            tampered = apply_addressed_xor(
                result.circuit, result.spec, divmod(result.addresses[0], 2), 1
            )
        yield name, result, target, tampered


def report():
    results = {}
    for name, result, target, tampered in scenarios():
        fidelity = float(
            state_fidelity(
                Statevector.from_instruction(result.circuit),
                Statevector.from_instruction(target),
            )
        )
        inverse = float(
            state_fidelity(
                Statevector.from_instruction(reverse_embedding(result)),
                Statevector.from_instruction(result.preparation),
            )
        )
        assert fidelity > 1 - 1e-10 and inverse > 1 - 1e-10
        standalone = QuantumCircuit(*result.circuit.qregs)
        for address in result.changed:
            if name == "qrds":
                standalone = apply_qrds_fractional_toggle(standalone, result.spec, address, 0)
            else:
                standalone = apply_addressed_xor(
                    standalone, result.spec, divmod(address, result.spec.side), 1
                )
        _, preparation_cost = compile_case(result.preparation)
        _, standalone_cost = compile_case(standalone)
        compiled, combined_cost = compile_case(result.circuit)
        difference = np.asarray(result.stego, dtype=float) - np.asarray(result.cover, dtype=float)
        mse = float(np.mean(difference**2))
        rows = []
        for scenario, circuit in (
            ("cover", result.preparation),
            ("marked", result.circuit),
            ("selected_bit_tampered", tampered),
        ):
            prepared = compiled if scenario == "marked" else compile_case(circuit)[0]
            measured = prepared.measure_all(inplace=False)
            for condition in ("ideal", "synthetic"):
                backend = simulator_for(condition)
                for shots in (128, 4096):
                    for seed in (42, 52, 62):
                        counts = dict(
                            backend.run(measured, shots=shots, seed_simulator=seed)
                            .result()
                            .get_counts()
                        )
                        assert sum(counts.values()) == shots
                        extracted = extract_lsb(counts, result.spec, result.addresses)
                        metrics = payload_metrics(result.payload, extracted["bits"])
                        decision = watermark_decision(result.payload, extracted["bits"])
                        if condition == "ideal" and shots == 4096:
                            assert decision == ("accept" if scenario == "marked" else "reject")
                        rows.append(
                            {
                                "scenario": scenario,
                                "condition": condition,
                                "shots": shots,
                                "seed": seed,
                                "counts": counts,
                                "extraction": extracted,
                                "metrics": {
                                    key: None if value is None else float(value)
                                    for key, value in metrics.items()
                                },
                                "public_mark_decision": decision,
                            }
                        )
        results[name] = {
            "cover": [float(x) for x in result.cover],
            "target": [float(x) for x in result.stego],
            "payload": result.payload,
            "addresses": result.addresses,
            "eligible_count": result.eligible_count,
            "changed_addresses": result.changed,
            "mse": mse,
            "mae": float(np.mean(np.abs(difference))),
            "state_fidelity": fidelity,
            "inverse_fidelity": inverse,
            "preparation": preparation_cost,
            "standalone": standalone_cost,
            "combined": combined_cost,
            "runs": rows,
        }
    return {
        "scope": "functional reference-assisted public-address baseline, not security validation",
        "noise": "ideal or 1% CX depolarizing and 1% independent readout flip",
        "basis": ["rz", "sx", "x", "cx"],
        "optimization_level": 1,
        "seed_transpiler": 42,
        "methods": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report(), indent=2), encoding="utf-8")
