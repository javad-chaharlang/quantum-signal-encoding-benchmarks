import numpy as np
import pytest

from qseb.benchmarks.learning_pilots import (
    classification_metrics,
    fidelity_kernel,
    group_split,
    quantum_states,
    rbf_kernel,
    select_budget,
    standardize,
)


def test_group_split_is_disjoint_and_repeatable():
    train, test = group_split(32, 24)
    assert not train & test
    assert train | test == set(range(32))
    assert (train, test) == group_split(32, 24)
    assert len(train) == 24


def test_training_only_standardization():
    train, test = standardize(np.array([[0, 2], [2, 2]]), np.array([[10, 4]]))
    np.testing.assert_allclose(train, [[-1, 0], [1, 0]])
    np.testing.assert_allclose(test, [[9, 2]])


def test_fidelity_and_rbf_kernels():
    x = np.array([[0, 0, 0, 0], [1, -1, 0.5, 0], [0, 0, 0, 0]])
    states = quantum_states(x)
    for kernel in (fidelity_kernel(states, states), rbf_kernel(x, x)):
        np.testing.assert_allclose(kernel, kernel.T, atol=1e-10)
        np.testing.assert_allclose(np.diag(kernel), 1, atol=1e-10)
        assert np.min(np.linalg.eigvalsh(kernel)) > -1e-10
        assert kernel[0, 2] == pytest.approx(1)


def test_tied_auc_and_selection_fallback():
    assert classification_metrics([0, 1], [0, 0])["roc_auc"] == 0.5
    assert classification_metrics([0, 1], [-1, 1])["balanced_accuracy"] == 1
    assert select_budget([0.1, 0.8, 0.9, 1]) == 256
    assert select_budget([0, 0, 0, 0]) == 4096
