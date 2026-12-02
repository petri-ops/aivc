"""Synthetic single-cell perturbation data.

This module is intentionally small and deterministic. It exists so that the
whole pipeline (data -> split -> model -> metric -> report) can be exercised
without downloading real data or depending on scanpy.

The synthetic data contains:
  - cell-type-specific baseline expression
  - batch effects
  - sparse, cell-type-scaled perturbation effects
  - a control population

It is **not** biology. It is a test fixture.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass
class CellData:
    """A minimal, AnnData-like container.

    Attributes
    ----------
    X:
        Expression matrix with shape ``(n_cells, n_genes)``.
    obs:
        Cell-level metadata. Must contain ``cell_id``, ``cell_type``,
        ``batch``, ``perturbation`` and ``is_control``.
    var:
        Gene-level metadata. Must contain ``gene_name``.
    truth:
        Optional ground truth for synthetic data (perturbation effects,
        cell-type effects, cell-type index).
    """

    X: np.ndarray
    obs: pd.DataFrame
    var: pd.DataFrame
    truth: dict[str, Any] | None = None

    @property
    def n_cells(self) -> int:
        return int(self.X.shape[0])

    @property
    def n_genes(self) -> int:
        return int(self.X.shape[1])

    @property
    def gene_names(self) -> list[str]:
        return self.var["gene_name"].astype(str).tolist()


def make_synthetic_data(
    n_cells: int = 240,
    n_genes: int = 120,
    n_cell_types: int = 4,
    n_perturbations: int = 6,
    n_batches: int = 2,
    control_frac: float = 0.3,
    seed: int = 42,
) -> CellData:
    """Generate a small synthetic perturbation dataset.

    Parameters
    ----------
    n_cells, n_genes:
        Matrix dimensions.
    n_cell_types:
        Number of latent cell types.
    n_perturbations:
        Number of non-control perturbations.
    n_batches:
        Number of technical batches.
    control_frac:
        Fraction of cells assigned to the control group.
    seed:
        Random seed for reproducibility.
    """
    if n_cell_types < 2:
        raise ValueError("n_cell_types must be >= 2")
    if n_perturbations < 1:
        raise ValueError("n_perturbations must be >= 1")
    if n_batches < 1:
        raise ValueError("n_batches must be >= 1")
    if not 0.0 <= control_frac < 1.0:
        raise ValueError("control_frac must be in [0, 1)")
    if n_cells < n_cell_types:
        raise ValueError("n_cells must be >= n_cell_types")

    rng = np.random.default_rng(seed)

    # Gene baseline + cell-type + batch effects.
    base = rng.gamma(shape=2.0, scale=1.0, size=n_genes)
    cell_type_effects = rng.normal(0.0, 0.8, size=(n_cell_types, n_genes))
    batch_effects = rng.normal(0.0, 0.2, size=(n_batches, n_genes))

    # Sparse perturbation effects.
    perturbation_names = [f"pert_{i}" for i in range(1, n_perturbations + 1)]
    perturbation_effects: dict[str, np.ndarray] = {}
    for name in perturbation_names:
        mask = rng.random(n_genes) < 0.15
        effect = rng.normal(0.0, 1.0, size=n_genes) * mask
        perturbation_effects[name] = effect.astype(np.float32)

    cell_types = rng.integers(0, n_cell_types, size=n_cells)
    batches = rng.integers(0, n_batches, size=n_cells)
    # object dtype prevents numpy from truncating "control" to the length of
    # the perturbation names (e.g. "pert_1" -> "<U6").
    perturbations = rng.choice(perturbation_names, size=n_cells).astype(object)
    is_control = rng.random(n_cells) < control_frac
    perturbations[is_control] = "control"

    # Guarantee at least one control and at least two perturbations.
    if not is_control.any():
        is_control[0] = True
        perturbations[0] = "control"

    mu = base[None, :] + cell_type_effects[cell_types] + batch_effects[batches]
    for i, name in enumerate(perturbations):
        if name == "control":
            continue
        # Stronger effect in higher-index cell types: creates context specificity.
        strength = 1.0 + 0.5 * float(cell_types[i])
        mu[i] += strength * perturbation_effects[name]

    mu = np.clip(mu, 1e-3, None)
    X = rng.poisson(mu * 5.0).astype(np.float32)

    obs = pd.DataFrame(
        {
            "cell_id": [f"cell_{i:04d}" for i in range(n_cells)],
            "cell_type": [f"ct_{c}" for c in cell_types],
            "batch": [f"batch_{b}" for b in batches],
            "perturbation": perturbations,
            "is_control": is_control,
        }
    )
    var = pd.DataFrame({"gene_name": [f"gene_{j:03d}" for j in range(n_genes)]})

    truth = {
        "perturbation_effects": perturbation_effects,
        "cell_type_effects": cell_type_effects.astype(np.float32),
        "cell_type_index": cell_types.astype(np.int64),
    }
    return CellData(X=X, obs=obs, var=var, truth=truth)
