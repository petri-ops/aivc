---
id: K-ALG-001
title: 掩码语言建模与表达值分箱
domain: ALG
status: draft
created: 2026-12-01
updated: 2026-12-01
version: 1
linked_practice: []
---

# K-ALG-001 — 掩码语言建模与表达值分箱

## 1. 概念

scGPT 把基因当作 token、表达值分箱后作为输入特征，并用 masked expression 作为自监督目标；Geneformer 用 rank-value tokenization 加 BERT MLM。二者都属于单细胞表征学习的预训练范式。

## 2. 与 AIVC 的关系

- 对应能力阶梯：L0。
- 对应模型机制：`ScGPTMini`、`GeneformerMini` 的 tokenization 与训练目标。
- 重要性：表征底座的质量决定后续扰动预测的上限。

## 3. 关键要点

- 缩小复现时必须保留 tokenization 与 masked 目标，不能只缩层数。
- 是否与 PCA/HVG 等简单基线拉开差距，是 L0 复现的关键判据。

## 4. 修正历史

- v1 (2026-12-01): 初稿。

## 5. 关联实践

暂无。待 L0 模型复现后补充。
