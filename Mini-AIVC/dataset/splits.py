"""Split utilities.

The most important rule in this project: **split by the thing you want to
generalize to**, not by random cells.

- L0: stratified by cell type (annotation task).
- L1: split by perturbation (unseen perturbation).
- L2: split by combination / cell line (unseen context).
- L4: keep an oracle set that is never seen during training.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def stratified_split(
    obs: pd.DataFrame,
    label_col: str = "cell_type",
    test_size: float = 0.25,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Split indices with per-class stratification.

    Every class with at least two cells contributes at least one test cell and
    at least one train cell. Classes with a single cell go to train.
    """
    if not 0.0 < test_size < 1.0:
        raise ValueError("test_size must be in (0, 1)")
    if label_col not in obs.columns:
        raise KeyError(f"{label_col!r} not in obs.columns")

    rng = np.random.default_rng(seed)
    train_idx: list[int] = []
    test_idx: list[int] = []

    for _, idx in obs.groupby(label_col, sort=True).indices.items():
        idx = np.asarray(idx, dtype=np.int64).copy()
        rng.shuffle(idx)
        if len(idx) == 1:
            train_idx.extend(idx.tolist())
            continue
        n_test = int(round(len(idx) * test_size))
        n_test = max(1, min(n_test, len(idx) - 1))
        test_idx.extend(idx[:n_test].tolist())
        train_idx.extend(idx[n_test:].tolist())

    return np.sort(np.asarray(train_idx, dtype=np.int64)), np.sort(
        np.asarray(test_idx, dtype=np.int64)
    )


def perturbation_split(
    obs: pd.DataFrame,
    test_perturbations: list[str] | tuple[str, ...],
    val_perturbations: list[str] | tuple[str, ...] = (),
    perturbation_col: str = "perturbation",
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Split indices by perturbation name.

    Returns
    -------
    train_idx, val_idx, test_idx
        Indices into ``obs``.
    """
    if perturbation_col not in obs.columns:
        raise KeyError(f"{perturbation_col!r} not in obs.columns")

    perturbations = obs[perturbation_col].astype(str).to_numpy()
    test_mask = np.isin(perturbations, list(test_perturbations))
    val_mask = np.isin(perturbations, list(val_perturbations))
    train_mask = ~(test_mask | val_mask)

    return (
        np.flatnonzero(train_mask).astype(np.int64),
        np.flatnonzero(val_mask).astype(np.int64),
        np.flatnonzero(test_mask).astype(np.int64),
    )


def assert_no_perturbation_overlap(
    obs: pd.DataFrame,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    perturbation_col: str = "perturbation",
) -> None:
    """Raise if any perturbation appears in both train and test."""
    train = set(obs.iloc[train_idx][perturbation_col].astype(str))
    test = set(obs.iloc[test_idx][perturbation_col].astype(str))
    overlap = sorted(train & test)
    if overlap:
        raise ValueError(f"Perturbation leakage between train/test: {overlap}")
