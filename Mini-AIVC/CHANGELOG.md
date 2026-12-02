# Changelog

All notable changes to Mini-AIVC are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.0.7] - 2026-12-01

### Removed

- Duplicate content sources were consolidated; the root survey remains as the
  Xiaohongshu pipeline's source, with `AIVC-Notes/content/overview.md` as the
  MkDocs copy.
- Obsolete `docs/stage_reports/` (superseded by numbered `P-*` notes in
  `AIVC-Notes`).
- Run directories without a `reproduce.lock.json`; authoritative evidence is
  under `out/R-*/`.
- Duplicate skill-local `assets/` and `scripts/`; templates and the ID
  allocator now live only in `AIVC-Notes`.

### Changed

- README and PLAN now describe per-block, on-demand execution instead of a
  global pipeline, and point stage reports to `AIVC-Notes` `P-*` notes.
- FAQ updated for DatlingerBock2021 and the current stub rationale.

## [0.0.6] - 2026-12-01

### Changed

- Reframed Mini-AIVC as a **continuously updated reproduction project**:
  training + behavioral analysis, with progressive understanding of AIVC
  composition as the goal.
- README / PLAN / MODEL now document the update mechanism, state markers
  (`planned` → `baseline-ready` → `reproducing` → `reproduced` → `analyzed`),
  and the understanding question each stage answers.
- Stage status tables distinguish "baseline-ready" from model reproduction.

## [0.0.5] - 2026-12-01

### Added

- DatlingerBock2021 (scPerturb v1.1, 32 MB) as the mini-friendly real dataset:
  CLI option, MD5-verified download, processed L1 subset, and
  `configs/l1_datlinger2021.yaml`.
- L1 baselines run on real data: 8,200 cells x 2,000 genes, 40 perturbations.

### Changed

- Generalized the Zenodo downloader to multiple scPerturb files with
  per-dataset range-segment caches.

## [0.0.4] - 2026-12-01

### Added

- Norman 2019 (scPerturb v1.1) real-data path: parallel Range download with
  MD5 verification, deterministic h5ad -> CellData subset builder, and
  `configs/l1_norman.yaml` for running L1 baselines on real data.
- `dataset/norman.py` plus an end-to-end test using a mini h5ad fixture.
- `data/manifest.json` entry for the Norman source, URL, size and MD5.

## [0.0.3] - 2026-12-01

### Added

- L1 baseline pipeline: perturbation-level split (control cells only in train),
  per-perturbation delta construction, no-change / mean-delta baselines, and
  L1 metrics (MSE/MAE, Pearson Δ, simplified PDS, DEG overlap).
- `dataset/perturbations.py` with `split_perturbation_names`,
  `indices_for_perturbations`, `control_mean`, and `mean_delta_by_perturbation`.
- L1 smoke test plus unit tests for the perturbation helpers.

### Changed

- `scripts/run_stage.py --smoke` now writes to `out/<stage>_smoke`.
- `configs/l1_perturbation.yaml` is active with 8 perturbations by default.

## [0.0.2] - 2026-12-01

### Changed

- **Reframed Mini-AIVC as a reproduction-first project.** Each stage is now
  anchored to published papers instead of invented tiny architectures.
- Replaced generic placeholders with paper-anchored modules:
  `ScGPTMini`, `GeneformerMini`, `GearsMini`, `CpaMini`, `ScGenMini`,
  `CellOTMini`, `DadMini`, `RBioMini`.
- Added `docs/reproductions/` with a reproduction protocol, a template, and
  paper-specific fidelity matrices / deviation logs for scGPT, Geneformer,
  GEARS, CPA, CellOT, DAD, and rBio.
- Added `configs/repro/*.yaml` with original-vs-scaled settings.
- Rewrote `docs/PLAN.md` and `README.md` around the reproduction-first framing.
- Updated `docs/MODEL.md` to a paper-anchored model table.

### Removed

- Old invented model modules: `model/representation.py`,
  `model/perturbation.py`, `model/context.py`, `model/explain.py`,
  `model/world_model.py`.
- L0 baseline classes moved to `model/baselines.py`.

## [0.0.1] - 2026-12-01

### Added

- Phase 0 repository scaffold: `dataset/`, `model/`, `trainer/`, `eval/`, `scripts/`,
  `configs/`, `tests/`, `docs/`.
- Project plan (`docs/PLAN.md`): five-stage roadmap (L0–L4), engineering rules,
  data/model/eval plans, milestones.
- Synthetic single-cell perturbation generator with cell types, batches,
  perturbations and controls.
- Data utilities: preprocessing (normalize/log/HVG), split utilities
  (stratified + perturbation-level), batching, gene tokenization.
- L0 pipeline: Majority baseline + PCA/logistic-regression baseline, accuracy,
  macro-F1, ARI, NMI.
- Evaluation utilities: MSE/MAE, Pearson Δ, simplified PDS, DEG overlap,
  leakage checks, report cards (JSON + Markdown).
- CLI: `download_data.py`, `preprocess_data.py`, `run_stage.py`.
- Tests: data, splits, metrics, tokenizer, and an L0 smoke test.
- GitHub Actions CI: lint + unit tests + L0 smoke on Python 3.10/3.12.
- Community files: README, CONTRIBUTING, CODE_OF_CONDUCT, PR/issue templates,
  CITATION, Apache-2.0 license.

### Notes

- Phase 0 uses synthetic data only. Real PBMC 3k and Norman 2019 integration
  are planned for v0.1/v0.2.
- L1–L4 models/trainers are stubs; they are intentionally visible in the
  repository so the roadmap and interfaces stay stable.
