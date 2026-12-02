#!/usr/bin/env python
"""Reproduce a locked run by ID.

Usage:
    python scripts/reproduce.py R-L1-001-20261201T114008

Verifies git/data state, prints the frozen config, then re-executes the stage
with ``config.frozen.yaml``. A reproduction creates a NEW run; it never
overwrites the original lock.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.reproducibility import load_lock, verify_data  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_id", help="R-<STAGE>-<NNN>-<TIMESTAMP>")
    parser.add_argument(
        "--skip-data-check",
        action="store_true",
        help="Skip dataset checksum verification (not recommended).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run_dir = ROOT / "out" / args.run_id
    lock_path = run_dir / "reproduce.lock.json"
    if not lock_path.exists():
        print(f"[error] no lock file: {lock_path}", file=sys.stderr)
        return 2

    lock = load_lock(lock_path)
    stage = str(lock["stage"])
    frozen = run_dir / "config.frozen.yaml"
    if not frozen.exists():
        print(f"[error] missing frozen config: {frozen}", file=sys.stderr)
        return 2

    if not args.skip_data_check:
        problems = verify_data(lock, ROOT)
        if problems:
            print("[error] data verification failed:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
            print(
                "Restore data with: python scripts/download_data.py --dataset "
                "<name> --prepare",
                file=sys.stderr,
            )
            return 3

    git = lock.get("git", {})
    if git.get("commit"):
        current = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        if current != git["commit"]:
            print(
                f"[warn] HEAD {current[:8]} != locked {git['commit'][:8]}",
                file=sys.stderr,
            )
    if git.get("dirty") is False:
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        if status:
            print("[warn] working tree is dirty; results may drift", file=sys.stderr)

    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "run_stage.py"),
        "--stage",
        stage,
        "--config",
        str(frozen.relative_to(ROOT)),
    ]
    print(f"[reproduce] {args.run_id}")
    print(f"[reproduce] {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=ROOT, check=False)
    if result.returncode != 0:
        return result.returncode

    print(
        f"[ok] reproduction completed; a NEW run was created under {ROOT / 'out'}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
