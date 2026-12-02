"""Geneformer mini reproduction (planned for v0.1 / v0.4).

Reference
---------
Theodoris, C.V., Xiao, L., Chopra, A. et al. *Transfer learning enables
predictions in network biology.* Nature 618, 616-624 (2023).
DOI: 10.1038/s41586-023-06139-9.
Official code: https://github.com/ctheodoris/Geneformer

Reproduction protocol
---------------------
docs/reproductions/geneformer.md

What we keep
------------
- rank-value tokenization
- BERT-style masked gene modeling
- cell embedding
- in silico perturbation (L3)

What we scale down
------------------
- 6 -> 2-4 layers
- 512 -> 128-256 hidden
- 30M -> 1-5万 cells
"""

from __future__ import annotations


class GeneformerMini:
    """Placeholder for the v0.1 Geneformer-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "GeneformerMini lands in v0.1. See docs/reproductions/geneformer.md."
        )


class GeneformerInSilico:
    """Placeholder for the v0.4 in silico perturbation workflow."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "GeneformerInSilico lands in v0.4. See docs/reproductions/geneformer.md."
        )
