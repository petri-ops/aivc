"""scGPT mini reproduction (planned for v0.1).

Reference
---------
Cui, H., Wang, C., Maan, H. et al. *scGPT: toward building a foundation model
for single-cell multi-omics using generative AI.* Nature Methods 21, 1470-1480
(2024). DOI: 10.1038/s41592-024-02201-0.
Official code: https://github.com/bowang-lab/scGPT

Reproduction protocol
---------------------
docs/reproductions/scgpt.md

What we keep
------------
- gene token + expression value binning
- masked gene-expression objective
- transformer encoder
- CLS / mean-pool cell embedding

What we scale down
------------------
- 12 -> 2-4 layers
- 512 -> 128-256 hidden
- ~50M -> 1-3M params
- 33M -> 1-5万 cells
"""

from __future__ import annotations


class ScGPTMini:
    """Placeholder for the v0.1 scGPT-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "ScGPTMini lands in v0.1. See docs/reproductions/scgpt.md."
        )


class ScGptGRN:
    """Placeholder for the v0.4 scGPT-style GRN inference (optional)."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "ScGptGRN is an optional v0.4 extension. See docs/reproductions/scgpt.md."
        )
