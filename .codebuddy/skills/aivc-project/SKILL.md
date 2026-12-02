---
name: aivc-project
description: This skill should be used when working in the AIVC workspace (Mini-AIVC, AIVC-Notes and AIVC-Publish) — for adding knowledge blocks, practice records, runs, reproductions, data preparation, publishing content, or any change that must preserve the project's numbering, engineering, and reproducibility rules. Use when asked to create/继续/扩展 AIVC 笔记、实践记录、复现实验、复现包、数据管线、发布内容、或维护该三项目结构的任何操作.
---

# AIVC Project

## Purpose

The AIVC workspace is a long-term, continuously updated record of **learning, reproducible practice, and publishing** around AI Virtual Cell. It is deliberately split into three projects so that engineering, knowledge, and content evolution do not contaminate each other. This skill fixes the conventions that make that possible.

All work must obey: **every claim in notes is traceable to an immutable run; every run is reproducible by a stranger with one command; every published item is assembled from notes and evidence, not invented.** Work is organized as independent numbered blocks, not as a global pipeline; there is no required execution order across stages.

## The three projects

| Project | Role | Contains | Never contains |
|---|---|---|---|
| `Mini-AIVC/` | Engineering / practice execution | Code, configs, tests, data scripts, CI, machine reports, lock files | Long-form learning notes, publishing config |
| `AIVC-Notes/` | Knowledge / notes / MkDocs publishing | Numbered knowledge blocks, practice records, index, timeline, MkDocs config | Executable model code, raw data, `.venv` |
| `AIVC-Publish/` | Content publishing pipeline | Topics, XHS drafts, notes, papers, build scripts, generated sites/cards | Numbering rules, reproduction lock files, model code |

Main interface: `Mini-AIVC/out/<run_id>/reproduce.lock.json`. Notes reference runs by ID; they never copy metric numbers as authoritative values. Publishing consumes notes and evidence but does not own K/P/R rules.

See `references/layout.md` for the full directory tree and responsibility boundaries.

## Global consistency rule

Treat the workspace as one system. A change is not complete until every
downstream artifact that depends on it has been updated and the generated
sites have been rebuilt. Partial updates are forbidden.

### Change propagation map

| Changed source | Must also update |
|---|---|
| Article content / title / section headings | deep note, paired XHS正文, `content/选题清单.md`, `AGENT_HANDOFF.md` current status, generated sites |
| Article status / tier / count | `content/选题清单.md`, `README.md`, `AIVC-Notes/content/timeline.md`, `AGENT_HANDOFF.md` |
| Article source or facts | reader-facing source line only; keep snapshots/checksums in `papers/originals/` and `repro_transcript.txt`; update both article files if the interpretation changes |
| Article writing rule / template | skill, template files, `AGENT_HANDOFF.md`, `README.md`, and existing articles affected by the rule |
| Mini-AIVC run / metric | `Mini-AIVC/out/R-*/reproduce.lock.json` is authoritative; referencing `P-*` note and any published article must be updated to the new run_id |
| K/P knowledge or practice block | `AIVC-Notes/content/index.md`, `timeline.md`, linked K/P blocks, and any article that references them |

### Single source of truth

- One fact has one authoritative source. Do not keep competing copies.
- Generated files (`AIVC-Publish/output/`, `AIVC-Notes/site/`) are never edited by hand; rebuild them from source.
- Status/count/title statements must be consistent across `README.md`, `AGENT_HANDOFF.md`, `选题清单.md`, article frontmatter, and `timeline.md`.
- If a rule changes, existing content must be migrated in the same commit; do not leave legacy wording behind.

### Required closure before commit

1. Update all dependent files listed in the propagation map.
2. Run `python pipeline/gate_lint.py` on both article files.
3. Run `python pipeline/check_sync.py`.
4. Run `python pipeline/check_env.py`.
5. Rebuild `build_lab_site.py` and `build_xhs_console.py`; run `mkdocs build --strict` when notes changed.
6. Commit and push only after local checks pass.
7. Wait for GitHub CI and Pages to succeed. If either fails, fix in the same branch before declaring done.

## ID scheme (only three prefixes)

| Prefix | Meaning | Example | Mutability |
|---|---|---|---|
| `K-` | Knowledge block | `K-BIO-001-cell-state.md` | Versioned and revisable (v1 → v2) |
| `P-` | Practice record | `P-L1-002-datlinger-real-data.md` | Append-only; one attempt = one ID |
| `R-` | Run instance | `R-L1-003-20261201T114008` | Immutable; frozen by lock file |

Rules:

- IDs are never deleted. Deprecated blocks keep a tombstone with the reason.
- `K-` domains: `BIO` (biology background), `MOD` (AI model design), `ALG` (algorithm principles).
- `P-` IDs are grouped by stage: `L0`–`L4`.
- `R-` IDs embed stage, per-stage sequence, and UTC timestamp.
- Cross-links use IDs, not prose ("见 `K-BIO-002`", not "见那篇讲扰动的那篇").
- `AIVC-Publish` does not allocate K/P/R IDs; it references notes and evidence by their IDs.

See `references/numbering.md` for allocation, naming, and link rules.

## Reproduction contract

A run is not complete until it has a lock file. Every runner must write:

```
Mini-AIVC/out/<run_id>/
├── report_card.json          # metrics from write_report_card
├── report.md                 # machine-readable summary
├── reproduce.lock.json       # frozen identity of the run
├── config.frozen.yaml        # fully resolved config actually used
└── environment.freeze.txt    # pip freeze snapshot
```

`reproduce.lock.json` must capture: run_id, command, git commit + dirty flag, resolved config hash, data file MD5/SHA256, seed, metrics, and artifact list.

Reproduction is one command:

```bash
python scripts/reproduce.py <run_id>
```

It verifies git/data state, then re-executes the frozen config. Never "fix" a lock file manually — create a new run.

See `references/reproduction.md` and `AIVC-Notes/templates/reproduce.lock.template.json`.

## Data policy

**Retain all data-processing code verbatim; externalize all data bytes.**

- Tracked in git: `dataset/*.py`, `configs/repro/*.yaml`, `data/manifest.json`, checksums.
- Not tracked: `data/raw/`, `data/processed/`, `*.h5ad`, `*.npz`, `.venv/`.
- `out/R-*/` lock evidence is tracked because it is small and is the proof of practice; other run artifacts are ignored.
- Every external dataset needs: source URL, MD5, byte size, license, and a deterministic subset builder.
- Download uses parallel HTTP Range with resume and MD5 verification (already implemented in `dataset/download.py`).
- `AIVC-Publish/papers/` and its survey/note sources are content sources for publishing, not engineering datasets.

See `references/data-policy.md`.

## Note writing

- Knowledge blocks answer **"what is true"**; practice records answer **"what I did and what it means"**.
- Practice records must contain: hypothesis, `run_id` reference, results *by reference* (not copied numbers), analysis, failure modes, and feedback to knowledge blocks.
- Knowledge blocks must contain: status (`draft`/`revised`/`stable`), creation/update dates, version, revision history, and linked practice records.
- `index.md` is the only entry point; `timeline.md` is the chronological view. Both are managed with `AIVC-Notes/scripts/new_block.py`.
- Publishing is `mkdocs build` from `AIVC-Notes/`. Notes must stay MkDocs-compatible (relative links, no absolute local paths).

Templates live only in `AIVC-Notes/templates/` and must be used when creating new blocks.

See `references/note-writing.md`, `AIVC-Notes/templates/knowledge.md`, `AIVC-Notes/templates/practice.md`.

## Publishing workflow

`AIVC-Publish/` is a self-contained content-production project. Articles are the main work line, but an article is not allowed unless it is grounded in practice. It consumes evidence and notes but follows its own editorial workflow documented in `AIVC-Publish/AGENT_HANDOFF.md`.

Every article must first complete a four-field article card:

- **主题**: one core judgment; not a general "field overview".
- **目的**: what judgment the reader should change, or what the reader should be able to do.
- **实践**: one real action anchoring the article — a Mini-AIVC run, original-source verification, real-data figure reproduction, code experiment, or documented human review.
- **来源**: reader-checkable source for each core judgment — official page, paper, public dataset page, or named source. Internal verification paths stay in repository files.

### Evidence tiers for publishing

Classify every article before writing:

| Tier | Name | Value | Counts as formal article? |
|---|---|---|---|
| A | Navigation / internal structure map | Helps the author and readers find the map; no standalone evidence | No |
| B | Source-based result interpretation | Explains official or paper results using a reader-checkable source | Yes |
| C | Code/data practice | Has a real run, lock file, real-data reproduction, or code experiment | Yes, preferred |
| D | Biological validation | Wet-lab or external biological validation | Out of current scope |

Rules:

- Tier A is `status: navigation`; it must not be counted as a formal实战 article and must not present structural diagrams as evidence.
- Tier B is `status: source-check`; it must identify the exact source table/section or official text and state what was checked.
- Tier C is `status: code-practice`; it must include a `run_id` or equivalent reproducible artifact.
- `partial-real` means the original source is not fully checked; do not promote it to source-check/code-practice until the missing original source or run is added.
- AI-generated summaries, AI-generated diagrams, and template aesthetics are **not practice** by themselves. They may support an article but cannot be the reason an article exists.
- An article is not useful merely because it is polished. It must help the reader make a judgment they could not make before reading.

### Original-source rule

Formal articles must be checked against the original source, not only against
AIVC-Notes, media summaries, or prior drafts.

- For a web source: save a raw HTML snapshot under `AIVC-Publish/papers/originals/`, record URL, fetch date, and SHA256, and maintain a `.source.md` note with exact passages/tables used.
- For a PDF source: keep the PDF, record SHA256, and save rendered pages for the exact figures/tables used under the article's `content/素材/**/originals/` directory.
- When the source contains a key figure or table, include the original figure/page in the article and label it as the original; generated charts must be labeled as repro/visualization.
- Every core number or claim must cite a source level: original source, official summary, paper text, AIVC-Notes block, or run lock.
- If original-source verification is missing, keep status `partial-real`; do not use `source-check`.
- Reader-facing article正文 includes only a natural source line or link; local snapshot paths, checksums, and verification notes stay in GitHub source files.

Workflow:

1. Select a topic from `AIVC-Publish/content/选题清单.md` and fill the article card. If practice or reader-checkable source is missing, do not write.
2. Write drafts under `AIVC-Publish/content/笔记/` from `_TEMPLATE-真实试用.md` and `_TEMPLATE-小红书-正文.md`.
3. Keep facts traceable to notes/papers/evidence; no invented data or metric claims.
4. Run `pipeline/check_env.py` before any build.
5. Build sites/consoles with `pipeline/build_lab_site.py` and `pipeline/build_xhs_console.py`.
6. Treat `AIVC-Publish/output/` as disposable; never put source files there.
7. Publishing itself is manual on the official platform; no API, login automation, or scraping.

Publishing content must not create new K/P IDs or metric claims; it may reference them.

## Workflows

### Adding a knowledge block

1. In `AIVC-Notes`, choose domain and next ID via `python scripts/new_block.py K BIO "cell state"`.
2. Fill `templates/knowledge.md`; set status and links.
3. Register in `content/index.md`.
4. Add a timeline entry with today's date.

### Adding a practice record

1. Execute the experiment in `Mini-AIVC`; confirm a lock file was produced.
2. In `AIVC-Notes`, create ID via `python scripts/new_block.py P L1 "datlinger real data"`.
3. Fill `templates/practice.md`; reference the `run_id` and knowledge IDs.
4. Register in `content/index.md` and `content/timeline.md`.
5. If results contradict a knowledge block, bump that block's version and record why.

### Reproducing an old result

1. `python scripts/reproduce.py <run_id>` in `Mini-AIVC`.
2. If data checksum fails, re-download with `scripts/download_data.py` (never bypass MD5).
3. Compare metrics to the lock file; any difference is a new run, not a correction.

### Publishing a topic

1. Pick a topic in `AIVC-Publish/content/选题清单.md`.
2. Verify each source claim against `AIVC-Notes`, `Mini-AIVC/out/R-*/`, `AIVC-Publish/notes/`, or `AIVC-Publish/papers/`.
3. Follow `AIVC-Publish/AGENT_HANDOFF.md`; never invent data or metrics.

## Non-negotiable rules

- No invented model names. Model names must correspond to cited papers.
- No test-set tuning. Fixed split, fixed seed, fixed metrics.
- No copying metrics from lock files into notes as "the value" — reference the run ID.
- No article without theme, purpose, practice anchor, and reader-checkable source.
- No navigation page or AI-generated structure diagram counted as a formal article.
- No `source-check` status without original-source verification and a saved source snapshot.
- No key figure replaced by a generated chart without labeling the generated chart as repro/visualization.
- No data-verification paths, shell commands, check output, SHA256, or local snapshot paths in reader-facing article正文; keep them in GitHub source files and repro transcripts.
- No `full-real` status for source verification until the original source is checked; use `source-check` or `partial-real`.
- No deleting IDs; deprecate with tombstone.
- No raw data, virtualenvs, or large binaries in git.
- No running model code from `AIVC-Notes` or `AIVC-Publish`; execution belongs to `Mini-AIVC`.
- No new K/P IDs from `AIVC-Publish`; publishing references existing notes and evidence.
- No generated `AIVC-Publish/output/` source files; it is rebuildable output only.
- No article-only edits: paired draft, backlog, status/count docs, and generated sites must stay consistent.
- No push before `check_sync.py`, article lint, environment check, site builds, and CI/Pages have passed.

## Resources

- `references/layout.md` — full directory tree, ownership, data flow.
- `references/numbering.md` — ID allocation, naming, cross-linking.
- `references/reproduction.md` — lock file spec, reproduce script behavior.
- `references/data-policy.md` — what is tracked, what is external, checksums.
- `references/note-writing.md` — block anatomy, index/timeline, publishing.

Templates and the ID allocator are owned by `AIVC-Notes` (the open-source
project), not duplicated here:

- `AIVC-Notes/templates/knowledge.md`
- `AIVC-Notes/templates/practice.md`
- `AIVC-Notes/templates/reproduce.lock.template.json`
- `AIVC-Notes/scripts/new_block.py`
