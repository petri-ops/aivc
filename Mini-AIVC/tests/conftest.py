from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataset.synthetic import make_synthetic_data  # noqa: E402


@pytest.fixture
def synthetic_data():
    return make_synthetic_data(
        n_cells=120,
        n_genes=60,
        n_cell_types=3,
        n_perturbations=4,
        n_batches=2,
        seed=7,
    )
