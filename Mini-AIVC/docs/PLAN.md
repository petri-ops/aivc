# Mini-AIVC 项目计划（复现导向）

> **把已发表的 AIVC 架构缩小到可运行、可理解、可核查的规模。**  
> 面向生信工程师、计算生物学学生，以及想从「跑 pipeline」走向「复现与评测模型」的工程师。  
> 版本：持续更新稿（2026-12-01 修订）  
> 日期：2026-12-01  
> 参考形态：MiniMind（极简、分阶段、可复现、教学优先）  
> 一句话：**不是发明新架构，而是持续复现已发表模型的训练与解析；把架构缩小到一台普通 GPU 能跑，记录每一处偏离，并随进度沉淀对 AIVC 组成的理解。**

---

## 0. 摘要

Mini-AIVC 是一个**持续更新**的复现工程，不是「从 0 发明一个小模型」的一次性交付。

它做四件事：

1. **选论文**：每个 stage 锚定 1–2 篇已发表、有代码/数据的 AIVC 相关论文；
2. **缩规模**：保留论文的核心机制（tokenization、训练目标、关键模块），把宽度、深度、基因数、细胞数、训练步数缩小；
3. **可核查**：为每个复现对象写 `docs/reproductions/<paper>.md`，记录原始架构、缩放方案、fidelity matrix、deviation log、参考指标；
4. **解析沉淀**：每个 stage 不只跑训练，还要解析模型行为（表征、扰动响应、注意力/通路、失败模式），回答「AIVC 由什么组成」；观察写入 stage report，随版本累积。

五级路径：

```
L0 细胞表征      → scGPT-mini / Geneformer-mini
L1 静态扰动      → GEARS-mini / CPA-mini / scGen-mini
L2 跨上下文/组合  → CPA-mini (combos) / CellOT-mini
L3 机制解释      → Geneformer in silico perturbation / scGPT GRN
L4 闭环决策      → Deep Adaptive Design-mini / rBio-mini（可选）
```

**非目标**：不追求 SOTA；不复现论文的完整数据规模；不训练 >10M 参数的大模型；不替代湿实验；不发明没有论文依据的新架构；不做一次性交付——项目按版本持续更新。

---

## 1. 背景：从「发明」到「复现」

### 1.1 为什么之前的方案不对

最初的脚手架里有 `TinyCellTransformer`、`PerturbMLP`、`ContextVAE`、`PriorMaskedModel` 等名字。它们的问题不是「小」，而是：

- **没有论文锚点**：为什么是 2 层而不是 4 层？为什么用 masked MSE 而不是别的目标？没有依据；
- **容易想当然**：小模型一旦偏离论文机制，就很难判断「失败」是因为规模太小，还是因为设计错了；
- **不可核查**：别人无法对照论文，判断你复现得对不对。

### 1.2 正确的定位

> **从 0 复现，不是从 0 发明。**

- **从 0 复现**：自己写代码，不 import 官方库；但架构、tokenization、训练目标、关键超参来自论文；
- **缩小化**：保留机制，缩小规模；每一处缩放都记录在 deviation log；
- **可核查**：每个模型有 citation、官方代码链接、fidelity matrix、参考指标。

### 1.3 缩小化的边界

缩小化不等于随便简化。我们区分四种保真度：

| 标记 | 含义 | 例子 |
|---|---|---|
| **Faithful** | 机制与论文一致 | scGPT 的 value binning + masked expression |
| **Scaled** | 机制一致，尺寸缩小 | 12 层 → 2–4 层；512 → 128–256 维 |
| **Approximated** | 因数据/算力/依赖限制做了近似 | 用 GO 子图代替完整基因图 |
| **Omitted** | 明确不复现 | 论文的完整预训练语料、多组学分支 |

每个复现文档都必须列出这四类，不能只说「我们复现了 X」。

---

## 2. 设计原则

### 原则 1：Paper-anchored

每个 stage 必须绑定至少一篇论文；模型/模块命名直接对应论文（`scGPT-mini`、`GEARS-mini`），不允许出现「没有出处」的架构名。

### 原则 2：Reproduce, not invent

核心代码自己写，但设计来自论文。官方代码只作为**参考实现**阅读，不作为运行时依赖；如果参考了某段实现，在代码注释和复现文档中注明。

### 原则 3：Scale down, keep mechanisms

优先缩小：

- 层数（12 → 2–4）；
- 隐藏维度（512 → 128–256）；
- 基因数（全转录组 → 2,000 HVG）；
- 细胞数（10^7–10^8 → 10^4–10^5）；
- 预训练步数/epochs；
- 图规模（完整 GO → 子图）。

**不轻易删除**：tokenization、训练目标、关键模块（如 GEARS 的 GNN、CPA 的 compositional latent、CellOT 的 OT）。

### 原则 4：Fidelity matrix + deviation log

每个复现文档必须有：

- **fidelity matrix**：Faithful / Scaled / Approximated / Omitted；
- **deviation log**：每一处偏离 + 原因 + 预期影响；
- **reference numbers**：论文报告值 / 我们的目标 / 是否可比。

### 原则 5：Baseline-first

每个 stage 先跑「笨基线」：

- L0：Majority、PCA、HVG；
- L1：mean delta、no-change、additive、linear；
- L2：additive、reference transfer；
- L3：random、attention-only；
- L4：random、uncertainty。

跑不赢基线不是失败，而是最重要的学习点。

### 原则 6：Eval-driven

固定 split、固定指标、固定 seed；报告 mean ± std；负结果保留；禁止 test 调参。

### 原则 7：Engineering-stable

配置、日志、checkpoint、resume、数据校验、单元测试、CI、依赖锁定。核心路径不依赖第三方模型、不依赖网络。

### 原则 8：Teaching-first

README 即教程；每个 stage 有报告；每个复现有「论文 → 代码」映射；解释「为什么这样做、哪里失败了」。

### 原则 9：Continuous & reflective

项目持续更新：每个模型先有复现文档，再实现训练代码，再补解析脚本与报告。状态用 `planned` → `baseline-ready` → `reproducing` → `reproduced` → `analyzed` 标记，README 与 CHANGELOG 同步反映进度。每次 release 都要回答一个问题：这一版让我们对 AIVC 的组成多理解了什么？

---

## 2.5 持续更新机制

Mini-AIVC 按版本持续演进，更新单位是一个「复现对象」，而不是一次大重构：

| 步骤 | 产出 | 位置 |
|---|---|---|
| 1. 选论文并写复现协议 | citation、原始架构、缩放方案、fidelity matrix 草案 | `docs/reproductions/<paper>.md` |
| 2. 实现训练 | `model/<name>_mini.py` + `trainer/train_lX.py` | 代码 |
| 3. 跑通基线与评测 | 指标、报告卡、失败分析 | `out/R-*/report.md` + `reproduce.lock.json` |
| 4. 行为解析 | 表征 / 扰动响应 / 注意力 / 通路 / 失败模式观察 | `AIVC-Notes` 的 `P-*` 实践记录 |
| 5. 发布状态 | 版本号、CHANGELOG、README 状态表 | 仓库根 |

每个 stage 对应一个理解问题：

- **L0**：细胞表征如何形成？哪些基因/结构决定细胞类型？
- **L1**：扰动响应如何编码？未见扰动的泛化来自哪里？
- **L2**：组合扰动与细胞背景如何外推？
- **L3**：模型注意力/表征是否对应已知通路与机制？
- **L4**：如何把预测转成实验设计决策？

随着 stage 推进，这些回答共同构成对 AIVC 组成的认识——这正是项目持续更新的主线。

---

## 3. 与 MiniMind 的对照

| 维度 | MiniMind | Mini-AIVC |
|---|---|---|
| 对象 | 语言模型 | 细胞模型 |
| 核心动作 | 从 0 实现 LLM | 从 0 复现 AIVC 论文 |
| 规模 | 26M–64M 参数 | 1M–10M 参数 |
| 数据 | 文本 jsonl | 单细胞/扰动 h5ad |
| 训练链路 | Pretrain / SFT / LoRA / RLHF | L0–L4 五级 |
| 教学 | README 即教程 | README + reproduction docs + stage reports |
| 评测 | C-Eval / C-MMLU | Cell-Eval / VCC 指标简化版 |
| 关键差异 | 结构可以自定义 | 结构必须对得上论文 |

**要借的**：极简代码、统一结构、单命令运行、完整链路、分阶段 release、README 即教程。

**要区别的**：Mini-AIVC 的「设计自由度」更低——架构不是我们说了算，而是论文说了算；我们只决定「缩小多少、哪些近似、哪些省略」。

---

## 4. 0 → N 学习路径（论文锚点）

这里定义 **N = 5**（L0–L4 五个 stage），v1.0 是整合 capstone。

| 版本 | Stage | 锚点论文 | 复现什么 | 缩小化 |
|---|---|---|---|---|
| v0.0 | 脚手架 | — | 工程骨架、数据、基线、评测 | — |
| v0.1 | **L0 表征** | **scGPT**（Nat Methods 2024）主；**Geneformer**（Nature 2023）辅 | gene token + value binning、masked expression、transformer encoder；rank-value tokenization + BERT MLM | 2–4 层、128–256 维、2k HVG、1–5 万细胞 |
| v0.2 | **L1 静态扰动** | **GEARS**（Nat Biotechnol 2024）主；**CPA**（MSB 2023）、**scGen**（Nat Methods 2019）辅 | GO 图 + GNN + perturbation embedding → delta；compositional VAE | 2 层 GNN、64–128 维、GO 子图、1–2k 基因 |
| v0.3 | **L2 跨上下文/组合** | **CPA**（combos）；**CellOT**（Nat Methods 2023） | compositional latent、条件组合；neural optimal transport | 32 维 latent、2 细胞系、2k 基因 |
| v0.4 | **L3 机制解释** | **Geneformer in silico perturbation**；**scGPT GRN** | attention/embedding-based gene ranking、GRN 推断 | 同 L0 小模型 + 通路验证 |
| v0.5 | **L4 闭环决策** | **Deep Adaptive Design**（ICML 2021）主；**rBio**（CZI 2025）可选 | 序列贝叶斯实验设计；RL + virtual-cell verifier | 小策略网络、5 轮 × 10 扰动、公开 oracle |
| v1.0 | **Capstone** | 全部 | 五级串成端到端教程 | — |

每个 stage 分两段：

- **0 → 1**：忠实的最小复现（能跑、能出数、能对上论文机制）；
- **1 → n**：缩放/消融/对比/失败分析/文档。

---

## 5. 范围与非目标

### 5.1 范围内

- L0–L4 五个 stage 的论文复现；
- 小数据（≤10 万细胞）与小模型（≤10M 参数）；
- CPU/单卡 GPU；
- 数据下载、预处理、切分、基线、评测；
- 复现文档（fidelity matrix + deviation log）；
- 单元测试、smoke test、CI；
- 可选第三方模型对照。

### 5.2 非目标

- 不追求 SOTA；
- 不复现论文的完整预训练规模；
- 不训练 >10M 参数；
- 不做真核全细胞模拟；
- 不做临床验证；
- 不发明没有论文依据的模块；
- 不使用私有/未授权数据；
- 不绑定商业 API。

---

## 6. 复现协议（Reproduction Protocol）

每个复现对象都必须回答以下 8 个问题，写在 `docs/reproductions/<paper>.md`。

### 6.1 论文与代码

- 论文 citation（作者、标题、期刊、年份、DOI）；
- 官方代码/权重链接；
- 许可证；
- 我们参考了哪些文件/函数（只读参考，不 import）。

### 6.2 原始架构

- tokenization / 输入表示；
- encoder / decoder；
- 训练目标；
- 关键模块（GNN、OT、VAE、transformer）；
- 原始超参数（层数、维度、heads、lr、batch size、epochs）；
- 原始数据规模。

### 6.3 缩放方案

- 层数、维度、heads；
- 基因数（HVG）；
- 细胞数；
- 图规模；
- epochs/steps；
- 预计参数量、显存、运行时间。

### 6.4 Fidelity matrix

| 组件 | 论文 | 我们 | 保真度 | 说明 |
|---|---|---|---|---|
| tokenization | value binning | value binning | Faithful | 同机制 |
| encoder | 12 层 / 512 | 4 层 / 256 | Scaled | 缩小 |
| GO graph | 完整 | 子图 | Approximated | 只保留与测试基因相关的边 |
| 多组学分支 | 有 | 无 | Omitted | 数据不足 |

### 6.5 Deviation log

| 偏离 | 原因 | 预期影响 | 是否可接受 |
|---|---|---|---|
| 12 层 → 4 层 | 算力 | 表征能力下降 | 是，教学优先 |
| 33M 细胞 → 2 万 | 下载/算力 | 预训练不足 | 是，改为微调/小规模预训练 |
| 完整 GO → 子图 | 依赖/速度 | 图先验变弱 | 是，需在报告中说明 |

### 6.6 参考指标

- 论文报告值（若有）；
- 我们的目标（不要求持平，要求「可比」或「baseline-relative」）；
- 若不可比，说明原因（数据子集、层数、epochs）。

### 6.7 Sanity checks

- 过拟合一个小 batch（loss 能降到接近 0）；
- shape/gradient 测试；
- 与官方实现的关键模块对照（只读）；
- 消融：去掉关键模块后性能应下降。

### 6.8 报告

- `docs/reproductions/<paper>.md`：复现协议；
- `out/R-*/reproduce.lock.json`：机器证据；
- `AIVC-Notes/content/practice/**/P-*.md`：结果、失败模式、下一步；
- `configs/repro/<paper>.yaml`：原始 vs 缩放的参数对照。

---

## 7. 总体架构与仓库结构

### 7.1 数据流

```
raw data (公共数据源)
   │  download_data.py --verify（SHA256）
   ▼
processed AnnData (.h5ad)
   │  preprocess.py（QC、归一化、HVG）
   ▼
splits (.parquet/.csv)
   │  split.py（按扰动/组合/细胞系）
   ▼
Dataset loader
   │
   ▼
Model（论文复现） → Trainer → Checkpoint → Evaluator → Report Card
   │                                                   │
   └──────────── 可选：官方实现/第三方模型对照 ─────────┘
```

### 7.2 仓库结构

```text
mini-aivc/
├── README.md
├── CHANGELOG.md
├── LICENSE                      # Apache-2.0
├── pyproject.toml
├── requirements.txt
├── Makefile
├── configs/
│   ├── base.yaml
│   ├── l0_representation.yaml
│   ├── l1_perturbation.yaml
│   ├── l2_context.yaml
│   ├── l3_explain.yaml
│   ├── l4_loop.yaml
│   └── repro/                   # 原始 vs 缩放参数对照
│       ├── scgpt.yaml
│       ├── geneformer.yaml
│       ├── gears.yaml
│       ├── cpa.yaml
│       ├── cellot.yaml
│       └── dad.yaml
├── data/
│   ├── manifest.json
│   ├── README.md
│   ├── raw/                     # gitignore
│   ├── processed/               # gitignore
│   └── splits/
├── dataset/
│   ├── download.py
│   ├── preprocess.py
│   ├── splits.py
│   ├── loaders.py
│   ├── tokenizer.py
│   └── synthetic.py
├── model/
│   ├── baselines.py             # Majority / PCA
│   ├── scgpt_mini.py            # L0 主
│   ├── geneformer_mini.py       # L0 辅
│   ├── gears_mini.py            # L1 主
│   ├── cpa_mini.py              # L1/L2
│   ├── scgen_mini.py            # L1 辅
│   ├── cellot_mini.py           # L2
│   ├── rbio_mini.py             # L4 可选
│   └── dad_mini.py              # L4 主
├── trainer/
│   ├── train_l0.py
│   ├── train_l1.py
│   ├── train_l2.py
│   ├── train_l3.py
│   └── train_l4.py
├── eval/
│   ├── baselines.py
│   ├── metrics.py
│   ├── leakage.py
│   └── report_card.py
├── scripts/
│   ├── download_data.py
│   ├── preprocess_data.py
│   ├── run_stage.py
│   └── reproduce.sh
├── docs/
│   ├── PLAN.md
│   ├── DATA.md
│   ├── MODEL.md
│   ├── EVAL.md
│   ├── FAQ.md
│   ├── reproductions/           # 复现协议 + 每篇论文一份
│   │   ├── README.md
│   │   ├── TEMPLATE.md
│   │   ├── scgpt.md
│   │   ├── geneformer.md
│   │   ├── gears.md
│   │   ├── cpa.md
│   │   ├── cellot.md
│   │   ├── dad.md
│   │   └── rbio.md
├── adapters/                    # 可选：第三方模型适配器
├── notebooks/
├── tests/
└── out/R-*/                     # 带 lock 的运行证据，其余 gitignore
```

### 7.3 核心接口

```python
class DatasetProtocol:
    def __len__(self) -> int: ...
    def __getitem__(self, idx: int) -> dict: ...
    @property
    def gene_names(self) -> list[str]: ...

class ModelProtocol:
    def forward(self, batch: dict) -> dict: ...
    def predict(self, batch: dict) -> dict: ...
    def embed(self, batch: dict) -> dict: ...

class BaselineProtocol:
    def fit(self, train: DatasetProtocol) -> None: ...
    def predict(self, batch: dict) -> dict: ...

class EvaluatorProtocol:
    def compute(self, pred: dict, target: dict) -> dict: ...
    def report(self, results: list[dict]) -> str: ...
```

替换数据/模型/评测不需要改 trainer；官方实现/第三方模型只需要实现 `ModelProtocol`。

---

## 8. 数据计划

### 8.1 数据集选择

| 阶段 | 数据集 | 规模 | 用途 | 备注 |
|---|---|---|---|---|
| L0 | PBMC 3k | 约 2,700 细胞 | 细胞类型注释 / 表征 | 10x Genomics；快速跑通 |
| L0 扩展 | Tabula Muris 子集 | 2–5 万细胞 | 多组织、多细胞类型 | 可选 |
| L1–L4 | Norman 2019 CRISPRa | 约 11 万细胞、284 扰动 | 单扰动、组合、通路、oracle | GEO GSE133344；scPerturb 预处理 |
| L2 可选 | SCI-Plex | 约 65 万细胞、3 细胞系 × 188 药物 | 跨细胞系/剂量 | 建议子集 |
| L1 外部验证 | Replogle K562 | 全基因组 CRISPRi | 验证泛化 | 可选 |
| L3 注释 | MSigDB / GO / Norman 靶基因 | — | 解释验证 | 公开 |

### 8.2 数据卡

每个数据集记录：来源、版本、许可、细胞/基因/扰动数、预处理、已知问题、SHA256、引用。

### 8.3 切分策略

| Stage | 切分 | 要点 |
|---|---|---|
| L0 | 按细胞类型分层 | 不让同一细胞/批次泄漏 |
| L1 | 按扰动基因切分 | 测试扰动完全未见 |
| L2 | 按组合/细胞系切分 | 测试组合/背景未见 |
| L3 | 保留已知通路/靶点 | 不把验证注释用于训练 |
| L4 | 留出 oracle | oracle 完全隔离 |

### 8.4 泄漏检查

- 同一扰动是否跨 train/test？
- 同一细胞系/批次是否跨 split？
- 同一 guide RNA 是否跨 split？
- 基因家族/旁系同源是否造成伪泛化？
- 官方/第三方模型的预训练语料是否包含测试集？
- HVG/归一化是否只在 train 上拟合？

### 8.5 小数据策略

- 默认 1–5 万细胞；必要时扩到 10 万；
- 2,000 HVG；
- 缓存预处理结果；
- `--smoke` 用 1,000 细胞；
- 数据不提交 git。

---

## 9. 模型与复现对象

### 9.1 总表

| Stage | 我们的模型 | 锚点论文 | 原始规模（论文） | 我们的规模 | 必须保留的机制 | 状态 |
|---|---|---|---|---|---|---|
| L0 | `ScGPTMini` | scGPT, Nat Methods 2024 | 3,300 万细胞；~5,000 万参数 | 1–5 万细胞；1–3M 参数；2–4 层 | gene token + value binning + masked expression + transformer | v0.1 |
| L0 | `GeneformerMini` | Geneformer, Nature 2023 | 3,000 万细胞；~10M–100M 参数 | 1–5 万细胞；1–3M 参数；2–4 层 | rank-value tokenization + BERT MLM + in silico perturbation | v0.1 |
| L1 | `GearsMini` | GEARS, Nat Biotechnol 2024 | GO 图 + GNN；数千基因 | GO 子图；2 层 GNN；64–128 维；1–2k 基因 | perturbation embedding + graph propagation + delta prediction | v0.2 |
| L1 | `CpaMini` | CPA, MSB 2023 | 组合扰动；多个 embedding | 32 维 latent；小 AE；2k 基因 | basal encoder + perturbation/covariate embeddings + decoder | v0.2 |
| L1 | `ScGenMini` | scGen, Nat Methods 2019 | VAE + latent perturbation | 小 VAE；32 维 latent | latent perturbation vector + decoder | v0.2 可选 |
| L2 | `CpaMini`（combos） | CPA, MSB 2023 | 组合扰动 | 同 L1 | compositional latent + combo embedding | v0.3 |
| L2 | `CellOTMini` | CellOT, Nat Methods 2023 | neural OT | 小 OT map；2k 基因 | optimal transport across contexts | v0.3 |
| L3 | `GeneformerInSilico` | Geneformer, Nature 2023 | in silico perturbation | 同 L0 小模型 | embedding shift / attention ranking | v0.4 |
| L3 | `ScGptGRN` | scGPT, Nat Methods 2024 | GRN inference | 同 L0 小模型 | attention-based gene-gene interaction | v0.4 可选 |
| L4 | `DadMini` | Deep Adaptive Design, ICML 2021 | sequential Bayesian design | 小策略网络；5 轮 × 10 扰动 | amortized sequential design | v0.5 |
| L4 | `RBioMini` | rBio, CZI 2025 | 3B LLM + GRPO | 小策略/小 verifier | RL from virtual-cell feedback | v0.5 可选 |

### 9.2 模型命名规则

- 命名必须对应论文：`ScGPTMini`、`GeneformerMini`、`GearsMini`、`CpaMini`、`CellOTMini`、`DadMini`、`RBioMini`；
- 后缀 `Mini` 表示「缩小复现」，不是「官方模型」；
- 不允许出现没有论文出处的模型名；
- 每个模型文件头部必须有 citation + 复现文档链接。

### 9.3 模型设计约束

- 单模型 ≤10M 参数；默认 1–3M；
- 层数 2–4，hidden 128–256，heads 4–8；
- 先跑通 MLP/AE，再 Transformer/GNN/VAE/OT；
- 不做大规模超参搜索；
- 所有模型支持 `--smoke` 和 CPU（或明确标注仅 GPU）；
- 所有模型能输出 embedding，方便 L3 复用。

### 9.4 官方实现怎么用

- **只读参考**：读官方代码/论文，理解实现细节；
- **不 import**：核心代码自己写，避免版本/依赖绑定；
- **对照测试**：关键模块（tokenization、loss、GNN 聚合）用官方实现做数值对照；
- **注明**：如果参考了某段实现，在代码注释和复现文档中写清楚。

### 9.5 可选：第三方模型适配器

| 模型 | 角色 | 备注 |
|---|---|---|
| scGPT / Geneformer / scFoundation | L0 对比 | 可选 |
| STATE / Tahoe-x1 | L1/L2 对比 | 可选 |
| GEARS / CPA / CellOT | 复现参考 | 论文锚点 |
| rBio | L4 参考 | 可选 |

核心 stage 不依赖任何第三方模型。

---

## 10. 训练与工程稳定性

### 10.1 环境

- Python 3.10–3.12；
- PyTorch 2.x（CPU/CUDA）；
- numpy、pandas、scikit-learn、PyYAML；
- scanpy/anndata（v0.1 起可选）；
- 依赖锁定；CPU-only 路径可用。

### 10.2 配置

- YAML + dataclass schema；
- CLI 覆盖：`--config`、`--seed`、`--device`、`--smoke`、`--dry-run`；
- 记录 config hash、git commit、数据 hash、包版本；
- `configs/repro/<paper>.yaml` 记录原始 vs 缩放参数。

### 10.3 数据稳定性

- `data/manifest.json`：URL、SHA256、大小、许可；
- `download_data.py --verify`：校验失败拒绝训练；
- 训练时**不访问网络**；
- schema 校验：细胞/基因数、NaN、重复；
- 数据卡 + 引用。

### 10.4 训练稳定性

- checkpoint：`last.pt`、`best.pt`、`train_state.json`；
- 原子写入；resume；early stopping；NaN guard；
- 固定 seed；尽量 deterministic；
- 每个 run 保存 `run_metadata.json`。

### 10.5 测试与 CI

- 单元测试 + smoke test；
- CPU-only CI；
- `ruff` lint；
- GitHub Actions：安装 → lint → 单测 → L0 smoke；
- 复现测试：关键模块 shape/数值对照。

### 10.6 版本与发布

- SemVer；CHANGELOG；
- 每个 release 附 model card / data card / reproduction doc；
- 破坏性变更写 migration；
- v1.0 提供完整教程和复现报告。

### 10.7 按需执行与复现

```bash
# 首次准备
pip install -e ".[dev]"
python scripts/download_data.py --dataset synthetic --verify

# 执行某条实践（示例）
python scripts/run_stage.py --stage l0 --smoke

# 复现某条历史实践：run_id 由 P-* 笔记给出
python scripts/reproduce.py <run_id>
```

---

## 11. 评测计划

### 11.1 各 stage 指标

| Stage | 主要指标 | 辅助指标 | 必做基线 |
|---|---|---|---|
| L0 | accuracy / macro-F1 | ARI/NMI、silhouette | Majority、PCA、HVG |
| L1 | MSE/MAE（全体 + DEG）、Pearson Δ | PDS、DES overlap、precision@k | mean delta、no-change、additive、linear、kNN |
| L2 | combo synergy、跨上下文 PDS/DES | 性能下降、校准 | additive、mean、reference transfer |
| L3 | precision@k、AUROC（已知通路） | 解释稳定性 | random、attention-only |
| L4 | hit rate@k、experiments-to-threshold | 校准、regret | random、uncertainty、UCB |

### 11.2 复现指标

- 论文报告值（若可比）；
- 我们的值；
- baseline-relative 提升；
- fidelity 说明：数据/层数/epochs 不同，不能直接比较。

### 11.3 统计规范

- 至少 3 seeds；
- mean ± std；
- bootstrap 95% CI（关键指标）；
- 不报告「单次最好」；
- 训练/验证/测试严格分离。

### 11.4 负结果模板

每个 stage 报告必须包含：

1. 问题；
2. 数据/切分/基线；
3. 模型与训练细节；
4. 结果（含基线）；
5. 失败模式；
6. 下一步。

### 11.5 报告卡

`report_card.json` + `report.md`，字段包括 stage、run_id、data_hash、config_hash、metrics、baselines、runtime、device。

---

## 12. 文档与教学设计

### 12.1 README 结构

参考 MiniMind：

```
# Mini-AIVC
## 项目介绍
## 快速开始
## 数据介绍
## 模型与复现对象
## 实验
## 评估
## 复现
## 扩展
## FAQ
## 更新日志 / Roadmap
```

### 12.2 复现文档

每个 `docs/reproductions/<paper>.md`：

- 论文 citation / DOI / 官方代码；
- 原始架构；
- 缩放方案；
- fidelity matrix；
- deviation log；
- 参考指标；
- 代码映射；
- 复现命令。

### 12.3 Stage 报告

`AIVC-Notes/content/practice/**/P-*.md`（对应 `out/R-*/reproduce.lock.json`）：

- 问题；
- 数据与切分；
- 方法与基线；
- 结果；
- 失败模式；
- 下一步；
- 复现命令。

### 12.4 教学专题

- 为什么 baseline 这么强？
- 什么是 leakage？
- PDS/DES/MAE 各测什么？
- 为什么「零样本」经常是「参考迁移」？
- 如何读一篇 AIVC 论文（五问法）。
- 复现一篇论文时，哪些可以缩、哪些不能缩？

---

## 13. 里程碑与时间表

| 阶段 | 周期（兼职） | 交付物 | 验收标准 |
|---|---|---|---|
| Phase 0 脚手架 | 第 0–1 周 | repo、CI、数据、基线、L0 smoke | ✅ 已完成 |
| v0.1 L0 | 第 2–5 周 | ScGPTMini + GeneformerMini + PBMC 3k | 能跑、有 baseline 对比、有 fidelity matrix |
| v0.2 L1 | 第 6–9 周 | GearsMini + CpaMini + Norman | 按扰动切分、有失败分析 |
| v0.3 L2 | 第 10–12 周 | CPA combos + CellOTMini | 跨组合/上下文、有 reference transfer |
| v0.4 L3 | 第 13–14 周 | GeneformerInSilico | 已知通路恢复高于随机 |
| v0.5 L4 | 第 15–17 周 | DadMini（+ RBioMini 可选） | 主动学习 vs random 有对比 |
| v1.0 | 第 18 周 | 教程、模型动物园、最终报告 | 新用户可复现 |

全职可压缩到 10–12 周。

### Definition of Done

- 代码合并；
- 单元测试 + smoke 通过；
- 一条命令可复现；
- 复现文档 + stage 报告完成；
- fidelity matrix + deviation log 完整；
- README 更新；
- 没有 P0 bug。

---

## 14. 团队与协作（可选）

| 角色 | 负责 |
|---|---|
| Data Lead | 数据下载、预处理、切分、数据卡 |
| Model Lead | L0–L4 模型复现、训练脚本 |
| Eval Lead | 基线、指标、泄漏检查、报告卡 |
| Docs/CI Lead | README、复现文档、测试、CI、release |

协作规范：

- 一个 stage 一个分支；
- PR 必须附复现命令 + 结果；
- review 重点看 fidelity/deviation/泄漏；
- 不合并没有测试的 trainer 改动。

---

## 15. 风险与预案

| 风险 | 影响 | 预案 |
|---|---|---|
| 论文代码/数据不可得 | 无法对照 | 用论文 + 官方代码只读参考；标注 Approximated |
| 完整预训练不可行 | 指标对不上 | 小规模预训练/微调；报告 baseline-relative |
| 复现结果不如论文 | 挫败 | 这是正常结果；写 deviation log + 失败分析 |
| 缩放过度导致机制丢失 | 复现失真 | fidelity matrix 必须标 Omitted；补消融 |
| 依赖漂移 | 环境崩溃 | 锁定版本；CPU 路径；CI |
| 范围蔓延 | 项目失控 | 冻结五级；非目标写进 README |
| 数据许可 | 无法发布 | 只提供下载脚本；不 redistribut |
| 生物可解释性不足 | 解释不可信 | curated pathway；找生物学家 review |

---

## 16. 成功指标

### 教学指标

- 新用户 30 分钟跑通 L0；
- 80% 学习者能解释「为什么 baseline 这么强」；
- 70% 学习者能独立完成一次泄漏检查；
- 至少 1 个「负结果」案例写进教程。

### 复现指标

- 每个复现对象有 fidelity matrix + deviation log；
- 每个 stage 有 baseline 对比；
- 关键模块有 shape/数值对照；
- 不把「缩放复现」宣传成「官方复现」。

### 工程指标

- CI 绿；
- 每个 stage 一条命令可复现；
- 核心路径无网络/无第三方模型依赖；
- 测试覆盖率 ≥60%（核心模块）。

---

## 17. 发布、许可与社区

- 代码：Apache 2.0；
- 文档：CC BY 4.0；
- 数据：遵循原始许可；不 redistribut；
- 模型：model card（参数、数据、训练、评测、限制）；
- 数据：data card；
- 贡献：CONTRIBUTING、CODE_OF_CONDUCT、issue/PR 模板；
- 发布：GitHub release + tag；可选 HF 模型动物园；
- 引用：CITATION.cff；
- 致谢：论文作者、官方代码、MiniMind、Arc/CZI/scPerturb。

---

## 18. 待确认决策（默认建议）

| 决策 | 选项 | 建议 |
|---|---|---|
| L0 主锚点 | scGPT / Geneformer | **scGPT 主，Geneformer 辅** |
| L1 主锚点 | GEARS / CPA / STATE | **GEARS 主，CPA/scGen 辅** |
| L2 锚点 | CPA / CellOT / CellFlow | **CPA（combos）+ CellOT（跨上下文）** |
| L3 锚点 | Geneformer in silico / scGPT GRN | **Geneformer 主** |
| L4 锚点 | DAD / rBio / 贝叶斯优化 | **DAD 主，rBio 可选** |
| 是否读官方代码 | 是 / 否 | **是，只读参考，不 import** |
| 是否复现完整预训练 | 是 / 否 | **否，小规模预训练/微调** |
| 语言 | 中文 / 英文 | **中文优先，英文 later** |
| 时间 | 12 周 / 18 周 | **兼职 18 周；全职 10–12 周** |

---

## 附录 A：论文 → 代码映射

| 论文 | 我们的模块 | 必须保留 | 可以缩 | 状态 |
|---|---|---|---|---|
| scGPT (2024) | `model/scgpt_mini.py` | value binning、masked expression、transformer | 层数、维度、细胞数 | v0.1 |
| Geneformer (2023) | `model/geneformer_mini.py` | rank-value tokenization、BERT MLM | 层数、维度、细胞数 | v0.1 |
| GEARS (2024) | `model/gears_mini.py` | GO 图、GNN、perturbation embedding | 图规模、维度 | v0.2 |
| CPA (2023) | `model/cpa_mini.py` | basal encoder、perturbation embedding、decoder | latent 维度、数据量 | v0.2/v0.3 |
| scGen (2019) | `model/scgen_mini.py` | VAE + latent perturbation | latent 维度、数据量 | v0.2 可选 |
| CellOT (2023) | `model/cellot_mini.py` | neural OT | 网络宽度、数据量 | v0.3 |
| Geneformer in silico (2023) | `model/geneformer_mini.py` | embedding shift / attention | 同 L0 | v0.4 |
| scGPT GRN (2024) | `model/scgpt_mini.py` | attention-based GRN | 同 L0 | v0.4 可选 |
| DAD (2021) | `model/dad_mini.py` | amortized sequential design | 策略网络、轮数 | v0.5 |
| rBio (2025) | `model/rbio_mini.py` | RL + virtual-cell verifier | 模型规模 | v0.5 可选 |

## 附录 B：数据集清单

| 数据集 | 规模 | 用途 | 访问/许可 |
|---|---|---|---|
| PBMC 3k | 约 2,700 细胞 | L0 | 10x Genomics 公开 |
| Tabula Muris | 约 10 万细胞 | L0 扩展 | 公开 |
| Norman 2019 CRISPRa | 约 11 万细胞、284 扰动 | L1–L4 | GEO GSE133344；scPerturb |
| SCI-Plex | 约 65 万细胞 | L2 可选 | 公开 |
| Replogle K562 | 全基因组 CRISPRi | L1 外部验证 | 公开 |
| MSigDB / GO | 通路注释 | L3 | 公开 |

## 附录 C：术语表

| 术语 | 含义 |
|---|---|
| AIVC | AI Virtual Cell，AI 虚拟细胞 |
| scFM | Single-cell Foundation Model |
| Perturb-seq | CRISPR 扰动 + 单细胞 RNA 测序 |
| PDS | Perturbation Discrimination Score |
| DES | Differential Expression Score |
| DEG | Differentially Expressed Gene |
| HVG | Highly Variable Gene |
| OOD | Out-of-Distribution |
| OT | Optimal Transport |
| DAD | Deep Adaptive Design |
| Fidelity matrix | 复现保真度矩阵 |
| Deviation log | 偏离记录 |
| Oracle | 闭环模拟中的真实标签替身 |

---

## 结语

Mini-AIVC 的目标不是「做一个更强的模型」，而是**做一个更可信的复现路径**：

> 让一个普通生信工程师，在一台普通 GPU 上，从 0 复现 scGPT / Geneformer / GEARS / CPA / CellOT 的核心机制；  
> 知道哪些地方忠实、哪些地方缩放、哪些地方省略；  
> 最后能判断一篇 AIVC 论文/产品，到底值不值得信。
