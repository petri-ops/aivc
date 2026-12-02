"""Perturbation-level dataset helpers for L1/L2.

The core rule is: split by *perturbation*, never by random cells. A control
population is unperturbed and may be shared as the baseline reference, but a
test perturbation must be completely absent from training.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def split_perturbation_names(
    obs: pd.DataFrame,
    test_size: float = 0.25,
    val_size: float = 0.0,
    seed: int = 42,
    perturbation_col: str = "perturbation",
    control_label: str = "control",
) -> tuple[list[str], list[str], list[str]]:
    """Split non-control perturbation names into train/val/test sets.

    At least two perturbations are kept for test when at least three exist, so
    scale-free metrics such as PDS remain meaningful on tiny fixtures.
    """
    if not 0.0 < test_size < 1.0:
        raise ValueError("test_size must be in (0, 1)")
    if not 0.0 <= val_size < 1.0:
        raise ValueError("val_size must be in [0, 1)")
    if test_size + val_size >= 1.0:
        raise ValueError("test_size + val_size must be < 1")
    if perturbation_col not in obs.columns:
        raise KeyError(f"{perturbation_col!r} not in obs.columns")

    names = sorted(
        set(obs[perturbation_col].astype(str)) - {control_label},
    )
    if len(names) < 2:
        raise ValueError("Need at least two non-control perturbations to split")

    rng = np.random.default_rng(seed)
    names_arr = np.array(names, dtype=object)
    rng.shuffle(names_arr)

    n_test = int(round(len(names_arr) * test_size))
    n_test = max(2, min(n_test, len(names_arr) - 1))
    n_val = int(round(len(names_arr) * val_size))
    n_val = min(n_val, len(names_arr) - n_test - 1)

    test = names_arr[:n_test].tolist()
    val = names_arr[n_test : n_test + n_val].tolist()
    train = names_arr[n_test + n_val :].tolist()
    return sorted(train), sorted(val), sorted(test)


def indices_for_perturbations(
    obs: pd.DataFrame,
    train_names: list[str] | tuple[str, ...],
    test_names: list[str] | tuple[str, ...],
    val_names: list[str] | tuple[str, ...] = (),
    perturbation_col: str = "perturbation",
    control_label: str = "control",
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Map perturbation names back to cell indices.

    Control cells are appended to the training split only: they provide the
    unperturbed reference for computing deltas and never enter the test split.
    """
    values = obs[perturbation_col].astype(str).to_numpy()
    train_mask = np.isin(values, list(train_names))
    val_mask = np.isin(values, list(val_names))
    test_mask = np.isin(values, list(test_names))
    control_mask = values == control_label

    overlap = set(train_names) & set(test_names) | set(val_names) & set(test_names)
    if overlap:
        raise ValueError(f"Perturbation appears in more than one split: {sorted(overlap)}")

    train_idx = np.flatnonzero(train_mask | control_mask).astype(np.int64)
    val_idx = np.flatnonzero(val_mask).astype(np.int64)
    test_idx = np.flatnonzero(test_mask).astype(np.int64)
    return np.sort(train_idx), np.sort(val_idx), np.sort(test_idx)


def control_mean(
    X: np.ndarray,
    obs: pd.DataFrame,
    train_idx: np.ndarray,
    perturbation_col: str = "perturbation",
    control_label: str = "control",
) -> np.ndarray:
    """Mean expression of control cells within the training split."""
    X = np.asarray(X, dtype=np.float32)
    mask = obs.iloc[train_idx][perturbation_col].astype(str).to_numpy() == control_label
    if not mask.any():
        raise ValueError("No control cells in the training split")
    return X[train_idx][mask].mean(axis=0).astype(np.float32)


def mean_delta_by_perturbation(
    X: np.ndarray,
    obs: pd.DataFrame,
    perturbations: list[str] | tuple[str, ...],
    reference: np.ndarray,
    perturbation_col: str = "perturbation",
) -> tuple[np.ndarray, list[str]]:
    """Return ``(mean expression - reference)`` per perturbation.

    Parameters
    ----------
    X:
        Cell-by-gene matrix for the split being summarized.
    obs:
        Metadata aligned with ``X``.
    perturbations:
        Perturbation names to summarize.
    reference:
        Unperturbed reference vector, usually ``control_mean(...)``.
    """
    X = np.asarray(X, dtype=np.float32)
    reference = np.asarray(reference, dtype=np.float32)
    values = obs[perturbation_col].astype(str).to_numpy()

    deltas: list[np.ndarray] = []
    names: list[str] = []
    for name in perturbations:
        mask = values == name
        if not mask.any():
            continue
        deltas.append(X[mask].mean(axis=0) - reference)
        names.append(name)
    if not deltas:
        raise ValueError("None of the requested perturbations has cells")
    return np.asarray(deltas, dtype=np.float32), names
