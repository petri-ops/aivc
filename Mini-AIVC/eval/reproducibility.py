"""Reproducibility lock files and run IDs.

A run is only evidence if a stranger can reconstruct it. This module freezes
the command, config, data identity, environment, and metrics into a lock file
next to the machine report.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def sha256_file(path: Path, chunk_size: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def md5_file(path: Path, chunk_size: int = 1 << 20) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_info(root: Path) -> dict[str, Any]:
    """Return commit and dirty flag; never fail the run on git errors."""
    info: dict[str, Any] = {"commit": None, "dirty": True}
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if commit.returncode == 0:
            info["commit"] = commit.stdout.strip() or None
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if status.returncode == 0:
            info["dirty"] = bool(status.stdout.strip())
    except OSError:
        pass
    return info


def allocate_run_id(stage: str, out_root: Path, when: datetime | None = None) -> str:
    """Allocate ``R-<STAGE>-<NNN>-<UTC timestamp>`` under ``out_root``."""
    stamp = (when or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%S")
    used = 0
    for path in Path(out_root).glob(f"R-{stage.upper()}-*-*"):
        parts = path.name.split("-")
        if len(parts) >= 3 and parts[2].isdigit():
            used = max(used, int(parts[2]))
    return f"R-{stage.upper()}-{used + 1:03d}-{stamp}"


def collect_data_identity(config: dict[str, Any], root: Path) -> list[dict[str, Any]]:
    """Collect checksums for data files referenced by a resolved config."""
    from dataset.download import SCPERTURB_FILES

    data_cfg = config.get("data", {})
    dataset = data_cfg.get("dataset", "synthetic")
    entries: list[dict[str, Any]] = []

    if dataset in ("norman", "datlinger2021"):
        key = "norman2019" if dataset == "norman" else "datlinger2021"
        filename, expected_md5, size = SCPERTURB_FILES[key]
        raw = root / data_cfg.get("raw_dir", "data/raw") / filename
        if raw.exists():
            entries.append(
                {
                    "role": "raw",
                    "path": str(raw.relative_to(root)),
                    "md5": md5_file(raw),
                    "sha256": sha256_file(raw),
                    "size_bytes": raw.stat().st_size,
                    "expected_md5": expected_md5,
                    "expected_size_bytes": size,
                }
            )
        processed_dir = root / data_cfg.get(
            "processed_dir", f"data/processed/{key}"
        )
        for name in ("norman.npz", "norman_obs.csv", "norman_var.csv"):
            path = processed_dir / name
            if path.exists():
                entries.append(
                    {
                        "role": "processed",
                        "path": str(path.relative_to(root)),
                        "md5": md5_file(path),
                        "sha256": sha256_file(path),
                        "size_bytes": path.stat().st_size,
                    }
                )

    return entries


def write_lock(
    root: Path,
    out_dir: Path,
    run_id: str,
    stage: str,
    command: str,
    config_path: str | Path,
    config: dict[str, Any],
    metrics: dict[str, float],
    extra: dict[str, Any] | None = None,
) -> Path:
    """Write the full reproduction lock bundle. Returns lock file path."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    frozen_config = out_dir / "config.frozen.yaml"
    frozen_payload = dict(config)
    frozen_payload["frozen"] = True
    frozen_payload.pop("output_dir", None)
    frozen_payload.pop("run_id", None)
    frozen_config.write_text(
        yaml.safe_dump(frozen_payload, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    freeze_path = out_dir / "environment.freeze.txt"
    try:
        freeze = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    except OSError:
        freeze = ""
    freeze_path.write_text(freeze, encoding="utf-8")

    payload: dict[str, Any] = {
        "run_id": run_id,
        "stage": stage,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "command": command,
        "python": platform.python_version(),
        "git": git_info(Path(root)),
        "config": {
            "path": str(config_path),
            "sha256": sha256_file(Path(config_path))
            if Path(config_path).exists()
            else None,
            "resolved_sha256": hashlib.sha256(
                json.dumps(config, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest(),
        },
        "data": collect_data_identity(config, Path(root)),
        "seed": config.get("seed", 42),
        "metrics": {k: float(v) for k, v in metrics.items()},
        "artifacts": [
            "report_card.json",
            "report.md",
            "config.frozen.yaml",
            "environment.freeze.txt",
            "reproduce.lock.json",
        ],
        "practice_id": None,
        "extra": extra or {},
    }
    lock_path = out_dir / "reproduce.lock.json"
    lock_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return lock_path


def load_lock(path: Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def verify_data(lock: dict[str, Any], root: Path) -> list[str]:
    """Return human-readable problems with the locked data files."""
    problems: list[str] = []
    for entry in lock.get("data", []):
        path = Path(root) / entry["path"]
        if not path.exists():
            problems.append(f"missing {entry['path']}")
            continue
        if entry.get("md5") and md5_file(path) != entry["md5"]:
            problems.append(f"md5 mismatch {entry['path']}")
        if entry.get("sha256") and sha256_file(path) != entry["sha256"]:
            problems.append(f"sha256 mismatch {entry['path']}")
    return problems
