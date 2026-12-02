---
id: P-L0-001
title: 合成数据上的细胞注释基线
stage: L0
date: 2026-12-01
run_id: R-L0-001-20261201T122803
validates: [K-BIO-001, K-MOD-001]
status: done
---

# P-L0-001 — 合成数据上的细胞注释基线

## 1. 假设

PCA + 逻辑回归能否在 held-out 细胞上跑赢多数类基线，从而验证数据 → 预处理 → 切分 → 基线 → 指标这条链路？

## 2. 执行

- 项目：`Mini-AIVC`
- 锁定记录：`Mini-AIVC/out/R-L0-001-20261201T122803/reproduce.lock.json`
- 一键复现：`python scripts/reproduce.py R-L0-001-20261201T122803`

## 3. 结果

> 阅读快照，权威值以对应报告卡为准。

| 方法 | accuracy | macro-F1 |
|---|---|---|
| Majority | 0.3871 | 0.1860 |
| PCA + LogReg | 1.0000 | 1.0000 |

## 4. 解析

合成数据的细胞类型效应过强，PCA 足以线性分离。1.0 只说明工程链路打通，不能说明真实数据上也成立。

## 5. 失败模式

- 合成数据无真实批次挑战；
- 无稀有细胞类型；
- PCA 是线性方法，不能验证非线性流形。

## 6. 对知识块的反馈

- `K-BIO-001`：无需修改。
- `K-MOD-001`：无需修改。

## 7. 复现

```bash
cd Mini-AIVC
python scripts/reproduce.py R-L0-001-20261201T122803
```
