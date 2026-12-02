"""rBio mini reproduction (optional, planned for v0.5).

Reference
---------
Istrate, A.-M. et al. *rBio: ...* bioRxiv (2025).
DOI: 10.1101/2025.08.18.670981.
Official code: https://github.com/czi-ai/rbio

Reproduction protocol
---------------------
docs/reproductions/rbio.md

What we keep
------------
- RL with a soft verifier
- virtual-cell model as reward signal
- comparison against no-verifier / hard-label baselines

What we scale down
------------------
- 3B LLM -> small policy
- simplified GRPO/REINFORCE
- small proxy verifier
"""

from __future__ import annotations


class RBioMini:
    """Placeholder for the optional v0.5 rBio-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "RBioMini is an optional v0.5 anchor. See docs/reproductions/rbio.md."
        )
