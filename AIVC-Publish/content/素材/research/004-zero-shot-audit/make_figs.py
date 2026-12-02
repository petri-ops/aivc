#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""004 zero-shot-audit 出图：核查 VCC 2026「零样本」的含金量。

fig1 靶点覆盖：300 个测试靶点中，多少个在别的细胞系数据集里已有扰动数据。
fig2 特异成分缺口：跨系相似度与细胞系特异成分斜率，模型 vs 实测重复。

数据源：AIVC-Publish/notes/虚拟细胞学习笔记.md §七（VCC 2026 官方总结原文口径）。
配色 brick-red #b5482f（模型/水分）+ celadon #2f7d72（实测）+ grey #6b7280。
标签用英文（DejaVu Sans 无 CJK 字形）。所有数值为官方公布值，不插值不平滑。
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
    "axes.titlesize": 11,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "figure.dpi": 150,
    "savefig.dpi": 200,
})


def finish(fig, name, tight=True):
    if tight:
        fig.tight_layout()
    p = os.path.join(OUT, name)
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", p)


def fig1_target_coverage():
    """300 个测试靶点里，外部数据集已覆盖的数量。"""
    labels = ["Replogle K562\nwhole-genome CRISPRi",
              "X-Atlas / Orion\nHCT116 + HEK293T",
              "U-87MG\nkinome screen"]
    values = [277, 298, 21]
    colors = [BRICK, CELADON, GREY]
    fig, ax = plt.subplots(figsize=(8.8, 3.8))
    y = np.arange(len(labels))
    for i, (v, c) in enumerate(zip(values, colors)):
        ax.barh(i, v, height=0.5, color=c, alpha=0.88)
        ax.text(v + 6, i, f"{v} / 300", va="center", ha="left",
                fontsize=9.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("test targets with prior perturbation data (of 300)")
    ax.set_title("VCC 2026 test targets: 'zero-shot' in cell line, not in biology")
    ax.grid(axis="x", color="#eeeeee", lw=0.7)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 365)
    finish(fig, "fig1_target_coverage.png")


def fig2_zero_shot_gap():
    """上：跨系相似度；下：细胞系特异成分斜率。两面板各自定限。"""
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 5.4))

    ax = axes[0]
    labels = ["Model predicted\ncross-line", "Measured\ncross-line", "Same-line\nreplicate"]
    ranges = [(0.77, 0.89), (0.55, 0.55), (0.91, 0.95)]
    colors = [BRICK, CELADON, GREY]
    y = np.arange(len(labels))
    for i, ((lo, hi), c) in enumerate(zip(ranges, colors)):
        ax.hlines(i, lo, hi, color=c, lw=8, alpha=0.85)
        if lo == hi:
            ax.plot(hi, i, "o", color=c, ms=7)
        else:
            ax.plot([lo, hi], [i, i], "|", color=c, ms=12, mew=2)
        ax.text(hi + 0.012, i, f"{lo:.2f}" if lo == hi else f"{lo:.2f}-{hi:.2f}",
                va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("cosine similarity")
    ax.set_title("Cross-cell-line response similarity", fontsize=10.5, color=INK)
    ax.grid(axis="x", color="#eeeeee", lw=0.7)
    ax.set_axisbelow(True)
    ax.set_xlim(0.45, 1.12)

    ax2 = axes[1]
    labels2 = ["Model predicted\nspecific component", "Replicate experiment\nspecific component"]
    ranges2 = [(0.02, 0.13), (1.02, 1.02)]
    colors2 = [BRICK, CELADON]
    y2 = np.arange(len(labels2))
    for i, ((lo, hi), c) in enumerate(zip(ranges2, colors2)):
        ax2.hlines(i, lo, hi, color=c, lw=8, alpha=0.85)
        if lo == hi:
            ax2.plot(hi, i, "o", color=c, ms=7)
        else:
            ax2.plot([lo, hi], [i, i], "|", color=c, ms=12, mew=2)
        ax2.text(hi + 0.02, i, f"{lo:.2f}" if lo == hi else f"{lo:.2f}-{hi:.2f}",
                 va="center", ha="left", fontsize=8.5, color=INK)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(labels2)
    ax2.set_xlabel("slope of cell-line-specific component")
    ax2.set_title("Specific component: model barely moves, replicate = 1.02",
                  fontsize=10.5, color=INK)
    ax2.grid(axis="x", color="#eeeeee", lw=0.7)
    ax2.set_axisbelow(True)
    ax2.set_xlim(-0.05, 1.35)

    finish(fig, "fig2_zero_shot_gap.png")


if __name__ == "__main__":
    fig1_target_coverage()
    fig2_zero_shot_gap()
