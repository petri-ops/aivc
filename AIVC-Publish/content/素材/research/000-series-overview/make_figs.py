#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""000 series-overview 出图：两张结构图，不引入任何测量数字。

fig1 三层地图：概念层 / 证据层 / 实践层，以及每层对应的笔记块与选题编号。
fig2 能力阶梯：L0-L4 五级的定性现状（来自 AIVC-Notes 的 K-MOD-001），
     只表达"到了哪一步"，不是精度数据；标签用英文（DejaVu Sans 无 CJK）。

配色沿用真实试用制式：brick-red #b5482f + celadon #2f7d72 + 墨蓝 #2c3e50。
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
BRICK = "#b5482f"
CELADON = "#2f7d72"
INK = "#2c3e50"
GREY = "#6b7280"
LIGHT = "#f2efe9"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "figure.dpi": 150,
    "savefig.dpi": 200,
})


def finish(fig, ax, name):
    fig.tight_layout()
    p = os.path.join(OUT, name)
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", p)


def fig1_series_map():
    """三层地图：每层的角色、对应笔记块、对应选题编号。无测量数据。"""
    fig, ax = plt.subplots(figsize=(8.2, 6.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    layers = [
        (8.0, BRICK, "CONCEPT", "what is true",
         "K-BIO-001  cell state  |  K-MOD-001  capability ladder  |  K-ALG-001  masked expression",
         "topics  002  003  006"),
        (4.6, CELADON, "EVIDENCE", "what actually holds",
         "VCC 2026 result  |  OmniVCBench  |  baseline debate  |  zero-shot audit",
         "topics  001  004  010  013  014"),
        (1.2, INK, "PRACTICE", "what I did and can reproduce",
         "Mini-AIVC  L0 / L1 baselines  |  R-* lock files  |  deviation logs",
         "topics  007  008  009"),
    ]
    for y, color, name, question, blocks, topics in layers:
        box = FancyBboxPatch((0.4, y), 9.2, 2.5,
                             boxstyle="round,pad=0.12,rounding_size=0.22",
                             facecolor=LIGHT, edgecolor=color, linewidth=2.0)
        ax.add_patch(box)
        ax.add_patch(Rectangle((0.4, y), 0.18, 2.5, facecolor=color, edgecolor="none"))
        ax.text(0.85, y + 2.02, name, fontsize=15, fontweight="bold", color=color, va="center")
        ax.text(0.85, y + 1.48, question, fontsize=10.5, color=GREY, va="center", style="italic")
        ax.plot([0.85, 9.15], [y + 1.12, y + 1.12], color="#d8d2c8", lw=0.9)
        ax.text(0.85, y + 0.72, blocks, fontsize=9.2, color=INK, va="center")
        ax.text(0.85, y + 0.28, topics, fontsize=9.2, color=color, va="center", fontweight="bold")
    # 单向数据流箭头：实践 -> 证据 -> 概念（右侧）
    ax.annotate("", xy=(9.85, 7.5), xytext=(9.85, 4.15),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.6))
    ax.annotate("", xy=(9.85, 3.7), xytext=(9.85, 0.4),
                arrowprops=dict(arrowstyle="->", color=GREY, lw=1.6))
    ax.text(9.62, 9.4, "evidence feeds concept", fontsize=8, color=GREY,
            rotation=90, va="top")
    ax.set_title("AIVC note series - three layers (structure, not measurement)",
                 fontsize=12, color=INK, pad=10, fontweight="bold")
    finish(fig, ax, "fig1_series_map.png")


def fig2_capability_ladder():
    """L0-L4 能力阶梯现状：定性分级，只表达阶段，不表达精度。"""
    stages = [
        ("L0", "representation", 0.90, "#7f9c86", "mature-ish"),
        ("L1", "static perturbation", 0.74, CELADON, "usable"),
        ("L2", "cross-context / combos", 0.52, BRICK, "active front"),
        ("L3", "mechanism / explanation", 0.30, "#c08a5a", "early"),
        ("L4", "closed-loop design", 0.14, GREY, "demo only"),
    ]
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    y = list(range(len(stages)))[::-1]
    for (code, name, frac, color, state), yi in zip(stages, y):
        ax.barh(yi, frac, height=0.58, color=color, alpha=0.9)
        # 名称与 state 都放在条外固定列：短条(L3/L4)内放长标签会被裁切
        ax.text(-0.02, yi, code, ha="right", va="center", fontsize=11,
                fontweight="bold", color=INK)
        ax.text(0.02, yi, name, ha="left", va="center", fontsize=9.5, color=INK)
        ax.text(1.03, yi, state, ha="left", va="center", fontsize=9.5, color=color)
    ax.set_yticks([])
    ax.set_xlim(-0.12, 1.34)
    ax.set_xticks([0, 0.5, 1.0])
    ax.set_xticklabels(["0", "0.5", "1.0"])
    ax.set_xlabel("qualitative stage  (NOT a measured score)")
    ax.set_title("Capability ladder: where AIVC stands in 2026", fontsize=12,
                 color=INK, fontweight="bold", pad=10)
    finish(fig, ax, "fig2_capability_ladder.png")


if __name__ == "__main__":
    fig1_series_map()
    fig2_capability_ladder()
