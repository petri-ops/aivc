"""Non-neural baselines.

These are not paper reproductions; they are the "must beat" floor:

- ``MajorityModel``: predict the most frequent label.
- ``PCAModel``: PCA embedding + logistic regression.

Every paper reproduction in ``model/*_mini.py`` should be compared against
these baselines before it is considered useful.
"""

from __future__ import annotations

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression


class MajorityModel:
    """Predict the most frequent training label."""

    def __init__(self) -> None:
        self.label_: str | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "MajorityModel":
        del X  # kept for a sklearn-like interface
        values, counts = np.unique(y, return_counts=True)
        self.label_ = str(values[int(np.argmax(counts))])
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.label_ is None:
            raise RuntimeError("MajorityModel is not fitted")
        return np.full(len(X), self.label_, dtype=object)


class PCAModel:
    """PCA embedding + logistic-regression classifier."""

    def __init__(self, n_components: int = 20, seed: int = 42) -> None:
        if n_components < 1:
            raise ValueError("n_components must be >= 1")
        self.n_components = n_components
        self.seed = seed
        self.pca_: PCA | None = None
        self.clf_: LogisticRegression | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "PCAModel":
        n_components = min(self.n_components, X.shape[0], X.shape[1])
        if n_components < 1:
            raise ValueError("Not enough cells/genes for PCA")
        self.pca_ = PCA(n_components=n_components, random_state=self.seed)
        Z = self.pca_.fit_transform(X)
        self.clf_ = LogisticRegression(max_iter=2000, random_state=self.seed)
        self.clf_.fit(Z, y)
        return self

    def embed(self, X: np.ndarray) -> np.ndarray:
        if self.pca_ is None:
            raise RuntimeError("PCAModel is not fitted")
        return self.pca_.transform(X)

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.clf_ is None:
            raise RuntimeError("PCAModel is not fitted")
        return self.clf_.predict(self.embed(X))
