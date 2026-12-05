"""Independent checks for padded-address coverage theory."""

from itertools import product

import pytest

from qseb.benchmarks.address_coverage import (
    address_coverage_probability,
    expected_missing_addresses,
    minimum_address_shots,
)
from qseb.benchmarks.shot_sensitivity import full_coverage_probability


@pytest.mark.parametrize(("effective", "total"), [(1, 2), (2, 4), (3, 4), (4, 4)])
@pytest.mark.parametrize("shots", [0, 1, 2, 3, 4])
def test_matches_exhaustive_enumeration(effective, total, shots):
    outcomes = product(range(total), repeat=shots)
    successful = sum(set(range(effective)).issubset(outcome) for outcome in outcomes)
    expected = successful / total**shots
    assert address_coverage_probability(effective, total, shots) == pytest.approx(expected)


@pytest.mark.parametrize("count", [1, 2, 4, 8])
def test_agrees_with_legacy_unpadded_model(count):
    assert address_coverage_probability(count, count, 32) == pytest.approx(
        full_coverage_probability(count, 32)
    )


def test_padding_and_threshold():
    assert expected_missing_addresses(2, 4, 1) == 1.5
    assert minimum_address_shots(2, 4, 0.95) > minimum_address_shots(2, 2, 0.95)
    shots = minimum_address_shots(3, 4, 0.99)
    assert address_coverage_probability(3, 4, shots) >= 0.99
    assert address_coverage_probability(3, 4, shots - 1) < 0.99


@pytest.mark.parametrize("dimensions", [(0, 4, 1), (5, 4, 1), (2, 4, -1), (True, 4, 1)])
def test_invalid_dimensions(dimensions):
    with pytest.raises(ValueError):
        address_coverage_probability(*dimensions)
