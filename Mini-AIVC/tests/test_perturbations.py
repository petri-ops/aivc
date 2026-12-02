from __future__ import annotations

import numpy as np
import pandas as pd

from dataset.perturbations import (
    control_mean,
    indices_for_perturbations,
    mean_delta_by_perturbation,
    split_perturbation_names,
)
from eval.leakage import assert_no_perturbation_leakage


def test_split_keeps_at_least_two_test_perturbations(synthetic_data):
    train, val, test = split_perturbation_names(
        synthetic_data.obs, test_size=0.25, seed=3
    )
    assert len(test) >= 2
    assert not set(train) & set(test)
    assert not set(val) & set(test)
    assert set(train) | set(val) | set(test) == {
        "pert_1",
        "pert_2",
        "pert_3",
        "pert_4",
    }


def test_control_cells_only_in_train(synthetic_data):
    train_names, _, test_names = split_perturbation_names(
        synthetic_data.obs, test_size=0.25, seed=3
    )
    train_idx, _, test_idx = indices_for_perturbations(
        synthetic_data.obs, train_names, test_names
    )
    obs = synthetic_data.obs
    assert set(np.flatnonzero(obs["perturbation"] == "control")) <= set(train_idx)
    assert_no_perturbation_leakage(obs, train_idx, test_idx)


def test_mean_delta_by_perturbation():
    X = np.array([[2.0, 4.0], [4.0, 8.0], [10.0, 20.0]], dtype=np.float32)
    obs = pd.DataFrame({"perturbation": ["control", "p1", "p2"]})
    reference = control_mean(X, obs, np.array([0]))
    np.testing.assert_allclose(reference, [2.0, 4.0])

    deltas, names = mean_delta_by_perturbation(X, obs, ["p1", "p2"], reference)
    assert names == ["p1", "p2"]
    np.testing.assert_allclose(deltas, [[2.0, 4.0], [8.0, 16.0]], rtol=1e-6)
