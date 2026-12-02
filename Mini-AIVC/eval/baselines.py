"""Simple baselines that every model must beat.

These are intentionally boring. If a fancy model cannot beat them, the model
is not ready; if the baseline is already strong, that is an important finding.
"""

from __future__ import annotations

import numpy as np


class MajorityBaseline:
    """Predict the most frequent label."""

    def fit(self, y: np.ndarray) -> "MajorityBaseline":
        values, counts = np.unique(y, return_counts=True)
        self.label_ = values[int(np.argmax(counts))]
        return self

    def predict(self, n: int) -> np.ndarray:
        if not hasattr(self, "label_"):
            raise RuntimeError("MajorityBaseline is not fitted")
        return np.full(n, self.label_, dtype=object)


class NoChangeBaseline:
    """Predict zero delta for every perturbation."""

    def fit(self, deltas: np.ndarray) -> "NoChangeBaseline":
        del deltas
        return self

    def predict(self, n: int, n_genes: int) -> np.ndarray:
        return np.zeros((n, n_genes), dtype=np.float32)


class MeanDeltaBaseline:
    """Predict the mean training delta for every perturbation."""

    def fit(self, deltas: np.ndarray) -> "MeanDeltaBaseline":
        deltas = np.asarray(deltas, dtype=np.float32)
        self.mean_delta_ = deltas.mean(axis=0)
        return self

    def predict(self, n: int) -> np.ndarray:
        if not hasattr(self, "mean_delta_"):
            raise RuntimeError("MeanDeltaBaseline is not fitted")
        return np.tile(self.mean_delta_, (n, 1))


class AdditiveBaseline:
    """Predict a combination as the sum of its single-perturbation deltas.

    ``single_deltas`` maps perturbation name -> delta vector. Unknown names are
    ignored (they contribute zero).
    """

    def __init__(self, single_deltas: dict[str, np.ndarray]) -> None:
        self.single_deltas = single_deltas

    def predict(self, perturbation_sets: list[list[str]], n_genes: int) -> np.ndarray:
        out = np.zeros((len(perturbation_sets), n_genes), dtype=np.float32)
        for i, names in enumerate(perturbation_sets):
            for name in names:
                delta = self.single_deltas.get(name)
                if delta is not None:
                    out[i] += delta
        return out
