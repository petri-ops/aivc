---
id: P-L1-001
title: 合成数据上的扰动基线
stage: L1
date: 2026-12-01
run_id: R-L1-003-20261201T122805
validates: [K-BIO-001, K-MOD-001]
status: done
---

# P-L1-001 — 合成数据上的扰动基线

## 1. 假设

在未见扰动上，mean-delta 基线能否比 no-change 更接近真实响应？

## 2. 执行

- 项目：`Mini-AIVC`
- 锁定记录：`Mini-AIVC/out/R-L1-003-20261201T122805/reproduce.lock.json`
- 一键复现：`python scripts/reproduce.py R-L1-003-20261201T122805`

## 3. 结果

> 阅读快照。

| 基线 | MSE | Pearson Δ | DEG overlap |
|---|---|---|---|
| no-change | 0.4011 | 0.0000 | 0.1111 |
| mean-delta | 0.4091 | 0.3101 | 0.1438 |

## 4. 解析

mean-delta 在相关性和 DEG 找回上赢，但绝对误差更大：合成扰动的效应方向随机，平均 delta 引入偏差。这提示「哪个基线赢」取决于指标视角。

## 5. 失败模式

- 只有 2 个测试扰动，PDS 为随机水平 0.5；
- 合成数据不代表真实生物效应分布。

## 6. 对知识块的反馈

- `K-BIO-001`：补充「扰动效应有共享结构，但方向可能抵消」的观察。

## 7. 复现

```bash
cd Mini-AIVC
python scripts/reproduce.py R-L1-003-20261201T122805
```
