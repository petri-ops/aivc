"""Small, dependency-light preprocessing helpers.

For real single-cell data we will switch to scanpy/anndata in v0.1. Phase 0
implements the same ideas in numpy so the smoke path stays fast and stable.
"""

from __future__ import annotations

import numpy as np


def normalize_total(X: np.ndarray, target_sum: float = 1e4) -> np.ndarray:
    """Library-size normalize each cell to ``target_sum``."""
    X = np.asarray(X, dtype=np.float32)
    counts = X.sum(axis=1, keepdims=True)
    counts = np.where(counts <= 0, 1.0, counts)
    return (X / counts * target_sum).astype(np.float32)


def log1p(X: np.ndarray) -> np.ndarray:
    """Log1p transform."""
    return np.log1p(np.asarray(X, dtype=np.float32))


def select_hvg(X: np.ndarray, n_top: int = 2000) -> np.ndarray:
    """Select the top-variance genes and return their indices (sorted)."""
    X = np.asarray(X)
    if n_top >= X.shape[1]:
        return np.arange(X.shape[1], dtype=np.int64)
    variances = X.var(axis=0)
    return np.sort(np.argsort(variances)[-n_top:]).astype(np.int64)


def preprocess(
    X: np.ndarray,
    n_hvg: int = 2000,
    target_sum: float = 1e4,
) -> tuple[np.ndarray, np.ndarray]:
    """Normalize, log-transform, and select highly variable genes.

    Returns
    -------
    X_processed:
        ``(n_cells, n_hvg)`` float32 matrix.
    hvg_idx:
        Indices of the selected genes in the original matrix.
    """
    X = normalize_total(X, target_sum=target_sum)
    X = log1p(X)
    hvg_idx = select_hvg(X, n_top=n_hvg)
    return X[:, hvg_idx].astype(np.float32), hvg_idx
