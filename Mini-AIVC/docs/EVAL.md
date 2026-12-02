# 评测说明

> 对应计划：[PLAN.md](PLAN.md) 第 10 节。  
> 原则：**固定 split、固定指标、固定 seed；基线优先；负结果也记录。**

## 1. 各 stage 指标

| Stage | 主要指标 | 辅助指标 | 必做基线 |
|---|---|---|---|
| L0 | accuracy、macro-F1 | ARI、NMI、silhouette | Majority、PCA、HVG |
| L1 | MSE/MAE（全体 + DEG）、Pearson Δ | PDS、DES overlap、precision@k | mean delta、no-change、additive、linear、kNN |
| L2 | combo synergy 相关、跨上下文 PDS/DES | 性能下降、校准 | additive、mean、reference transfer |
| L3 | precision@k、AUROC（已知通路） | 解释稳定性、counterfactual 一致性 | black-box、random、prior-only |
| L4 | hit rate@k、experiments-to-threshold | 校准、regret | random、uncertainty、UCB |

> Phase 0.3 状态：L0 指标与 L1 的 no-change / mean-delta 基线已在合成数据上跑通。
> additive / linear / kNN 基线需要扰动侧特征（基因、GO、表达先验），待 L2 与论文模型接入后补齐。

## 2. 指标定义（Phase 0 已实现）

### classification

- `accuracy`：预测正确的比例；
- `macro_f1`：各类 F1 的宏平均，适合类别不均衡；
- `adjusted_rand_index`、`normalized_mutual_info`：聚类/标签一致性。

### perturbation

- `mean_squared_error` / `mean_absolute_error`：整体误差；
- `pearson_delta`：预测 Δ 与真实 Δ 的相关性；
- `perturbation_discrimination_score`（简化 PDS）：每个扰动的预测是否更接近自己的真实 Δ，而不是其它扰动；
- `deg_overlap`：top-k 绝对 Δ 的 Jaccard 重叠。

> 这些指标都只是“第一层”。真实评测还需要：DEG 方向、效应量、校准、OOD、不确定性。

## 3. 切分纪律

- L0：按 cell type 分层；
- L1：按 perturbation 切分，测试扰动完全未见；
- L2：按 combination / cell line 切分；
- L4：oracle 完全隔离；
- 任何时候都不允许“按细胞随机切分”来评估扰动泛化。

## 4. 泄漏检查清单

- [ ] 同一 perturbation 是否跨 train/test？
- [ ] 同一 cell line / batch 是否跨 split？
- [ ] 同一 guide RNA 是否跨 split？
- [ ] 基因家族/旁系同源是否造成伪泛化？
- [ ] 第三方模型预训练语料是否包含测试集？
- [ ] HVG/归一化是否只在 train 上拟合？
- [ ] test 是否被用于调参？

## 5. 统计规范

- 至少 3 个 seed；
- 报告 mean ± std；
- 关键指标给 bootstrap 95% CI；
- 不报告“单次最好”；
- 表格注明基线是否调参。

## 6. 报告卡

每次 run 输出：

```text
out/<stage>/
├── report_card.json
└── report.md
```

`report_card.json` 字段：

```json
{
  "stage": "l0",
  "created_at": "...",
  "runtime_sec": 1.23,
  "metrics": {"pca_accuracy": 0.9},
  "config": {},
  "extra": {}
}
```

## 7. 负结果模板

每个 stage 报告必须包含：

1. 问题；
2. 数据/切分/基线；
3. 模型与训练细节；
4. 结果（含基线）；
5. 失败模式：哪些扰动/基因/细胞类型失败？为什么？
6. 下一步。

## 8. 不做什么

- 不在 test 上调参；
- 不只看单一指标；
- 不把“相关性”当“因果”；
- 不把“跨细胞系”当“真正零样本”；
- 不隐藏负结果。
