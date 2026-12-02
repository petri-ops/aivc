"""End-to-end check of the Norman h5ad -> CellData -> L1 path.

Uses a tiny synthetic h5ad fixture so CI does not need the 700 MB download.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from dataset.norman import load_norman_processed, load_norman_subset, save_norman_processed
from trainer.train_l1 import run_l1

anndata = pytest.importorskip("anndata")


def _make_h5ad(path) -> None:
    rng = np.random.default_rng(11)
    n_cells, n_genes = 500, 80
    perturbations = ["control"] + [f"gene_{i}" for i in range(1, 11)]
    obs = pd.DataFrame(
        {
            "perturbation": np.repeat(perturbations, n_cells // len(perturbations)),
        }
    )
    X = rng.poisson(2.0, size=(len(obs), n_genes)).astype(np.float32)
    adata = anndata.AnnData(X=X, obs=obs)
    adata.write_h5ad(path)


def test_norman_subset_and_l1(tmp_path):
    h5ad_path = tmp_path / "norman_mini.h5ad"
    _make_h5ad(h5ad_path)

    data, meta = load_norman_subset(
        h5ad_path,
        max_cells=300,
        max_genes=40,
        max_perturbations=8,
        min_cells_per_pert=10,
        max_cells_per_pert=50,
        seed=3,
    )
    assert data.n_cells <= 300
    assert data.n_genes == 40
    assert meta["dataset"] == "norman_2019"
    assert meta["control_label"] == "control"
    assert set(data.obs["perturbation"]) <= set(meta["selected_perturbations"])

    processed_dir = tmp_path / "processed" / "norman"
    save_norman_processed(data, meta, processed_dir)
    loaded = load_norman_processed(processed_dir)
    assert loaded.n_cells == data.n_cells
    assert list(loaded.obs.columns) == list(data.obs.columns)

    config = {
        "seed": 3,
        "data": {
            "dataset": "norman",
            "processed_dir": str(processed_dir),
            "test_size": 0.25,
        },
        "eval": {"deg_k": 10},
        "output_dir": str(tmp_path / "l1_norman"),
    }
    metrics = run_l1(config)

    assert "no_change_mse" in metrics
    assert "mean_delta_pearson_delta" in metrics
    payload = json.loads((tmp_path / "l1_norman" / "report_card.json").read_text())
    assert payload["stage"] == "l1"
    assert payload["extra"]["dataset"] == "norman"
    assert len(payload["extra"]["test_perturbations"]) >= 2
