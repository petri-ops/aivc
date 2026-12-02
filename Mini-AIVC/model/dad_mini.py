"""Deep Adaptive Design (DAD) mini reproduction (planned for v0.5).

Reference
---------
Foster, A., Ivanova, D.R., Malik, I., Rainforth, T. *Deep Adaptive Design:
Amortizing Sequential Bayesian Experimental Design.* ICML 2021.
arXiv:2103.02438.

Reproduction protocol
---------------------
docs/reproductions/dad.md

What we keep
------------
- sequential design (multiple rounds)
- amortized policy network
- history encoder
- information-gain / surrogate reward
- comparison against random / uncertainty baselines
"""

from __future__ import annotations


class DadMini:
    """Placeholder for the v0.5 DAD-mini model."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        del args, kwargs
        raise NotImplementedError(
            "DadMini lands in v0.5. See docs/reproductions/dad.md."
        )
