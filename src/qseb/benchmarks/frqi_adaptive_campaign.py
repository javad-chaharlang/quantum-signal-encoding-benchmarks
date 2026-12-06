"""Independent analytic feasibility evaluation of adaptive FRQI allocation."""

from time import perf_counter

import numpy as np

from qseb.benchmarks.frqi_adaptive_budget import (
    CAPS,
    LOOKS,
    C,
    T,
    certificate,
    cost,
    feasible_states,
    run_policy,
)
from qseb.benchmarks.frqi_certificate_campaign import corpus
from qseb.benchmarks.frqi_exact_campaign import fresh_corpus
from qseb.benchmarks.frqi_noise_campaign import (
    CHANNELS,
    _analytic,
    _known_channel,
    _score,
    noise_corpus,
)

REPEATS = 5


def evaluation_corpora():
    old = corpus() + fresh_corpus() + noise_corpus()
    used = {(g["side"], tuple(np.ravel(g["image"]))) for g in old}
    development = [g.copy() for i, g in enumerate(noise_corpus()) if i % 4 < 2]
    rng = np.random.default_rng(20261213)
    test = []
    for side in (2, 4):
        y, x = np.indices((side, side))
        for family in ("smooth", "edge", "near_extreme"):
            for _ in range(2):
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
                    raise RuntimeError("could not generate disjoint image")
                test.append({"side": side, "family": family, "image": image.tolist()})
    for groups in (development, test):
        for i, group in enumerate(groups):
            group["group"] = i
    return development, test


def prefixes_for(group, channel_index, repeat, split):
    """Generate independent disjoint batches and cumulative prefixes."""
    sample, calibrate, _ = _analytic(group["image"], CHANNELS[channel_index])
    stream = (group["group"] * len(CHANNELS) + channel_index) * REPEATS + repeat
    seed = 400000 + (0 if split == "development" else 10000) + stream * 15
    prefixes = [[], [], []]
    raw = []
    start = perf_counter()
    for i, looks in enumerate(LOOKS):
        previous = 0
        total = 0 if i < 2 else np.zeros((group["side"] ** 2, 2), dtype=np.int64)
        for shots in looks:
            count = shots - previous
            if i < 2:
                batch = calibrate(i, count, seed)
                if not 0 <= batch <= count:
                    raise ValueError("invalid calibration count")
                total += batch
                prefixes[i].append((int(total), shots))
                saved = int(batch)
            else:
                batch = sample(count, seed)
                if batch.shape != total.shape or np.any(batch < 0) or batch.sum() != count:
                    raise ValueError("invalid target count")
                total = total + batch
                prefixes[i].append(total.copy())
                saved = batch.tolist()
            raw.append({"stream": i, "shots": count, "seed": seed, "counts": saved})
            seed += 1
            previous = shots
    return prefixes, raw, perf_counter() - start


def observed_at(prefixes, state):
    return tuple(prefixes[i][j] for i, j in enumerate(state))


def select_fixed(groups):
    states = feasible_states(CAPS[-1])
    successes = {state: 0 for state in states}
    raw = []
    for group in groups:
        for i in range(len(CHANNELS)):
            for repeat in range(REPEATS):
                prefixes, batches, seconds = prefixes_for(group, i, repeat, "development")
                raw.append(
                    {
                        "group": group["group"],
                        "channel": i,
                        "repeat": repeat,
                        "batches": batches,
                        "sampling_seconds": seconds,
                    }
                )
                for state in states:
                    result = certificate(observed_at(prefixes, state), fixed=True)
                    successes[state] += int(result["certified"])
    selected = {
        str(cap): min(feasible_states(cap), key=lambda s: (-successes[s], cost(s), s))
        for cap in CAPS
    }
    return (
        selected,
        raw,
        [
            {"state": state, "certificates": successes[state], "cost": cost(state)}
            for state in states
        ],
    )


def _metrics(result, group, state, cap, seconds, path):
    a, b, t = state
    score = _score(result, group["image"], T[t], C[a] + C[b])
    return {
        **score,
        "unused_shots": cap - score["total_shots"],
        "normalized_cost": score["total_shots"] / cap,
        "policy_seconds": seconds,
        "state": state,
        "path": path,
    }


def evaluate(prefixes, group, channel_index, selected):
    output = {}
    for cap in CAPS:
        state = selected[str(cap)]
        start = perf_counter()
        fixed = certificate(observed_at(prefixes, state), fixed=True)
        methods = {
            "fixed": _metrics(fixed, group, state, cap, perf_counter() - start, []),
        }
        for policy in ("balanced", "width"):
            state, result, path, seconds = run_policy(prefixes, cap, policy)
            methods[policy] = _metrics(result, group, state, cap, seconds, path)
        target_index = max(i for i, t in enumerate(T) if t <= cap)
        shots = T[target_index]
        start = perf_counter()
        oracle = _known_channel(prefixes[2][target_index], CHANNELS[channel_index], (shots,))
        score = _score(oracle, group["image"], shots, 0)
        methods["oracle"] = {
            **score,
            "unused_shots": cap - shots,
            "normalized_cost": shots / cap,
            "policy_seconds": perf_counter() - start,
            "state": [None, None, target_index],
            "path": [],
        }
        output[str(cap)] = methods
    return output


def summarize(rows):
    rng = np.random.default_rng(20261214)
    boot = np.concatenate([rng.integers(i, i + 2, size=(1000, 2)) for i in range(0, 12, 2)], axis=1)
    metrics = (
        "certified",
        "false_certificate",
        "total_shots",
        "target_shots",
        "calibration_shots",
        "coverage",
        "unused_shots",
        "normalized_cost",
        "policy_seconds",
    )
    summary = {}
    for i, channel in enumerate(CHANNELS):
        subset = [r for r in rows if r["channel"] == i]
        by_cap = {}
        for cap in map(str, CAPS):
            methods = {}
            for name in subset[0]["decisions"][cap]:
                values = [r["decisions"][cap][name] for r in subset]
                result = {}
                for metric in metrics:
                    means = np.array([r[metric] for r in values], dtype=float)
                    means = means.reshape(12, REPEATS).mean(axis=1)
                    result[metric] = {
                        "mean": float(means.mean()),
                        "group_bootstrap_95": np.quantile(
                            means[boot].mean(axis=1), [0.025, 0.975]
                        ).tolist(),
                    }
                for metric in ("mae", "max_error"):
                    observed = [r[metric] for r in values if r[metric] is not None]
                    result[metric] = {
                        "mean": float(np.mean(observed)) if observed else None,
                        "n": len(observed),
                    }
                result["false_certificates"] = sum(r["false_certificate"] for r in values)
                result["trials"] = len(values)
                methods[name] = result
            by_cap[cap] = methods
        summary[str(i)] = {"channel": channel, "caps": by_cap}
    return summary


def adaptive_campaign():
    start = perf_counter()
    development, test = evaluation_corpora()
    selected, dev_raw, dev_scores = select_fixed(development)
    rows = []
    for group in test:
        for i in range(len(CHANNELS)):
            for repeat in range(REPEATS):
                prefixes, batches, seconds = prefixes_for(group, i, repeat, "test")
                rows.append(
                    {
                        "group": group["group"],
                        "channel": i,
                        "repeat": repeat,
                        "batches": batches,
                        "sampling_seconds": seconds,
                        "decisions": evaluate(prefixes, group, i, selected),
                    }
                )
    assert len(rows) == len(dev_raw) == 240
    return {
        "sampler": "analytic",
        "development_groups": development,
        "test_groups": test,
        "development_trials": dev_raw,
        "development_scores": dev_scores,
        "fixed_allocations": selected,
        "test_trials": rows,
        "summary": summarize(rows),
        "offline_preparations": (len(rows) + len(dev_raw)) * CAPS[-1],
        "seconds": perf_counter() - start,
    }
