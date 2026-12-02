"""Norman 2019 (scPerturb v1.1) h5ad -> Mini-AIVC CellData.

The source file is ~700 MB and contains ~111k K562 cells with single-gene and
two-gene CRISPRa perturbations. For teaching runs we build a deterministic,
memory-bounded subset: keep perturbations with enough cells, sample cells per
perturbation, select HVGs on the sampled cells, and store a compact npz copy.

The processed data is **not** redistributed; only the local derivative is
written under ``data/processed/``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from dataset.download import md5_file
from dataset.preprocess import log1p, normalize_total
from dataset.synthetic import CellData

_PERTURBATION_COLS = ("perturbation", "condition", "perturbation_name", "guide")
_CONTROL_LABELS = {"control", "ctrl", "unperturbed", "none", "wt", "untreated"}


def _find_perturbation_column(adata: Any) -> str:
    for column in _PERTURBATION_COLS:
        if column in adata.obs.columns:
            return column
    raise KeyError(
        "Cannot find a perturbation column in obs. "
        f"Tried: {', '.join(_PERTURBATION_COLS)}; "
        f"available: {', '.join(map(str, adata.obs.columns))}"
    )


def _find_control_label(values: pd.Series) -> str:
    lowered = {str(value).strip().lower(): str(value) for value in values.unique()}
    for candidate in _CONTROL_LABELS:
        if candidate in lowered:
            return lowered[candidate]
    raise ValueError(f"No control label found among {sorted(lowered)}")


def load_norman_subset(
    h5ad_path: Path,
    max_cells: int = 20000,
    max_genes: int = 2000,
    max_perturbations: int = 100,
    min_cells_per_pert: int = 20,
    max_cells_per_pert: int = 200,
    seed: int = 42,
    dataset_name: str = "norman_2019",
) -> tuple[CellData, dict[str, Any]]:
    """Read the h5ad and return a compact ``CellData`` plus metadata."""
    import anndata as ad

    if min_cells_per_pert < 2:
        raise ValueError("min_cells_per_pert must be >= 2")

    h5ad_path = Path(h5ad_path)
    if not h5ad_path.exists():
        raise FileNotFoundError(
            f"Missing {h5ad_path}. Run: "
            "python scripts/download_data.py --dataset norman"
        )

    adata = ad.read_h5ad(h5ad_path)
    pert_col = _find_perturbation_column(adata)
    values = adata.obs[pert_col].astype(str).to_numpy()
    control_label = _find_control_label(pd.Series(values))

    counts = pd.Series(values).value_counts()
    eligible = [name for name, n in counts.items() if n >= min_cells_per_pert]
    if control_label not in eligible:
        eligible.append(control_label)

    rng = np.random.default_rng(seed)
    non_control = [name for name in eligible if name != control_label]
    if len(non_control) > max_perturbations:
        non_control = sorted(
            rng.choice(non_control, size=max_perturbations, replace=False).tolist()
        )
    selected = [control_label] + non_control

    cell_indices: list[int] = []
    for name in selected:
        idx = np.flatnonzero(values == name).astype(np.int64)
        if len(idx) > max_cells_per_pert:
            idx = rng.choice(idx, size=max_cells_per_pert, replace=False)
        cell_indices.extend(idx.tolist())
    cell_indices = np.sort(np.asarray(cell_indices, dtype=np.int64))
    if len(cell_indices) > max_cells:
        cell_indices = np.sort(
            rng.choice(cell_indices, size=max_cells, replace=False)
        )

    X_subset = adata.X[cell_indices]
    if hasattr(X_subset, "toarray"):
        X_dense = X_subset.toarray()
    else:
        X_dense = np.asarray(X_subset)
    X_dense = X_dense.astype(np.float32)

    mean = X_dense.mean(axis=0)
    square_mean = (X_dense**2).mean(axis=0)
    variance = np.maximum(square_mean - mean**2, 0.0)
    n_genes = min(max_genes, X_dense.shape[1])
    hvg_idx = np.sort(np.argsort(variance)[-n_genes:]).astype(np.int64)

    X = log1p(normalize_total(X_dense[:, hvg_idx])).astype(np.float32)

    obs = pd.DataFrame(
        {
            "cell_id": [f"norman_{int(i):06d}" for i in cell_indices],
            "cell_type": ["K562"] * len(cell_indices),
            "batch": ["norman_2019"] * len(cell_indices),
            "perturbation": values[cell_indices],
            "is_control": values[cell_indices] == control_label,
        }
    )
    var = pd.DataFrame(
        {"gene_name": [str(adata.var_names[i]) for i in hvg_idx]}
    )

    data = CellData(X=X, obs=obs, var=var, truth=None)
    meta: dict[str, Any] = {
        "dataset": dataset_name,
        "source": "scPerturb v1.1 / Zenodo 7278143",
        "source_file": h5ad_path.name,
        "source_md5": md5_file(h5ad_path),
        "perturbation_col": pert_col,
        "control_label": control_label,
        "seed": seed,
        "n_cells": data.n_cells,
        "n_genes": data.n_genes,
        "n_perturbations": len(non_control),
        "selected_perturbations": selected,
        "max_cells": max_cells,
        "max_genes": max_genes,
        "min_cells_per_pert": min_cells_per_pert,
        "max_cells_per_pert": max_cells_per_pert,
    }
    return data, meta


def save_norman_processed(
    data: CellData,
    meta: dict[str, Any],
    out_dir: Path,
) -> Path:
    """Write the compact subset to ``out_dir`` for the L1 runner."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    npz_path = out_dir / "norman.npz"
    np.savez_compressed(npz_path, X=data.X)
    data.obs.to_csv(out_dir / "norman_obs.csv", index=False)
    data.var.to_csv(out_dir / "norman_var.csv", index=False)
    (out_dir / "norman_meta.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return npz_path


def load_norman_processed(out_dir: Path) -> CellData:
    """Load a previously prepared Norman subset."""
    out_dir = Path(out_dir)
    npz_path = out_dir / "norman.npz"
    obs_path = out_dir / "norman_obs.csv"
    var_path = out_dir / "norman_var.csv"
    for path in (npz_path, obs_path, var_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path}. Run: "
                "python scripts/download_data.py --dataset norman --prepare"
            )
    with np.load(npz_path) as payload:
        X = payload["X"]
    return CellData(
        X=X,
        obs=pd.read_csv(obs_path),
        var=pd.read_csv(var_path),
        truth=None,
    )
