"""GEARS mini reproduction (planned for v0.2).

Reference
---------
Roohani, Y., Huang, K., Leskovec, J. *Predicting transcriptional outcomes of
novel multigene perturbations with GEARS.* Nature Biotechnology 42, 927-936
(2024). DOI: 10.1038/s41587-023-01905-6.
Official code: https://github.com/snap-stanford/GEARS

Reproduction protocol
---------------------
docs/reproductions/gears.md

What we keep
------------
- GO / gene-graph prior
- GNN message passing
- perturbation embedding
- delta prediction
- combinatorial generalization

What we scale down
------------------
- full GO -> GO subgraph
- 5k -> 1-2k genes
- 2-layer GNN, 64-128 hidden
"""

from __future__ import annotations


class GearsMini:
    """Placeholder for the v0.2 GEARS-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "GearsMini lands in v0.2. See docs/reproductions/gears.md."
        )
