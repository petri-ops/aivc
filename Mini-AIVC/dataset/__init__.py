"""Data utilities for Mini-AIVC.

Phase 0 is deliberately dependency-light: numpy + pandas + scikit-learn.
Real single-cell data (PBMC 3k, Norman 2019) will be added in v0.1/v0.2.
"""

from dataset.synthetic import CellData, make_synthetic_data

__all__ = ["CellData", "make_synthetic_data"]
__version__ = "0.0.1"
