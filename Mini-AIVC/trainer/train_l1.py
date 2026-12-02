"""L1: static perturbation prediction (baseline floor).

Phase 0.3 answers a deliberately modest question:

    On unseen perturbations, do trivial delta baselines beat no-change?

This exercises the full L1 pipeline without any neural model:
synthetic data -> perturbation-level split -> delta construction ->
no-change / mean-delta baselines -> perturbation metrics -> report card.
The paper-anchored models (GearsMini, CpaMini, ScGenMini) land in v0.2.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

from dataset.perturbations import (
    control_mean,
    indices_for_perturbations,
    mean_delta_by_perturbation,
    split_perturbation_names,
)
from dataset.preprocess import preprocess
from dataset.synthetic import CellData, make_synthetic_data
from eval.baselines import MeanDeltaBaseline, NoChangeBaseline
from eval.leakage import assert_disjoint_indices, assert_no_perturbation_leakage
from eval.metrics import (
    deg_overlap,
    mean_absolute_error,
    mean_squared_error,
    pearson_delta,
    perturbation_discrimination_score,
)
from eval.report_card import write_report_card


def _build_data(config: dict[str, Any]) -> CellData:
    data_cfg = config.get("data", {})
    return make_synthetic_data(
        n_cells=int(data_cfg.get("n_cells", 240)),
        n_genes=int(data_cfg.get("n_genes", 120)),
        n_cell_types=int(data_cfg.get("n_cell_types", 4)),
        n_perturbations=int(data_cfg.get("n_perturbations", 8)),
        n_batches=int(data_cfg.get("n_batches", 2)),
        control_frac=float(data_cfg.get("control_frac", 0.3)),
        seed=int(config.get("seed", 42)),
    )


def _load_data(config: dict[str, Any]) -> CellData:
    data_cfg = config.get("data", {})
    dataset_name = data_cfg.get("dataset", "synthetic")
    if dataset_name in ("norman", "datlinger2021"):
        from dataset.norman import load_norman_processed

        default_dir = (
            "data/processed/norman"
            if dataset_name == "norman"
            else "data/processed/datlinger2021"
        )
        return load_norman_processed(
            Path(data_cfg.get("processed_dir", default_dir))
        )
    return _build_data(config)


def _score_baseline(
    name: str,
    pred: np.ndarray,
    true: np.ndarray,
    k: int,
) -> dict[str, float]:
    """Score one ``(n_test_perturbations, n_genes)`` prediction matrix."""
    n = true.shape[0]
    return {
        f"{name}_mse": mean_squared_error(true, pred),
        f"{name}_mae": mean_absolute_error(true, pred),
        f"{name}_pearson_delta": float(
            np.mean([pearson_delta(true[i], pred[i]) for i in range(n)])
        ),
        f"{name}_pds": perturbation_discrimination_score(pred, true),
        f"{name}_deg_overlap": float(
            np.mean([deg_overlap(pred[i], true[i], k=k) for i in range(n)])
        ),
    }


def run_l1(
    config: dict[str, Any],
    data: CellData | None = None,
) -> dict[str, float]:
    """Run the L1 baseline pipeline and return metrics."""
    seed = int(config.get("seed", 42))
    data_cfg = config.get("data", {})
    eval_cfg = config.get("eval", {})
    out_dir = Path(config.get("output_dir", "out/l1"))

    if data is None:
        data = _load_data(config)

    is_real = data_cfg.get("dataset", "synthetic") in ("norman", "datlinger2021")
    if is_real:
        X = np.asarray(data.X, dtype=np.float32)
        hvg_idx = np.arange(data.n_genes, dtype=np.int64)
    else:
        X, hvg_idx = preprocess(data.X, n_hvg=int(data_cfg.get("n_hvg", 80)))
    obs = data.obs

    train_names, val_names, test_names = split_perturbation_names(
        obs,
        test_size=float(data_cfg.get("test_size", 0.25)),
        val_size=float(data_cfg.get("val_size", 0.0)),
        seed=seed,
    )
    train_idx, val_idx, test_idx = indices_for_perturbations(
        obs, train_names, test_names, val_names=val_names
    )
    assert_disjoint_indices(train_idx, test_idx)
    assert_no_perturbation_leakage(obs, train_idx, test_idx)

    reference = control_mean(X, obs, train_idx)
    train_deltas, train_used = mean_delta_by_perturbation(
        X[train_idx], obs.iloc[train_idx], train_names, reference
    )
    test_deltas, test_used = mean_delta_by_perturbation(
        X[test_idx], obs.iloc[test_idx], test_names, reference
    )

    n_test, n_genes = test_deltas.shape
    k = int(eval_cfg.get("deg_k", min(10, n_genes)))

    started = time.time()
    no_change = NoChangeBaseline().fit(train_deltas).predict(n_test, n_genes)
    mean_delta = MeanDeltaBaseline().fit(train_deltas).predict(n_test)
    metrics: dict[str, float] = {}
    metrics.update(_score_baseline("no_change", no_change, test_deltas, k))
    metrics.update(_score_baseline("mean_delta", mean_delta, test_deltas, k))
    runtime_sec = time.time() - started

    n_control = int((obs.iloc[train_idx]["perturbation"] == "control").sum())
    write_report_card(
        out_dir=out_dir,
        stage="l1",
        metrics=metrics,
        config=config,
        runtime_sec=runtime_sec,
        extra={
            "dataset": data_cfg.get("dataset", "synthetic"),
            "n_cells": data.n_cells,
            "n_genes": data.n_genes,
            "n_hvg": int(len(hvg_idx)),
            "n_train_cells": int(len(train_idx)),
            "n_val_cells": int(len(val_idx)),
            "n_test_cells": int(len(test_idx)),
            "n_control_cells_train": n_control,
            "train_perturbations": train_used,
            "val_perturbations": list(val_names),
            "test_perturbations": test_used,
            "deg_k": k,
            "baselines": ["no_change", "mean_delta"],
            "note": (
                "L1 baseline floor; additive/linear/kNN baselines require "
                "perturbation-side features and land with GearsMini/CpaMini."
            ),
        },
    )
    return metrics
