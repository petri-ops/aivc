# Numbering and cross-linking

## Three prefixes only

| Prefix | Scope | Format | Example |
|---|---|---|---|
| `K` | knowledge block | `K-<DOMAIN>-<NNN>` | `K-BIO-001` |
| `P` | practice record | `P-<STAGE>-<NNN>` | `P-L1-002` |
| `R` | run instance | `R-<STAGE>-<NNN>-<YYYYMMDD>T<HHMMSS>` | `R-L1-003-20261201T114008` |

Domains: `BIO`, `MOD`, `ALG`. Stages: `L0`, `L1`, `L2`, `L3`, `L4`.

Only `AIVC-Notes` allocates `K-` and `P-`; `Mini-AIVC` allocates `R-` at run time. `AIVC-Publish` never allocates IDs — it references existing notes/runs by ID.

## Allocation

- Sequence numbers are zero-padded to three digits and **never reused**.
- Allocate with `AIVC-Notes/scripts/new_block.py` rather than by inspection; it scans existing files.
- Run IDs are allocated by the runner at execution time, not by hand. The sequence is the count of existing runs for that stage plus one.
- A block filename is `<ID>-<slug>.md`, e.g. `K-BIO-001-cell-state.md`.
- Slugs are lowercase, ASCII, hyphen-separated, and immutable once allocated.

## Mutability

| ID type | Can edit content? | Can delete? | Versioning |
|---|---|---|---|
| `K-` | Yes | No (tombstone instead) | `v1`, `v2`, … in front matter |
| `P-` | Only to append errata | No | Append-only sections |
| `R-` | No | No | Immutable by definition |

To deprecate a block: keep the file, set `status: deprecated`, add `deprecated_at` and `superseded_by` (if any), and leave a one-line reason. Never remove the ID from `index.md`.

## Cross-links

- Always link by ID in backticks: `见 K-BIO-002`, `复现 R-L1-003-20261201T114008`.
- In MkDocs, also provide a real relative link when the target is in the same project: `[K-BIO-002](../knowledge/bio/K-BIO-002-perturbation-response.md)`.
- Practice → knowledge: list IDs under `验证知识`.
- Knowledge → practice: list IDs under `关联实践`.
- Run → practice: lock file contains `practice_id` once the note is written.

## Index and timeline invariants

- `index.md` lists every allocated ID exactly once, grouped by prefix then domain/stage, with status.
- `timeline.md` lists events sorted by date ascending; each event is one of: K-created, K-revised, P-created, P-erratum, R-created, K-deprecated.
- Every ID in `index.md` must resolve to a file; every file with an ID must appear in `index.md`. Validate this before publishing.
