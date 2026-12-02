"""CPA mini reproduction (planned for v0.2 / v0.3).

Reference
---------
Lotfollahi, M., Klimovskaia Susmelj, A., De Donno, C. et al. *Predicting
cellular responses to complex perturbations in high-throughput screens.*
Molecular Systems Biology 19, e11517 (2023).
DOI: 10.15252/msb.202211517.
Official code: https://github.com/theislab/cpa

Reproduction protocol
---------------------
docs/reproductions/cpa.md

What we keep
------------
- basal expression encoder
- perturbation / covariate embeddings
- compositional latent (combination = embedding composition)
- decoder

What we scale down
------------------
- latent -> 32
- encoder/decoder -> 2-3 layer MLP
- whole transcriptome -> 2k HVG
"""

from __future__ import annotations


class CpaMini:
    """Placeholder for the v0.2/v0.3 CPA-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "CpaMini lands in v0.2/v0.3. See docs/reproductions/cpa.md."
        )
