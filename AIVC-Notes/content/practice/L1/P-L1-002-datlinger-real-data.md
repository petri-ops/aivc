---
id: P-L1-002
title: DatlingerBock2021 真实数据基线
stage: L1
date: 2026-12-01
run_id: R-L1-001-20261201T121237
validates: [K-BIO-001, K-BIO-002, K-MOD-001]
status: done
---

# P-L1-002 — DatlingerBock2021 真实数据基线

## 1. 假设

在真实扰动数据、未见扰动上，mean-delta 基线能否稳定优于 no-change？

## 2. 执行

- 项目：`Mini-AIVC`
- 锁定记录：`Mini-AIVC/out/R-L1-001-20261201T121237/reproduce.lock.json`
- 一键复现：`python scripts/reproduce.py R-L1-001-20261201T121237`
- 数据：`DatlingerBock2021.h5ad`（32 MB，MD5 已锁定），子集 8,200 细胞 × 2,000 基因、40 扰动。

## 3. 结果

> 阅读快照，权威值以 lock 文件为准。

| 基线 | MSE | MAE | Pearson Δ | PDS | DEG overlap |
|---|---|---|---|---|---|
| no-change | 0.0119 | 0.0799 | 0.0000 | 0.1000 | 0.0000 |
| mean-delta | 0.0063 | 0.0581 | 0.6852 | 0.1000 | 0.2048 |

## 4. 解析

真实扰动效应存在共享结构，mean-delta 在误差、相关性、DEG 找回上全面胜出。但 PDS 停在 0.1（10 个测试扰动的随机水平），说明基线抓共性、区分不了具体扰动。这是「baseline is strong but not sufficient」的典型案例。

## 5. 失败模式

- PDS 随机：缺少扰动特异信息；
- 预处理子集仅 40 扰动，规模小于论文设置；
- 未比较 additive/linear/kNN（需要扰动侧特征）。

## 6. 对知识块的反馈

- `K-BIO-001`：确认真实数据中存在共享响应结构；补充 v2。
- `K-BIO-002`：本实验未涉及跨细胞系，暂无修改。
- `K-MOD-001`：L1 基线闭环成立，模型复现仍未开始。

## 7. 复现

```bash
cd Mini-AIVC
python scripts/reproduce.py R-L1-001-20261201T121237
```

## 8. 脚本索引

- 基线执行：`Mini-AIVC/trainer/train_l1.py`
- CLI 入口：`Mini-AIVC/scripts/run_stage.py`
- 扰动切分与 delta 构造：`Mini-AIVC/dataset/perturbations.py`
- h5ad 子集构建：`Mini-AIVC/dataset/norman.py`
- 真实数据配置：`Mini-AIVC/configs/l1_datlinger2021.yaml`
- 运行证据：`Mini-AIVC/out/R-L1-001-20261201T121237/reproduce.lock.json`
- 发布侧出图：`AIVC-Publish/content/素材/mini-aivc/008-baseline-first/make_figs.py`
