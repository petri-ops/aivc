#!/usr/bin/env python
"""One-command runner for a Mini-AIVC stage.

Examples
--------
    python scripts/run_stage.py --stage l0 --smoke
    python scripts/run_stage.py --stage l0 --config configs/l0_representation.yaml
    python scripts/run_stage.py --stage l0 --dry-run
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.reproducibility import allocate_run_id, write_lock  # noqa: E402
from trainer.train_l0 import run_l0  # noqa: E402
from trainer.train_l1 import run_l1  # noqa: E402
from trainer.train_l2 import run_l2  # noqa: E402
from trainer.train_l3 import run_l3  # noqa: E402
from trainer.train_l4 import run_l4  # noqa: E402

RUNNERS = {
    "l0": run_l0,
    "l1": run_l1,
    "l2": run_l2,
    "l3": run_l3,
    "l4": run_l4,
}

STAGE_CONFIGS = {
    "l0": "configs/l0_representation.yaml",
    "l1": "configs/l1_perturbation.yaml",
    "l2": "configs/l2_context.yaml",
    "l3": "configs/l3_explain.yaml",
    "l4": "configs/l4_loop.yaml",
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge ``override`` into a copy of ``base``."""
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: str | Path) -> dict[str, Any]:
    base_path = ROOT / "configs" / "base.yaml"
    base = yaml.safe_load(base_path.read_text(encoding="utf-8")) if base_path.exists() else {}
    override_path = Path(path)
    if not override_path.is_absolute():
        override_path = ROOT / override_path
    override = (
        yaml.safe_load(override_path.read_text(encoding="utf-8"))
        if override_path.exists()
        else {}
    )
    if override and override.get("frozen"):
        return override
    return deep_merge(base or {}, override or {})


def apply_smoke_overrides(config: dict[str, Any], stage: str = "l0") -> dict[str, Any]:
    config = deep_merge(config, {})
    config.setdefault("data", {})
    config["data"].update(
        {
            "n_cells": 120,
            "n_genes": 60,
            "n_cell_types": 3,
            "n_perturbations": 8,
            "n_hvg": 40,
        }
    )
    config["output_dir"] = f"out/{stage}_smoke"
    return config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", default="l0", choices=sorted(RUNNERS))
    parser.add_argument(
        "--config",
        default=None,
        help="Stage config path. Defaults to configs/<stage>_*.yaml.",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Use a tiny synthetic fixture and write to out/l0_smoke.",
    )
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--device", default=None, choices=["cpu", "cuda"])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--no-lock",
        action="store_true",
        help="Do not write a reproduce.lock.json bundle (not recommended).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config_path = args.config or STAGE_CONFIGS[args.stage]
    config = load_config(config_path)

    if args.seed is not None:
        config["seed"] = args.seed
    if args.device is not None:
        config["device"] = args.device
    if args.smoke:
        config = apply_smoke_overrides(config, args.stage)

    if args.dry_run:
        print(json.dumps(config, indent=2, ensure_ascii=False))
        return 0

    run_id = allocate_run_id(args.stage, ROOT / "out")
    out_dir = ROOT / "out" / run_id
    config["output_dir"] = str(out_dir.relative_to(ROOT))
    config["run_id"] = run_id

    runner = RUNNERS[args.stage]
    try:
        metrics = runner(config)
    except NotImplementedError as exc:
        print(f"[planned] {args.stage}: {exc}")
        return 2

    if not args.no_lock:
        command = (
            f"python scripts/run_stage.py --stage {args.stage} "
            f"--config {config_path}"
        )
        lock_path = write_lock(
            root=ROOT,
            out_dir=out_dir,
            run_id=run_id,
            stage=args.stage,
            command=command,
            config_path=config_path,
            config=config,
            metrics=metrics,
        )
        print(f"[ok] run_id: {run_id}")
        print(f"[ok] lock: {lock_path.relative_to(ROOT)}")

    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print(f"[ok] report: {out_dir / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
