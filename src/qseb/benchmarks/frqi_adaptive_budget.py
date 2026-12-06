"""Finite-look adaptive allocation using observed counts only."""

from time import perf_counter

import numpy as np

from qseb.benchmarks.frqi_calibrated_certificate import calibrated_certificate

C = (4096, 16384, 65536, 262144)
T = (256, 1024, 4096, 16384, 65536, 262144, 1048576)
LOOKS = (C, C, T)
CAPS = (393216, 1572864)
INITIAL = (0, 0, 0)


def cost(state):
    return sum(LOOKS[i][j] for i, j in enumerate(state))


def feasible_states(cap):
    return [
        (a, b, t)
        for a in range(len(C))
        for b in range(len(C))
        for t in range(len(T))
        if cost((a, b, t)) <= cap
    ]


def certificate(observed, *, fixed=False):
    a, b, counts = observed
    shots = int(counts.sum())
    return calibrated_certificate(
        counts[:, 0].tolist(),
        counts[:, 1].tolist(),
        calibration_zero=a,
        calibration_one=b,
        checkpoints=(shots,) if fixed else T,
        calibration_checkpoints=None if fixed else C,
        maximum=15,
    )


def radius(result):
    return max(15.0 if r["radius"] is None else r["radius"] for r in result["intervals"])


def _predict_counts(counts, increment):
    flat = counts.ravel()
    expected = increment * (flat + 0.5) / (flat.sum() + 0.5 * len(flat))
    integer = np.floor(expected).astype(np.int64)
    remaining = increment - int(integer.sum())
    order = np.argsort(-(expected - integer), kind="stable")
    integer[order[:remaining]] += 1
    return counts + integer.reshape(counts.shape)


def forecast(observed, stream, increment):
    values = list(observed)
    if stream < 2:
        wrong, total = values[stream]
        extra = round(increment * (wrong + 0.5) / (total + 1))
        values[stream] = (wrong + extra, total + increment)
    else:
        values[2] = _predict_counts(values[2], increment)
    return tuple(values)


def next_state(state, observed, cap, policy, result):
    candidates = []
    for i, j in enumerate(state):
        if j + 1 == len(LOOKS[i]):
            continue
        new = list(state)
        new[i] += 1
        new = tuple(new)
        if cost(new) > cap:
            continue
        increment = cost(new) - cost(state)
        if policy == "balanced":
            score = LOOKS[i][j] / LOOKS[i][-1]
        elif policy == "width":
            predicted = certificate(forecast(observed, i, increment))
            score = -(radius(result) - radius(predicted)) / increment
        else:
            raise ValueError("unknown policy")
        candidates.append((score, 0 if policy == "balanced" else increment, i, new))
    return min(candidates)[-1] if candidates else None


def run_policy(prefixes, cap, policy):
    """Reveal only the selected cumulative prefix at each decision."""
    state = INITIAL
    if cost(state) > cap:
        raise ValueError("cap too small")
    start = perf_counter()
    path = []
    while True:
        observed = tuple(prefixes[i][j] for i, j in enumerate(state))
        result = certificate(observed)
        path.append({"state": state, "cost": cost(state), "certified": result["certified"]})
        if result["certified"]:
            break
        new = next_state(state, observed, cap, policy, result)
        if new is None:
            break
        state = new
    return state, result, path, perf_counter() - start
