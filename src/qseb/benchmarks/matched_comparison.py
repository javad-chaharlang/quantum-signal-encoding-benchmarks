"""Small, matched simulator comparisons. No hardware or speedup claims."""

from collections import Counter
from math import asin, pi, sqrt
from statistics import mean, stdev

from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

from qseb.audio import (
    build_frqa_circuit,
    build_qrda_circuit,
    build_qrds_circuit,
    decode_frqa_counts,
    decode_qrda_counts,
    decode_qrds_counts_with_diagnostics,
)
from qseb.image import build_frqi_circuit, build_neqr_circuit, decode_image_counts

BASIS = ("rz", "sx", "x", "cx")


def compile_case(circuit, seed=42):
    """Use a common all-to-all basis without hardware routing."""
    compiled = transpile(
        circuit, basis_gates=list(BASIS), optimization_level=1, seed_transpiler=seed
    )
    return compiled, {
        "qubits": circuit.num_qubits,
        "raw_size": circuit.size(),
        "raw_depth": circuit.depth(),
        "transpiled_size": compiled.size(),
        "transpiled_depth": compiled.depth(),
        "cx": int(compiled.count_ops().get("cx", 0)),
    }


def simulator_for(condition):
    if condition == "ideal":
        return AerSimulator()
    if condition != "synthetic":
        raise ValueError("unknown noise condition")
    noise = NoiseModel(basis_gates=list(BASIS))
    noise.add_all_qubit_quantum_error(depolarizing_error(0.01, 2), "cx")
    noise.add_all_qubit_readout_error(ReadoutError([[0.99, 0.01], [0.01, 0.99]]))
    return AerSimulator(noise_model=noise)


def evaluate_counts(decoded, expected, shots, *, invalid=0, angle_max=None):
    """Score only observed valid estimates; count missing and invalid explicitly.

    For basis words, decoded and expected must share the same integer grid.
    For FRQI, angle_max maps conditional color-one frequency to that grid.
    """
    if shots <= 0 or not expected or invalid < 0:
        raise ValueError("expected nonempty reference, positive shots and valid invalid count")
    observed = sum(sum(row.values()) for row in decoded.values())
    if observed + invalid != shots:
        raise ValueError("shot accounting does not close")
    estimates = []
    for address in range(len(expected)):
        frequencies = decoded.get(address, {})
        total = sum(frequencies.values())
        if not total:
            estimates.append(None)
        elif angle_max is None:
            estimates.append(min(frequencies, key=lambda value: (-frequencies[value], value)))
        else:
            p = frequencies.get(1, 0) / total
            estimates.append(round(2 * angle_max * asin(sqrt(p)) / pi))
    errors = [
        abs(value - target)
        for value, target in zip(estimates, expected, strict=True)
        if value is not None
    ]
    covered = len(errors)
    padding = sum(
        sum(row.values()) for address, row in decoded.items() if address >= len(expected)
    )
    return {
        "estimated": estimates,
        "coverage": covered / len(expected),
        "exact_fraction_all_addresses": sum(error == 0 for error in errors) / len(expected),
        "conditional_mae_grid_units": sum(errors) / covered if covered else None,
        "conditional_mse_grid_units": sum(error**2 for error in errors) / covered
        if covered
        else None,
        "valid_padding_shot_fraction": padding / shots,
        "invalid_code_shot_fraction": invalid / shots,
        "shots": shots,
    }


def _map_words(decoded, transform):
    mapped = {}
    for address, row in decoded.items():
        mapped[address] = Counter()
        for value, frequency in row.items():
            mapped[address][transform(value)] += frequency
    return mapped


def _run(circuit, spec, method, expected, budgets, seeds, conditions):
    compiled, resources = compile_case(circuit)
    measured = compiled.measure_all(inplace=False)
    rows = []
    for condition in conditions:
        backend = simulator_for(condition)
        for shots in budgets:
            for seed in seeds:
                counts = dict(
                    backend.run(measured, shots=shots, seed_simulator=seed).result().get_counts()
                )
                invalid = 0
                angle_max = None
                if method == "qrda":
                    decoded = _map_words(decode_qrda_counts(counts, spec), lambda x: x - 4)
                elif method == "frqa":
                    decoded = decode_frqa_counts(counts, spec)
                elif method == "qrds":
                    valid, invalid_by_address = decode_qrds_counts_with_diagnostics(counts, spec)
                    invalid = sum(invalid_by_address.values())
                    decoded = _map_words(valid, lambda x: int(2 * x))
                else:
                    decoded = decode_image_counts(counts, spec)
                    if method == "frqi":
                        angle_max = spec.max_intensity
                row = evaluate_counts(
                    decoded, expected, shots, invalid=invalid, angle_max=angle_max
                )
                rows.append({"condition": condition, "seed": seed, "counts": counts, **row})
    summary = []
    for condition in conditions:
        for shots in budgets:
            group = [
                row for row in rows if row["condition"] == condition and row["shots"] == shots
            ]
            statistics = {}
            for key in ("coverage", "exact_fraction_all_addresses", "conditional_mae_grid_units"):
                values = [row[key] for row in group if row[key] is not None]
                statistics[key] = {
                    "n": len(values),
                    "mean": mean(values) if values else None,
                    "sd": stdev(values) if len(values) > 1 else None,
                }
            summary.append({"condition": condition, "shots": shots, **statistics})
    return {"resources": resources, "runs": rows, "summary": summary}


def compare_mono_audio(
    samples=(-3, 0, 3),
    *,
    budgets=(128, 4096),
    seeds=(42, 52, 62),
    conditions=("ideal", "synthetic"),
):
    """Match the signed integer grid -3..3 with QRDS step 1/2 and width 3."""
    values = list(samples)
    if not values or any(value < -3 or value > 3 for value in values):
        raise ValueError("use the common signed grid -3 through 3")
    configurations = {
        "qrda": build_qrda_circuit(
            [x + 4 for x in values], amplitude_bits=3, add_barriers=False
        ),
        "frqa": build_frqa_circuit(values, amplitude_bits=3, add_barriers=False),
        "qrds": build_qrds_circuit(
            [x / 2 for x in values], integer_bits=1, fractional_bits=1, add_barriers=False
        ),
    }
    return {
        "common_grid": values,
        "qrds_physical_units_per_grid_step": 0.5,
        "methods": {
            method: _run(circuit, spec, method, values, budgets, seeds, conditions)
            for method, (circuit, spec) in configurations.items()
        },
    }


def compare_grayscale_image(
    image,
    *,
    intensity_bits=8,
    budgets=(128, 4096),
    seeds=(42, 52, 62),
    conditions=("ideal", "synthetic"),
):
    """Match identical grayscale data and total measurement budgets."""
    values = [value for row in image for value in row]
    configurations = {
        "frqi": build_frqi_circuit(image, intensity_bits=intensity_bits),
        "neqr": build_neqr_circuit(image, intensity_bits=intensity_bits),
    }
    return {
        "image": image,
        "intensity_bits": intensity_bits,
        "methods": {
            method: _run(circuit, spec, method, values, budgets, seeds, conditions)
            for method, (circuit, spec) in configurations.items()
        },
    }
