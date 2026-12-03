#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""008 baseline-first figures from Mini-AIVC L1 real-data lock evidence."""
from __future__ import annotations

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
    "figure.dpi": 150,
    "savefig.dpi": 200,
})


def finish(fig, ax, name, xlim=None):
    if xlim:
        ax.set_xlim(*xlim)
    fig.tight_layout()
    target = os.path.join(OUT, name)
    fig.savefig(target, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", target)


def fig0_workflow():
    fig, ax = plt.subplots(figsize=(10.5, 3.2))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 3)
    ax.axis("off")

    steps = [
        (0.2, "real subset", "8,200 cells\n2,000 genes\n40 perturbations", GREY),
        (2.3, "split by perturbation", "30 train\n10 held-out\nno cell-level leakage", CELADON),
        (4.4, "build two baselines", "no-change\nmean-delta", BRICK),
        (6.5, "score predictions", "MSE / MAE\nPearson d / PDS\nDEG overlap", CELADON),
        (8.6, "interpret boundary", "shared response yes\nspecific identity no", INK),
    ]
    for x, title, body, color in steps:
        ax.add_patch(plt.Rectangle((x, 0.55), 1.75, 1.85, facecolor="white", edgecolor=color, lw=2))
        ax.text(x + 0.12, 2.05, title, fontsize=10, color=color, fontweight="bold", va="top")
        ax.text(x + 0.12, 1.25, body, fontsize=8.2, color=INK, va="center")
        if x < 8:
            ax.annotate("", xy=(x + 2.12, 1.48), xytext=(x + 1.82, 1.48),
                        arrowprops=dict(arrowstyle="->", color=GREY, lw=1.4))

    ax.set_title("008 baseline-first practice workflow", fontsize=12, color=INK, fontweight="bold")
    finish(fig, ax, "fig0_workflow.png")


def fig1_metric_shift():
    metrics = ["MSE", "MAE", "Pearson d", "DEG overlap"]
    no_change = [0.0119, 0.0799, 0.0000, 0.0000]
    mean_delta = [0.0063, 0.0581, 0.6852, 0.2048]
    x = np.arange(len(metrics))
    w = 0.34

    fig, ax = plt.subplots(figsize=(9.0, 4.5))
    ax.bar(x - w / 2, no_change, w, label="no-change", color=GREY)
    ax.bar(x + w / 2, mean_delta, w, label="mean-delta", color=BRICK)
    for i, (a, b) in enumerate(zip(no_change, mean_delta)):
        ax.text(i - w / 2, a + 0.012, f"{a:.4f}", ha="center", va="bottom", fontsize=7.5)
        ax.text(i + w / 2, b + 0.012, f"{b:.4f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("metric value (mixed scales, read per metric)")
    ax.set_title("Mean-delta wins on shared response signals")
    ax.legend(loc="upper left", frameon=False)
    ax.set_ylim(0, 0.82)
    finish(fig, ax, "fig1_baseline_metric_shift.png")


def fig2_error_and_overlap():
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.8))
    axes[0].bar(["no-change", "mean-delta"], [0.011922, 0.006338], color=[GREY, CELADON])
    axes[0].set_title("MSE (lower is better)")
    for i, v in enumerate([0.011922, 0.006338]):
        axes[0].text(i, v + 0.0003, f"{v:.4f}", ha="center", fontsize=8)
    axes[0].set_ylim(0, 0.014)

    axes[1].bar(["no-change", "mean-delta"], [0.0, 0.20482], color=[GREY, BRICK])
    axes[1].set_title("DEG overlap @ k=10")
    for i, v in enumerate([0.0, 0.20482]):
        axes[1].text(i, v + 0.006, f"{v:.4f}", ha="center", fontsize=8)
    axes[1].set_ylim(0, 0.24)

    fig.suptitle("Real-data baseline: error drops and DEG recovery appears", fontsize=11, color=INK)
    fig.tight_layout()
    target = os.path.join(OUT, "fig2_error_deg_gain.png")
    fig.savefig(target, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", target)


def fig3_pds_random_level():
    fig, ax = plt.subplots(figsize=(8.0, 3.4))
    labels = ["random level\n10 test perturbations", "no-change", "mean-delta"]
    values = [0.1, 0.1, 0.1]
    colors = [GREY, GREY, BRICK]
    bars = ax.bar(labels, values, color=colors, alpha=0.9)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, 0.102, "0.1000", ha="center", va="bottom", fontsize=9)
    ax.axhline(0.1, color=INK, ls="--", lw=1)
    ax.set_ylim(0, 0.14)
    ax.set_ylabel("PDS")
    ax.set_title("PDS stays at random level: shared shift is not perturbation identity")
    finish(fig, ax, "fig3_pds_random_level.png")


if __name__ == "__main__":
    fig0_workflow()
    fig1_metric_shift()
    fig2_error_and_overlap()
    fig3_pds_random_level()
