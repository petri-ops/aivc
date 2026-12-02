"""L0: cell representation / annotation.

Phase 0 answers a deliberately modest question:

    Can a simple representation (PCA) + classifier beat the majority baseline
    on a held-out cell population?

That is enough to exercise the full pipeline: data -> preprocess -> split ->
baseline -> model -> metrics -> report card. The tiny transformer lands in v0.1.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

from dataset.preprocess import preprocess
from dataset.splits import stratified_split
from dataset.synthetic import CellData, make_synthetic_data
from eval.metrics import (
    accuracy,
    adjusted_rand_index,
    macro_f1,
    normalized_mutual_info,
)
from eval.report_card import write_report_card
from model.baselines import MajorityModel, PCAModel


def _build_data(config: dict[str, Any]) -> CellData:
    data_cfg = config.get("data", {})
    return make_synthetic_data(
        n_cells=int(data_cfg.get("n_cells", 240)),
        n_genes=int(data_cfg.get("n_genes", 120)),
        n_cell_types=int(data_cfg.get("n_cell_types", 4)),
        n_perturbations=int(data_cfg.get("n_perturbations", 6)),
        n_batches=int(data_cfg.get("n_batches", 2)),
        control_frac=float(data_cfg.get("control_frac", 0.3)),
        seed=int(config.get("seed", 42)),
    )


def run_l0(
    config: dict[str, Any],
    data: CellData | None = None,
) -> dict[str, float]:
    """Run the L0 pipeline and return metrics."""
    seed = int(config.get("seed", 42))
    data_cfg = config.get("data", {})
    model_cfg = config.get("model", {})
    out_dir = Path(config.get("output_dir", "out/l0"))

    if data is None:
        data = _build_data(config)

    n_hvg = int(data_cfg.get("n_hvg", 80))
    X, hvg_idx = preprocess(data.X, n_hvg=n_hvg)

    y = data.obs["cell_type"].astype(str).to_numpy()
    train_idx, test_idx = stratified_split(
        obs=data.obs,
        label_col="cell_type",
        test_size=float(data_cfg.get("test_size", 0.25)),
        seed=seed,
    )

    started = time.time()
    majority = MajorityModel().fit(X[train_idx], y[train_idx])
    pred_majority = majority.predict(X[test_idx])

    if len(np.unique(y[train_idx])) < 2:
        # Degenerate smoke fixture: PCA + logistic regression needs >= 2 classes.
        pred_pca = pred_majority
        pca_note = "fallback_to_majority"
    else:
        pca = PCAModel(
            n_components=int(model_cfg.get("n_components", 20)),
            seed=seed,
        ).fit(X[train_idx], y[train_idx])
        pred_pca = pca.predict(X[test_idx])
        pca_note = "pca_logreg"

    metrics = {
        "majority_accuracy": accuracy(y[test_idx], pred_majority),
        "majority_macro_f1": macro_f1(y[test_idx], pred_majority),
        "pca_accuracy": accuracy(y[test_idx], pred_pca),
        "pca_macro_f1": macro_f1(y[test_idx], pred_pca),
        "pca_ari": adjusted_rand_index(y[test_idx], pred_pca),
        "pca_nmi": normalized_mutual_info(y[test_idx], pred_pca),
    }
    runtime_sec = time.time() - started

    write_report_card(
        out_dir=out_dir,
        stage="l0",
        metrics=metrics,
        config=config,
        runtime_sec=runtime_sec,
        extra={
            "n_cells": data.n_cells,
            "n_genes": data.n_genes,
            "n_hvg": int(len(hvg_idx)),
            "n_train": int(len(train_idx)),
            "n_test": int(len(test_idx)),
            "model": pca_note,
        },
    )
    return metrics
