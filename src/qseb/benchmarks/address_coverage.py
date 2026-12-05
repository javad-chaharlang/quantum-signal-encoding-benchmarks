"""Ideal uniform-address coverage with explicit effective and padded addresses.

The theory applies only to independent shots with uniform address probability.
It does not model amplitude errors, angle estimation, correlated noise or QPU use.
"""


def _validate(effective: int, total: int, shots: int) -> None:
    for value in (effective, total, shots):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("address counts and shots must be integers")
    if not 1 <= effective <= total or shots < 0:
        raise ValueError("require 1 <= effective <= total and nonnegative shots")


def _advance(probabilities: list[float], effective: int, total: int) -> list[float]:
    updated = [0.0] * (effective + 1)
    for seen, probability in enumerate(probabilities):
        new_probability = (effective - seen) / total
        updated[seen] += probability * (1.0 - new_probability)
        if seen < effective:
            updated[seen + 1] += probability * new_probability
    return updated


def address_coverage_probability(effective: int, total: int, shots: int) -> float:
    """Probability of observing all effective addresses at least once."""
    _validate(effective, total, shots)
    probabilities = [1.0] + [0.0] * effective
    for _ in range(shots):
        probabilities = _advance(probabilities, effective, total)
    return min(1.0, max(0.0, probabilities[effective]))


def expected_missing_addresses(effective: int, total: int, shots: int) -> float:
    """Expected effective addresses never observed in independent uniform shots."""
    _validate(effective, total, shots)
    return effective * ((total - 1) / total) ** shots


def minimum_address_shots(
    effective: int, total: int, target: float, *, maximum_shots: int = 1_000_000
) -> int:
    """Find the smallest shot count satisfying the ideal coverage target."""
    _validate(effective, total, maximum_shots)
    if maximum_shots < 1 or not 0 < target < 1:
        raise ValueError("require positive maximum_shots and 0 < target < 1")
    probabilities = [1.0] + [0.0] * effective
    for shots in range(1, maximum_shots + 1):
        probabilities = _advance(probabilities, effective, total)
        if min(1.0, max(0.0, probabilities[effective])) >= target:
            return shots
    raise RuntimeError("target coverage not reached within maximum_shots")
