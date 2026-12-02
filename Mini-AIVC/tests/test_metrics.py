from __future__ import annotations

import numpy as np
import pytest

from eval.metrics import (
    accuracy,
    deg_overlap,
    mean_absolute_error,
    mean_squared_error,
    pearson_delta,
    perturbation_discrimination_score,
)


def test_accuracy_perfect():
    assert accuracy(np.array([0, 1, 2]), np.array([0, 1, 2])) == 1.0


def test_accuracy_partial():
    assert accuracy(np.array([0, 0, 1, 1]), np.array([0, 1, 1, 0])) == 0.5


def test_mse_mae():
    y_true = np.array([1.0, 2.0])
    y_pred = np.array([1.0, 4.0])
    assert mean_squared_error(y_true, y_pred) == pytest.approx(2.0)
    assert mean_absolute_error(y_true, y_pred) == pytest.approx(1.0)


def test_pearson_delta_perfect():
    y = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert pearson_delta(y, y) == pytest.approx(1.0)


def test_pearson_delta_zero_variance():
    y = np.ones((2, 2))
    assert pearson_delta(y, y) == 0.0


def test_pds_perfect():
    true = np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]])
    assert perturbation_discrimination_score(true, true) == 1.0


def test_pds_single_perturbation():
    true = np.array([[1.0, 2.0]])
    assert perturbation_discrimination_score(true, true) == 1.0


def test_pds_wrong():
    pred = np.zeros((2, 2))
    true = np.array([[1.0, 0.0], [-1.0, 0.0]])
    # Both predictions are equidistant from both truths -> strict "<" fails.
    assert perturbation_discrimination_score(pred, true) == 0.0


def test_deg_overlap_perfect():
    delta = np.array([3.0, -2.0, 1.0, 0.0])
    assert deg_overlap(delta, delta, k=2) == 1.0


def test_deg_overlap_partial():
    pred = np.array([3.0, -2.0, 0.0, 0.0])
    true = np.array([0.0, 0.0, 1.0, -1.0])
    assert deg_overlap(pred, true, k=1) == 0.0
