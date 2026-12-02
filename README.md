# AIVC Workspace

虚拟细胞（AI Virtual Cell）的**学习记录 + 可复现实践 + 内容发布**工作区。

长期目标：把「学到的概念」「跑过的实验」「发布的笔记」放进同一个可追溯体系里——每条知识可修订，每次实践可复现，每篇发布有出处。

---

## 1. 目录总览

```text
d:/1.WorkDir/AIVC/
├── Mini-AIVC/                    # 工程实践（开源）
├── AIVC-Notes/                   # 知识沉淀（开源）
├── AIVC-Publish/                 # 内容发布流水线
├── .codebuddy/skills/aivc-project/   # 项目规则（skill）
└── README.md                     # 本文件
```

| 项目 | 角色 | 是否开源 | 核心内容 |
|---|---|---|---|
| `Mini-AIVC/` | 工程实践 | 是 | 缩小复现、数据管线、评测、lock 复现 |
| `AIVC-Notes/` | 知识沉淀 | 是 | 编号化知识块、实践记录、MkDocs 出版 |
| `AIVC-Publish/` | 内容发布 | 视情况 | 选题、图文笔记、小红书发布台 |

三者不是一条流水线，没有必须从头跑到尾的顺序。每个 `P-*` 实践块自带命令，单独执行、单独复现。

---

## 2. Mini-AIVC（工程实践）

**一句话**：用普通机器从 0 复现已发表 AIVC 模型的核心机制，并记录每一处偏离。

```text
Mini-AIVC/
├── dataset/            # 下载、合成数据、scPerturb h5ad 子集、预处理、切分、tokenization
├── model/              # 论文锚点模型（ScGPTMini/GearsMini/... 占位 + 基线）
├── trainer/            # run_l0 … run_l4
├── eval/               # 指标、基线、泄漏检查、报告卡、reproducibility
├── configs/            # base + L0–L4 stage 配置 + repro 原始/缩小对照
├── scripts/            # setup/data/run_stage/reproduce（.ps1 + .py）
├── tests/              # 单元测试 + smoke + h5ad 端到端
├── docs/               # PLAN / MODEL / DATA / EVAL / FAQ / reproductions
├── data/
│   ├── manifest.json   # 数据来源、MD5、大小、许可（入库）
│   ├── raw/            # 原始数据（不入库）
│   └── processed/      # 处理后数据（不入库）
└── out/R-*/            # 带 lock 的运行证据（其余产物忽略）
```

### 当前状态（v0.0.7）

- L0：Majority + PCA/LogReg 基线，合成数据；
- L1：no-change + mean-delta 基线，合成数据 + DatlingerBock2021 真实数据（32 MB）；
- 4 条带 lock 的运行证据：`R-L0-001-*`、`R-L1-001-*`、`R-L1-002-*`、`R-L1-003-*`；
- 7 篇论文复现协议（scGPT / Geneformer / GEARS / CPA / CellOT / DAD / rBio）；
- 28 个测试通过，`ruff check .` 通过。

### 复现契约

每次 stage 运行都会写入：

```text
Mini-AIVC/out/<run_id>/
├── report_card.json
├── report.md
├── reproduce.lock.json       # 冻结 git/config/data/seed/metrics
├── config.frozen.yaml
└── environment.freeze.txt
```

任何人拿到源码后，用一条命令复现历史结果：

```powershell
cd Mini-AIVC
.\scripts\reproduce.ps1 -RunId <run_id>
```

详细规则见 `Mini-AIVC/docs/EVAL.md`、`Mini-AIVC/docs/reproductions/`。

---

## 3. AIVC-Notes（知识沉淀）

**一句话**：把概念理解和实践过程编号化，形成可持续增长的学习笔记。

```text
AIVC-Notes/
├── content/
│   ├── knowledge/       # K-* 知识块
│   │   ├── bio/         # K-BIO-* 生物学背景
│   │   ├── model/       # K-MOD-* AI 模型设计
│   │   └── algo/        # K-ALG-* 算法原理
│   ├── practice/L0..L4/ # P-* 实践记录
│   ├── index.md         # 所有编号的地图
│   ├── timeline.md      # 时间线
│   └── overview.md      # 全景综述（MkDocs 版）
├── scripts/new_block.py # 分配 K-/P- 编号
├── templates/           # 知识块 / 实践块 / lock 模板（唯一来源）
└── mkdocs.yml           # 出版配置
```

### 三类编号

| 前缀 | 含义 | 特点 |
|---|---|---|
| `K-` | 知识块 | 可修订，带版本和修正历史 |
| `P-` | 实践记录 | 追加式，一次尝试一个编号 |
| `R-` | 运行实例 | 不可变，由 `Mini-AIVC` lock 文件冻结 |

当前已有：4 个 `K-*`、3 个 `P-*`；实践记录通过 `run_id` 引用 `Mini-AIVC` 的机器证据，不把指标当权威值复制。

### 出版

```bash
cd AIVC-Notes
pip install mkdocs mkdocs-material
mkdocs build --strict
```

---

## 4. AIVC-Publish（内容发布）

**一句话**：把学习与实践加工成面向读者的图文内容，并生成发布台。

```text
AIVC-Publish/
├── pipeline/            # 11 个脚本 + site_assets.py：自检、机检、建站、出图、发布台等
├── content/
│   ├── 选题清单.md
│   ├── 笔记/            # 真实试用版 + 小红书正文版
│   ├── 素材/
│   └── 库/              # 外部 clone（如 md2card，不入库）
├── notes/               # 虚拟细胞学习笔记（事实核对优先级高）
├── papers/              # 3 篇评测论文
├── output/              # 纯产物，gitignore
│   ├── aivc-site/       # 工作笔记静态站
│   └── xhs-site/        # 小红书发布台
├── AGENT_HANDOFF.md     # 流水线接手说明
└── requirements.txt     # 本流水线专属依赖
```

**文章主线规则**：每篇文章必须先有主题、目的、实践锚点和来源，缺任一不做。正式 `source-check` 文章必须复核原文；原文快照、SHA256 和校验记录留在 GitHub 仓库中，正文只保留读者能核对的来源名称/链接和必要图注。文章定位是结果解读，不是证据链展示。

流水线只做「发布前装配」，不调用小红书接口、不模拟登录；最终发布由人工在官方平台完成。产物 `output/` 可随时由 `pipeline/` 重建，不入库。

流水线自检：

```powershell
cd AIVC-Publish
python pipeline/check_env.py
# 当前：PASS=13 WARN=5 FAIL=0
# WARN 为 bcftools/samtools/bgzip/tabix/playwright 可选链路，不阻塞出图/机检/建站
```

已完成 P0 五篇文章包，但按真实性分级重新计数：000 是 `navigation` 系列导航页，不算正式文章；001 / 004 / 010 是 `source-check` 正式文章；002 是 `partial-real`，原始 Cell 综述尚未核验；当前还没有 `code-practice` 文章，008 是下一篇。结构图只作为内部示意，不作为证据图。

每篇均为双文件笔记（深度稿 + 小红书正文）+ 自带素材目录（`make_figs.py` + `repro_transcript.txt` + 真实数据图）+ 5 张 1080×1440 卡片。`gate_lint.py` 全部 ERROR=0 WARN=0，`check_figs` TOTAL FAILS=0，发布台 records=5、卡片 25 张，站点 5 篇笔记页。000 固定为系列开篇，后续选题按 `content/选题清单.md` 的 P1/P2 顺延。

出图默认走 `pipeline/make_cards_matplotlib.py`（不依赖浏览器，折行按视觉宽度计算）；md2card 已 clone、`npm install` 完成、5173 可起，Chromium 已安装，Playwright 尚未装好，因此四主题卡片链路暂未跑通。选题清单中 010 的开源 MCQ 上限已按论文原文修正为 33.8%，旧值 30.5% 记为弃用口径。

详见 `AIVC-Publish/AGENT_HANDOFF.md`。

---

## 5. 三项目之间的数据流

```text
Mini-AIVC 执行实验
    ↓ out/<run_id>/reproduce.lock.json
AIVC-Notes 写 P-* 实践记录（引用 run_id）
    ↓ 归纳出 K-* 知识块 / MkDocs 出版
AIVC-Publish 选题、写图文、建站、生成发布台
```

方向是单向的：笔记不能作为指标来源，发布内容不能反向修改工程证据。

**全局一致性规则**：项目是整体，不允许只改一处。文章标题、状态、来源、数量或规则变化时，必须同步双文件笔记、`选题清单.md`、`README.md`、`AGENT_HANDOFF.md`、时间线和相关模板/skill，然后重建站点并提交。`AIVC-Publish/pipeline/check_sync.py` 会检查双文件配对、文章卡字段、来源字段和正文残留的自证/路径内容；CI 与 Pages 都会在构建前运行它。

---

## 6. 项目规则（skill）

完整规则固化在项目级 skill，任何新增知识块、实践记录、运行、数据或复现脚本都必须遵守：

```text
.codebuddy/skills/aivc-project/
├── SKILL.md
└── references/
    ├── layout.md          # 三项目结构、职责边界
    ├── numbering.md       # K/P/R 编号规则
    ├── reproduction.md    # lock 文件与复现契约
    ├── data-policy.md     # 数据外置与校验
    └── note-writing.md    # 笔记写作与出版
```

模板与编号脚本只在 `AIVC-Notes/templates/`、`AIVC-Notes/scripts/` 维护，skill 只引用路径，避免重复来源。

---

## 7. 设计原则

- 记录学习与实践过程，知识随项目持续更新；
- 工程稳定：固定 split/seed/指标，任何人可复现；
- 原始数据外置，数据处理代码和校验值全保留；
- 项目本体轻量，适合开源；
- 所有内容分块编号，时间线可追溯；
- 不追求 SOTA，先求机制对得上、偏离说得清、结果可比较。
