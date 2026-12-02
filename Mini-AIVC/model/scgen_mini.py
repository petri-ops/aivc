"""scGen mini reproduction (optional, planned for v0.2).

Reference
---------
Lotfollahi, M., Wolf, F.A., Theis, F.J. *scGen predicts single-cell
perturbation responses.* Nature Methods 16, 715-721 (2019).
DOI: 10.1038/s41592-019-0494-8.
Official code: https://github.com/theislab/scgen

Reproduction protocol
---------------------
See docs/PLAN.md (L1 secondary anchor).

What we keep
------------
- VAE encoder / decoder
- latent perturbation vector
- cross-cell-type response prediction
"""

from __future__ import annotations


class ScGenMini:
    """Placeholder for the optional v0.2 scGen-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "ScGenMini is an optional v0.2 anchor. See docs/PLAN.md."
        )
