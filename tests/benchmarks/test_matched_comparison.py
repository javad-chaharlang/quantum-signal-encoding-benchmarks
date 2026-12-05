from collections import Counter

import pytest

from qseb.benchmarks.matched_comparison import (
    compare_grayscale_image,
    compare_mono_audio,
    evaluate_counts,
)


def test_missing_invalid_and_padding_remain_separate():
    decoded = {0: Counter({1: 2}), 2: Counter({0: 1})}
    result = evaluate_counts(decoded, [1, 2], 4, invalid=1)
    assert result["estimated"] == [1, None]
    assert result["coverage"] == 0.5
    assert result["exact_fraction_all_addresses"] == 0.5
    assert result["conditional_mae_grid_units"] == 0
    assert result["valid_padding_shot_fraction"] == 0.25
    assert result["invalid_code_shot_fraction"] == 0.25


def test_reject_incomplete_shot_accounting():
    with pytest.raises(ValueError, match="accounting"):
        evaluate_counts({0: Counter({0: 1})}, [0], 2)


def test_matched_mono_ideal_reconstructs_common_grid():
    report = compare_mono_audio(budgets=(512,), seeds=(42,), conditions=("ideal",))
    for method in report["methods"].values():
        assert method["runs"][0]["estimated"] == [-3, 0, 3]
        assert method["runs"][0]["coverage"] == 1
        assert method["resources"]["qubits"] == 5


def test_matched_image_ideal_uses_equal_budget():
    report = compare_grayscale_image(
        [[0, 1], [2, 3]],
        intensity_bits=2,
        budgets=(1024,),
        seeds=(42,),
        conditions=("ideal",),
    )
    for method in report["methods"].values():
        assert method["runs"][0]["shots"] == 1024
        assert method["runs"][0]["coverage"] == 1
        assert method["runs"][0]["estimated"] == [0, 1, 2, 3]


def test_noisy_image_smoke():
    report = compare_grayscale_image(
        [[0, 1], [2, 3]],
        intensity_bits=2,
        budgets=(128,),
        seeds=(42,),
        conditions=("synthetic",),
    )
    assert all(
        0 <= method["runs"][0]["exact_fraction_all_addresses"] <= 1
        for method in report["methods"].values()
    )
