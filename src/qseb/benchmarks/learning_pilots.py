"""Small, held-out synthetic learning pilots; no quantum-advantage claims."""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qseb.benchmarks.matched_comparison import compile_case, evaluate_counts, simulator_for
from qseb.hiding import embed_neqr
from qseb.image import build_frqi_circuit, decode_image_counts, exact_image_probabilities

BUDGETS = (64, 256, 1024, 4096)
SEEDS = (42, 52, 62)


def group_split(n, train, seed=2026):
    if not 0 < train < n:
        raise ValueError("nonempty train and test groups required")
    order = np.random.default_rng(seed).permutation(n)
    return set(map(int, order[:train])), set(map(int, order[train:]))


def descriptors(image):
    """Same four blind, classical descriptors for all classifiers."""
    x = np.asarray(image, dtype=float)
    return np.array(
        [
            x.mean(),
            x.std(),
            np.mean(x.astype(int) % 2),
            (np.abs(np.diff(x, axis=0)).mean() + np.abs(np.diff(x, axis=1)).mean()) / 2,
        ]
    )


def standardize(train, test):
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale = np.where(scale > 1e-12, scale, 1)
    return (train - center) / scale, (test - center) / scale


def feature_circuit(row):
    """Four-qubit fixed feature map; inputs are classical descriptors."""
    angles = np.tanh(np.asarray(row, dtype=float)) * np.pi / 2
    circuit = QuantumCircuit(len(angles))
    for q, value in enumerate(angles):
        circuit.h(q)
        circuit.rz(float(value), q)
        circuit.ry(float(value), q)
    for q in range(len(angles) - 1):
        circuit.cx(q, q + 1)
        circuit.rz(float(angles[q] * angles[q + 1]), q + 1)
        circuit.cx(q, q + 1)
    return circuit


def quantum_states(rows):
    return np.asarray([Statevector.from_instruction(feature_circuit(row)).data for row in rows])


def fidelity_kernel(left, right):
    return np.abs(left @ right.conj().T) ** 2


def rbf_kernel(left, right):
    squared = ((left[:, None, :] - right[None, :, :]) ** 2).sum(axis=2)
    return np.exp(-squared / left.shape[1])


def classification_metrics(labels, scores):
    labels = np.asarray(labels)
    scores = np.asarray(scores)
    if set(labels) != {0, 1} or len(labels) != len(scores):
        raise ValueError("both binary classes and matching scores required")
    predicted = scores >= 0
    positive, negative = scores[labels == 1], scores[labels == 0]
    differences = positive[:, None] - negative[None, :]
    auc = np.mean((differences > 0) + 0.5 * (differences == 0))
    return {
        "accuracy": float(np.mean(predicted == labels)),
        "balanced_accuracy": float(
            (np.mean(predicted[labels == 1]) + np.mean(~predicted[labels == 0])) / 2
        ),
        "roc_auc": float(auc),
        "scores": scores.tolist(),
        "predictions": predicted.astype(int).tolist(),
    }


def _ridge_classifier(train_kernel, test_kernel, labels):
    alpha = np.linalg.solve(train_kernel + 0.1 * np.eye(len(labels)), 2 * labels - 1)
    return test_kernel @ alpha


def _read_ideal_neqr(circuit, spec):
    probabilities = exact_image_probabilities(circuit, spec)
    assert len(probabilities) == spec.side**2
    values = {}
    for (address, word), probability in probabilities.items():
        assert abs(probability - 1 / spec.side**2) < 1e-10
        assert address not in values
        values[address] = word
    return np.array([values[i] for i in range(spec.side**2)]).reshape(spec.side, spec.side)


def steganalysis_pilot():
    """32 paired image groups; ideal NEQR target readout, not noisy shots."""
    rng = np.random.default_rng(20261205)
    train_groups, test_groups = group_split(32, 24)
    rows = []
    used = set()
    for group in range(32):
        while True:
            base = rng.integers(1, 6)
            horizontal, vertical = rng.integers(-1, 2, size=2)
            y, x = np.indices((4, 4))
            cover = np.clip(
                base + horizontal * x + vertical * y + rng.integers(-1, 2, size=(4, 4)),
                0,
                7,
            )
            key = tuple(cover.ravel())
            if key not in used:
                used.add(key)
                break
        addresses = [int(a) for a in rng.choice(16, 8, replace=False)]
        payload = [int(b) for b in rng.integers(0, 2, size=8)]
        embedded = embed_neqr(cover.tolist(), payload, intensity_bits=3, addresses=addresses)
        clean = _read_ideal_neqr(embedded.preparation, embedded.spec)
        stego = _read_ideal_neqr(embedded.circuit, embedded.spec)
        np.testing.assert_array_equal(clean, cover)
        np.testing.assert_array_equal(stego.ravel(), embedded.stego)
        for label, image in ((0, clean), (1, stego)):
            rows.append(
                {
                    "group": group,
                    "label": label,
                    "features": descriptors(image).tolist(),
                    "image": image.tolist(),
                    "changed": len(embedded.changed),
                    "split": "train" if group in train_groups else "test",
                }
            )
    train = [row for row in rows if row["group"] in train_groups]
    test = [row for row in rows if row["group"] in test_groups]
    train_x, test_x = standardize(
        np.array([r["features"] for r in train]), np.array([r["features"] for r in test])
    )
    train_y = np.array([r["label"] for r in train])
    test_y = np.array([r["label"] for r in test])
    train_states, test_states = quantum_states(train_x), quantum_states(test_x)
    kernels = {
        "linear": (train_x @ train_x.T / 4 + 1, test_x @ train_x.T / 4 + 1),
        "rbf": (rbf_kernel(train_x, train_x), rbf_kernel(test_x, train_x)),
        "quantum_fidelity": (
            fidelity_kernel(train_states, train_states),
            fidelity_kernel(test_states, train_states),
        ),
    }
    methods = {
        name: classification_metrics(test_y, _ridge_classifier(k, cross, train_y))
        for name, (k, cross) in kernels.items()
    }
    _, resources = compile_case(feature_circuit(train_x[0]))
    return {
        "scope": "synthetic blind NEQR pilot, exact state readout and ideal fidelity kernel",
        "training_groups": sorted(train_groups),
        "test_groups": sorted(test_groups),
        "regularization": 0.1,
        "embedding_bits_per_image": 8,
        "unchanged_pairs": sum(r["changed"] == 0 for r in train + test) // 2,
        "feature_map_resources": resources,
        "feature_statevectors": len(rows),
        "test_labels": test_y.tolist(),
        "methods": methods,
        "rows": rows,
    }


def _selection_features(image, shots):
    flat = np.asarray(image, dtype=float).ravel() / 15
    budget = np.log2(shots) / 12
    return np.array(
        [
            flat.mean(),
            flat.std(),
            np.mean(flat * (1 - flat)),
            budget,
            budget**2,
            budget * flat.std(),
        ]
    )


def select_budget(predictions, threshold=0.8):
    """Fixed threshold, cheapest predicted pass; maximum-budget fallback."""
    for budget, score in zip(BUDGETS, predictions, strict=True):
        if score >= threshold:
            return budget
    return BUDGETS[-1]


def selection_pilot():
    """Held-out FRQI budget selection; outcomes are actual ideal Aer counts."""
    rng = np.random.default_rng(20261206)
    train_groups, test_groups = group_split(24, 16, seed=2027)
    backend = simulator_for("ideal")
    rows = []
    images = []
    used = set()
    for group in range(24):
        while True:
            image = rng.integers(0, 16, size=(2, 2)).tolist()
            key = tuple(v for row in image for v in row)
            if key not in used:
                used.add(key)
                break
        images.append(image)
        expected = [v for row in image for v in row]
        circuit, spec = build_frqi_circuit(image, intensity_bits=4)
        compiled, resource = compile_case(circuit)
        measured = compiled.measure_all(inplace=False)
        for shots in BUDGETS:
            for seed in SEEDS:
                counts = dict(
                    backend.run(measured, shots=shots, seed_simulator=seed).result().get_counts()
                )
                score = evaluate_counts(
                    decode_image_counts(counts, spec), expected, shots, angle_max=15
                )
                mae = score["conditional_mae_grid_units"]
                passed = score["coverage"] == 1 and mae is not None and mae <= 0.5
                rows.append(
                    {
                        "group": group,
                        "shots": shots,
                        "seed": seed,
                        "pass": bool(passed),
                        "coverage": score["coverage"],
                        "mae": mae,
                        "counts": counts,
                        "cx": resource["cx"],
                    }
                )
    training = [row for row in rows if row["group"] in train_groups]
    training_x = np.array([_selection_features(images[r["group"]], r["shots"]) for r in training])
    training_y = np.array([r["pass"] for r in training], dtype=float)
    center = training_x.mean(axis=0)
    scale = np.where(training_x.std(axis=0) > 1e-12, training_x.std(axis=0), 1)
    design = np.column_stack([np.ones(len(training_x)), (training_x - center) / scale])
    weights = np.linalg.solve(
        design.T @ design + 0.1 * np.eye(design.shape[1]), design.T @ training_y
    )
    pooled = [
        float(np.mean([r["pass"] for r in training if r["shots"] == shots])) for shots in BUDGETS
    ]
    decisions = []
    for group in sorted(test_groups):
        x = np.array([_selection_features(images[group], shots) for shots in BUDGETS])
        predictions = np.clip(
            np.column_stack([np.ones(len(x)), (x - center) / scale]) @ weights, 0, 1
        )
        choices = {
            "ridge_surrogate": select_budget(predictions),
            "pooled_training_rate": select_budget(pooled),
            "fixed_1024": 1024,
            "maximum_budget": 4096,
        }
        for method, shots in choices.items():
            outcomes = [r for r in rows if r["group"] == group and r["shots"] == shots]
            assert len(outcomes) == len(SEEDS)
            decisions.append(
                {
                    "method": method,
                    "group": group,
                    "shots": shots,
                    "pass_rate": float(np.mean([r["pass"] for r in outcomes])),
                    "predicted_scores": predictions.tolist() if method == "ridge_surrogate" else [],
                }
            )
    summary = {}
    for name in sorted({r["method"] for r in decisions}):
        selected = [r for r in decisions if r["method"] == name]
        summary[name] = {
            "heldout_pass_rate": float(np.mean([r["pass_rate"] for r in selected])),
            "mean_selected_shots": float(np.mean([r["shots"] for r in selected])),
        }
    return {
        "scope": "synthetic four-pixel FRQI selection, ideal Aer; ridge scores not calibrated",
        "success_rule": "full coverage and conditional MAE <= 0.5 intensity units",
        "decision_threshold": 0.8,
        "training_groups": sorted(train_groups),
        "test_groups": sorted(test_groups),
        "training_runs": len(training),
        "all_runs": len(rows),
        "budgets": BUDGETS,
        "seeds": SEEDS,
        "pooled_training_rates": pooled,
        "images": images,
        "decisions": decisions,
        "summary": summary,
        "rows": rows,
    }
