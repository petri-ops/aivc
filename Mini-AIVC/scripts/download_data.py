#!/usr/bin/env python
"""Download or generate data for Mini-AIVC.

Supports the synthetic generator and the scPerturb Norman 2019 download
(with MD5 verification). PBMC 3k is planned for v0.1.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataset.download import (  # noqa: E402
    download_scperturb,
    save_synthetic,
    verify_synthetic,
)
from dataset.norman import load_norman_subset, save_norman_processed  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        default="synthetic",
        choices=["synthetic", "pbmc3k", "norman", "datlinger2021"],
        help="Dataset to prepare.",
    )
    parser.add_argument(
        "--out",
        default="data/processed",
        help="Output directory for generated/processed data.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify the SHA256 checksum after generation.",
    )
    parser.add_argument("--n-cells", type=int, default=240)
    parser.add_argument("--n-genes", type=int, default=120)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--raw-dir", default="data/raw", help="Raw h5ad directory.")
    parser.add_argument("--force", action="store_true", help="Re-download even if cached.")
    parser.add_argument(
        "--prepare",
        action="store_true",
        help="After download, build the compact L1 subset under --out/norman.",
    )
    parser.add_argument("--max-cells", type=int, default=20000)
    parser.add_argument("--max-genes", type=int, default=2000)
    parser.add_argument("--max-perturbations", type=int, default=100)
    parser.add_argument("--min-cells-per-pert", type=int, default=20)
    parser.add_argument("--max-cells-per-pert", type=int, default=200)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.dataset == "pbmc3k":
        print(
            "PBMC 3k integration is planned for v0.1.\n"
            "For Phase 0, use: python scripts/download_data.py --dataset synthetic"
        )
        return 2

    if args.dataset in ("norman", "datlinger2021"):
        key = "norman2019" if args.dataset == "norman" else "datlinger2021"
        dataset_name = "norman_2019" if key == "norman2019" else "datlinger_2021"
        path, digest = download_scperturb(key, Path(args.raw_dir), force=args.force)
        print(f"[ok] wrote {path}")
        print(f"[ok] md5 {digest}")
        if args.prepare:
            data, meta = load_norman_subset(
                path,
                max_cells=args.max_cells,
                max_genes=args.max_genes,
                max_perturbations=args.max_perturbations,
                min_cells_per_pert=args.min_cells_per_pert,
                max_cells_per_pert=args.max_cells_per_pert,
                seed=args.seed,
                dataset_name=dataset_name,
            )
            npz_path = save_norman_processed(data, meta, Path(args.out) / key)
            print(
                f"[ok] prepared {npz_path} "
                f"({data.n_cells} cells x {data.n_genes} genes, "
                f"{meta['n_perturbations']} perturbations)"
            )
        return 0

    out_dir = Path(args.out)
    npz_path, checksum = save_synthetic(
        out_dir=out_dir,
        n_cells=args.n_cells,
        n_genes=args.n_genes,
        seed=args.seed,
    )
    print(f"[ok] wrote {npz_path}")
    print(f"[ok] sha256 {checksum}")

    if args.verify:
        ok = verify_synthetic(out_dir)
        print(f"[{'ok' if ok else 'FAIL'}] checksum verification")
        return 0 if ok else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
