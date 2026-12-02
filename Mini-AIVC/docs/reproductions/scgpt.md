# scGPT — Mini reproduction

> 状态：planned（v0.1）  
> Stage：L0  
> 我们的模型：`ScGPTMini`  
> 复现命令：`python scripts/run_stage.py --stage l0`

## 1. 论文与代码

- **Citation**：Cui, H., Wang, C., Maan, H. et al. *scGPT: toward building a foundation model for single-cell multi-omics using generative AI.* **Nature Methods** 21, 1470–1480 (2024).
- **DOI**：10.1038/s41592-024-02201-0
- **官方代码**：https://github.com/bowang-lab/scGPT
- **许可证**：MIT（以官方仓库为准）
- **只读参考**：`scgpt/model/model.py`、`scgpt/tokenizer`、`scgpt/trainer`（不 import）

## 2. 原始架构

- **输入 / tokenization**：基因 token + 表达值分箱（value binning，约 50 个 bin）；特殊 token 包括 `<cls>`、`<pad>`、`<mask>`。
- **Encoder**：Transformer encoder；whole-human 配置约 12 层、512 维、8 头（以官方代码为准）。
- **训练目标**：masked gene expression modeling（对被 mask 的基因预测其表达 bin/值）。
- **关键模块**：gene embedding、value-bin embedding、masked expression head、cell embedding（CLS/mean pool）。
- **原始数据规模**：约 3,300 万细胞（whole-human）。
- **原始参数量**：约 5,000 万（whole-human 配置）。
- **下游**：细胞类型注释、扰动预测、GRN 推断、多组学整合。

## 3. 我们复现什么

**必须保留：**

- 基因 token + 表达值分箱；
- masked gene expression 训练目标；
- Transformer encoder；
- cell embedding（CLS 或 mean pool）；
- 微调接口（细胞类型分类）。

**可以缩放：**

- 层数、hidden、heads；
- 基因数（HVG）；
- 细胞数；
- 预训练 epochs/steps。

**明确不复现：**

- 3,300 万细胞的全量预训练；
- 多组学分支（ATAC、蛋白）；
- 论文的全部下游任务与超参搜索。

## 4. 缩放方案

| 维度 | 论文 | 我们 | 说明 |
|---|---|---|---|
| 层数 | ~12 | 2–4 | 教学优先 |
| hidden | ~512 | 128–256 | 显存/速度 |
| heads | ~8 | 4–8 | 与 hidden 匹配 |
| 基因数 | 全转录组 | 2,000 HVG | 先用 HVG |
| 细胞数 | 3,300 万 | 1–5 万 | PBMC 3k / 子集 |
| epochs | 大规模预训练 | 10–30 | 小规模 |
| 参数量 | ~50M | 1–3M | ≤10M 约束 |

## 5. Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| gene token | gene id embedding | gene id embedding | **Faithful** | 同机制 |
| value binning | ~50 bins | ~50 bins | **Faithful** | 同机制 |
| encoder | 12 层 Transformer | 2–4 层 Transformer | **Scaled** | 缩小 |
| objective | masked expression | masked expression | **Faithful** | 同目标 |
| cell embedding | CLS | CLS / mean pool | **Faithful** | 同机制 |
| pretraining data | 33M cells | 1–5 万 cells | **Scaled** | 小规模 |
| multi-omics | 有 | 无 | **Omitted** | 数据/范围限制 |

## 6. Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| 12 层 → 2–4 层 | 算力/教学 | 表征能力下降 | 是 |
| 512 → 128–256 维 | 显存/速度 | 容量下降 | 是 |
| 33M → 1–5 万细胞 | 下载/算力 | 预训练不足，改为小规模预训练/微调 | 是，需在报告中说明 |
| 全转录组 → 2k HVG | 速度 | 基因覆盖下降 | 是 |
| 多组学 → 单模态 | 数据/范围 | 不能复现多组学结论 | 是，明确 Omitted |

## 7. 参考指标 / 评测计划

- **论文报告**：细胞类型注释、扰动预测、GRN 等（具体数值以论文为准）。
- **我们的目标**：在 PBMC 3k / 子集上，与 Majority、PCA、HVG 基线比较；不要求达到论文数值。
- **是否可比**：不可直接比较（数据规模/层数/epochs 不同）；报告 baseline-relative 提升。
- **评测数据**：PBMC 3k；可选 Tabula Muris 子集。
- **基线**：Majority、PCA + LogReg、HVG + LogReg。
- **指标**：accuracy、macro-F1、ARI、NMI。

## 8. 论文 → 代码映射

| 论文组件 | 代码位置 | 备注 |
|---|---|---|
| gene/value tokenization | `dataset/tokenizer.py` | `GeneVocab` + `bin_expression` |
| Transformer encoder | `model/scgpt_mini.py` | v0.1 实现 |
| masked expression loss | `model/scgpt_mini.py` | v0.1 实现 |
| cell embedding | `model/scgpt_mini.py` | CLS/mean pool |
| training loop | `trainer/train_l0.py` | 复用 L0 pipeline |

## 9. 状态

- [ ] 代码
- [ ] 单元测试
- [ ] smoke
- [ ] stage report
- [ ] fidelity/deviation 完整
