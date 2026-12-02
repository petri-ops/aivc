#!/usr/bin/env python
"""Preprocess the synthetic dataset into a cached, HVG-reduced matrix."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataset.download import load_synthetic  # noqa: E402
from dataset.preprocess import preprocess  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default="data/processed")
    parser.add_argument("--n-hvg", type=int, default=80)
    parser.add_argument("--out", default="data/processed/synthetic_processed.npz")
    args = parser.parse_args(argv)

    data = load_synthetic(Path(args.data_dir))
    X, hvg_idx = preprocess(data.X, n_hvg=args.n_hvg)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        out_path,
        X=X,
        hvg_idx=hvg_idx,
        gene_names=np.asarray(data.gene_names, dtype=object)[hvg_idx],
    )
    summary = {
        "n_cells": int(X.shape[0]),
        "n_genes": int(data.n_genes),
        "n_hvg": int(len(hvg_idx)),
        "out": str(out_path),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
