# rBio — Mini reproduction (optional)

> 状态：optional（v0.5）  
> Stage：L4  
> 我们的模型：`RBioMini`  
> 复现命令：`python scripts/run_stage.py --stage l4`

## 1. 论文与代码

- **Citation**：Istrate, A.-M. et al. *rBio: ...* bioRxiv (2025).
- **DOI**：10.1101/2025.08.18.670981
- **官方代码**：https://github.com/czi-ai/rbio
- **许可证**：以官方仓库为准
- **只读参考**：`rbio/` 训练脚本、RLEMF/RLPK 实现（不 import）

## 2. 原始架构

- **底座**：Qwen2.5-3B。
- **训练**：GRPO + “soft supervision”。
- **核心**：用虚拟细胞模型（如 TranscriptFormer）作为 soft verifier，给出与生物现实对齐程度的概率奖励。
- **两种验证机制**：RLEMF（RL from Experimental Model Feedback）、RLPK（RL from Prior Knowledge）。
- **任务**：PerturbQA 基因扰动问答/预测。

## 3. 我们复现什么

**必须保留：**

- RL + soft verifier 的核心思想；
- 用虚拟细胞模型作为奖励信号；
- 与无 verifier / 硬标签基线对比。

**可以缩放：**

- policy/LLM 规模（不复现 3B）；
- 训练步数；
- 任务范围（只做小规模扰动预测）。

**明确不复现：**

- 3B LLM 全量训练；
- 论文的全部 benchmark；
- 复杂的 RL 基础设施。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| 底座 | Qwen2.5-3B | 小型 policy/MLP | 缩小 |
| RL | GRPO | 简化 GRPO/REINFORCE | 教学优先 |
| verifier | 虚拟细胞模型 | 小型 proxy verifier | 缩小 |
| 任务 | PerturbQA | 小规模扰动子集 | 算力 |
| 训练步数 | 多 | 少 | 教学优先 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| RL + soft verifier | 有 | 有 | **Faithful** | 同思想 |
| GRPO | 有 | 简化版 | **Approximated** | 缩小 |
| LLM 底座 | Qwen2.5-3B | 小型 policy | **Scaled** | 缩小 |
| 虚拟细胞 verifier | TranscriptFormer | 小型 proxy | **Approximated** | 缩小 |
| benchmark | PerturbQA | 子集 | **Scaled** | 缩小 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| 3B → 小型 policy | 算力 | 推理/泛化下降 | 是 |
| GRPO 简化 | 复杂度 | 训练稳定性下降 | 是，报告说明 |
| verifier 缩小 | 算力 | 奖励信号变弱 | 是 |
| 任务子集 | 算力 | 不能直接比较论文 | 是 |

## 7. 参考指标 / 评测计划

- **论文报告**：PerturbQA SOTA、OOD 泛化（以论文为准）。
- **我们的目标**：与无 verifier、硬标签、random 基线比较；不要求达到论文数值。
- **是否可比**：不可直接比较（底座/规模不同）；报告 baseline-relative。
- **评测数据**：小规模扰动子集。
- **指标**：F1、PDS、OOD 泛化。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| soft verifier | `model/rbio_mini.py` | v0.5 可选 |
| RL loop | `model/rbio_mini.py` | v0.5 可选 |
| verifier proxy | `model/`（复用 L1/L2 模型） | 可选 |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
