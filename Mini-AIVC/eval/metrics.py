"""Metrics used across the five stages.

Phase 0 implements the L0 classification metrics plus the perturbation metrics
that will be used by L1/L2. Every metric is small, deterministic, and unit
tested.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    adjusted_rand_score,
    f1_score,
    normalized_mutual_info_score,
)


def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(accuracy_score(y_true, y_pred))


def macro_f1(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(f1_score(y_true, y_pred, average="macro", zero_division=0))


def adjusted_rand_index(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(adjusted_rand_score(y_true, y_pred))


def normalized_mutual_info(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(normalized_mutual_info_score(y_true, y_pred))


def mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)
    return float(np.mean((y_true - y_pred) ** 2))


def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=np.float64)
    y_pred = np.asarray(y_pred, dtype=np.float64)
    return float(np.mean(np.abs(y_true - y_pred)))


def pearson_delta(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Pearson correlation between flattened predicted and true deltas.

    Returns 0.0 when either side has zero variance, which is a deliberate
    conservative choice for tiny test fixtures.
    """
    a = np.asarray(y_true, dtype=np.float64).ravel()
    b = np.asarray(y_pred, dtype=np.float64).ravel()
    if a.size == 0 or b.size == 0 or a.size != b.size:
        raise ValueError("y_true and y_pred must have the same non-zero size")
    if a.std() == 0.0 or b.std() == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def perturbation_discrimination_score(
    pred_deltas: np.ndarray,
    true_deltas: np.ndarray,
) -> float:
    """A simplified, scale-free PDS.

    For each perturbation i, check whether the prediction for i is closer to
    its own true delta than to any other perturbation's true delta. Returns the
    fraction of perturbations that pass.

    Parameters
    ----------
    pred_deltas, true_deltas:
        Arrays with shape ``(n_perturbations, n_genes)``.
    """
    pred = np.asarray(pred_deltas, dtype=np.float64)
    true = np.asarray(true_deltas, dtype=np.float64)
    if pred.shape != true.shape:
        raise ValueError("pred_deltas and true_deltas must have the same shape")
    n = pred.shape[0]
    if n == 0:
        return 0.0
    if n == 1:
        return 1.0

    hits = 0
    for i in range(n):
        own = np.linalg.norm(pred[i] - true[i])
        others = [
            np.linalg.norm(pred[i] - true[j])
            for j in range(n)
            if j != i
        ]
        if own < min(others):
            hits += 1
    return float(hits / n)


def deg_overlap(
    pred_delta: np.ndarray,
    true_delta: np.ndarray,
    k: int = 20,
) -> float:
    """Jaccard overlap between the top-k absolute deltas."""
    pred = np.asarray(pred_delta, dtype=np.float64).ravel()
    true = np.asarray(true_delta, dtype=np.float64).ravel()
    if pred.shape != true.shape:
        raise ValueError("pred_delta and true_delta must have the same shape")
    k = min(k, pred.size)
    if k == 0:
        return 0.0
    pred_top = set(np.argsort(np.abs(pred))[-k:].tolist())
    true_top = set(np.argsort(np.abs(true))[-k:].tolist())
    union = pred_top | true_top
    if not union:
        return 0.0
    return float(len(pred_top & true_top) / len(union))
