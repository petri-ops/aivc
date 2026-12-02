#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""010 OmniVCBench 出图：所有数字来自论文原文 Table 2 / §4.2 / Appendix A.9。
数据源：AIVC-Publish/papers/OmniVCBench_extracted.txt（一手论文 PDF 抽取文本）。

fig1 模型对照：最强 proprietary 与最强 open-weight 的 MCQ / AIVC-Judge。
fig2 层级分解：GPT-5.6-sol 在 L1/L2/L3 的 MCQ 与 Judge，突出 L3 掉分。

配色 brick-red #b5482f（proprietary）+ celadon #2f7d72（open-weight）+ grey。
标签用英文（DejaVu Sans 无 CJK 字形），中文叙述放在 md 笔记里。
数据点保持原值，不插值不平滑。
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
BRICK = "#b5482f"
CELADON = "#2f7d72"
GREY = "#6b7280"
INK = "#2c3e50"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "figure.dpi": 150,
    "savefig.dpi": 200,
})


def finish(fig, name):
    fig.tight_layout()
    p = os.path.join(OUT, name)
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", p)


def fig1_model_comparison():
    """Table 2：四个 proprietary 与代表性 open-weight 的 MCQ Avg / Judge Avg。"""
    # (label, mcq_avg, judge_avg, is_proprietary)
    models = [
        ("GPT-5.6-sol", 55.1, 3.28, True),
        ("Grok-4.6", 50.3, 3.10, True),
        ("Claude-Sonnet-4-5", 49.4, 2.68, True),
        ("GPT-5.6-luna", 43.7, 3.16, True),
        ("Qwen3-VL-8B", 33.8, 2.33, False),
        ("InternVL3.5-8B", 30.3, 2.32, False),
        ("Qwen3-VL-4B", 30.5, 2.23, False),
        ("LLaVA-Med-7B", 15.9, 1.86, False),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    y = np.arange(len(models))

    ax = axes[0]
    for i, (lab, mcq, _judge, prop) in enumerate(models):
        c = BRICK if prop else CELADON
        ax.barh(i, mcq, height=0.6, color=c, alpha=0.88)
        ax.text(mcq + 0.8, i, f"{mcq:.1f}", va="center", ha="left",
                fontsize=8.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([m[0] for m in models])
    ax.invert_yaxis()
    ax.set_xlabel("MCQ accuracy (%)")
    ax.set_title("Multiple-choice accuracy", fontsize=10.5, color=INK)
    ax.set_xlim(0, 63)
    ax.grid(axis="x", color="#eeeeee", lw=0.7)
    ax.set_axisbelow(True)

    ax2 = axes[1]
    for i, (lab, _mcq, judge, prop) in enumerate(models):
        c = BRICK if prop else CELADON
        ax2.barh(i, judge, height=0.6, color=c, alpha=0.88)
        ax2.text(judge + 0.05, i, f"{judge:.2f}", va="center", ha="left",
                 fontsize=8.5, color=INK)
    ax2.set_yticks(y)
    ax2.set_yticklabels([])
    ax2.invert_yaxis()
    ax2.set_xlabel("AIVC-Judge score (1-5)")
    ax2.set_title("Open-response judge", fontsize=10.5, color=INK)
    ax2.set_xlim(0, 3.75)
    ax2.grid(axis="x", color="#eeeeee", lw=0.7)
    ax2.set_axisbelow(True)

    fig.suptitle("OmniVCBench: best model reaches 3.28 / 5 (Table 2)",
                 fontsize=12, color=INK, fontweight="bold", y=1.02)
    finish(fig, "fig1_model_comparison.png")


def fig2_level_breakdown():
    """GPT-5.6-sol 在 L1/L2/L3 的 MCQ 与 Judge，突出 L2->L3 掉分。"""
    levels = ["L1", "L2", "L3"]
    mcq = [58.6, 60.6, 44.2]
    judge = [3.37, 3.68, 2.76]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
    x = np.arange(len(levels))

    ax = axes[0]
    bars = ax.bar(x, mcq, 0.55, color=[CELADON, CELADON, BRICK], alpha=0.9)
    for b, v in zip(bars, mcq):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.1f}",
                ha="center", va="bottom", fontsize=9, color=INK, rotation=90)
    ax.set_xticks(x)
    ax.set_xticklabels(levels)
    ax.set_ylabel("MCQ accuracy (%)")
    ax.set_title("MCQ by task level", fontsize=10.5, color=INK)
    ax.set_ylim(0, 72)

    ax2 = axes[1]
    bars2 = ax2.bar(x, judge, 0.55, color=[CELADON, CELADON, BRICK], alpha=0.9)
    for b, v in zip(bars2, judge):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v:.2f}",
                 ha="center", va="bottom", fontsize=9, color=INK, rotation=90)
    ax2.set_xticks(x)
    ax2.set_xticklabels(levels)
    ax2.set_ylabel("AIVC-Judge score (1-5)")
    ax2.set_title("Open-response by task level", fontsize=10.5, color=INK)
    ax2.set_ylim(0, 4.4)

    fig.suptitle("GPT-5.6-sol: L2 to L3 drops on both tracks",
                 fontsize=12, color=INK, fontweight="bold", y=1.02)
    finish(fig, "fig2_level_breakdown.png")


if __name__ == "__main__":
    fig1_model_comparison()
    fig2_level_breakdown()
