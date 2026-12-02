# CellOT — Mini reproduction

> 状态：planned（v0.3）  
> Stage：L2  
> 我们的模型：`CellOTMini`  
> 复现命令：`python scripts/run_stage.py --stage l2`

## 1. 论文与代码

- **Citation**：Bunne, C., Stark, S.G., Gut, G. et al. *Learning single-cell perturbation responses using neural optimal transport.* **Nature Methods** 20, 1759–1768 (2023).
- **DOI**：10.1038/s41592-023-01969-x
- **官方代码**：https://github.com/bunne-lab/cellot
- **许可证**：MIT（以官方仓库为准）
- **只读参考**：`cellot/models/icnn.py`、`cellot/models/cellot.py`、`cellot/trainer.py`（不 import）

## 2. 原始架构

- **输入 / tokenization**：源分布（control）与目标分布（perturbed）的表达矩阵。
- **核心**：neural optimal transport；用输入凸神经网络（ICNN）参数化 OT 映射。
- **训练目标**：OT 损失（Wasserstein 距离）+ 映射正则。
- **关键模块**：ICNN、OT map、分布匹配、cell-type-specific 映射。
- **原始数据**：scRNA-seq / 高内涵成像扰动数据（以论文为准）。

## 3. 我们复现什么

**必须保留：**

- neural OT 的核心思想；
- ICNN 或等价的凸映射；
- 从 control 分布到 perturbed 分布的学习；
- 跨上下文/细胞类型的映射设定。

**可以缩放：**

- 网络宽度/深度；
- 基因数；
- 细胞数；
- OT 迭代步数。

**明确不复现：**

- 论文的全部数据集与成像模态；
- 大规模超参搜索；
- 所有正则项。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| 映射网络 | ICNN | 小型 ICNN | 缩小 |
| 基因数 | 全转录组 | 2,000 HVG | 速度 |
| 细胞数 | 大规模 | 1–5 万 | 算力 |
| OT 步数 | 较多 | 较少 | 教学优先 |
| 参数量 | 较小 | <1M | ≤10M 约束 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| neural OT | 有 | 有 | **Faithful** | 同机制 |
| ICNN | 有 | 小型 ICNN | **Scaled** | 缩小 |
| distribution mapping | 有 | 有 | **Faithful** | 同目标 |
| 成像模态 | 有 | 无 | **Omitted** | 范围限制 |
| 数据规模 | 大 | 子集 | **Scaled** | 缩小 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| ICNN 缩小 | 算力 | 映射能力下降 | 是 |
| 全转录组 → 2k HVG | 速度 | 覆盖下降 | 是 |
| 成像模态省略 | 范围 | 不能复现成像结论 | 是，明确 Omitted |
| OT 步数减少 | 教学 | 收敛可能不足 | 是，报告说明 |

## 7. 参考指标 / 评测计划

- **论文报告**：OT 距离、分布匹配、跨上下文预测（以论文为准）。
- **我们的目标**：与 mean、additive、reference transfer 基线比较；不要求达到论文数值。
- **是否可比**：不可直接比较（数据/维度不同）；报告 baseline-relative。
- **评测数据**：Norman/SCI-Plex 子集；跨细胞系设定。
- **指标**：分布距离、MSE/MAE、Pearson Δ、PDS/DES。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| ICNN | `model/cellot_mini.py` | v0.3 实现 |
| OT loss | `model/cellot_mini.py` | v0.3 实现 |
| distribution mapping | `model/cellot_mini.py` | v0.3 实现 |
| training loop | `trainer/train_l2.py` | v0.3 实现 |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
