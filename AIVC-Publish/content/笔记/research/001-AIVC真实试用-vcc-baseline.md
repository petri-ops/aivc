---
title: "VCC 2026 结果解读：冠军分数与混合管线"
category: "真实试用"
tags: ["AIVC", "VCC", "评测", "虚拟细胞"]
cover: "content/素材/research/001-vcc-baseline/fig1_six_metrics.png"
date: "2026-12-01"
status: "source-check"
role: "result-interpretation"
note: "数据来自 Arc Institute VCC 2026 官方总结；图表按公布数值绘制"
theme: "冠军分 0.4399 是相对参照系，不是准确率"
purpose: "读者读完后能解释 VCC 分数和混合管线为什么重要"
practice: "复核官方原文与关键图，并用官方数值表重画六指标和相似度图"
source: "Arc Institute, Virtual Cell Challenge 2026: Winners and Wrap-Up, 2026-11-20, https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up"
---

# 001｜VCC 2026 结果解读：冠军分数与混合管线

这篇拆解 VCC 2026（Virtual Cell Challenge，虚拟细胞挑战赛）的官方结果：分数怎么算、谁在赢、模型与实测差多远。所有数字来自 Arc Institute 官方总结原文，属一手来源。

## 0 这篇文章回答什么

| 字段 | 内容 |
|---|---|
| 主题 | 冠军分 0.4399 是相对参照系，不是准确率 |
| 目的 | 读者读完后能解释 VCC 分数和混合管线为什么重要 |
| 实践 | 用 Arc Institute 官方公布的数值重画六指标和相似度图，并引用官方方法图 |
| 来源 | Arc Institute, *Virtual Cell Challenge 2026: Winners and Wrap-Up*（2026-11-20） |
| 边界 | 解读官方结果，不把图表解读成独立评测 |

## 1 问题设定与适用边界

VCC 是围绕扰动响应预测的公开评测。2026 年这一届的任务是零样本跨细胞系预测：组织方只给验证细胞系的数据，测试细胞系不提供训练集。

- 适用：判断当前 AIVC（AI Virtual Cell，AI 虚拟细胞）在扰动预测上的真实水平，理解竞赛分数的参照系。
- 不适用：直接作为模型选型依据。前三名中只有部分方法公开了实现，公开数据也不完整。
- 来源：Arc Institute, *Virtual Cell Challenge 2026: Winners and Wrap-Up*，2026-11-20。
  https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up

## 2 评测设置与参照系

| 属性 | 取值 | 出处 |
|---|---|---|
| 赛事规模 | 5441 个注册、1469 支队伍、26827 次验证提交 | 官方总结 |
| 任务设置 | 6 个细胞系 × 300 个敲低靶点 × 400 个细胞/扰动 | 官方总结 |
| 指标 | PDS、MSE、NMAE、FIDELITY、REACH、JACCARD 共 6 项 | cell-eval2 |
| 参照系 | 0 = 细胞背景均值，1 = 真实数据 5 次随机半分割的均值 | 官方总结 |
| 冠军总分 | 0.4399（覆盖背景均值到一次独立重复实验之间 44% 的距离） | 官方总结 |
| 来源 | Arc Institute 官方总结 | 原文链接见上 |

## 3 指标拆解与获胜管线

**任务构建。** 验证细胞系为 Cal-33、HeLa、Jurkat；测试细胞系为 AC16、MOLM13、U-87MG。组织方处理超过 10 亿个细胞、深度测序超过 3000 万个细胞，只保留中位 on-target 敲低不低于 80% 的扰动，并下采样到 400 个细胞。这条构建规则决定了测试的严格程度。

**六项指标的分工。** PDS（Perturbation Discrimination Score，扰动区分得分）判断预测效应是否更接近自己的实测效应；MSE（Mean Squared Error，均方误差）衡量去噪后的平方表达误差；NMAE（Normalized Mean Absolute Error，归一化平均绝对误差）针对真正变化的基因；FIDELITY 检查差异表达基因（DEG，Differentially Expressed Gene）的方向与数量；REACH 衡量按预测显著性排序能走多深；JACCARD 是预测与实测显著基因集合的重叠。

**总分归一化。** 每个指标在细胞系内缩放到 0 到 1 的区间，6 项指标 × 3 个测试细胞系做非加权平均。参照只用一半细胞，所以单项分数可以超过 1；MSE 被截断在 0 到 1 的区间内。

**前三名的结构。** 冠军 BioInsight 用协变量校正回归、随机效应 meta 分析、SVD/ridge 校正与合成细胞；亚军 FlowState 只用公开数据，三个分支分别管排序、方向、幅度；季军 X-team 使用 X-Cell Transfer 管线。三者都是模块化管线，没有单一端到端模型。官方页面给出了三支队伍的图示，见下方原图。

![BioInsight 官方图](../../素材/research/001-vcc-baseline/originals/bioinsight-ai-lab.png)
![FlowState 官方图](../../素材/research/001-vcc-baseline/originals/flowstate.png)
![X-team 官方图](../../素材/research/001-vcc-baseline/originals/x-team.png)

> 来源：Arc Institute VCC 2026 官方总结。

![官方六指标图](../../素材/research/001-vcc-baseline/originals/evaluation-metrics.png)

> 来源：Arc Institute VCC 2026 官方总结。

![六指标拆解](../../素材/research/001-vcc-baseline/fig1_six_metrics.png)

## 4 结果与误差结构

**跨细胞系相似度差距。** 模型预测的跨系余弦相似度落在 0.77 到 0.89 的区间，实测跨系只有 0.55，同系重复实验则是 0.91 到 0.95 的区间。细胞系特异成分的模型斜率仅 0.02 到 0.13，重复实验为 1.02。官方判断是：细胞系特异的响应部分正是虚拟细胞模型要超越其他系统的关键，而它目前基本缺失。

![相似度差距](../../素材/research/001-vcc-baseline/fig2_similarity_gap.png)

**DEG 调用过量。** 实测中位调用数量是 22 到 44 个基因，X-team 是 122 到 136 个，BioInsight 约 500 个，其余前十名在 340 到 4200 个的区间。JACCARD 的最佳值只有 0.07，说明预测与实测显著基因集合的重叠仍然很低。

![DEG 调用数量](../../素材/research/001-vcc-baseline/fig3_deg_overcall.png)

## 5 工程含义

1. 读竞赛分数先确认参照系。0.4399 不是准确率，而是相对背景均值与重复实验之间距离的覆盖比例。
2. 参考数据的迁移方式至少与模型架构同等重要。前三名都依赖其他细胞系的已测响应，FlowState 用公开数据做到第二名。
3. 从预测效应到生成细胞这一步也影响评分。官方数据显示，同一伪 bulk 预测下重抽细胞可改变评分最多 0.004，超过第三名与第四名的差距。
4. 零样本的定义要严格。300 个测试靶点中，277 个在 Replogle K562 全基因组筛选中有数据，298 个在 X-Atlas/Orion 中有数据。这是目标细胞系无扰动数据的零样本，不是未见生物学。

## 6 结论

VCC 2026 的结果不支持「端到端模型已能替代实验」的判断。可核对的结论有三条：冠军总分 0.4399 的相对含义、模块化管线包揽前三、跨细胞系特异性明显不足。官方给出的定位是 decision-grade support, not decision-exclusive（决策级参考，而非决策替代）。


