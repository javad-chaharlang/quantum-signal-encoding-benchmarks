"""Fresh, disjoint paired comparison of FRQI confidence interval methods."""

from time import perf_counter

import numpy as np

from qseb.benchmarks.frqi_certificate import certify
from qseb.benchmarks.frqi_certificate_campaign import (
    CHECKPOINTS,
    FAMILIES,
    REPEATS,
    _aer_sampler,
    _analytic_sampler,
    corpus,
)
from qseb.benchmarks.frqi_exact_certificate import exact_certificate


def fresh_corpus():
    rng = np.random.default_rng(20261209)
    used = {(g["side"], tuple(np.ravel(g["image"]))) for g in corpus()}
    groups = []
    for side in (2, 4):
        y, x = np.indices((side, side))
        for family in FAMILIES:
            for _ in range(6):
                for _attempt in range(10000):
                    if family == "uniform":
                        image = np.full((side, side), rng.integers(0, 16))
                    elif family == "smooth":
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
                    if key not in used:
                        used.add(key)
                        break
                else:
                    raise RuntimeError("could not generate a unique image in the fixed stratum")
                groups.append(
                    {
                        "group": len(groups),
                        "side": side,
                        "family": family,
                        "image": image.tolist(),
                    }
                )
    return groups


def _score(function, counts, image, family):
    result = function(
        counts[:, 0].tolist(),
        counts[:, 1].tolist(),
        checkpoints=family,
        maximum=15,
    )
    errors = [
        abs(row["estimate"] - target)
        for row, target in zip(result["intervals"], np.ravel(image), strict=True)
        if row["estimate"] is not None
    ]
    error = float(max(errors)) if len(errors) == len(counts) else None
    return {
        "certified": result["certified"],
        "false_certificate": bool(result["certified"] and error > 0.5),
        "max_error": error,
        "mae": float(np.mean(errors)) if error is not None else None,
    }


def compare_trial(group, repeat, sample):
    counts = np.zeros((group["side"] ** 2, 2), dtype=np.int64)
    looks = []
    previous = 0
    for look, shots in enumerate(CHECKPOINTS):
        seed = 200000 + (group["group"] * REPEATS + repeat) * len(CHECKPOINTS) + look
        batch = sample(shots - previous, seed)
        if batch.shape != counts.shape or np.any(batch < 0) or batch.sum() != shots - previous:
            raise ValueError("invalid batch")
        counts += batch
        previous = shots
        looks.append(
            {
                "shots": shots,
                "seed": seed,
                "batch_counts": batch.tolist(),
                "hoeffding": _score(certify, counts, group["image"], CHECKPOINTS),
                "exact": _score(exact_certificate, counts, group["image"], CHECKPOINTS),
                "fixed_exact": _score(exact_certificate, counts, group["image"], (shots,)),
            }
        )
    decisions = {}
    for method in ("hoeffding", "exact"):
        selected = next((r for r in looks if r[method]["certified"]), looks[-1])
        decisions[method] = {"shots": selected["shots"], **selected[method]}
    for budget in (4096, 16384, 65536, 262144):
        row = next(r for r in looks if r["shots"] == budget)
        decisions[f"fixed_exact_{budget}"] = {"shots": budget, **row["fixed_exact"]}
    return {"group": group["group"], "repeat": repeat, "looks": looks, "decisions": decisions}


def compare_campaign(sampler="aer"):
    if sampler not in ("aer", "analytic"):
        raise ValueError("unknown sampler")
    setup = _aer_sampler if sampler == "aer" else _analytic_sampler
    groups = fresh_corpus()
    rows = []
    start = perf_counter()
    for group in groups:
        sample, resources, seconds = setup(group["image"])
        group["resources"] = resources
        group["setup_seconds"] = seconds
        for repeat in range(REPEATS):
            rows.append(compare_trial(group, repeat, sample))
    assert len(rows) == 960
    rng = np.random.default_rng(20261210)
    boot = np.concatenate(
        [rng.integers(i, i + 6, size=(1000, 6)) for i in range(0, 48, 6)], axis=1
    )
    summary = {}
    metrics = ("shots", "certified", "false_certificate", "max_error", "mae")
    for method in rows[0]["decisions"]:
        summary[method] = {}
        for metric in metrics:
            values = np.array([r["decisions"][method][metric] for r in rows], dtype=float).reshape(
                48, REPEATS
            )
            means = np.nanmean(values, axis=1)
            summary[method][metric] = {
                "mean": float(np.nanmean(means)),
                "group_bootstrap_95": np.nanquantile(
                    np.nanmean(means[boot], axis=1), [0.025, 0.975]
                ).tolist(),
            }
        summary[method]["false_certificates"] = sum(
            int(r["decisions"][method]["false_certificate"]) for r in rows
        )
    return {
        "sampler": sampler,
        "trials": rows,
        "groups": groups,
        "summary": summary,
        "offline_preparations": len(rows) * CHECKPOINTS[-1],
        "total_seconds": perf_counter() - start,
    }
