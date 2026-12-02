<div align="center">

# Mini-AIVC

**持续更新的 AIVC 模型复现工程：从训练到解析，逐步理解虚拟细胞**  
面向生信工程师、计算生物学学生，以及想从「跑 pipeline」走向「复现、评测与解析模型」的工程师。

[项目计划](docs/PLAN.md) · [复现协议](docs/reproductions/README.md) · [数据说明](docs/DATA.md) · [评测说明](docs/EVAL.md) · [FAQ](docs/FAQ.md) · [模型状态](docs/MODEL.md)

</div>

---

> **当前状态：`v0.0.7` 持续更新的复现工程；L0/L1 基线闭环，已跑通真实扰动数据。**
> L0/L1 最小闭环可在**纯 CPU + 合成数据**上跑通；L1 另在 DatlingerBock2021 真实数据（32 MB、8,200 细胞 × 2,000 基因、40 扰动）上跑通。
> `v0.1` 将接入 PBMC 3k + `ScGPTMini` / `GeneformerMini`；下一步在真实数据上实现 `GearsMini` / `CpaMini`。

---

## 这个项目是什么

AIVC 领域已经有很多模型：Geneformer、scGPT、scFoundation、STATE、Tahoe-x1、X-Cell、GEARS、CPA、CellOT……但「从数据到训练到评测」的完整、可复现、可核查的教程很少。

Mini-AIVC 的定位是：

> **一个持续更新的复现工程**——不是从 0 发明架构，而是从 0 复现已发表模型的**训练与解析**；缩小规模、记录偏离，并随着每个 stage 的推进逐步沉淀对 AIVC 组成的认识。

具体做法：

1. **选论文**：每个 stage 锚定 1–2 篇已发表、有代码/数据的论文；
2. **缩规模**：保留核心机制（tokenization、训练目标、关键模块），缩小层数/维度/基因数/细胞数；
3. **可核查**：每个复现对象有 `docs/reproductions/<paper>.md`，记录 fidelity matrix 和 deviation log；
4. **训练 + 解析**：每个模型既跑通训练，也做行为解析（表征、扰动响应、注意力/通路、失败模式），把观察写进 `AIVC-Notes` 的 `P-*` 实践记录；
5. **持续更新**：按版本推进，CHANGELOG 记录每次改动，状态表实时反映进度。

一句话：

> **用一台普通 GPU，从 0 复现 scGPT / Geneformer / GEARS / CPA / CellOT 的训练与解析，在知道哪些地方忠实、哪些地方缩放、哪些地方省略的同时，逐步理解虚拟细胞由哪些模块组成。**

详细计划见 [docs/PLAN.md](docs/PLAN.md)。

---

## 五级阶梯与论文锚点

```
L0 细胞表征      → scGPT / Geneformer
L1 静态扰动      → GEARS / CPA / scGen
L2 跨上下文/组合  → CPA (combos) / CellOT
L3 机制解释      → Geneformer in silico perturbation / scGPT GRN
L4 闭环决策      → Deep Adaptive Design / rBio（可选）
```

| 阶段 | 核心问题 | 锚点论文 | 我们的模型 | 状态 |
|---|---|---|---|---|
| **L0** | tiny model 能否学到有用的细胞表征？ | scGPT (2024) / Geneformer (2023) | `ScGPTMini` / `GeneformerMini` | 基线已跑通；模型待复现（v0.1） |
| **L1** | 能否预测未见单基因扰动？ | GEARS (2024) / CPA (2023) / scGen (2019) | `GearsMini` / `CpaMini` | 基线已跑通（含真实数据）；模型待复现（v0.2） |
| **L2** | 能否外推到组合扰动 / 新细胞系？ | CPA (2023) / CellOT (2023) | `CpaMini` / `CellOTMini` | v0.3 |
| **L3** | 重要基因是否对应已知通路？ | Geneformer in silico (2023) | `GeneformerInSilico` | v0.4 |
| **L4** | 主动学习能否用更少实验找到高效应扰动？ | Deep Adaptive Design (2021) / rBio (2025) | `DadMini` / `RBioMini` | v0.5 |

---

## 复现对象：原始 vs 缩小

| 模型 | 论文原始规模 | 我们的规模 | 必须保留的机制 |
|---|---|---|---|
| `ScGPTMini` | 3,300 万细胞；~50M 参数；12 层 | 1–5 万细胞；1–3M 参数；2–4 层 | gene token + value binning + masked expression |
| `GeneformerMini` | 3,000 万细胞；~10M 参数（V1） | 1–5 万细胞；1–3M 参数；2–4 层 | rank-value tokenization + BERT MLM |
| `GearsMini` | GO 图 + GNN；5k 基因 | GO 子图；2 层 GNN；1–2k 基因 | GO 图 + GNN + perturbation embedding + delta |
| `CpaMini` | 组合扰动；较大 latent | 32 维 latent；小 AE；2k 基因 | basal encoder + perturbation embedding + decoder |
| `CellOTMini` | neural OT；ICNN | 小 ICNN；2k 基因 | optimal transport across contexts |
| `DadMini` | 序列贝叶斯实验设计 | 5 轮 × 10 扰动；小策略 | amortized sequential design |

> 完整 fidelity matrix / deviation log 见 [docs/reproductions/](docs/reproductions/)。

---

## 按需命令（不是端到端流水线）

Mini-AIVC 不是一个必须从 0 跑到 N 的 pipeline，而是一组可按编号独立执行的实践。**每条实践记录（`P-*`）自带自己的命令，只跑你关心的那一条即可。**

首次准备（一次性，环境或数据缺失时才做）：

```powershell
.\scripts\setup.ps1
.\scripts\data.ps1
```

跑某条实践（示例）：

```powershell
# L0 smoke：纯合成数据，不需要网络
.\.venv\Scripts\python.exe scripts/run_stage.py --stage l0 --smoke

# L1 真实数据：DatlingerBock2021
.\.venv\Scripts\python.exe scripts/run_stage.py --stage l1 --config configs/l1_datlinger2021.yaml
```

每次运行都会写入 `out/R-<stage>-<NNN>-<timestamp>/`，包含 `report_card.json`、冻结配置、环境快照和 `reproduce.lock.json`。复现某条历史运行：

```powershell
.\scripts\reproduce.ps1 -RunId R-L1-001-20261201T121237
```

工程自检（可选）：

```bash
pytest -q
ruff check .
```

---

## 当前版本能做什么

- 生成小型合成单细胞 + 扰动数据（细胞类型、批次、扰动、对照组）
- 按细胞类型分层切分；按扰动切分（control 仅进 train）
- L0 基线：Majority、PCA + Logistic Regression
- L1 基线：no-change、mean delta；未见扰动上的 MSE/MAE、Pearson Δ、简化 PDS、DEG overlap
- 指标：accuracy、macro-F1、ARI、NMI、MSE/MAE、Pearson Δ、简化 PDS、DEG overlap
- 运行锁定：`out/R-*` 下 `report_card.json` + `reproduce.lock.json` + 冻结配置 + 环境快照；`scripts/reproduce.py <run_id>` 一键复现
- 单元测试 + L0/L1 smoke test + GitHub Actions CI
- 数据 manifest、SHA256 校验、下载脚本骨架
- 复现协议 + 7 份论文复现文档（scGPT / Geneformer / GEARS / CPA / CellOT / DAD / rBio）
- 小型真实扰动数据 DatlingerBock2021 端到端跑通：下载/校验/子集/基线/报告

**还不能做：**

- ⏳ 真实 PBMC 3k / Norman 2019 的一键下载与预处理（v0.1 / v0.2）
- ⏳ `ScGPTMini` / `GeneformerMini` / `GearsMini` / `CpaMini` / `CellOTMini` 的正式实现（v0.1–v0.3）
- ⏳ 机制解释与闭环决策（v0.4–v0.5）

---

## 仓库结构

```text
mini-aivc/
├── configs/                 # YAML 配置 + repro/ 原始 vs 缩放参数
├── data/                    # manifest、数据说明；原始/处理后数据不入库
├── dataset/                 # 数据下载、预处理、切分、加载、tokenization
├── model/                   # 论文复现模型（Phase 0 只有基线）
│   ├── baselines.py
│   ├── scgpt_mini.py
│   ├── geneformer_mini.py
│   ├── gears_mini.py
│   ├── cpa_mini.py
│   ├── scgen_mini.py
│   ├── cellot_mini.py
│   ├── dad_mini.py
│   └── rbio_mini.py
├── trainer/                 # 各 stage 训练脚本
├── eval/                    # 基线、指标、泄漏检查、报告卡
├── scripts/                 # download / preprocess / run_stage / reproduce
├── tests/                   # 单元测试 + smoke test
├── docs/                    # 工程文档（PLAN / MODEL / DATA / EVAL / FAQ）
│   └── reproductions/       # 复现协议 + 每篇论文一份
├── adapters/                # 可选：第三方模型适配器
├── notebooks/               # 教学 notebook（后续）
└── out/R-*/                 # 带 lock 的运行证据（其余 gitignore）
```

---

## 设计原则

1. **Paper-anchored**：每个 stage 必须绑定论文；模型命名对应论文。
2. **Reproduce, not invent**：代码自己写，但设计来自论文；官方代码只读参考，不 import。
3. **Scale down, keep mechanisms**：缩小层数/维度/数据，不轻易删除关键机制。
4. **Fidelity matrix + deviation log**：每处偏离都记录。
5. **Baseline-first**：先跑笨基线，再上模型。
6. **Eval-driven**：固定 split、固定指标、固定 seed，负结果也记录。
7. **Engineering-stable**：配置、日志、checkpoint、resume、测试、CI。
8. **Teaching-first**：每个 stage 有报告，解释「为什么」和「失败在哪里」。

---

## 数据与许可

- 代码：[Apache-2.0](LICENSE)
- 文档：CC BY 4.0（除非另有说明）
- 数据：遵循原始数据许可；本仓库**不 redistribut 原始数据**，只提供下载脚本与校验值。
- Phase 0 使用**合成数据**，不涉及任何人类受试者数据。

---

## 参考与致谢

**论文锚点：**

- scGPT：Cui et al., *Nature Methods* 21, 1470–1480 (2024).
- Geneformer：Theodoris et al., *Nature* 618, 616–624 (2023).
- GEARS：Roohani et al., *Nature Biotechnology* 42, 927–936 (2024).
- CPA：Lotfollahi et al., *Molecular Systems Biology* 19, e11517 (2023).
- scGen：Lotfollahi et al., *Nature Methods* 16, 715–721 (2019).
- CellOT：Bunne et al., *Nature Methods* 20, 1759–1768 (2023).
- Deep Adaptive Design：Foster et al., *ICML* 2021, arXiv:2103.02438.
- rBio：Istrate et al., bioRxiv (2025).

**项目形态参考：**

- [MiniMind](https://github.com/jingyaogong/minimind)：极简、分阶段、从 0 实现的教学项目形态。
- [Arc Virtual Cell Atlas](https://arcinstitute.org/tools/virtualcellatlas)、[CZI Virtual Cells Platform](https://virtualcellmodels.cziscience.com)、[scPerturb](https://scperturb.org)：未来真实数据与评测的参考。

---

## 贡献

欢迎 issue / PR。请先读 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [docs/PLAN.md](docs/PLAN.md)。

> 这个项目的第一目标不是「更强」，而是「更可复现、更可核查、更适合教学」。
