# Data policy

## Principle

Retain data-processing **code** verbatim; externalize data **bytes**. A clone of the repository must contain everything needed to reconstruct any dataset from a checksummed source.

## Tracked in git

- `dataset/*.py` — download, synthetic generator, h5ad subset builder, preprocessing, splits, tokenizer.
- `configs/repro/*.yaml` — original vs scaled parameters.
- `data/manifest.json` — dataset registry with source URL, MD5, byte size, license, status.
- `docs/DATA.md` — human-readable data card and preparation commands.
- `out/R-*/reproduce.lock.json` and other small machine evidence.

## Not tracked in git

- `data/raw/`, `data/processed/`, `*.h5ad`, `*.npz`, `*.csv` generated from data.
- `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.ruff_cache/`.
- Model weights, large embeddings, external model caches.

## Dataset registry fields

Each dataset in `data/manifest.json` must declare:

- `version`, `status`, `description`, `license`, `url`
- `md5` and `size_bytes` when a single canonical file is downloaded
- `sha256` for locally generated derivatives (stored in lock files)
- `notes` explaining redistribution status and preparation command

## Download rules

- Download via `dataset/download.py::download_scperturb` (parallel Range + resume).
- Always verify MD5 before accepting a file; never skip verification to save time.
- Keep finished range segments in `<raw>/.<dataset>.parts/` so an interrupted download resumes.
- Large datasets (e.g. Norman 2019, ~700 MB) are optional; a mini-friendly subset (DatlingerBock2021, ~32 MB) is the default for teaching runs.

## Subset builder rules

- `dataset/norman.py` is the canonical h5ad → `CellData` converter for scPerturb files.
- Subsetting must be deterministic given a seed: eligible perturbations, per-perturbation cell sampling, HVG selection, normalization.
- Store `meta.json` with the subset: source file, source MD5, control label, selected perturbations, seed, dimensions.
- Never hand-edit processed files. Re-run `--prepare` instead.

## Open-source readiness

Total tracked size should remain a few MB. If a contributor clones the repo, `make data` must be sufficient to obtain all datasets required by tracked run IDs.
