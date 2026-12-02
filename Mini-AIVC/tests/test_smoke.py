from __future__ import annotations

import json

from trainer.train_l0 import run_l0
from trainer.train_l1 import run_l1


def test_l0_smoke(tmp_path):
    config = {
        "seed": 5,
        "data": {
            "n_cells": 120,
            "n_genes": 60,
            "n_cell_types": 3,
            "n_perturbations": 4,
            "n_batches": 2,
            "test_size": 0.25,
            "n_hvg": 40,
        },
        "model": {"name": "pca", "n_components": 10},
        "output_dir": str(tmp_path / "l0"),
    }
    metrics = run_l0(config)

    assert 0.0 <= metrics["pca_accuracy"] <= 1.0
    assert 0.0 <= metrics["majority_accuracy"] <= 1.0
    assert (tmp_path / "l0" / "report.md").exists()
    assert (tmp_path / "l0" / "report_card.json").exists()

    payload = json.loads((tmp_path / "l0" / "report_card.json").read_text())
    assert payload["stage"] == "l0"
    assert "pca_accuracy" in payload["metrics"]


def test_l1_smoke(tmp_path):
    config = {
        "seed": 5,
        "data": {
            "n_cells": 120,
            "n_genes": 60,
            "n_cell_types": 3,
            "n_perturbations": 8,
            "n_batches": 2,
            "control_frac": 0.3,
            "test_size": 0.25,
            "n_hvg": 40,
        },
        "eval": {"deg_k": 10},
        "model": {"name": "baselines"},
        "output_dir": str(tmp_path / "l1"),
    }
    metrics = run_l1(config)

    assert "no_change_mse" in metrics
    assert "mean_delta_pearson_delta" in metrics
    assert (tmp_path / "l1" / "report.md").exists()
    assert (tmp_path / "l1" / "report_card.json").exists()

    payload = json.loads((tmp_path / "l1" / "report_card.json").read_text())
    assert payload["stage"] == "l1"
    assert len(payload["extra"]["test_perturbations"]) >= 2
    assert payload["extra"]["baselines"] == ["no_change", "mean_delta"]
