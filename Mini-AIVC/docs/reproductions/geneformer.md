# Geneformer — Mini reproduction

> 状态：planned（v0.1 L0；v0.4 in silico）  
> Stage：L0 / L3  
> 我们的模型：`GeneformerMini` / `GeneformerInSilico`  
> 复现命令：`python scripts/run_stage.py --stage l0`

## 1. 论文与代码

- **Citation**：Theodoris, C.V., Xiao, L., Chopra, A. et al. *Transfer learning enables predictions in network biology.* **Nature** 618, 616–624 (2023).
- **DOI**：10.1038/s41586-023-06139-9
- **官方代码**：https://github.com/ctheodoris/Geneformer
- **许可证**：MIT（以官方仓库为准）
- **只读参考**：`geneformer/tokenizer`、`geneformer/emb_extractor`、`geneformer/in_silico_perturber`（不 import）

## 2. 原始架构

- **输入 / tokenization**：rank-value encoding——按每个细胞内的表达值排序，基因 token 用其 rank 表示；不是绝对表达值分箱。
- **Encoder**：BERT-style Transformer encoder；V1 约 6 层、512 维（以官方代码为准）。
- **训练目标**：masked gene modeling（BERT MLM）。
- **关键模块**：rank-value tokenizer、gene embedding、cell embedding、in silico perturbation（删除/过表达基因，观察 embedding 位移）。
- **原始数据规模**：约 3,000 万细胞（V1）。
- **下游**：细胞类型注释、网络生物学、in silico perturbation、GRN。

## 3. 我们复现什么

**必须保留：**

- rank-value tokenization；
- BERT-style masked gene modeling；
- cell embedding；
- in silico perturbation（L3）。

**可以缩放：**

- 层数、hidden、heads；
- 基因数；
- 细胞数；
- 预训练 epochs。

**明确不复现：**

- 3,000 万细胞的全量预训练；
- Geneformer-V2 的大规模配置；
- 论文的全部下游任务。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| 层数 | ~6（V1） | 2–4 | 教学优先 |
| hidden | ~512 | 128–256 | 显存/速度 |
| heads | ~16 | 4–8 | 与 hidden 匹配 |
| 基因数 | 全转录组 | 2,000 HVG | 先用 HVG |
| 细胞数 | 3,000 万 | 1–5 万 | PBMC 3k / 子集 |
| epochs | 大规模预训练 | 10–30 | 小规模 |
| 参数量 | ~10M（V1） | 1–3M | ≤10M 约束 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| tokenization | rank-value | rank-value | **Faithful** | 同机制 |
| encoder | BERT-style | BERT-style | **Faithful** | 同结构 |
| objective | MLM | MLM | **Faithful** | 同目标 |
| cell embedding | CLS/mean | CLS/mean | **Faithful** | 同机制 |
| in silico perturbation | embedding shift | embedding shift | **Faithful** | L3 复现 |
| pretraining data | 30M cells | 1–5 万 cells | **Scaled** | 小规模 |
| V2 scale | 更大 | 无 | **Omitted** | 范围限制 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| 6 层 → 2–4 层 | 算力/教学 | 表征能力下降 | 是 |
| 512 → 128–256 维 | 显存/速度 | 容量下降 | 是 |
| 30M → 1–5 万细胞 | 下载/算力 | 预训练不足 | 是，报告说明 |
| 全转录组 → 2k HVG | 速度 | 基因覆盖下降 | 是 |
| V2 不复现 | 范围 | 不能比较 V2 | 是，明确 Omitted |

## 7. 参考指标 / 评测计划

- **论文报告**：细胞类型注释、in silico perturbation 的基因排名等（以论文为准）。
- **我们的目标**：在 PBMC 3k / 子集上，与 Majority、PCA、HVG 基线比较；L3 用已知通路/靶点做 sanity check。
- **是否可比**：不可直接比较（规模不同）；报告 baseline-relative。
- **评测数据**：PBMC 3k；L3 用 Norman 2019 + MSigDB/GO。
- **指标**：accuracy、macro-F1、ARI、NMI；L3 用 precision@k / AUROC。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| rank-value tokenization | `dataset/tokenizer.py` | 需新增 `rank_value_encode` |
| BERT encoder | `model/geneformer_mini.py` | v0.1 实现 |
| MLM loss | `model/geneformer_mini.py` | v0.1 实现 |
| in silico perturbation | `model/geneformer_mini.py` | v0.4 实现 |
| training loop | `trainer/train_l0.py` | 复用 L0 pipeline |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
