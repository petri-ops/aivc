# GEARS — Mini reproduction

> 状态：planned（v0.2）  
> Stage：L1  
> 我们的模型：`GearsMini`  
> 复现命令：`python scripts/run_stage.py --stage l1`

## 1. 论文与代码

- **Citation**：Roohani, Y., Huang, K., Leskovec, J. *Predicting transcriptional outcomes of novel multigene perturbations with GEARS.* **Nature Biotechnology** 42, 927–936 (2024).
- **DOI**：10.1038/s41587-023-01905-6
- **官方代码**：https://github.com/snap-stanford/GEARS
- **许可证**：MIT（以官方仓库为准）
- **只读参考**：`gears/gears.py`、`gears/model.py`、`gears/pertdata.py`（不 import）

## 2. 原始架构

- **输入 / tokenization**：基因表达 + 扰动基因列表；基因节点特征 + GO 图/基因共表达图。
- **Encoder**：GNN（GraphSAGE 风格）在基因图上传播；扰动基因 embedding 通过图传播影响邻居。
- **预测头**：MLP 预测扰动后的表达/delta；支持单基因和多基因组合。
- **训练目标**：预测扰动后表达（通常为 MSE）。
- **关键模块**：GO 图先验、GNN 消息传递、perturbation embedding、组合泛化。
- **原始数据**：Norman 2019 CRISPRa（约 11 万细胞、284 扰动）。
- **原始规模**：约 5,000 HVG；GO 图数千节点。

## 3. 我们复现什么

**必须保留：**

- GO/基因图先验；
- GNN 消息传递；
- perturbation embedding；
- delta 预测；
- 组合扰动泛化设定。

**可以缩放：**

- 基因数（1–2k）；
- GO 子图规模；
- GNN 层数/维度；
- 数据子集。

**明确不复现：**

- 完整 GO 图；
- 论文的全部超参搜索；
- 所有组合设定。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| 基因数 | ~5,000 | 1,000–2,000 | HVG |
| GO 图 | 完整 | 子图 | 只保留与测试基因相关的边 |
| GNN 层数 | 2–3 | 2 | 教学优先 |
| hidden | 较大 | 64–128 | 显存/速度 |
| 数据 | Norman 全量 | 子集 | 50–100 扰动 |
| 参数量 | 较小 | <1M | ≤10M 约束 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| GO graph | 完整 | 子图 | **Approximated** | 图先验变弱 |
| GNN | GraphSAGE 风格 | 2 层 GNN | **Faithful/Scaled** | 同机制，缩小 |
| perturbation embedding | 有 | 有 | **Faithful** | 同机制 |
| delta prediction | 有 | 有 | **Faithful** | 同目标 |
| combo generalization | 有 | 有 | **Faithful** | 同设定 |
| full data | Norman 全量 | 子集 | **Scaled** | 规模缩小 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| 完整 GO → 子图 | 依赖/速度 | 图先验变弱 | 是，报告说明 |
| 5k → 1–2k 基因 | 速度 | 覆盖下降 | 是 |
| 全量 → 子集 | 算力 | 训练信号减少 | 是 |
| 超参搜索 → 固定 | 教学 | 可能非最优 | 是 |

## 7. 参考指标 / 评测计划

- **论文报告**：Norman 数据上的 MSE/Pearson、组合泛化（以论文为准）。
- **我们的目标**：与 mean delta、no-change、additive、linear、kNN 基线比较；不要求达到论文数值。
- **是否可比**：不可直接比较（基因数/图规模/数据子集不同）；报告 baseline-relative。
- **评测数据**：Norman 2019 子集；按扰动切分。
- **指标**：MSE/MAE（全体 + DEG）、Pearson Δ、简化 PDS、DES overlap。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| GO 图构建 | `dataset/`（待新增） | 需下载 GO/基因共表达 |
| GNN | `model/gears_mini.py` | v0.2 实现 |
| perturbation embedding | `model/gears_mini.py` | v0.2 实现 |
| delta head | `model/gears_mini.py` | v0.2 实现 |
| training loop | `trainer/train_l1.py` | v0.2 实现 |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
