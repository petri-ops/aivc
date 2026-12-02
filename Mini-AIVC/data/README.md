# 数据目录

本目录只存放**数据说明书、manifest 和小型切分文件**。原始数据与处理后的大文件不入库。

## 目录约定

```text
data/
├── manifest.json      # 数据集清单：来源、版本、许可、校验值
├── README.md          # 本文件
├── raw/               # 原始下载文件（gitignore）
├── processed/         # 预处理后的文件（gitignore）
└── splits/            # 固定切分文件（可提交，便于复现）
```

## Phase 0：合成数据

Phase 0 使用 `dataset.synthetic.make_synthetic_data` 生成的合成数据，目的是：

- 不依赖网络；
- 不涉及人类数据；
- CI 可以在几分钟内跑完；
- 让数据格式、切分、评测先跑通。

生成命令：

```bash
python scripts/download_data.py --dataset synthetic
```

生成文件：

- `data/processed/synthetic.npz`：表达矩阵 + 元数据；
- `data/processed/synthetic_obs.csv`：细胞级元数据；
- `data/processed/synthetic_var.csv`：基因级元数据；
- `data/processed/synthetic_truth.npz`：合成扰动的 ground truth；
- `data/processed/synthetic.npz.sha256`：校验值。

## 计划接入的真实数据

| 数据集 | 阶段 | 用途 | 状态 |
|---|---|---|---|
| PBMC 3k | L0 | 细胞类型注释 / 表征 | v0.1 计划 |
| Norman 2019 CRISPRa | L1–L4 | 单扰动、组合、通路、oracle | v0.2 计划 |
| SCI-Plex | L2 | 跨细胞系 / 剂量 | 可选 |
| Replogle K562 | L1 | 外部验证 | 可选 |

## 数据纪律

- 不提交原始数据、处理后的大文件、模型权重；
- 新数据集必须更新 `manifest.json` 和本文件；
- 必须记录许可、来源、版本、SHA256；
- 不确定许可的数据，默认不使用。
