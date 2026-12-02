#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""002 aivc-concept 出图：概念与架构演进，不引入任何测量数字。

fig1 架构演进：2024 Cell 路线图（UR + 虚拟仪器）-> 2026 VCWM（四模块世界模型）。
fig2 概念边界：AIVC 与 scFM / whole-cell model 的分工，来自综述 §1.2 的辨析。

数据源：AIVC-Publish/AIVC研究进展全景综述_2026-11.md §1.2 / §1.3 / §1.4 / §1.5。
配色沿用真实试用制式：brick-red #b5482f + celadon #2f7d72 + 墨蓝 #2c3e50。
标签用英文（DejaVu Sans 无 CJK 字形），中文叙述放在 md 笔记里。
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


def _panel(ax, x, y, w, h, color):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.10,rounding_size=0.18",
                         facecolor=LIGHT, edgecolor=color, linewidth=1.8)
    ax.add_patch(box)
    ax.add_patch(Rectangle((x, y), 0.14, h, facecolor=color, edgecolor="none"))


def _block(ax, x, y, w, h, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.04,rounding_size=0.08",
                                facecolor="white", edgecolor=color, linewidth=1.1))


def fig1_architecture_evolution():
    """2024 UR+VI 与 2026 VCWM 的模块对照。结构图，不是测量数据。"""
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 14)
    ax.axis("off")

    _panel(ax, 0.4, 1.8, 6.3, 10.6, BRICK)
    _panel(ax, 7.3, 1.8, 6.3, 10.6, CELADON)

    ax.text(0.8, 11.7, "2024  CELL ROADMAP", fontsize=13,
            fontweight="bold", color=BRICK, va="center")
    ax.text(0.8, 10.9, "UR + virtual instruments", fontsize=10,
            color=GREY, va="center", style="italic")

    _block(ax, 0.85, 8.5, 5.4, 1.4, BRICK)
    ax.text(1.1, 9.3, "Universal Representation", fontsize=10.5,
            fontweight="bold", color=INK, va="center")
    ax.text(1.1, 8.7, "molecular | cell | multicell", fontsize=9,
            color=GREY, va="center")

    _block(ax, 0.85, 6.1, 2.55, 1.4, BRICK)
    ax.text(1.05, 6.8, "Decoder VI", fontsize=10,
            fontweight="bold", color=INK, va="center")
    ax.text(1.05, 6.35, "UR to readout", fontsize=8.8,
            color=GREY, va="center")

    _block(ax, 3.7, 6.1, 2.55, 1.4, BRICK)
    ax.text(3.9, 6.8, "Manipulator VI", fontsize=10,
            fontweight="bold", color=INK, va="center")
    ax.text(3.9, 6.35, "UR to perturbed UR", fontsize=8.8,
            color=GREY, va="center")

    ax.text(0.8, 3.2, "a queryable cell representation", fontsize=10,
            color=BRICK, va="center", style="italic")

    ax.text(7.7, 11.7, "2026  CELL  VCWM", fontsize=13,
            fontweight="bold", color=CELADON, va="center")
    ax.text(7.7, 10.9, "stateful world model", fontsize=10,
            color=GREY, va="center", style="italic")

    right = [
        (9.0, "1  Multimodal encoder"),
        (7.5, "2  Intervention-conditioned transition"),
        (6.0, "3  Multimodal decoder"),
        (4.5, "4  Design / generation module"),
    ]
    for y, label in right:
        _block(ax, 7.75, y, 5.4, 1.0, CELADON)
        ax.text(7.95, y + 0.5, label, fontsize=10,
                color=INK, va="center")

    ax.text(7.7, 3.2, "executes counterfactual experiments", fontsize=10,
            color=CELADON, va="center", style="italic")

    ax.set_title("From representation to world model - architecture shift (structure, not data)",
                 fontsize=12, color=INK, fontweight="bold", pad=10)
    finish(fig, ax, "fig1_architecture_evolution.png")


def fig2_concept_boundary():
    """AIVC 与相邻概念的分工。来自综述 §1.2 辨析，无测量数据。"""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 10)
    ax.axis("off")

    items = [
        (0.4, GREY, "scFM", "sequence / expression model",
         ["cell as sentence", "gene as token"],
         "output: embedding", "limit: no intervention"),
        (5.35, CELADON, "AIVC", "state + intervention",
         ["counterfactual query", "perturbation transfer"],
         "output: perturbed state", "limit: context specificity weak"),
        (10.3, INK, "whole-cell model", "mechanistic equations",
         ["spatial stochastic sim", "cell-cycle kinetics"],
         "output: growth / division", "limit: hard to scale"),
    ]
    for x, color, name, sub, desc, out, lim in items:
        _panel(ax, x, 1.4, 4.3, 7.2, color)
        ax.text(x + 0.3, 7.7, name, fontsize=12.5,
                fontweight="bold", color=color, va="center")
        ax.text(x + 0.3, 7.05, sub, fontsize=9,
                color=GREY, va="center")
        ax.plot([x + 0.3, x + 4.0], [6.6, 6.6], color="#d8d2c8", lw=0.9)
        ax.text(x + 0.3, 5.9, desc[0], fontsize=9.5,
                color=INK, va="center")
        ax.text(x + 0.3, 5.2, desc[1], fontsize=9.5,
                color=INK, va="center")
        ax.text(x + 0.3, 4.0, out, fontsize=9,
                color=GREY, va="center")
        ax.text(x + 0.3, 2.9, lim, fontsize=9,
                color=BRICK, va="center")

    ax.set_title("AIVC vs neighboring concepts - what each one can answer",
                 fontsize=12, color=INK, fontweight="bold", pad=10)
    finish(fig, ax, "fig2_concept_boundary.png")


if __name__ == "__main__":
    fig1_architecture_evolution()
    fig2_concept_boundary()
