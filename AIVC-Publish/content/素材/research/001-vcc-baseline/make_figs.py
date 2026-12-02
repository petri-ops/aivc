#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""001 vcc-baseline 出图：全部数字来自 AIVC-Publish/notes/虚拟细胞学习笔记.md §七
（来源层级：VCC 2026 官方总结原文 https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up）。

配色：brick-red #b5482f（差异/模型）+ celadon #2f7d72（实测/正确）+ grey #6b7280（次要）。
标签用英文（DejaVu Sans 无 CJK 字形），中文叙述放在 md 笔记里。

数据点保持原始值，不做 jitter / 平滑 / 插值。所有数值为官方公布的区间或点估计，
区间图用 hlines 表示范围，不伪造中间点。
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
    "legend.fontsize": 8,
    "figure.dpi": 150,
    "savefig.dpi": 200,
})


def finish(fig, ax, name, xlim=None, ylim=None):
    """统一收尾：先定限 -> tight_layout -> 最后放文本（避免裁切/重叠）。"""
    if xlim:
        ax.set_xlim(*xlim)
    if ylim:
        ax.set_ylim(*ylim)
    fig.tight_layout()
    p = os.path.join(OUT, name)
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", p)


def fig1_six_metrics():
    """VCC 2026 前三名六指标（官方总分拆解）。JACCARD 含负值，纵轴从负起。"""
    metrics = ["PDS", "MSE", "NMAE", "FIDELITY", "REACH", "JACCARD"]
    teams = [
        ("BioInsight", [0.8313, 0.6842, 0.4399, 0.1908, 0.4288, 0.0642], BRICK),
        ("FlowState",  [0.8363, 0.3632, 0.3286, 0.1695, 0.3128, -0.0018], CELADON),
        ("X-team",     [0.7346, 0.4681, 0.3038, 0.0659, 0.3186, 0.0667], GREY),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    x = np.arange(len(metrics))
    w = 0.25
    for i, (label, vals, color) in enumerate(teams):
        bars = ax.bar(x + (i - 1) * w, vals, w, label=label, color=color,
                      edgecolor="white", linewidth=0.6)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.012,
                    f"{v:.4f}", ha="center", va="bottom",
                    fontsize=6.5, color=INK, rotation=90)
    ax.axhline(0, color="#cccccc", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("score (within-cell-line scaled)")
    ax.set_title("VCC 2026 top-3: six metrics (official breakdown)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=3, frameon=False)
    ax.set_ylim(-0.09, 1.02)
    finish(fig, ax, "fig1_six_metrics.png", ylim=(-0.09, 1.02))


def fig2_similarity_gap():
    """跨细胞系余弦相似度：模型预测 0.77-0.89 / 实测 0.55 / 同系重复 0.91-0.95。"""
    labels = ["Model predicted\ncross-line", "Measured\ncross-line", "Same-line\nreplicate"]
    ranges = [(0.77, 0.89), (0.55, 0.55), (0.91, 0.95)]
    colors = [BRICK, CELADON, GREY]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    y = np.arange(len(labels))
    for i, ((lo, hi), color) in enumerate(zip(ranges, colors)):
        ax.hlines(i, lo, hi, color=color, lw=9, alpha=0.85)
        if lo == hi:
            ax.plot(hi, i, "o", color=color, ms=7)
        else:
            ax.plot([lo, hi], [i, i], "|", color=color, ms=12, mew=2)
        ax.text(hi + 0.012, i, f"{lo:.2f}" if lo == hi else f"{lo:.2f}-{hi:.2f}",
                va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("cosine similarity")
    ax.set_title("Cross-cell-line response: prediction vs measurement")
    ax.grid(axis="x", color="#eeeeee", lw=0.7)
    ax.set_axisbelow(True)
    finish(fig, ax, "fig2_similarity_gap.png", xlim=(0.45, 1.12))


def fig3_deg_overcall():
    """DEG 调用数量：实测中位 22-44 / X-team 122-136 / BioInsight ~500 / 其余前十 340-4200。"""
    labels = ["Measured median", "X-team", "BioInsight", "Other top-10"]
    ranges = [(22, 44), (122, 136), (500, 500), (340, 4200)]
    colors = [CELADON, GREY, BRICK, BRICK]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    y = np.arange(len(labels))
    for i, ((lo, hi), color) in enumerate(zip(ranges, colors)):
        width = max(hi - lo, 8)
        ax.barh(i, width, left=lo, height=0.42, color=color, alpha=0.85)
        txt = f"{lo}" if lo == hi else f"{lo}-{hi}"
        ax.text(hi * 1.18, i, txt, va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xscale("log")
    ax.set_xlabel("number of DEG calls (log scale)")
    ax.set_title("Over-calling DEG: official per-target counts")
    ax.grid(axis="x", color="#eeeeee", lw=0.7)
    ax.set_axisbelow(True)
    finish(fig, ax, "fig3_deg_overcall.png", xlim=(12, 30000))


if __name__ == "__main__":
    fig1_six_metrics()
    fig2_similarity_gap()
    fig3_deg_overcall()
