"""Incremental coherent operation resources and independently defined outcomes."""

from math import pi

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, state_fidelity

from qseb.audio import (
    build_frqa_circuit,
    build_qrda_circuit,
    build_qrds_circuit,
    build_qrma_circuit,
)
from qseb.benchmarks.matched_comparison import compile_case
from qseb.image import apply_pixel_operation, build_frqi_circuit, build_neqr_circuit
from qseb.processing import (
    apply_addressed_word_swap,
    apply_addressed_xor,
    apply_qrds_fractional_toggle,
)


def evaluate_operation(prepared, spec, operation, reference, inverse=None):
    """Report standalone and whole-circuit costs without conflating them.

    The whole-circuit delta can be negative due to compiler cancellation.
    Reference preparation is used solely for validation, never by the edit.
    """
    blank = QuantumCircuit(*prepared.qregs)
    edit_only = operation(blank, spec)
    edited = operation(prepared, spec)
    restored = (inverse or operation)(edited, spec)
    before = Statevector.from_instruction(prepared)
    after = Statevector.from_instruction(edited)
    target = Statevector.from_instruction(reference)
    fidelity = float(state_fidelity(after, target))
    inverse_fidelity = float(state_fidelity(Statevector.from_instruction(restored), before))
    if min(fidelity, inverse_fidelity) < 1 - 1e-10:
        raise RuntimeError("coherent operation validation failed")
    _, baseline_metrics = compile_case(prepared)
    _, edit_metrics = compile_case(edit_only)
    _, combined_metrics = compile_case(edited)
    return {
        "target_state_fidelity": fidelity,
        "inverse_state_fidelity": inverse_fidelity,
        "unchanged_state_fidelity": float(state_fidelity(before, after)),
        "preparation": baseline_metrics,
        "standalone_operation": edit_metrics,
        "combined": combined_metrics,
        "combined_minus_preparation": {
            key: combined_metrics[key] - baseline_metrics[key]
            for key in ("raw_size", "raw_depth", "transpiled_size", "transpiled_depth", "cx")
        },
    }


def processing_cases():
    """Deterministic small examples; not a statistical ranking of representations."""
    cases = []
    for name, builder, values, expected in (
        ("qrda", build_qrda_circuit, [0, 3, 2], [0, 2, 2]),
        ("frqa", build_frqa_circuit, [-3, -1, 2], [-3, -2, 2]),
    ):
        circuit, spec = builder(values, amplitude_bits=3, add_barriers=False)
        target, _ = builder(expected, amplitude_bits=3, add_barriers=False)
        cases.append(
            (
                name + "_xor",
                circuit,
                spec,
                lambda c, s: apply_addressed_xor(c, s, 1, 1),
                target,
                None,
                values,
                expected,
            )
        )
    for name, values, expected, operation in (
        (
            "qrds_guarded_toggle",
            [-0.75, 0.25, 0.5],
            [-0.75, 0, 0.5],
            lambda c, s: apply_qrds_fractional_toggle(c, s, 1, 0),
        ),
        (
            "qrds_blocked_toggle",
            [-0.75, 0.25, 0.5],
            [-0.75, 0.25, 0.5],
            lambda c, s: apply_qrds_fractional_toggle(c, s, 0, 0),
        ),
        (
            "qrds_word_swap",
            [-0.75, 0.25, 0.5],
            [-0.75, -0.25, 0.5],
            lambda c, s: apply_addressed_word_swap(c, s, 1, 1, 7),
        ),
    ):
        circuit, spec = build_qrds_circuit(
            values, integer_bits=0, fractional_bits=2, add_barriers=False
        )
        target, _ = build_qrds_circuit(
            expected, integer_bits=0, fractional_bits=2, add_barriers=False
        )
        cases.append((name, circuit, spec, operation, target, None, values, expected))

    values = [[1, 2, 3], [0, -1, -2]]
    expected = [[1, 2, 3], [0, -2, -2]]
    circuit, spec = build_qrma_circuit(values)
    target, _ = build_qrma_circuit(expected)
    cases.append(
        (
            "qrma_xor",
            circuit,
            spec,
            lambda c, s: apply_addressed_xor(c, s, (1, 1), 1),
            target,
            None,
            values,
            expected,
        )
    )
    values = [[0, 1], [2, 3]]
    expected = [[0, 1], [3, 3]]
    circuit, spec = build_neqr_circuit(values, intensity_bits=2)
    target, _ = build_neqr_circuit(expected, intensity_bits=2)
    cases.append(
        (
            "neqr_xor",
            circuit,
            spec,
            lambda c, s: apply_addressed_xor(c, s, (1, 0), 1),
            target,
            None,
            values,
            expected,
        )
    )
    circuit, spec = build_frqi_circuit(values, intensity_bits=2)
    target, _ = build_frqi_circuit(expected, intensity_bits=2)
    cases.append(
        (
            "frqi_rotation",
            circuit,
            spec,
            lambda c, s: apply_pixel_operation(c, s, 1, 0, pi / 3),
            target,
            lambda c, s: apply_pixel_operation(c, s, 1, 0, -pi / 3),
            values,
            expected,
        )
    )
    return cases


def compare_processing_operations():
    reports = {}
    for name, circuit, spec, operation, target, inverse, values, expected in processing_cases():
        reports[name] = {
            "input": values,
            "expected_output": expected,
            "changed": values != expected,
            **evaluate_operation(circuit, spec, operation, target, inverse),
        }
    return reports
