---
title: "跑不赢基线不是失败：L1 真实数据基线解读"
category: "真实试用"
tags: ["AIVC", "Mini-AIVC", "baseline", "扰动预测"]
cover: "content/素材/mini-aivc/008-baseline-first/fig1_baseline_metric_shift.png"
date: "2026-12-03"
status: "code-practice"
role: "code-practice"
note: "数据来自 Mini-AIVC 的 L1 真实数据基线运行；本篇做结果解读"
theme: "baseline-first 是判断模型是否值得做的参照系"
purpose: "读者读完后能解释 mean-delta 学到了什么、没学到什么"
practice: "用真实扰动数据上的 no-change 与 mean-delta 结果做结果解读"
source: "DatlingerBock2021, scPerturb v1.1；Mini-AIVC L1 真实数据基线"
---

<!-- META
主题: baseline-first 是判断模型是否值得做的参照系
目的: 读者读完后能解释 mean-delta 学到了什么、没学到什么
实践: 用真实扰动数据上的 no-change 与 mean-delta 结果做结果解读
来源: DatlingerBock2021, scPerturb v1.1；Mini-AIVC L1 真实数据基线
-->

# 008｜跑不赢基线不是失败：L1 真实数据基线解读

做扰动预测模型之前，先问一个很朴素的问题：如果不训练模型会怎样？这次实践把 DatlingerBock2021 真实扰动数据切成未见扰动，用 no-change 和 mean-delta 两个简单基线先看地板在哪里。结果很清楚：mean-delta 赢了大多数指标，但 PDS 停在随机水平。这里藏着这篇文章最重要的判断。

## 0 读前定位

| 字段 | 内容 |
|---|---|
| 主题 | baseline-first 是判断模型是否值得做的参照系 |
| 目的 | 解释 mean-delta 学到了什么、没学到什么 |
| 实践 | 在真实扰动数据的未见扰动上比较两个简单基线 |
| 来源 | DatlingerBock2021, scPerturb v1.1；Mini-AIVC L1 真实数据基线 |
| 边界 | 这是基线结果解读，不是模型训练结果 |

## 1 为什么先看笨基线

L1 的目标是预测未见扰动的表达变化。面对这个任务，直接上模型很容易；但如果没有简单基线，就没法判断模型到底多学到了东西。

这里用两个基线：

- no-change：认为扰动前后没有变化；
- mean-delta：把训练扰动里观测到的平均变化搬到测试扰动上。

它们都不理解具体基因、具体通路，也不做细胞状态推理。正因为它们笨，才能成为一个干净的参照。

数据子集为 8,200 个细胞、2,000 个基因、40 个扰动，其中 30 个扰动用于训练，10 个扰动用于测试。测试扰动在训练阶段完全没见过。

## 2 mean-delta 抓到了什么

在真实数据里，mean-delta 明显优于 no-change：

| 指标 | no-change | mean-delta | 变化 |
|---|---:|---:|---|
| MSE | 0.0119 | 0.0063 | 更低 |
| MAE | 0.0799 | 0.0581 | 更低 |
| Pearson Δ | 0.0000 | 0.6852 | 明显更高 |
| PDS | 0.1000 | 0.1000 | 不变 |
| DEG overlap | 0.0000 | 0.2048 | 从零到部分找回 |

![基线指标对比](../../素材/mini-aivc/008-baseline-first/fig1_baseline_metric_shift.png)

误差下降、相关性上升、DEG overlap 从 0 到 0.2048，说明真实扰动效应不是完全独立的。很多扰动共享一部分表达变化方向，取平均就能抓到这块共性。

![误差与 DEG 变化](../../素材/mini-aivc/008-baseline-first/fig2_error_deg_gain.png)

这对项目很重要：后面任何 L1 模型都必须超过 mean-delta，才算真的学到了扰动特异信息。只比 no-change 赢，不足以说明模型有效。

## 3 PDS 停在随机水平说明什么

最有意思的是 PDS。两个基线的 PDS 都是 0.1000，而这正好是 10 个测试扰动下的随机水平。

![PDS 随机水平](../../素材/mini-aivc/008-baseline-first/fig3_pds_random_level.png)

这不是矛盾，而是很清楚的分工：

- MSE、MAE、Pearson Δ、DEG overlap 说明 mean-delta 抓到了共享响应；
- PDS 说明它区分不了「这是哪一个具体扰动」。

换句话说，mean-delta 知道「扰动大概会让细胞往哪个方向动」，但不知道「这次是 EGR2、LAT1 还是 ZAP70」。对 AIVC 来说，前者是有用的基线，后者才是模型需要补上的能力。

## 4 这对模型复现意味着什么

这次结果给后续模型复现划了三条线。

第一，模型训练目标不能只看绝对误差。mean-delta 已经把 MSE 和 MAE 压低了，如果模型只报告误差，很容易给出虚假的安全感。

第二，必须报告扰动区分能力。PDS 停在随机水平说明「预测像平均响应」还不够。真正有用的模型要把扰动身份、通路背景和细胞背景结合起来。

第三，失败模式本身就是结果。mean-delta 抓到共性，但没有扰动特异性；这不是实验失败，而是下一步模型设计的起点。GearsMini、CpaMini 这类模型要回答的正是这部分缺口。

## 5 结论

这组基线没有跑赢一个复杂模型，因为它根本不是模型。它的价值是先把地板钉住。

真实数据告诉我们：共享扰动响应很强，简单平均就能学到不少；但扰动特异性仍然缺失，PDS 还停在随机水平。后面的模型复现如果只比 no-change 赢，意义有限；真正的门槛是超过 mean-delta，并在扰动区分上走出随机区。
