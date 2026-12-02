---
title: "OmniVCBench 解读：最强模型看实验图表只有 3.28 分"
category: "真实试用"
tags: ["AIVC", "OmniVCBench", "评测", "论文解读"]
cover: "content/素材/papers/010-omnivcbench/fig1_model_comparison.png"
date: "2026-12-01"
status: "source-check"
role: "paper-review"
note: "已复核论文 PDF 原文、Table 2 与 Figure 1/2 原页；本篇为论文解读，未重跑评测"
theme: "预测能力强，不等于会解释实验图表"
purpose: "读者读完后知道 AIVC 的解释层仍然很弱"
practice: "复核论文 PDF 原页，抽取原文数字并重画模型对照和 L1/L2/L3 分解图"
evidence: "papers/originals/OmniVCBench.source.md；papers/OmniVCBench_arXiv2026.pdf；content/素材/papers/010-omnivcbench/originals/；repro_transcript.txt"
---

# 010｜OmniVCBench 解读：最强模型看实验图表只有 3.28 分

前面几篇讲 VCC，评的是模型能不能预测扰动后的表达。这篇换一层：模型能不能看懂细胞实验的图表，并解释、提出假设。OmniVCBench 专门测这个。结论有点扎心——最强的闭源模型在开放题上只有 3.28 分，满分 5。

## 0 文章卡

| 字段 | 内容 |
|---|---|
| 主题 | 预测能力强，不等于会解释实验图表 |
| 目的 | 读者读完后知道 AIVC 的解释层仍然很弱 |
| 实践 | 复核论文 PDF 原页，抽取原文数字并重画模型对照和 L1/L2/L3 分解图 |
| 证据 | `papers/originals/OmniVCBench.source.md`；论文 PDF；`010-omnivcbench/originals/`；`repro_transcript.txt` |
| 边界 | 已核对论文原页；未下载 6077 题数据集，未重跑 OmniVCBench |

## 1 功能定位与适用范围

- 适用：理解 AIVC 的「解释层」现状，判断多模态大模型能不能当生物学推理的助手。
- 不适用：当作扰动预测能力的排名。这里测的是读图与推理，不是表达谱预测。
- 口径：`papers/OmniVCBench_arXiv2026.pdf` 与 `papers/originals/OmniVCBench.source.md`；`notes/虚拟细胞学习笔记.md` 只作二次核对。

## 2 关键属性

| 属性 | 取值 | 出处 |
|---|---|---|
| 题目规模 | 6077 个单图/多子图问答对 | 论文 §3.1 |
| 任务分层 | L1 证据推断 2576、L2 机制解释 1763、L3 假设提出 1738 | 论文 §3.1 |
| 评测方式 | MCQ（六选一）与开放题双轨，同一批题 | 论文 §3.2 |
| 评分 | AIVC-Judge，1–5 分，任务条件化、参考感知 | 论文 §3.3 |
| 最强模型 | GPT-5.6-sol：MCQ 55.1%，开放题 3.28/5 | 论文 Table 2 |
| 开权重模型 | MCQ 15.9%–33.8%，开放题均低于 2.40 | 论文 §4.2 |

数据层级：一手（论文原文）。

## 3 成分拆解

**三层任务对应 AIVC 的三个动词。** L1 是从图里推断数值、方向、关系、结果，对应 Predict；L2 是用生物学机制解释观察到的结果，对应 Explain；L3 是给出有证据支撑、可检验的新假设，对应 Discover。题目来自论文里的图和实验背景，标注经三名标注者一致审计，从 7923 个候选里留下 6077 个，一致率 93.15%，Fleiss κ 0.8560。L3 那部分单独审计过，超过 96% 的条目确实是提出新假设，不是复述。

**双轨评测：选择题和开放题。** 每个题既能做六选一，也能写开放回答。开放回答由 AIVC-Judge 按任务给分。作者还把模型实际犯的错做成 MCQ 干扰项（MDHNM），让选择题贴近真实错误。两条轨在 11 个共享模型上相关系数 Spearman ρ 0.964，看着很像；但只看四个闭源模型，相关性掉到 Pearson r 0.208，还出现排名倒挂。也就是说选择题能粗略反映开放题，但在头部模型之间不可靠。

![论文 Figure 1 原页](../../素材/papers/010-omnivcbench/originals/paper-page-02.png)

> 论文 Figure 1 原页：AIVC workflow 中的解释层位置。来源与 SHA256 见 `papers/originals/OmniVCBench.source.md`。

![论文 Figure 2 原页](../../素材/papers/010-omnivcbench/originals/paper-page-05.png)

> 论文 Figure 2 原页：数据构建与双轨评测流程。

![模型对照](../../素材/papers/010-omnivcbench/fig1_model_comparison.png)

> 程序化复现图：数值来自论文 Table 2 / §4.2，脚本见 `make_figs.py`。

**头部模型也只拿 3.28。** GPT-5.6-sol 两条轨都排第一，MCQ 55.1%，开放题 3.28/5。开权重模型 MCQ 落在 15.9% 到 33.8%，开放题全部低于 2.40。差距明显，但头部模型自己也没到能用的水平。3.28 分放在 1 到 5 的量表里，大概就是「说对了一部分，机制讲不全」。

![论文 Table 2 原页](../../素材/papers/010-omnivcbench/originals/paper-page-08.png)

> 论文 Table 2 原页：本文使用的 MCQ / AIVC-Judge 数字以此表为准。

**L2 到 L3 掉得最狠。** GPT-5.6-sol 的开放题分数，L2 是 3.68，L3 掉到 2.76。MCQ 也是 L2 60.6%、L3 44.2%。解释已有结果还行，自己提假设就明显不行。有意思的是，掉分集中在「没给提示的批判性」维度；在附录一个冻结的 24 题小样本里，同样的回答又拿到 4.75 到 4.83。这说明分数下滑有一部分是评分场景造成的，不完全是回答质量。这一点作者自己标了出来，读分数时要留个心眼。

![层级分解](../../素材/papers/010-omnivcbench/fig2_level_breakdown.png)

**看图确实有用，但没图也能猜不少。** 在分层的 300 题样本上，三位人工标注者的 MCQ 准确率是 55.3% 到 74.7%，GPT-5.6-sol 带图是 57.3%，落在人的区间里。去掉图，同一批题掉到 34.7%，不过仍是随机基线 16.7% 的两倍。图有实质贡献，但题干、选项线索和领域先验也撑起了一部分。两个开权重模型去掉图后分数没掉，说明它们压根没怎么用图。

## 4 严格复现与证据链

数据核对路径与出图命令：

```powershell
# 一手来源：论文 PDF 抽取文本
# 本地：AIVC-Publish/papers/OmniVCBench_extracted.txt
cd AIVC-Publish/content/素材/papers/010-omnivcbench
python make_figs.py
python "$HOME\.workbuddy\skills\bioSkills-figure-quality\check_figs.py" make_figs.py
```

出图自检结果：`TOTAL FAILS = 0`。所有数字来自论文原文，数据点保持原值。

**口径差异（保留，不混用）：** 旧笔记写「开源模型 MCQ 约 15.9%–30.5%」，论文原文 Table 2 和 §4.2 明确写的是 15.9%–33.8%，上限来自 Qwen3-VL-8B 的 33.8%。30.5% 对应的是 Qwen3-VL-4B，疑为旧笔记取了个别模型当上限。本篇按一手论文口径用 33.8%，旧值弃用，这里记一笔以免后续混用。

**未覆盖（诚实标注）：** 没有下载 6077 题数据集重跑评测，也没有复现 AIVC-Judge 的打分流程。图表是论文原文数值的可视化，不是独立评测结果。

## 5 实践要点

1. AIVC 的解释层比预测层更弱。预测有 VCC 这类赛事在推，解释和假设提出刚有基准，头部模型也没到能用的水平。
2. 看分数先看层级。L2 机制解释 3.68，L3 假设提出 2.76，把两者混成一个「推理能力」会掩盖真实短板。
3. 选择题不能完全替代开放题。头部模型之间 MCQ 排名不可靠，做模型对比时两条轨都要跑。
4. 数字冲突时回到一手。开源 MCQ 上限这处差异，按论文原文改，旧值记档不删。

## 6 小结

OmniVCBench 把评测推进到「解释层」：读图推断、机制解释、假设提出。最强的 GPT-5.6-sol 也只拿 3.28/5，开权重模型全部低于 2.40，L3 假设提出是共同短板。这个结果和 VCC 那边的结论对得上：AIVC 在 L1 能用，L3 到 L4 还是示范。

相关记录：本篇不分配 K/P 编号。一手数据见 `papers/OmniVCBench_extracted.txt`（Table 2、§4.2、Appendix A.9）；二手交叉核对见 `notes/虚拟细胞学习笔记.md` §七。
