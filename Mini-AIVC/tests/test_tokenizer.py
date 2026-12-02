from __future__ import annotations

import numpy as np

from dataset.tokenizer import GeneVocab, bin_expression


def test_gene_vocab_roundtrip():
    vocab = GeneVocab(["gene_a", "gene_b"])
    assert len(vocab) == 3  # pad + 2 genes
    assert vocab.pad_id == 0
    assert vocab.encode(["gene_a", "missing", "gene_b"]) == [1, 0, 2]


def test_bin_expression_range():
    X = np.array([[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]], dtype=np.float32)
    bins = bin_expression(X, n_bins=10)
    assert bins.shape == X.shape
    assert bins.min() >= 0
    assert bins.max() <= 9
    assert bins.dtype.kind in "iu"
