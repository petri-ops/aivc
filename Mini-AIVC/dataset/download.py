"""Dataset download / generation helpers.

Phase 0 only implements the synthetic generator. Real datasets (PBMC 3k,
Norman 2019) will be added in v0.1/v0.2 with manifest + SHA256 verification.

Design rule: **training never downloads data**. Download/generate first, then
train from local files.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from dataset.synthetic import CellData, make_synthetic_data


def sha256_file(path: Path, chunk_size: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_synthetic(
    out_dir: Path,
    n_cells: int = 240,
    n_genes: int = 120,
    n_cell_types: int = 4,
    n_perturbations: int = 6,
    n_batches: int = 2,
    control_frac: float = 0.3,
    seed: int = 42,
) -> tuple[Path, str]:
    """Generate and save a synthetic dataset. Returns (npz_path, sha256)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    data = make_synthetic_data(
        n_cells=n_cells,
        n_genes=n_genes,
        n_cell_types=n_cell_types,
        n_perturbations=n_perturbations,
        n_batches=n_batches,
        control_frac=control_frac,
        seed=seed,
    )

    npz_path = out_dir / "synthetic.npz"
    truth = data.truth or {}
    np.savez_compressed(
        npz_path,
        X=data.X,
        cell_type_index=truth.get("cell_type_index", np.array([], dtype=np.int64)),
        cell_type_effects=truth.get("cell_type_effects", np.empty((0, 0), dtype=np.float32)),
    )
    data.obs.to_csv(out_dir / "synthetic_obs.csv", index=False)
    data.var.to_csv(out_dir / "synthetic_var.csv", index=False)

    perturbation_effects = truth.get("perturbation_effects", {})
    if perturbation_effects:
        np.savez_compressed(out_dir / "synthetic_truth.npz", **perturbation_effects)

    checksum = sha256_file(npz_path)
    (out_dir / "synthetic.npz.sha256").write_text(checksum + "\n", encoding="utf-8")

    metadata = {
        "dataset": "synthetic",
        "version": "1",
        "n_cells": data.n_cells,
        "n_genes": data.n_genes,
        "n_cell_types": n_cell_types,
        "n_perturbations": n_perturbations,
        "n_batches": n_batches,
        "seed": seed,
        "sha256": checksum,
        "files": [
            "synthetic.npz",
            "synthetic_obs.csv",
            "synthetic_var.csv",
            "synthetic_truth.npz",
        ],
    }
    (out_dir / "synthetic_meta.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return npz_path, checksum


def load_synthetic(out_dir: Path) -> CellData:
    """Load a previously generated synthetic dataset."""
    out_dir = Path(out_dir)
    npz_path = out_dir / "synthetic.npz"
    obs_path = out_dir / "synthetic_obs.csv"
    var_path = out_dir / "synthetic_var.csv"
    for path in (npz_path, obs_path, var_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path}. Run: python scripts/download_data.py --dataset synthetic"
            )

    with np.load(npz_path) as payload:
        X = payload["X"]
    obs = pd.read_csv(obs_path)
    var = pd.read_csv(var_path)
    return CellData(X=X, obs=obs, var=var, truth=None)


def verify_synthetic(out_dir: Path) -> bool:
    """Verify the synthetic checksum against the sidecar file."""
    out_dir = Path(out_dir)
    npz_path = out_dir / "synthetic.npz"
    checksum_path = out_dir / "synthetic.npz.sha256"
    if not npz_path.exists() or not checksum_path.exists():
        return False
    expected = checksum_path.read_text(encoding="utf-8").strip()
    return sha256_file(npz_path) == expected


# scPerturb v1.1, Zenodo record 7278143 (DOI 10.5281/zenodo.7278143, CC BY 4.0).
ZENODO_RECORD = "7278143"
# name -> (filename, md5, size in bytes)
SCPERTURB_FILES: dict[str, tuple[str, str, int]] = {
    "norman2019": (
        "NormanWeissman2019_filtered.h5ad",
        "c870e6967d91c017d9da827bab183cd6",
        698_680_199,
    ),
    "datlinger2021": (
        "DatlingerBock2021.h5ad",
        "5cfbcb4770e9c859a07b2cc44fd12066",
        33_600_780,
    ),
}
NORMAN_FILENAME, NORMAN_MD5, NORMAN_SIZE = SCPERTURB_FILES["norman2019"]


def md5_file(path: Path, chunk_size: int = 1 << 20) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def zenodo_url(filename: str) -> str:
    return (
        f"https://zenodo.org/api/records/{ZENODO_RECORD}/"
        f"files/{filename}/content"
    )


def download_scperturb(
    name: str,
    raw_dir: Path,
    force: bool = False,
    chunk_size: int = 1 << 20,
    n_connections: int = 8,
) -> tuple[Path, str]:
    """Download and verify one scPerturb h5ad by short name.

    Zenodo is slow per connection, so the file is fetched in parallel HTTP
    Range segments. Finished segments are cached under ``data/raw/`` and
    reused on restart.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed

    if name not in SCPERTURB_FILES:
        raise ValueError(
            f"Unknown dataset {name!r}. Available: {', '.join(SCPERTURB_FILES)}"
        )
    filename, expected_md5, size = SCPERTURB_FILES[name]
    url = zenodo_url(filename)

    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / filename

    if target.exists() and not force:
        digest = md5_file(target)
        if digest == expected_md5:
            print(f"[ok] using cached {target} (md5 {digest})", flush=True)
            return target, digest
        print(f"[warn] cached file md5 mismatch: {digest}; re-downloading", flush=True)

    part_dir = raw_dir / f".{name}.parts"
    part_dir.mkdir(parents=True, exist_ok=True)
    segment_size = (size + n_connections - 1) // n_connections
    segments: list[tuple[int, int, int]] = []
    for i in range(n_connections):
        start = i * segment_size
        end = min(start + segment_size, size) - 1
        if start < size:
            segments.append((i, start, end))

    print(f"[download] {url}", flush=True)
    print(
        f"[download] {size:,} bytes in {len(segments)} range segments",
        flush=True,
    )

    def fetch(segment: tuple[int, int, int]) -> tuple[int, int]:
        i, start, end = segment
        part_path = part_dir / f"part_{i:03d}"
        expected = end - start + 1
        if part_path.exists() and part_path.stat().st_size == expected:
            print(f"[segment {i:02d}] cached", flush=True)
            return i, expected

        for attempt in range(1, 4):
            try:
                print(
                    f"[segment {i:02d}] start bytes {start}-{end} (attempt {attempt})",
                    flush=True,
                )
                response = requests.get(
                    url,
                    headers={"Range": f"bytes={start}-{end}"},
                    stream=True,
                    timeout=(30, 600),
                )
                if response.status_code != 206:
                    code = response.status_code
                    response.close()
                    raise RuntimeError(f"HTTP {code}, expected 206")
                written = 0
                with part_path.open("wb") as fh:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        if not chunk:
                            continue
                        fh.write(chunk)
                        written += len(chunk)
                response.close()
                if written != expected:
                    raise RuntimeError(f"got {written} bytes, expected {expected}")
                print(f"[segment {i:02d}] done {written:,} bytes", flush=True)
                return i, written
            except Exception as exc:  # noqa: BLE001 - log and retry network errors
                print(f"[segment {i:02d}] error: {exc}", flush=True)
                part_path.unlink(missing_ok=True)
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
        raise RuntimeError("unreachable")

    done_bytes = 0
    with ThreadPoolExecutor(max_workers=len(segments)) as pool:
        futures = [pool.submit(fetch, segment) for segment in segments]
        for future in as_completed(futures):
            _, written = future.result()
            done_bytes += written
            pct = 100.0 * done_bytes / size
            print(
                f"[download] {done_bytes:,} / {size:,} bytes ({pct:.1f}%)",
                flush=True,
            )

    print("[download] merging segments", flush=True)
    tmp = target.with_name(target.name + ".part")
    with tmp.open("wb") as out:
        for i in range(len(segments)):
            part_path = part_dir / f"part_{i:03d}"
            with part_path.open("rb") as fh:
                while True:
                    block = fh.read(chunk_size)
                    if not block:
                        break
                    out.write(block)

    digest = md5_file(tmp)
    if digest != expected_md5:
        raise ValueError(f"MD5 mismatch: expected {expected_md5}, got {digest}")
    print(f"[ok] md5 verified: {digest}", flush=True)
    tmp.replace(target)
    for i in range(len(segments)):
        (part_dir / f"part_{i:03d}").unlink(missing_ok=True)
    part_dir.rmdir()
    return target, digest


def download_norman(
    raw_dir: Path,
    force: bool = False,
    chunk_size: int = 1 << 20,
    n_connections: int = 8,
) -> tuple[Path, str]:
    """Backward-compatible wrapper for the Norman 2019 dataset."""
    return download_scperturb("norman2019", raw_dir, force, chunk_size, n_connections)
