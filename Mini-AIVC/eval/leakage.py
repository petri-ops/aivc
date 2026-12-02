"""Leakage checks.

Leakage is the most common reason a "great" AIVC result does not generalize.
These helpers are intentionally explicit and easy to call from tests/CI.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def split_overlap(
    obs: pd.DataFrame,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    columns: tuple[str, ...] = ("perturbation", "batch", "cell_id"),
) -> dict[str, list[str]]:
    """Return the values shared between train/test for each column."""
    report: dict[str, list[str]] = {}
    train = obs.iloc[train_idx]
    test = obs.iloc[test_idx]
    for column in columns:
        if column not in obs.columns:
            continue
        report[column] = sorted(set(train[column].astype(str)) & set(test[column].astype(str)))
    return report


def assert_no_perturbation_leakage(
    obs: pd.DataFrame,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    perturbation_col: str = "perturbation",
) -> None:
    """Raise if a perturbation appears in both train and test."""
    train = set(obs.iloc[train_idx][perturbation_col].astype(str))
    test = set(obs.iloc[test_idx][perturbation_col].astype(str))
    overlap = sorted(train & test)
    if overlap:
        raise ValueError(f"Perturbation leakage between train/test: {overlap}")


def assert_disjoint_indices(train_idx: np.ndarray, test_idx: np.ndarray) -> None:
    """Raise if the same cell index appears in both splits."""
    overlap = np.intersect1d(train_idx, test_idx)
    if overlap.size:
        raise ValueError(f"Index overlap between train/test: {overlap[:10].tolist()}")
