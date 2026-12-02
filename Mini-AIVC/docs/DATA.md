# 数据说明

> 对应计划：[PLAN.md](PLAN.md) 第 7 节。  
> 原则：**训练不下载数据；下载先校验；原始数据不入库。**

## 1. 数据分层

Mini-AIVC 使用两类数据：

| 类型 | 例子 | 用途 | 特点 |
|---|---|---|---|
| **观测数据** | PBMC 3k、Tabula Muris、CELLxGENE | 细胞表征、注释、聚类 | 无干预，不能直接做因果/扰动预测 |
| **干预数据** | Norman 2019、Replogle、Tahoe-100M | 扰动响应预测 | 有 intervention，适合 L1–L4 |

Phase 0 只使用**合成数据**，它同时包含“细胞类型 + 批次 + 扰动 + 对照”，用于跑通工程链路。

## 2. Phase 0：合成数据

生成器：`dataset/synthetic.py::make_synthetic_data`

数据包含：

- `n_cells × n_genes` 的表达矩阵（Poisson 采样）；
- 细胞类型特异基线；
- 批次效应；
- 稀疏、细胞类型缩放的扰动效应；
- 对照组（`perturbation == "control"`）。

生成命令：

```bash
python scripts/download_data.py --dataset synthetic --verify
```

输出：

```text
data/processed/
├── synthetic.npz
├── synthetic.npz.sha256
├── synthetic_obs.csv
├── synthetic_var.csv
├── synthetic_truth.npz
└── synthetic_meta.json
```

> 合成数据只用于测试/教学，不代表任何真实生物学。

## 3. 计划接入的真实数据

### L0：PBMC 3k

- 来源：10x Genomics；
- 规模：约 2,700 个 PBMC；
- 用途：细胞类型注释 / 表征；
- 接入版本：v0.1；
- 注意：需确认上游许可，不 redistribut 原始数据。

### L1–L4：Norman 2019 CRISPRa

- 来源：GEO GSE133344；
- 预处理版本：scPerturb（推荐）；
- 规模：约 11 万 K562 细胞、284 个扰动（含组合）；
- 用途：单扰动、组合、通路、主动学习 oracle；
- 接入版本：v0.2；
- 注意：按扰动切分；检查 guide/gene 重叠；确认许可。

已实现：`dataset/norman.py` 可从本地 h5ad 构建确定性子集（默认 ≤2 万细胞、≤2000 基因、≤100 扰动）。`scripts/download_data.py --dataset norman --prepare` 会下载、校验并生成 `data/processed/norman/`。若网络下载过慢，可把已下载的 `NormanWeissman2019_filtered.h5ad` 放到 `data/raw/` 后重跑带 `--prepare` 的命令（脚本会先校验 MD5）。

**Mini 项目推荐**：Norman 原文件约 700 MB，下载成本高。同属 scPerturb v1.1 的 `DatlingerBock2021.h5ad` 仅 32 MB，已下载并预处理到 `data/processed/datlinger2021/`（8,200 细胞 × 2,000 基因、40 扰动），L1 基线已在该真实数据上跑通。用 `scripts/download_data.py --dataset datlinger2021 --prepare` 可复现。

### 可选：SCI-Plex

- 3 个细胞系 × 188 个药物；
- 用途：L2 跨细胞系/剂量；
- 接入版本：v0.3 可选。

### 可选：Replogle K562

- 全基因组 CRISPRi；
- 用途：L1 外部验证；
- 接入版本：v0.2 可选。

## 4. 切分规则

| Stage | 切分方式 | 防止的泄漏 |
|---|---|---|
| L0 | 按 cell_type 分层 | 同一细胞/批次泄漏 |
| L1 | 按 perturbation 切分 | 同一扰动泄漏 |
| L2 | 按 combination / cell line 切分 | 同一组合/背景泄漏 |
| L3 | 保留已知通路/靶点作验证 | 注释泄漏 |
| L4 | 留出 oracle 扰动 | 闭环作弊 |

## 5. 数据卡字段

每个数据集必须记录：

- 名称、版本、来源 URL；
- 许可；
- 细胞数、基因数、扰动数、批次；
- 预处理步骤；
- 已知问题；
- SHA256；
- 引用。

## 6. 数据纪律

- 不提交 `data/raw/`、`data/processed/`、`*.h5ad`、`*.npz`；
- 不提交模型权重；
- 新数据集必须更新 `data/manifest.json` 与本文件；
- 许可不明确的数据默认不用；
- 人类数据必须遵守知情同意与本地法规。
