"""Minimal dataset / batching utilities.

Phase 0 keeps the interface small. The goal is that a PyTorch ``Dataset`` can
be added later without changing the rest of the pipeline.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import numpy as np
import pandas as pd


class CellDataset:
    """A lightweight view over a ``CellData``-style matrix."""

    def __init__(
        self,
        X: np.ndarray,
        obs: pd.DataFrame,
        var: pd.DataFrame,
        indices: np.ndarray | None = None,
    ) -> None:
        self.X = np.asarray(X, dtype=np.float32)
        self.obs = obs.reset_index(drop=True)
        self.var = var.reset_index(drop=True)
        if indices is None:
            indices = np.arange(self.X.shape[0], dtype=np.int64)
        self.indices = np.asarray(indices, dtype=np.int64)

    def __len__(self) -> int:
        return int(self.indices.size)

    def __getitem__(self, i: int) -> dict[str, Any]:
        j = int(self.indices[i])
        row = self.obs.iloc[j]
        return {
            "x": self.X[j],
            "cell_id": str(row["cell_id"]),
            "cell_type": str(row["cell_type"]),
            "batch": str(row["batch"]),
            "perturbation": str(row["perturbation"]),
            "is_control": bool(row["is_control"]),
        }

    def batch_iterator(
        self,
        batch_size: int = 32,
        shuffle: bool = False,
        seed: int = 42,
    ) -> Iterator[dict[str, Any]]:
        if batch_size < 1:
            raise ValueError("batch_size must be >= 1")
        order = self.indices.copy()
        if shuffle:
            rng = np.random.default_rng(seed)
            rng.shuffle(order)

        for start in range(0, len(order), batch_size):
            idx = order[start : start + batch_size]
            rows = self.obs.iloc[idx]
            yield {
                "x": self.X[idx],
                "cell_id": rows["cell_id"].astype(str).to_numpy(),
                "cell_type": rows["cell_type"].astype(str).to_numpy(),
                "batch": rows["batch"].astype(str).to_numpy(),
                "perturbation": rows["perturbation"].astype(str).to_numpy(),
                "is_control": rows["is_control"].to_numpy(dtype=bool),
            }
