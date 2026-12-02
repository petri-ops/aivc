#!/usr/bin/env bash
set -euo pipefail

# Reproduce the Phase 0 smoke pipeline from a clean checkout.
# Usage: bash scripts/reproduce.sh

python -m pip install -e ".[dev]"
python scripts/download_data.py --dataset synthetic --verify
python scripts/run_stage.py --stage l0 --smoke
pytest -q
ruff check .
echo "[ok] Phase 0 reproduction finished"
