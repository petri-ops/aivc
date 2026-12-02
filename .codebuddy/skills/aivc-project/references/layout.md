# Workspace layout and ownership

## Root

```
d:/1.WorkDir/AIVC/
├── Mini-AIVC/                  # engineering project
├── AIVC-Notes/                 # knowledge / notes / MkDocs publishing
├── AIVC-Publish/               # Xiaohongshu content pipeline (self-contained)
│   ├── pipeline/ content/ notes/ papers/
│   ├── AGENT_HANDOFF.md requirements.txt
│   └── AIVC研究进展全景综述_2026-11.md
└── .codebuddy/skills/aivc-project/   # this skill (project convention)
```

The Xiaohongshu pipeline is a separate, self-contained content-production
project under `AIVC-Publish/`. It consumes `../Mini-AIVC` evidence but does not
own the numbering or reproduction rules. Its survey copy is a content source,
not a duplicate to delete.

## Mini-AIVC tree

```
Mini-AIVC/
├── dataset/                    # download, synthetic, norman, preprocess, splits, tokenizer
├── model/                      # paper-anchored model stubs + baselines
├── trainer/                    # run_l0 … run_l4
├── eval/                       # metrics, baselines, leakage, report_card, reproducibility
├── configs/                    # base + stage configs
├── configs/repro/              # original vs scaled parameters per paper
├── scripts/                    # download_data, run_stage, reproduce, setup
├── tests/                      # unit + smoke + end-to-end h5ad tests
├── docs/                       # engineering docs (PLAN, MODEL, DATA, EVAL, FAQ, reproductions)
├── data/
│   ├── manifest.json           # tracked: sources, md5, size, license
│   ├── raw/                    # gitignored
│   └── processed/              # gitignored
├── out/R-*/                    # tracked machine evidence of practice
├── pyproject.toml, requirements*.txt, Makefile
└── .github/workflows/          # CI
```

## AIVC-Notes tree

```
AIVC-Notes/
├── content/
│   ├── knowledge/
│   │   ├── bio/                # K-BIO-*
│   │   ├── model/              # K-MOD-*
│   │   └── algo/               # K-ALG-*
│   ├── practice/
│   │   ├── L0/                 # P-L0-*
│   │   ├── L1/                 # P-L1-*
│   │   └── ...
│   ├── index.md                # master map of all IDs
│   └── timeline.md             # chronological view
├── scripts/new_block.py        # single source of ID allocator + scaffolder
├── templates/                  # single source of K/P/lock templates
├── mkdocs.yml                  # publishing config
└── README.md                   # how to write and publish notes
```

## AIVC-Publish tree

```
AIVC-Publish/
├── pipeline/                   # check_env, gate_lint, build_lab_site, build_xhs_console, ...
├── content/
│   ├── 选题清单.md              # editorial backlog
│   ├── 笔记/                    # long-form + XHS drafts
│   ├── 素材/                    # figures/data for each topic
│   └── 库/                      # external clones (gitignored)
├── notes/                      # learning notes with source hierarchy
├── papers/                     # PDFs + extracted text for publishing evidence
├── output/                     # rebuildable generated sites/cards (gitignored)
├── AGENT_HANDOFF.md            # publishing workflow details
└── requirements.txt            # publishing-only dependencies
```

## Responsibility boundary

| Concern | Owner | Reason |
|---|---|---|
| Running experiments | Mini-AIVC | Code, data, venv, tests live here |
| Producing metrics | Mini-AIVC | Single source of truth via lock files |
| Explaining results | AIVC-Notes | Human-facing, versioned, published |
| Learning concepts | AIVC-Notes | Grows independently of code |
| Data acquisition | Mini-AIVC | Deterministic, checksummed scripts |
| MkDocs publishing | AIVC-Notes | Stable knowledge/practice site |
| XHS content assembly | AIVC-Publish | Editorial drafts, cards, console |
| K/P/R allocation | AIVC-Notes only | Publishing references IDs, never creates them |

## Data flow (one direction, per practice block)

```
one P-* note's command
  → Mini-AIVC execution
  → out/<run_id>/reproduce.lock.json
  → author writes/updates that P-* note referencing run_id
  → author may bump linked K-* blocks
  → AIVC-Notes mkdocs build publishes knowledge + practice
  → AIVC-Publish may assemble selected material into XHS drafts/cards
```

The flow is **per block**, not a global pipeline. There is no required order
L0 → L1 → L2; each practice record is independently executable and reproducible.

Never reverse the flow: notes must not be used as the source of metric values, and Mini-AIVC must not import from AIVC-Notes.

## Change propagation and sync closure

A change is complete only when all dependent files have been updated:

```text
article content/title/status
  → paired deep note + XHS正文
  → 选题清单.md
  → README.md / AGENT_HANDOFF.md / timeline.md when status or count changes
  → skill/template when the rule changes
  → rebuild output/aivc-site + output/xhs-site
  → commit + push
  → CI success + Pages success
```

`pipeline/check_sync.py` checks article pairs, article-card fields, reader-facing
text, forbidden self-proof/path text, and backlog coverage. CI and Pages both
run it before building. Generated sites are never hand-edited.

One fact has one authoritative source; do not leave stale duplicated statements.
