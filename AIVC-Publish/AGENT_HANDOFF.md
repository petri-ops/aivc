# AIVC 小红书流水线 · 接手说明

## 当前状态（2026-12-01）

- 已从 `D:/1.WorkDir/RedBook` 复刻小红书内容流水线，现统一位于 `AIVC-Publish/`，完成 AIVC 场景适配。
- 内容源已就位：全景综述（105 KB / ~1400 行）、`notes/虚拟细胞学习笔记.md`（13 节，标注一手/二手来源与口径差异，事实核对优先级高于综述）、同级 `../Mini-AIVC`（v0.0.7）、`papers/`（3 篇评测论文）。
- `content/选题清单.md` 共 14 条选题（P0/P1/P2），VCC 2026 数字采用笔记中的官方总结口径。
- `pipeline/` 现有 11 个脚本（环境自检、文案机检、站点生成、matplotlib 卡片、出图编排、md2card 驱动、出图兜底、旧版切图、封面卡、发布台生成、发布台服务）+ 1 个样式模块 `site_assets.py`。
- `content/笔记/` 已建 `research/`、`mini-aivc/`、`papers/` 三个分类；正式笔记数量以目录实际内容为准（模板 `_TEMPLATE-*` 不计数）。
- `output/` 为纯产物，可随时由 `pipeline/` 重建；当前站点已生成 6 篇笔记，发布台 records=6、30 张卡片。
- 已完成 000 系列导航页：概念层 / 证据层 / 实践层三层框架，图 1 三层地图 + 图 2 L0–L4 阶梯（定性，非测量）；两篇机检 0/0，`check_figs` 0 FAILS，5 张卡片，发布台可识别。000 状态为 `navigation`，不算正式文章；图 2 明确为内部结构示意，不作为证据图。001 是第一篇正式文章（`source-check`）。逐篇核对后已补文章卡字段。
- 卡片脚本 `make_cards_matplotlib.py` 已从正文 md 读取卡片字段：`封面栏目` / `封面大字` / `封面来源` / `结语金句`（不填则用默认值）；`gate_lint.py` 已把这些字段纳入元数据豁免。
- 已完成 P0-001：双文件笔记 `001-AIVC真实试用-vcc-baseline.md` / `001-AIVC小红书-vcc-baseline-正文.md`；素材目录 `content/素材/research/001-vcc-baseline/` 自带三张官方数据图、出图脚本与 `repro_transcript.txt`；两篇 `gate_lint` 均 ERROR=0 WARN=0，`check_figs` TOTAL FAILS=0。
- 已完成 P0 剩余三篇（2026-12-01 深夜），站点由 2 篇扩到 5 篇：
  - 002 概念演进：`content/素材/research/002-aivc-concept/`（架构演进图 + 概念边界图），双文件在 `content/笔记/research/`。概念来自自编综述 §1.3–1.5 转述，尚未核验原始 Cell 综述全文；逐篇核对后降级为 `partial-real`，待补真实综述原文后升级。
  - 004 零样本核查：`content/素材/research/004-zero-shot-audit/`（靶点覆盖图 + 特异成分缺口双面板图），双文件在 `content/笔记/research/`。300 靶点中 298 个在 X-Atlas/Orion 有数据，来自 VCC 官方总结。
  - 010 OmniVCBench：`content/素材/papers/010-omnivcbench/`（模型对照图 + L1/L2/L3 分解图），双文件在 `content/笔记/papers/`。**口径差异**：旧笔记写开源 MCQ 上限 30.5%，论文原文 Table 2 / §4.2 明确为 33.8%（Qwen3-VL-8B），按一手用 33.8%，旧值记档弃用。
  - 三篇均 `gate_lint` ERROR=0 WARN=0、`check_figs` TOTAL FAILS=0，且人工看图复核无裁切。发布台 records=5，卡片 25 张（每篇 5 张）。
- 卡片脚本 `make_cards_matplotlib.py` 折行逻辑改为按视觉宽度（`_vis_width`：中文/全角 1.0、英文数字 0.55），修掉标题末字甩行与来源字段折三行挤底的问题；素材绑定由写死 `fig2_similarity_gap.png` 改为按编号匹配任意 `fig2_*.png`。
- 出图现状：`content/库/md2card` 已 clone 并完成 `npm install`，5173 可起；Chromium 已安装，Python Playwright 尚未装好（自检 WARN，不阻塞）。当前卡片改用 `pipeline/make_cards_matplotlib.py` 从正文 md 直接排版生成（每篇 5 张 1080×1440），已通过人工看图复核。需要四主题卡片时，装好 playwright 后仍可用 `trial2xhs.py` 覆盖生成。
- 当前自检：`PASS=13 WARN=5 FAIL=0`；5 个 WARN 为 bcftools/samtools/bgzip/tabix/playwright 可选链路。
- 已完成 008「跑不赢基线不是失败」：首篇 `code-practice`，完整复盘 DatlingerBock2021 真实数据 L1 基线实践；包含实践流程图、指标对比图、PDS 随机水平图与 5 张卡片，机检 0/0。
- `trial2xhs.py` / `serve_console.py` 的解释器已改为 `sys.executable`，不再绑定固定的 managed venv。

## 前置条件

- Windows 11 + Python 3.9+（推荐 3.12/3.13）+ markdown + matplotlib。
- 可选出图链路：`content/库/md2card`（git clone）、node/npm、playwright + chromium。
- 不需要 clone bioSkills（已去除该依赖），不需要 bcftools/samtools（缺失只告警）。

## 一次性执行（PowerShell，可直接粘贴）

```powershell
cd D:/1.WorkDir/AIVC/AIVC-Publish
python pipeline/check_env.py
python pipeline/build_lab_site.py
python pipeline/build_xhs_console.py
```

## 文章主线规范

这组内容是系列文章，不是资料堆砌。每篇文章必须同时具备四项，缺任一就不动笔。正式 `source-check` 文章还必须复核原文、保存原文快照，并在关键处使用原文图/表页：

1. **主题**：只讲清一个核心判断；不把「领域综述」当主题。
2. **目的**：读者读完应改变一个判断，或能做一件事；不写泛泛「了解 X」。
3. **实践**：至少有一项真实动作，类型可以是 Mini-AIVC run、论文原文核查、真实数据图复现、代码实验或人工看图复核；没有实践就先不做文章。
4. **来源**：正文只写读者能核对的官方页面 / 论文 / 公开资料名称与链接。原文快照、SHA256、校验记录和复现脚本只保留在 GitHub 仓库中，不进入读者文章。

模板已把这些字段放在 `_TEMPLATE-真实试用.md` 和 `_TEMPLATE-小红书-正文.md` 的文章卡 / META 区。写稿前先填文章卡，写完后检查正文是否真的围绕主题和目的服务。

## 全局同步规则

文章不是孤立文件。改一篇文章，必须在同一次提交中同步所有关联内容：

```text
文章正文 + 小红书正文
  → content/选题清单.md
  → README.md / AGENT_HANDOFF.md / AIVC-Notes/timeline.md（状态、层级、数量变化时）
  → skill / template（规则变化时）
  → 重建 output/aivc-site 与 output/xhs-site
  → push 后等待 CI + Pages 成功
```

`pipeline/check_sync.py` 是同步门禁，检查双文件配对、文章卡字段、来源字段、选题清单收录，以及正文里是否残留自证/路径/命令。CI 与 Pages 都会在构建前运行它。

## 成功标准

1. `check_env.py` 输出 `FAIL=0`（WARN 不阻塞）；`check_sync.py` 输出 `SYNC CHECK: OK`
2. 每篇文章卡四字段齐全：主题 / 目的 / 实践 / 来源
3. `build_lab_site.py` 生成 `output/aivc-site/index.html` + `style.css`，无异常
4. 每篇笔记的 `gate_lint.py` 判 `ERROR=0`
5. 出图后卡片数按篇计 5 张；发布台 records 与完成篇数一致

## 写新文章的路径

1. 从 `content/选题清单.md` 选一条；先写出主题、目的、实践锚点、来源四项
2. 在 `content/笔记/<分类>/` 建 `00X-AIVC真实试用-<topic>.md` 与 `00X-AIVC小红书-<topic>-正文.md`
3. 素材放 `content/素材/<分类>/00X-<topic>/`（自带数据 + `make_figs.py` + `repro_transcript.txt`）
4. 跑 `gate_lint.py` 两篇 → `check_figs.py` → `build_lab_site.py`
5. 生成卡片：`make_cards_matplotlib.py`（默认）或 Playwright 就绪后 `trial2xhs.py`
6. 跑 `build_xhs_console.py` → 双击 `output/xhs-site/launch_console.bat` → 人工复制发布

## 不要做的事

- 不要把源（笔记 / 素材 / 脚本）放进 `output/`：站点生成会先 `shutil.rmtree(SITE)` 再重建
- 不要调小红书 API、不要模拟登录、不要写自动发帖脚本
- 不要自造玩具数据：素材目录必须自带可独立复现的数据与脚本
- 不要用「姐妹」等运营话术、不要标题党说教、不要超 20 字标题
- 不要未执行就写「我跑通了」；未真跑部分必须如实标注

## 已知差异 / 注意

- 原版 RedBook 的 `TRIALS` 49 行注册表、bioSkills 分类树依赖已移除；AIVC 版自动扫描 `content/笔记/` 子目录。
- 新增分类需同步三处：`build_lab_site.py` 的 `DOMAIN_OF` / `CAT_CN`，`build_xhs_console.py` 的 `CATS` / `CAT_CN`。
- 所有路径从 `__file__` 推导（根目录为 `AIVC-Publish/`），可用环境变量 `AIVC_BASE` 覆盖；不要再写死 `D:/1.WorkDir/...`。
- `Mini-AIVC` 是同级外部内容源，脚本按 `../Mini-AIVC` 检查；跑流水线前确认同级工程存在。
- Windows 中文路径不要走发布台 `/api/regen` 的 JSON 参数，直接用 venv python + argv 传参。
- md2card 5173 是单实例，四主题出图必须串行；改稿重出前删旧 `*-standalone-hd/` 目录，否则旧 PNG 残留虚高。
