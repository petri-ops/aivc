# 复现协议（Reproduction Protocol）

> 这里记录「我们复现了哪篇论文、复现到什么程度、哪些地方缩小/近似/省略」。
> 目标不是宣称「官方复现」，而是让读者能对照论文判断：**哪些是 Faithful，哪些是 Scaled，哪些是 Approximated，哪些是 Omitted。**

## 1. 为什么需要这个目录

AIVC 领域模型很多，但「缩小复现」最容易出现两个问题：

1. **只借名字，不借机制**：叫 scGPT-mini，但 tokenization/目标/结构已经变了；
2. **只报结果，不报偏离**：读者不知道哪些差异是规模造成的，哪些是设计造成的。

这个目录用固定模板解决这两个问题：每篇论文一份文档，必须有 **fidelity matrix** 和 **deviation log**。

## 2. 复现对象

| Stage | 我们的模型 | 论文 | 文档 | 状态 |
|---|---|---|---|---|
| L0 | `ScGPTMini` | scGPT, Nat Methods 2024 | [scgpt.md](scgpt.md) | v0.1 |
| L0 | `GeneformerMini` | Geneformer, Nature 2023 | [geneformer.md](geneformer.md) | v0.1 |
| L1 | `GearsMini` | GEARS, Nat Biotechnol 2024 | [gears.md](gears.md) | v0.2 |
| L1/L2 | `CpaMini` | CPA, MSB 2023 | [cpa.md](cpa.md) | v0.2/v0.3 |
| L2 | `CellOTMini` | CellOT, Nat Methods 2023 | [cellot.md](cellot.md) | v0.3 |
| L4 | `DadMini` | Deep Adaptive Design, ICML 2021 | [dad.md](dad.md) | v0.5 |
| L4 可选 | `RBioMini` | rBio, CZI 2025 | [rbio.md](rbio.md) | v0.5 可选 |

## 3. 四个保真度标记

| 标记 | 含义 | 要求 |
|---|---|---|
| **Faithful** | 机制与论文一致 | 代码里能指出对应公式/模块 |
| **Scaled** | 机制一致，尺寸缩小 | 记录原始值/我们的值 |
| **Approximated** | 因数据/依赖/算力做近似 | 说明近似方式和预期影响 |
| **Omitted** | 明确不复现 | 说明为什么、影响是什么 |

## 4. 每份文档必须包含

1. 论文 citation / DOI / 官方代码；
2. 原始架构（tokenization、encoder/decoder、目标、关键模块、超参、数据规模）；
3. 我们复现什么；
4. 缩放方案（层数、维度、基因数、细胞数、epochs）；
5. fidelity matrix；
6. deviation log；
7. 参考指标 / 评测计划；
8. 论文 → 代码映射；
9. 状态与复现命令。

## 5. 官方代码怎么用

- **只读参考**：读论文 + 官方代码，理解实现细节；
- **不 import**：核心代码自己写；
- **数值对照**：关键模块（tokenization、loss、GNN 聚合、OT  solver）用官方实现做小规模对照；
- **注明**：如果参考了某段实现，在代码注释和本文档中写清楚。

## 6. 语言纪律

- 不说「我们复现了 X」而不加限定；说「我们复现了 X 的核心机制，规模缩小为 Y」；
- 不把「在子集上跑通」说成「达到论文指标」；
- 不隐藏负结果；
- 不把 `Mini` 版本说成官方模型。

## 7. 模板

新增复现对象时，复制 [TEMPLATE.md](TEMPLATE.md)。
