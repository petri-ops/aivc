"""CellOT mini reproduction (planned for v0.3).

Reference
---------
Bunne, C., Stark, S.G., Gut, G. et al. *Learning single-cell perturbation
responses using neural optimal transport.* Nature Methods 20, 1759-1768 (2023).
DOI: 10.1038/s41592-023-01969-x.
Official code: https://github.com/bunne-lab/cellot

Reproduction protocol
---------------------
docs/reproductions/cellot.md

What we keep
------------
- neural optimal transport
- input-convex neural network (ICNN) map
- control -> perturbed distribution mapping
- cross-context setting

What we scale down
------------------
- small ICNN
- 2k HVG
- reduced OT steps
"""

from __future__ import annotations


class CellOTMini:
    """Placeholder for the v0.3 CellOT-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "CellOTMini lands in v0.3. See docs/reproductions/cellot.md."
        )
