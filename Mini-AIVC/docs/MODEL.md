# 模型与复现对象

> 对应计划：[PLAN.md](PLAN.md) 第 9 节。  
> 原则：**模型命名必须对应论文；缩小可以，发明不行。**  
> 项目持续更新：每个模型既要复现训练，也要做行为解析，逐步回答「AIVC 由什么组成」。

## 1. 总表

| Stage | 我们的模型 | 锚点论文 | 原始规模 | 我们的规模 | 必须保留的机制 | 状态 |
|---|---|---|---|---|---|---|
| L0 | `ScGPTMini` | scGPT, Nat Methods 2024 | 3,300 万细胞；~50M 参数 | 1–5 万细胞；1–3M 参数；2–4 层 | gene token + value binning + masked expression + transformer | v0.1 |
| L0 | `GeneformerMini` | Geneformer, Nature 2023 | 3,000 万细胞；~10M 参数（V1） | 1–5 万细胞；1–3M 参数；2–4 层 | rank-value tokenization + BERT MLM | v0.1 |
| L1 | `GearsMini` | GEARS, Nat Biotechnol 2024 | GO 图 + GNN；5k 基因 | GO 子图；2 层 GNN；1–2k 基因 | perturbation embedding + graph propagation + delta prediction | v0.2 |
| L1 | `CpaMini` | CPA, MSB 2023 | 组合扰动；较大 latent | 32 维 latent；小 AE；2k 基因 | basal encoder + perturbation embedding + decoder | v0.2 |
| L1 | `ScGenMini` | scGen, Nat Methods 2019 | VAE + latent perturbation | 小 VAE；32 维 latent | latent perturbation vector + decoder | v0.2 可选 |
| L2 | `CpaMini`（combos） | CPA, MSB 2023 | 组合扰动 | 同 L1 | compositional latent + combo embedding | v0.3 |
| L2 | `CellOTMini` | CellOT, Nat Methods 2023 | neural OT | 小 ICNN；2k 基因 | optimal transport across contexts | v0.3 |
| L3 | `GeneformerInSilico` | Geneformer, Nature 2023 | in silico perturbation | 同 L0 小模型 | embedding shift / attention ranking | v0.4 |
| L3 | `ScGptGRN` | scGPT, Nat Methods 2024 | GRN inference | 同 L0 小模型 | attention-based gene-gene interaction | v0.4 可选 |
| L4 | `DadMini` | Deep Adaptive Design, ICML 2021 | sequential Bayesian design | 小策略网络；5 轮 × 10 扰动 | amortized sequential design | v0.5 |
| L4 | `RBioMini` | rBio, CZI 2025 | 3B LLM + GRPO | 小策略/小 verifier | RL from virtual-cell feedback | v0.5 可选 |

## 1.5 训练与解析状态

状态含义：`planned` → `baseline-ready` → `reproducing` → `reproduced` → `analyzed`。

| 阶段 | 当前状态 | 已跑通的基线 | 下一步解析重点 |
|---|---|---|---|
| L0 | baseline-ready | Majority、PCA + Logistic Regression（合成数据） | PCA 嵌入结构、细胞类型分离度、失败细胞类型 |
| L1 | baseline-ready | no-change、mean delta（合成数据 + DatlingerBock2021 真实数据） | 哪些扰动被学到、DEG 方向、跨扰动混淆 |
| L2–L4 | planned | — | 待对应 stage 启动后定义 |

> 基线不是只用来「被超越」的靶子，也是解析对象：先理解简单方法的行为，才能判断模型到底多学到了什么。

## 2. 命名规则

- 名字对应论文：`ScGPTMini`、`GeneformerMini`、`GearsMini`、`CpaMini`、`CellOTMini`、`DadMini`、`RBioMini`；
- 后缀 `Mini` 表示「缩小复现」，不是官方模型；
- 不允许没有论文出处的模型名；
- 每个模型文件头部必须有 citation + 复现文档链接。

## 3. 四类保真度

| 标记 | 含义 |
|---|---|
| **Faithful** | 机制与论文一致 |
| **Scaled** | 机制一致，尺寸缩小 |
| **Approximated** | 因数据/依赖/算力做近似 |
| **Omitted** | 明确不复现 |

每个模型都要在 `docs/reproductions/<paper>.md` 里给出 fidelity matrix + deviation log。

## 4. 官方实现怎么用

- **只读参考**：读论文/官方代码，理解实现；
- **不 import**：核心代码自己写；
- **数值对照**：关键模块用官方实现做小规模对照；
- **注明**：参考了哪段实现，写在代码注释和复现文档里。

## 5. 基线

每个复现都必须先跑：

- L0：Majority、PCA、HVG；
- L1：mean delta、no-change、additive、linear、kNN；
- L2：additive、mean、reference transfer；
- L3：random、attention-only；
- L4：random、uncertainty、UCB。

跑不赢基线不是失败，是重要的学习点。

## 6. 复现文档索引

- [scGPT](reproductions/scgpt.md)
- [Geneformer](reproductions/geneformer.md)
- [GEARS](reproductions/gears.md)
- [CPA](reproductions/cpa.md)
- [CellOT](reproductions/cellot.md)
- [DAD](reproductions/dad.md)
- [rBio](reproductions/rbio.md)

## 7. 参数预算

- 单模型 ≤10M 参数；
- 默认 1–3M；
- 层数 2–4，hidden 128–256，heads 4–8；
- 优先 MLP/AE，再 Transformer/GNN/VAE/OT；
- 不做大规模超参搜索。

## 8. 理解沉淀：每个 stage 回答什么

模型复现的最终目的不是跑出指标，而是逐步拼出 AIVC 的组成图：

| Stage | 理解问题 | 解析产出 |
|---|---|---|
| L0 | 细胞表征由什么决定？ | 嵌入空间结构、细胞类型分离度、token/attention 与基因的关系 |
| L1 | 扰动响应如何编码？ | delta 分布、DEG 方向、未见扰动的泛化来源与失败模式 |
| L2 | 组合与上下文如何外推？ | 组合效应、细胞系特异响应、reference transfer 的边界 |
| L3 | 模型是否学到机制？ | 注意力/嵌入与已知通路的一致性、反事实稳定性 |
| L4 | 预测如何变成决策？ | 主动设计的收益、校准、regret |

每条 `P-*` 实践记录必须包含「解析」段；这些段落累积起来，就是项目对 AIVC 组成的持续理解。
