---
title: "VCC 2026 零样本核查：靶点在别的细胞系里都测过"
category: "真实试用"
tags: ["AIVC", "VCC", "零样本", "评测"]
cover: "content/素材/research/004-zero-shot-audit/fig1_target_coverage.png"
date: "2026-12-01"
status: "source-check"
role: "evidence-check"
note: "已复核 Arc Institute 官方总结原文快照；本篇核查「零样本」的定义边界，未做二次实验"
theme: "VCC 2026 的零样本是跨细胞系，不是未见靶点"
purpose: "读者读完后能解释零样本水分在哪里"
practice: "复核官方原文快照，并用官方公布的靶点覆盖和相似度数值重画两张核查图"
evidence: "papers/originals/VCC2026_wrapup.source.md；papers/originals/VCC2026_wrapup.html；content/素材/research/004-zero-shot-audit/repro_transcript.txt"
---

# 004｜VCC 2026 零样本核查：靶点在别的细胞系里都测过

VCC 2026 反复强调一个设定：零样本跨细胞系，测试细胞系不给训练集。这句话容易被读成「模型见到了全新的生物学」。官方给出的数据不是这么回事。这篇只核一件事——零样本到底零在哪。

## 0 文章卡

| 字段 | 内容 |
|---|---|
| 主题 | VCC 2026 的零样本是跨细胞系，不是未见靶点 |
| 目的 | 读者读完后能解释零样本水分在哪里 |
| 实践 | 复核 Arc Institute 原文快照，并用官方数值重画两张核查图 |
| 证据 | `papers/originals/VCC2026_wrapup.source.md`；`VCC2026_wrapup.html`；`repro_transcript.txt` |
| 边界 | 已核对官方页面原文；未独立核对 Replogle / X-Atlas 原始矩阵，未重新评测模型 |

## 1 功能定位与适用范围

- 适用：理解 VCC 2026 的难度边界，判断一个「零样本」结果到底证明了什么。
- 不适用：否定赛事价值。零样本跨细胞系本身仍难，只是难的地方和直觉不同。
- 口径：官方 URL https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up ；原文快照 `papers/originals/VCC2026_wrapup.source.md`。`notes/虚拟细胞学习笔记.md` 只作二次核对。

## 2 关键属性

| 属性 | 取值 | 出处 |
|---|---|---|
| 任务设定 | 零样本跨细胞系，测试系不给训练集 | 官方总结 |
| 验证细胞系 | Cal-33、HeLa、Jurkat | 官方总结 |
| 测试细胞系 | AC16、MOLM13、U-87MG | 官方总结 |
| 测试面板 | 300 个敲低靶点，129 个与验证面板共享，171 个是新的 | 官方总结 |
| 跨系余弦相似度 | 模型预测 0.77–0.89，实测 0.55，同系重复 0.91–0.95 | 官方总结 |
| 特异成分斜率 | 模型 0.02–0.13，重复实验 1.02 | 官方总结 |

## 3 成分拆解

**两个「零」要分开。** 一个是目标细胞系里没有扰动数据，这个成立：测试系 AC16、MOLM13、U-87MG 确实不给训练集，模型要靠别的细胞系的已测响应迁移过去。另一个是靶点从没被测过，这个不成立。官方列的覆盖数字很直接：300 个测试靶点里，277 个在 Replogle K562 全基因组筛选里有数据，298 个在 X-Atlas/Orion（HCT116 和 HEK293T）里有数据，21 个在 U-87MG kinome 筛选里被靶向过。同一个基因在别的细胞背景里被敲过，模型见过这类扰动的效应模式。这是「目标细胞系无扰动数据」的零样本，不是「未见生物学」的零样本。

![靶点覆盖](../../素材/research/004-zero-shot-audit/fig1_target_coverage.png)

**新靶点确实更难，但难得有限。** 171 个靶点没在验证面板出现过，这些靶点的 per-target PDS 平均下降 0.025。下降存在，但幅度不大。这也侧面说明，模型并没有完全依赖「这个靶点在训练面板里见过」——真正的挑战在细胞背景的迁移，不在靶点本身的新旧。

**细胞系特异成分才是缺口。** 跨细胞系响应的余弦相似度，模型预测落在 0.77 到 0.89，实测只有 0.55，同系重复实验是 0.91 到 0.95。模型把不同细胞系的响应预测得太像了。更直接的是特异成分斜率：模型只有 0.02 到 0.13，重复实验是 1.02。这条斜率衡量的是「模型能不能把细胞系独有的那部分响应调出来」，模型的数字接近零。官方判断是：细胞系特异的响应，正是虚拟细胞模型要超越其他系统的关键，而它目前基本缺失。

![特异成分缺口](../../素材/research/004-zero-shot-audit/fig2_zero_shot_gap.png)

## 4 严格复现与证据链

数据核对路径与出图命令：

```powershell
# 一手来源：Arc Institute 官方总结
# 原文快照：papers/originals/VCC2026_wrapup.source.md
# HTML 快照：papers/originals/VCC2026_wrapup.html
cd AIVC-Publish/content/素材/research/004-zero-shot-audit
python make_figs.py
python "$HOME\.workbuddy\skills\bioSkills-figure-quality\check_figs.py" make_figs.py
```

出图自检结果：`TOTAL FAILS = 0`。两张图全部由官方公布的数值生成，数据点保持原值，区间用范围线表示，无插值。

**未覆盖（诚实标注）：** 没有重跑赛事提交，也没有独立核对 Replogle 与 X-Atlas 的原始筛选矩阵，靶点覆盖数字来自官方总结。官方口径区分「靶点在别的数据集里测过」和「在目标细胞系里测过」，本篇沿用这个区分，不把前者当成后者，也不把两者混成一个「零样本」。

## 5 实践要点

1. 看到「零样本」先问两句：零的是细胞背景，还是靶点，还是两者都零？VCC 2026 零的是前者。
2. 判断难度要看迁移链条。模型可以借别的细胞系的已测响应，这不是作弊，是官方允许的设定；把它算进成绩解读才准确。
3. 跨系相似度 0.77–0.89 对实测 0.55，这个差距不是「差一点」，是模型没抓住细胞背景特异的那部分响应。
4. 官方的定位仍然适用：decision-grade support, not decision-exclusive。

## 6 小结

VCC 2026 的零样本，零在目标细胞系，不零在靶点——300 个测试靶点里 298 个在别的数据集里测过。模型真正的短板也不是没见过靶点，而是调不出细胞系特异的响应：特异成分斜率 0.02–0.13，重复实验 1.02。读零样本结果，先把「零」的对象说清楚。

相关记录：本篇不分配 K/P 编号。事实依据见 `notes/虚拟细胞学习笔记.md` §七与 `papers/` 下的评测论文原文。
