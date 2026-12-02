# Reproduction contract

## Lock file location

Every executed stage writes to:

```
Mini-AIVC/out/<run_id>/reproduce.lock.json
```

`run_id` format: `R-<STAGE>-<NNN>-<YYYYMMDD>T<HHMMSS>` in UTC.

## Required fields

See `AIVC-Notes/templates/reproduce.lock.template.json`. The minimum set:

- `run_id`, `stage`, `created_at`
- `command` — the exact argv used
- `git.commit` and `git.dirty` — from `git rev-parse HEAD` and `git status --porcelain`
- `config.path` and `config.sha256` — resolved config file and its hash
- `config.resolved` — the full merged config actually used
- `data` — list of `{role, path, md5, sha256, size_bytes}`; at least raw or processed data identity
- `seed`
- `metrics` — identical to `report_card.json` metrics
- `artifacts` — file names in the run directory

## Generation rules

- The runner calls `eval.reproducibility.write_lock(...)` after producing the report card.
- `environment.freeze.txt` is written once per lock via `pip freeze`.
- `config.frozen.yaml` is the dumped resolved config, so reproduction never depends on `configs/base.yaml` changing later.
- If git is unavailable or the repo has no commit, set `git.commit` to `null` and `git.dirty` to `true`; do not fail the run.
- Hash data files by streaming; never load h5ad into memory just to hash it.

## Reproduce script

`Mini-AIVC/scripts/reproduce.py <run_id>`:

1. Locate `out/<run_id>/reproduce.lock.json`; fail clearly if missing.
2. Warn if `git.dirty` differs from the lock, or if HEAD differs.
3. Verify each data entry: if a file is missing or hash mismatches, print the exact `download_data.py` command to restore it, then stop.
4. Re-execute `config.frozen.yaml` with the recorded stage runner.
5. Write a **new** run with a new run_id; never overwrite the old lock.

## What reproducibility does and does not promise

Promises: same code commit, same config, same data bytes, same seed → same metrics up to floating-point and BLAS nondeterminism.

Does not promise: identical wall-clock time, identical library builds across Python versions, or GPU kernel determinism. Record `environment.freeze.txt` to narrow these.

## Notes referencing runs

A practice record references `run_id` but never copies metrics as authoritative. When a note needs to show a number for reading convenience, label it "snapshot" and keep the run ID adjacent.
