# CPA — Mini reproduction

> 状态：planned（v0.2 L1；v0.3 combos）  
> Stage：L1 / L2  
> 我们的模型：`CpaMini`  
> 复现命令：`python scripts/run_stage.py --stage l1` / `--stage l2`

## 1. 论文与代码

- **Citation**：Lotfollahi, M., Klimovskaia Susmelj, A., De Donno, C. et al. *Predicting cellular responses to complex perturbations in high-throughput screens.* **Molecular Systems Biology** 19, e11517 (2023).
- **DOI**：10.15252/msb.202211517
- **官方代码**：https://github.com/theislab/cpa
- **许可证**：MIT（以官方仓库为准）
- **只读参考**：`cpa/models/cpa.py`、`cpa/training`（不 import）

## 2. 原始架构

- **输入 / tokenization**：基础表达（basal expression）+ 扰动 embedding（药物/基因/协变量）。
- **Encoder**：基础表达 encoder → latent。
- **Decoder**：latent + perturbation embeddings → 重建表达。
- **训练目标**：重建损失 + 扰动分类/对抗性 disentanglement（以论文/代码为准）。
- **组合机制**：组合扰动的 embedding 可加/组合，支持未见组合。
- **关键模块**：basal encoder、perturbation embedding、compositional latent、decoder。
- **原始数据**：SCI-Plex 等高通量筛选数据。

## 3. 我们复现什么

**必须保留：**

- basal encoder；
- perturbation/covariate embedding；
- compositional latent（组合 = embedding 组合）；
- decoder；
- 组合泛化设定。

**可以缩放：**

- latent 维度；
- encoder/decoder 层数；
- 基因数；
- 数据量。

**明确不复现：**

- 论文的全部数据集；
- 所有对抗性/正则项（按需保留）；
- 大规模超参搜索。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| latent | 较大 | 32 | 教学优先 |
| encoder/decoder | 多层 | 2–3 层 MLP | 缩小 |
| 基因数 | 全转录组 | 2,000 HVG | 速度 |
| 数据 | SCI-Plex 等 | Norman/SCI-Plex 子集 | 算力 |
| 参数量 | 较小 | <1M | ≤10M 约束 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| basal encoder | 有 | 有 | **Faithful** | 同机制 |
| perturbation embedding | 有 | 有 | **Faithful** | 同机制 |
| compositional latent | 有 | 有 | **Faithful** | 同机制 |
| decoder | 有 | 有 | **Faithful** | 同机制 |
| 对抗性 disentanglement | 有 | 可选/简化 | **Approximated** | 视实现 |
| 数据规模 | 大 | 子集 | **Scaled** | 缩小 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| latent 缩小 | 算力 | 容量下降 | 是 |
| 全转录组 → 2k HVG | 速度 | 覆盖下降 | 是 |
| 对抗项简化 | 复杂度 | disentanglement 变弱 | 是，报告说明 |
| 数据子集 | 算力 | 训练信号减少 | 是 |

## 7. 参考指标 / 评测计划

- **论文报告**：组合扰动预测、重建、disentanglement（以论文为准）。
- **我们的目标**：与 additive、mean、reference transfer 基线比较；不要求达到论文数值。
- **是否可比**：不可直接比较（数据/维度不同）；报告 baseline-relative。
- **评测数据**：Norman combos；可选 SCI-Plex 子集。
- **指标**：MSE/MAE、Pearson Δ、combo synergy、PDS/DES。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| basal encoder | `model/cpa_mini.py` | v0.2 实现 |
| perturbation embedding | `model/cpa_mini.py` | v0.2 实现 |
| compositional latent | `model/cpa_mini.py` | v0.2/v0.3 |
| decoder | `model/cpa_mini.py` | v0.2 实现 |
| training loop | `trainer/train_l1.py` / `train_l2.py` | v0.2/v0.3 |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
