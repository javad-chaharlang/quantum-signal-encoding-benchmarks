"""Paired FRQI color-readout pilot with explicit calibration preparation costs."""

from time import perf_counter

import numpy as np

from qseb.benchmarks.frqi_calibrated_certificate import calibrated_certificate
from qseb.benchmarks.frqi_certificate import _intensity
from qseb.benchmarks.frqi_certificate_campaign import CHECKPOINTS, corpus, probabilities
from qseb.benchmarks.frqi_exact_campaign import fresh_corpus
from qseb.benchmarks.frqi_exact_certificate import exact_certificate

CHANNELS = ((0.0, 0.0), (0.01, 0.03), (0.02, 0.08), (0.05, 0.10))
CALIBRATION = (4096, 65536)
REPEATS = 5


def noise_corpus():
    rng = np.random.default_rng(20261211)
    used = {(g["side"], tuple(np.ravel(g["image"]))) for g in corpus() + fresh_corpus()}
    groups = []
    for side in (2, 4):
        y, x = np.indices((side, side))
        for family in ("smooth", "edge", "near_extreme"):
            for _ in range(4):
                for _attempt in range(10000):
                    if family == "smooth":
                        dx, dy = rng.integers(-2, 3, size=2)
                        image = np.clip(rng.integers(0, 16) + dx * x + dy * y, 0, 15)
                    elif family == "edge":
                        axis = x if rng.integers(0, 2) else y
                        split = rng.integers(1, side)
                        low, high = rng.integers(0, 7), rng.integers(9, 16)
                        image = np.where(axis < split, low, high)
                        if rng.integers(0, 2):
                            image = np.flip(image, axis=(0, 1))
                    else:
                        image = rng.choice([0, 1, 14, 15], size=(side, side))
                    key = (side, tuple(np.ravel(image)))
                    if key not in used and len(set(key[1])) > 1:
                        used.add(key)
                        break
                else:
                    raise RuntimeError("could not generate disjoint nonuniform image")
                groups.append(
                    {
                        "group": len(groups),
                        "side": side,
                        "family": family,
                        "image": image.tolist(),
                    }
                )
    return groups


def channel_probabilities(image, channel):
    a, b = channel
    joint = probabilities(image).reshape(-1, 2)
    return (joint @ np.array([[1 - a, a], [b, 1 - b]])).ravel()


def _analytic(image, channel):
    joint = channel_probabilities(image, channel)

    def target(shots, seed):
        return np.random.default_rng(seed).multinomial(shots, joint).reshape(-1, 2)

    def calibration(bit, shots, seed):
        return int(np.random.default_rng(seed).binomial(shots, channel[bit]))

    return target, calibration, None


def _aer(image, channel):
    from qiskit import QuantumCircuit
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, ReadoutError

    from qseb.benchmarks.matched_comparison import compile_case
    from qseb.image import build_frqi_circuit, decode_image_counts

    a, b = channel
    model = NoiseModel()
    model.add_readout_error(ReadoutError([[1 - a, a], [b, 1 - b]]), [0])
    backend = AerSimulator(noise_model=model, max_parallel_threads=1)
    circuit, spec = build_frqi_circuit(image, intensity_bits=4)
    compiled, resources = compile_case(circuit)
    measured = compiled.measure_all(inplace=False)
    known = [QuantumCircuit(1, 1), QuantumCircuit(1, 1)]
    known[1].x(0)
    for qc in known:
        qc.measure(0, 0)

    def counts(qc, shots, seed):
        return backend.run(qc, shots=shots, seed_simulator=seed).result().get_counts()

    def target(shots, seed):
        decoded = decode_image_counts(counts(measured, shots, seed), spec)
        return np.array(
            [[decoded.get(a, {}).get(b, 0) for b in (0, 1)] for a in range(spec.side**2)],
            dtype=np.int64,
        )

    def calibration(bit, shots, seed):
        return int(counts(known[bit], shots, seed).get(str(1 - bit), 0))

    return target, calibration, resources


def _known_channel(counts, channel, checkpoints):
    """Treat channel rates as known: oracle or deliberately naive plug-in."""
    a, b = channel
    result = exact_certificate(
        counts[:, 0].tolist(), counts[:, 1].tolist(), checkpoints=checkpoints, maximum=15
    )
    result["certified"] = a + b < 1
    for z, o, row in zip(counts[:, 0], counts[:, 1], result["intervals"], strict=True):
        if z + o == 0 or a + b >= 1:
            row.update(estimate=None, lower=0.0, upper=15.0, radius=None)
            result["certified"] = False
            continue
        # Transform probability endpoints recovered from the intensity interval.
        lo, hi = np.sin(np.pi * np.array([row["lower"], row["upper"]]) / 30) ** 2
        scale = 1 - a - b
        lo, hi = max(0.0, (lo - a) / scale), min(1.0, (hi - a) / scale)
        if lo > hi:
            row.update(estimate=None, lower=0.0, upper=15.0, radius=None)
            result["certified"] = False
            continue
        estimate = _intensity(float(np.clip((o / (z + o) - a) / scale, lo, hi)), 15)
        lower, upper = _intensity(lo, 15), _intensity(hi, 15)
        radius = max(estimate - lower, upper - estimate)
        row.update(estimate=estimate, lower=lower, upper=upper, radius=radius)
        result["certified"] = result["certified"] and radius <= 0.5
    return result


def _score(result, image, target_shots, cal_shots):
    errors = [
        abs(row["estimate"] - value)
        for row, value in zip(result["intervals"], np.ravel(image), strict=True)
        if row["estimate"] is not None
    ]
    error = float(max(errors)) if len(errors) == np.size(image) else None
    return {
        "certified": result["certified"],
        "false_certificate": bool(result["certified"] and error > 0.5),
        "max_error": error,
        "mae": float(np.mean(errors)) if error is not None else None,
        "coverage": len(errors) / np.size(image),
        "target_shots": target_shots,
        "calibration_shots": cal_shots,
        "total_shots": target_shots + cal_shots,
    }


def noise_trial(group, channel_index, repeat, sample, calibrate):
    channel = CHANNELS[channel_index]
    seed0 = 300000 + (group["group"] * len(CHANNELS) * REPEATS + channel_index * REPEATS
                      + repeat) * 10
    calibration = {}
    raw_calibration = []
    for bit in (0, 1):
        previous, wrong = 0, 0
        for i, budget in enumerate(CALIBRATION):
            seed = seed0 + 6 + bit * len(CALIBRATION) + i
            batch = calibrate(bit, budget - previous, seed)
            if not 0 <= batch <= budget - previous:
                raise ValueError("invalid calibration count")
            raw_calibration.append(
                {"bit": bit, "seed": seed, "shots": budget - previous, "wrong": batch}
            )
            wrong += batch
            calibration[bit, budget] = (wrong, budget)
            previous = budget
    counts = np.zeros((group["side"] ** 2, 2), dtype=np.int64)
    looks = []
    previous = 0
    for i, budget in enumerate(CHECKPOINTS):
        batch = sample(budget - previous, seed0 + i)
        if batch.shape != counts.shape or np.any(batch < 0) or batch.sum() != budget - previous:
            raise ValueError("invalid target counts")
        counts += batch
        previous = budget
        methods = {
            "naive": (_known_channel(counts, (0.0, 0.0), CHECKPOINTS), 0),
            "oracle": (_known_channel(counts, channel, CHECKPOINTS), 0),
        }
        for cal in CALIBRATION:
            zero, one = calibration[0, cal], calibration[1, cal]
            plug = (zero[0] / cal, one[0] / cal)
            methods[f"plugin_{cal}"] = (_known_channel(counts, plug, CHECKPOINTS), 2 * cal)
            kw = dict(calibration_zero=zero, calibration_one=one, maximum=15)
            args = (counts[:, 0].tolist(), counts[:, 1].tolist())
            result = calibrated_certificate(*args, checkpoints=CHECKPOINTS, **kw)
            methods[f"calibrated_{cal}"] = (result, 2 * cal)
            if budget == CHECKPOINTS[-1]:
                result = calibrated_certificate(*args, checkpoints=(budget,), **kw)
                methods[f"fixed_calibrated_{cal}"] = (result, 2 * cal)
        looks.append(
            {
                "shots": budget,
                "seed": seed0 + i,
                "batch_counts": batch.tolist(),
                "methods": {
                    name: _score(result, group["image"], budget, cost)
                    for name, (result, cost) in methods.items()
                },
            }
        )
    decisions = {}
    for method in looks[-1]["methods"]:
        candidates = [r["methods"][method] for r in looks if method in r["methods"]]
        decisions[method] = next((r for r in candidates if r["certified"]), candidates[-1])
    return {
        "group": group["group"],
        "channel": channel_index,
        "repeat": repeat,
        "calibration": raw_calibration,
        "looks": looks,
        "decisions": decisions,
    }


def noise_campaign(sampler="aer"):
    if sampler not in ("analytic", "aer"):
        raise ValueError("unknown sampler")
    setup = _analytic if sampler == "analytic" else _aer
    start = perf_counter()
    groups = noise_corpus()
    rows = []
    for group in groups:
        for i, channel in enumerate(CHANNELS):
            sample, calibrate, resources = setup(group["image"], channel)
            group["resources"] = resources
            for repeat in range(REPEATS):
                rows.append(noise_trial(group, i, repeat, sample, calibrate))
    rng = np.random.default_rng(20261212)
    boot = np.concatenate(
        [rng.integers(i, i + 4, size=(1000, 4)) for i in range(0, 24, 4)], axis=1
    )
    summary = {}
    metrics = ("certified", "false_certificate", "total_shots", "target_shots", "coverage")
    for i, channel in enumerate(CHANNELS):
        selected = [r for r in rows if r["channel"] == i]
        methods = {}
        for name in selected[0]["decisions"]:
            decisions = [r["decisions"][name] for r in selected]
            result = {}
            for metric in metrics:
                values = np.array([r[metric] for r in decisions], dtype=float)
                means = values.reshape(24, REPEATS).mean(axis=1)
                result[metric] = {
                    "mean": float(means.mean()),
                    "group_bootstrap_95": np.quantile(
                        means[boot].mean(axis=1), [0.025, 0.975]
                    ).tolist(),
                }
            for metric in ("max_error", "mae"):
                values = [r[metric] for r in decisions if r[metric] is not None]
                result[metric] = {
                    "mean": float(np.mean(values)) if values else None,
                    "n": len(values),
                }
            result["false_certificates"] = sum(r["false_certificate"] for r in decisions)
            result["trials"] = len(decisions)
            methods[name] = result
        summary[str(i)] = {"channel": channel, "methods": methods}
    return {
        "sampler": sampler,
        "groups": groups,
        "trials": rows,
        "summary": summary,
        "offline_target_preparations": len(rows) * CHECKPOINTS[-1],
        "offline_calibration_preparations": len(rows) * 2 * CALIBRATION[-1],
        "seconds": perf_counter() - start,
    }
