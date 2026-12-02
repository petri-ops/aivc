"""Gene / expression tokenization for the L0 tiny model.

The scheme is deliberately simple:

- each gene gets a token id (0 is reserved for padding);
- each expression value is binned into ``n_bins`` buckets;
- the final token is the sum of a gene embedding and a value-bin embedding.

This is the same idea used by many single-cell transformers, but small enough
to inspect and modify.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class GeneVocab:
    gene_names: list[str]

    def __post_init__(self) -> None:
        if not self.gene_names:
            raise ValueError("gene_names must not be empty")
        self.token_to_id = {name: i + 1 for i, name in enumerate(self.gene_names)}
        self.id_to_token = {i: name for name, i in self.token_to_id.items()}
        self.pad_id = 0

    def __len__(self) -> int:
        return len(self.gene_names) + 1

    def encode(self, genes: list[str]) -> list[int]:
        return [self.token_to_id.get(g, self.pad_id) for g in genes]


def bin_expression(
    X: np.ndarray,
    n_bins: int = 50,
    clip_quantile: float = 0.99,
) -> np.ndarray:
    """Bin log-normalized expression into ``[0, n_bins - 1]`` integers.

    Values are clipped at ``clip_quantile`` to reduce the influence of extreme
    outliers. The bin edges are computed per gene on the provided matrix.
    """
    X = np.asarray(X, dtype=np.float32)
    if X.ndim != 2:
        raise ValueError("X must be 2-D (n_cells, n_genes)")
    if n_bins < 1:
        raise ValueError("n_bins must be >= 1")

    upper = np.quantile(X, clip_quantile, axis=0)
    upper = np.where(upper <= 0, 1.0, upper)
    scaled = np.clip(X / upper[None, :], 0.0, 1.0)
    bins = np.floor(scaled * n_bins).astype(np.int64)
    return np.clip(bins, 0, n_bins - 1)
