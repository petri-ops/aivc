from __future__ import annotations

import numpy as np

from dataset.synthetic import make_synthetic_data


def test_synthetic_shapes(synthetic_data):
    assert synthetic_data.X.shape == (120, 60)
    assert synthetic_data.n_cells == 120
    assert synthetic_data.n_genes == 60
    assert len(synthetic_data.gene_names) == 60
    assert len(synthetic_data.obs) == 120


def test_synthetic_has_no_nan(synthetic_data):
    assert np.isfinite(synthetic_data.X).all()
    assert (synthetic_data.X >= 0).all()


def test_synthetic_has_control_and_perturbations(synthetic_data):
    obs = synthetic_data.obs
    assert obs["is_control"].any()
    assert (~obs["is_control"]).any()
    assert obs.loc[obs["is_control"], "perturbation"].eq("control").all()
    assert (obs.loc[~obs["is_control"], "perturbation"] != "control").all()


def test_synthetic_is_reproducible():
    a = make_synthetic_data(n_cells=50, n_genes=30, n_cell_types=2, seed=11)
    b = make_synthetic_data(n_cells=50, n_genes=30, n_cell_types=2, seed=11)
    assert np.array_equal(a.X, b.X)
    assert a.obs.equals(b.obs)


def test_synthetic_rejects_bad_shapes():
    try:
        make_synthetic_data(n_cells=2, n_genes=10, n_cell_types=4)
    except ValueError as exc:
        assert "n_cells" in str(exc)
    else:
        raise AssertionError("expected ValueError")
