# Writing notes

## Two block types

### Knowledge block (`K-*`)

Answers "what is true". Template: `AIVC-Notes/templates/knowledge.md`.

Required front matter: `id`, `title`, `domain`, `status`, `created`, `updated`, `version`, `linked_practice`.

Body sections: 概念 / 与 AIVC 的关系 / 修正历史 / 关联实践.

Rules:

- One concept per block. If a block grows beyond one idea, split it and allocate a new ID.
- Biology, model design, and algorithm principles are separate domains; do not mix them.
- Revision increments `version` and appends to 修正历史. Never erase the previous understanding.

### Practice record (`P-*`)

Answers "what I did and what it means". Template: `AIVC-Notes/templates/practice.md`.

Required front matter: `id`, `title`, `stage`, `date`, `run_id`, `validates`, `status`.

Body sections: 假设 / 执行 / 结果 / 解析 / 失败模式 / 对知识块的反馈 / 复现.

Rules:

- `run_id` is mandatory; a practice record without a run is a plan, not a record. Set `status: planned` and omit `run_id` only for planned blocks.
- Results reference the lock file by run ID. Show a small table only as a labeled snapshot.
- 失败模式 is mandatory, even when everything worked.
- 对知识块的反馈 must state whether any `K-*` block needs a version bump.

## Index and timeline

- `index.md` is generated/updated by `new_block.py`; never hand-edit the ID rows.
- `timeline.md` is chronological and includes every creation, revision, and deprecation.
- Before publishing, verify: every ID has a file, every file has an ID, every `P-*` with `status: done` has a valid `run_id`.

## Publishing

### MkDocs (AIVC-Notes)

- `mkdocs.yml` uses the `material` theme; `docs_dir: content`.
- All links must be relative to `content/`. Never use absolute Windows paths.
- Images live in `content/assets/` and must be compressed before commit.
- `mkdocs build --strict` must pass. Fix broken links rather than disabling strict mode.

### XHS content (AIVC-Publish)

- Articles are the main work line, but each article must be practice-grounded.
- Before drafting, complete the article card: 主题 / 目的 / 实践 / 来源.
- 主题 = one core judgment; 目的 = reader's changed judgment or action; 实践 = real action with anchor; 来源 = reader-checkable official page / paper / public source. Internal verification paths do not appear in the article.
- Classify the article tier before writing:
  - `navigation` / A: map or internal structure; not a formal article; never present as evidence.
  - `source-check` / B: verification against an official summary or paper section; formal article.
  - `code-practice` / C: real run, lock file, or code/data experiment; preferred formal article.
  - `partial-real`: original source not fully checked; do not present as full-real.
- AI summaries, generated diagrams, and template aesthetics are not practice. They can support an article, but cannot be its reason for existence.
- Select topics from `content/选题清单.md`; each draft must list source notes/papers/evidence.
- For `source-check`, verify against the original source and save a snapshot:
  - web source → `papers/originals/*.html` + `.source.md` with URL, fetch date, SHA256, exact passages/tables;
  - PDF source → PDF SHA256 + rendered figure/table pages under `content/素材/**/originals/`.
- Include key original figures/pages in the article when the argument depends on them; label generated charts as repro/visualization.
- Section titles must be generated from the article's actual content, not copied from a fixed template. Avoid generic labels such as `关键属性`, `成分拆解`, `关键观察`, `实践要点`, `严格复现`, `证据链与图表说明`.
- There is no required section count or order. Keep only the sections the argument needs; add, merge, rename, reorder, or remove sections as the content requires.
- Good headings are specific and scannable for a bioinformatics engineer, e.g. `VCC 2026 在评什么`, `参照系决定分数怎么读`, `冠军管线为什么不是单一模型`, `细胞背景迁移才是缺口`, `对评测设计的启示`. These are examples, not a title list.
- Do **not** put data-verification paths, shell commands, `check_figs` output, SHA256 values, or local snapshot paths in the reader-facing article body. Those belong in `papers/originals/`, `repro_transcript.txt`, and the GitHub repository. Article正文只保留自然来源说明、原文图注和必要的来源链接。
- `content/笔记/` holds both long-form trial notes and XHS正文 drafts.
- `output/` is generated only; rebuild via `pipeline/build_lab_site.py` and `pipeline/build_xhs_console.py`.
- Run `pipeline/check_env.py` before builds; `FAIL` must be zero.
- Do not create K/P IDs or metric claims in XHS drafts; reference existing IDs and runs.
- Final posting is manual; no API calls, login automation, or scraping.

## Voice and language

- Write in Simplified Chinese; keep technical terms in English where standard (e.g. `tokenization`, `deviation log`).
- Prefer tables for comparisons and numbered lists for procedures.
- State negative results explicitly; the project values "baseline not beaten" as a finding.
