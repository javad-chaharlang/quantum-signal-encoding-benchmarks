"""Matched finite-checkpoint FRQI campaign, with independent ideal sampling oracle."""

from time import perf_counter

import numpy as np

from qseb.benchmarks.frqi_certificate import certify

CHECKPOINTS = (256, 1024, 4096, 16384, 65536, 262144)
FAMILIES = ("uniform", "smooth", "edge", "near_extreme")
REPEATS = 20
DELTA = 0.05
TOLERANCE = 0.5
MAXIMUM = 15
FIXED = (4096, 65536)


def corpus():
    """48 distinct images; two validation and four test images per stratum."""
    rng = np.random.default_rng(20261207)
    groups = []
    for side in (2, 4):
        used = set()
        y, x = np.indices((side, side))
        for family in FAMILIES:
            for index in range(6):
                while True:
                    if family == "uniform":
                        image = np.full((side, side), rng.integers(3, 13))
                    elif family == "smooth":
                        base = rng.integers(4, 12)
                        dx, dy = rng.integers(-2, 3, size=2)
                        image = np.clip(base + dx * x + dy * y, 0, MAXIMUM)
                    elif family == "edge":
                        axis = x if rng.integers(0, 2) else y
                        split = rng.integers(1, side)
                        low, high = rng.integers(2, 6), rng.integers(10, 14)
                        image = np.where(axis < split, low, high)
                        if rng.integers(0, 2):
                            image = np.flip(image, axis=(0, 1))
                    else:
                        image = rng.choice([0, 1, 14, 15], size=(side, side))
                    key = tuple(int(v) for v in image.ravel())
                    if key not in used:
                        used.add(key)
                        break
                groups.append(
                    {
                        "group": len(groups),
                        "side": side,
                        "family": family,
                        "split": "validation" if index < 2 else "test",
                        "image": image.tolist(),
                    }
                )
    return groups


def batch_seed(group, repeat, look):
    """Disjoint deterministic seed identifiers across the entire campaign."""
    return 100000 + (group * REPEATS + repeat) * len(CHECKPOINTS) + look


def probabilities(image):
    """Independent joint (address, color) probabilities under ideal FRQI."""
    flat = np.asarray(image).ravel()
    p = np.sin(np.pi * flat / (2 * MAXIMUM)) ** 2
    return np.column_stack((1 - p, p)).ravel() / len(flat)


def outcome(counts, image, family):
    result = certify(
        counts[:, 0].tolist(),
        counts[:, 1].tolist(),
        checkpoints=family,
        maximum=MAXIMUM,
        delta=DELTA,
        tolerance=TOLERANCE,
    )
    errors = [
        abs(row["estimate"] - target)
        for row, target in zip(result["intervals"], np.asarray(image).ravel(), strict=True)
        if row["estimate"] is not None
    ]
    full = len(errors) == len(counts)
    max_error = float(max(errors)) if full else None
    return {
        "certified": result["certified"],
        "false_certificate": bool(result["certified"] and max_error > TOLERANCE),
        "max_error": max_error,
        "mae": float(np.mean(errors)) if full else None,
        "coverage": len(errors) / len(counts),
    }


def _aer_sampler(image):
    from qiskit_aer import AerSimulator

    from qseb.benchmarks.matched_comparison import compile_case
    from qseb.image import build_frqi_circuit, decode_image_counts, exact_image_probabilities

    start = perf_counter()
    circuit, spec = build_frqi_circuit(image, intensity_bits=4)
    reference = probabilities(image).reshape(-1, 2)
    actual = exact_image_probabilities(circuit, spec)
    np.testing.assert_allclose(
        [[actual.get((a, b), 0.0) for b in (0, 1)] for a in range(len(reference))],
        reference,
        atol=1e-10,
    )
    compiled, resources = compile_case(circuit)
    measured = compiled.measure_all(inplace=False)
    backend = AerSimulator(max_parallel_threads=1)
    setup_seconds = perf_counter() - start

    def sample(shots, seed):
        raw = backend.run(measured, shots=shots, seed_simulator=seed).result().get_counts()
        decoded = decode_image_counts(raw, spec)
        return np.array(
            [[decoded.get(a, {}).get(b, 0) for b in (0, 1)] for a in range(len(reference))],
            dtype=np.int64,
        )

    return sample, resources, setup_seconds


def _analytic_sampler(image):
    p = probabilities(image)

    def sample(shots, seed):
        return np.random.default_rng(seed).multinomial(shots, p).reshape(-1, 2)

    return sample, None, None


def trial(group, repeat, sample):
    """Generate all disjoint batches for matched offline prefix comparison."""
    image = group["image"]
    counts = np.zeros((group["side"] ** 2, 2), dtype=np.int64)
    looks = []
    elapsed = 0.0
    previous = 0
    for look, budget in enumerate(CHECKPOINTS):
        seed = batch_seed(group["group"], repeat, look)
        start = perf_counter()
        batch = sample(budget - previous, seed)
        elapsed += perf_counter() - start
        if batch.shape != counts.shape or np.any(batch < 0) or batch.sum() != budget - previous:
            raise ValueError("invalid batch count accounting")
        counts += batch
        previous = budget
        looks.append(
            {
                "shots": budget,
                "seed": seed,
                "batch_counts": batch.tolist(),
                "cumulative_counts": counts.tolist(),
                "sampling_seconds": elapsed,
                "adaptive_family": outcome(counts, image, CHECKPOINTS),
                "single_look": outcome(counts, image, (budget,)),
            }
        )
    return {"group": group["group"], "repeat": repeat, "looks": looks}


def decisions(row, fixed_selected):
    looks = row["looks"]
    by_budget = {r["shots"]: r for r in looks}
    adaptive = next((r for r in looks if r["adaptive_family"]["certified"]), looks[-1])
    plans = {
        "adaptive": (adaptive, "adaptive_family"),
        "matched_cap": (looks[-1], "adaptive_family"),
        "fixed_cap": (looks[-1], "single_look"),
        "fixed_4096": (by_budget[FIXED[0]], "single_look"),
        "fixed_65536": (by_budget[FIXED[1]], "single_look"),
        "fixed_validation": (by_budget[fixed_selected], "single_look"),
    }
    return {
        name: {
            "shots": record["shots"],
            "shared_prefix_sampling_seconds": record["sampling_seconds"],
            **record[key],
        }
        for name, (record, key) in plans.items()
    }


def summarize(rows, groups):
    """Select fixed budget on validation only; bootstrap held-out image groups."""
    validation = {g["group"] for g in groups if g["split"] == "validation"}
    heldout = {g["group"] for g in groups if g["split"] == "test"}
    training = [r for r in rows if r["group"] in validation]
    rates = [
        float(np.mean([r["looks"][i]["single_look"]["certified"] for r in training]))
        for i in range(len(CHECKPOINTS))
    ]
    selected = next(
        (s for s, rate in zip(CHECKPOINTS, rates, strict=True) if rate >= 0.95),
        CHECKPOINTS[-1],
    )
    test = [r for r in rows if r["group"] in heldout]
    per_group = {}
    for row in test:
        per_group.setdefault(row["group"], []).append(decisions(row, selected))
    rng = np.random.default_rng(20261208)
    ordered = sorted(per_group)
    strata = {}
    for g in groups:
        if g["group"] in heldout:
            strata.setdefault((g["side"], g["family"]), []).append(ordered.index(g["group"]))
    boot = np.concatenate(
        [rng.choice(v, size=(1000, len(v)), replace=True) for v in strata.values()], axis=1
    )
    metrics = ("shots", "certified", "false_certificate", "max_error", "mae", "coverage")
    summary = {}
    for method in next(iter(per_group.values()))[0]:
        summary[method] = {}
        for metric in metrics:
            values = np.array(
                [
                    np.mean(
                        [
                            row[method][metric]
                            for row in per_group[g]
                            if row[method][metric] is not None
                        ]
                    )
                    for g in ordered
                ]
            )
            summary[method][metric] = {
                "mean": float(values.mean()),
                "group_bootstrap_95": np.quantile(
                    values[boot].mean(axis=1), [0.025, 0.975]
                ).tolist(),
            }
        summary[method]["false_certificates"] = sum(
            int(r[method]["false_certificate"]) for g in ordered for r in per_group[g]
        )
        summary[method]["trials"] = len(test)
    return {
        "validation_rates": dict(zip(map(str, CHECKPOINTS), rates, strict=True)),
        "selected_fixed_budget": selected,
        "validation_trials": len(training),
        "heldout_trials": len(test),
        "heldout_summary": summary,
    }


def campaign(sampler="aer"):
    if sampler not in ("aer", "analytic"):
        raise ValueError("unknown sampler")
    groups = corpus()
    rows = []
    setup = _aer_sampler if sampler == "aer" else _analytic_sampler
    start = perf_counter()
    for group in groups:
        sample, resources, seconds = setup(group["image"])
        group["circuit_resources"] = resources
        group["setup_seconds"] = seconds
        for repeat in range(REPEATS):
            rows.append(trial(group, repeat, sample))
    assert len(rows) == 960
    assert len({look["seed"] for row in rows for look in row["looks"]}) == 5760
    return {
        "sampler": sampler,
        "checkpoints": CHECKPOINTS,
        "delta": DELTA,
        "tolerance": TOLERANCE,
        "offline_preparations": len(rows) * CHECKPOINTS[-1],
        "total_seconds": perf_counter() - start,
        "groups": groups,
        "trials": rows,
        **summarize(rows, groups),
    }
