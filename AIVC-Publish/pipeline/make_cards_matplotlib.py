#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 matplotlib 把「小红书正文 md」直接排成 3:4 卡片（md2card 不可用时的降级路径）。

输入：content/笔记/<分类>/00X-AIVC小红书-<topic>-正文.md
产物：output/xhs-site/xhs-cards/<分类>/<slug>/notebook-standalone-hd/01.png ...
卡片内容从 md 解析，避免正文与卡片两张皮；素材图从同编号素材目录自动绑定。

用法：python pipeline/make_cards_matplotlib.py <正文md>
"""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 5.4, 7.2          # 1080x1440 @ 200dpi
DPI = 200
BRICK = "#b5482f"
CELADON = "#2f7d72"
INK = "#2c3e50"
GREY = "#6b7280"
PAPER = "#faf9f6"

_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
FONT_PATH = next((p for p in _FONT_CANDIDATES if os.path.exists(p)), None)
FP = FontProperties(fname=FONT_PATH) if FONT_PATH else FontProperties()


def parse(md_path):
    raw = open(md_path, encoding="utf-8").read()
    def grab(pattern, default=""):
        m = re.search(pattern, raw, flags=re.M)
        return m.group(1).strip() if m else default
    title = grab(r"标题建议:\s*(.+)")
    cover = grab(r"封面文案[:：]\s*(.+)")
    kicker = grab(r"封面栏目[:：]\s*(.+)", "AIVC / VCC 2026")
    big = grab(r"封面大字[:：]\s*(.+)", "冠军总分 0.4399")
    source = grab(r"封面来源[:：]\s*(.+)", "数据：VCC 2026 官方总结")
    ending = grab(r"结语金句[:：]\s*(.+)", "decision-grade support, not decision-exclusive")
    body = raw.split("\n---\n", 1)[-1]
    body = re.sub(r"^#\s+.*$", "", body, flags=re.M)
    points = re.findall(r"要点[一二三四五六｜|]+[｜|]?\s*(.+?)(?=\n\n|\n要点|\n结论|\Z)", body, flags=re.S)
    cm = re.search(r"结论[:：]?\s*(.+?)(?=\n\n|\n#|\Z)", body, flags=re.S)
    conclusion = cm.group(1).strip() if cm else ""
    tm = re.search(r"(#[^\n]+)\s*$", body)
    tags = tm.group(1).strip() if tm else ""
    return (title, cover, [p.strip().replace("\n", "") for p in points],
            conclusion.strip().replace("\n", ""), tags, kicker, big, source, ending)


def new_canvas(bg=PAPER):
    fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    return fig, ax


def _vis_width(s):
    """中文/全角按 1.0 个单位，英文/数字/半角按 0.55 个单位估算视觉宽度。"""
    return sum(1.0 if ord(ch) > 0x2E80 else 0.55 for ch in s)


def label(ax, x, y, text, size=15, color=INK, weight="normal", va="top", linesp=1.55):
    """按视觉宽度与字号折行，优先在标点后断行；返回占用到的 y 坐标。"""
    if size >= 24:
        max_units = 12.5
    elif size >= 16:
        max_units = 17
    else:
        max_units = 21
    # 先按标点切段（标点留在前段末尾），再按视觉宽度合并，避免标点出现在行首
    segments = re.split(r"(?<=[，。；：])", text)
    chunks, line = [], ""
    for seg in segments:
        if _vis_width(line) + _vis_width(seg) <= max_units:
            line += seg
            continue
        if line:
            chunks.append(line)
            line = ""
        if _vis_width(seg) > max_units:
            cur = ""
            for ch in seg:
                if cur and _vis_width(cur) + _vis_width(ch) > max_units:
                    chunks.append(cur)
                    cur = ""
                cur += ch
            if cur:
                line = cur
        else:
            line = seg
    if line:
        chunks.append(line)
    cur = y
    unit = size / 72 / H * linesp
    for c in chunks:
        ax.text(x, cur, c, fontproperties=FP, fontsize=size, color=color,
                fontweight=weight, va=va, ha="left")
        cur -= unit
    return cur


def save(fig, out_dir, idx):
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, f"{idx:02d}.png")
    fig.savefig(p, dpi=DPI, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", p)


def card_cover(title, cover, out_dir, kicker, big, source):
    fig, ax = new_canvas()
    ax.add_patch(plt.Rectangle((0, 0.055), 0.022, 0.89, color=BRICK, transform=ax.transAxes))
    ax.text(0.10, 0.90, kicker, fontproperties=FP, fontsize=12, color=CELADON, va="top")
    y = label(ax, 0.10, 0.83, title, size=27, color=INK, weight="bold", linesp=1.28)
    label(ax, 0.10, y - 0.035, cover, size=15, color=BRICK, linesp=1.5)
    ax.plot([0.10, 0.90], [0.30, 0.30], color="#dddddd", lw=1)
    label(ax, 0.10, 0.265, big, size=20, color=INK, weight="bold", linesp=1.35)
    label(ax, 0.10, 0.155, source, size=11, color=GREY, linesp=1.4)
    ax.text(0.10, 0.055, "AIVC 工作笔记 · 系列", fontproperties=FP, fontsize=10, color=GREY, va="bottom")
    save(fig, out_dir, 1)


def card_points(points, out_dir, img_path=None):
    for i, p in enumerate(points, start=2):
        fig, ax = new_canvas()
        ax.text(0.09, 0.94, f"0{i-1}", fontproperties=FP, fontsize=14, color=BRICK, va="top")
        y = label(ax, 0.09, 0.87, p, size=15.5, color=INK, linesp=1.7)
        if img_path and os.path.exists(img_path) and i == 4:
            im = Image.open(img_path)
            ax.imshow(im, extent=(0.09, 0.91, max(0.12, y - 0.32), max(0.14, y - 0.035)),
                      aspect="auto", zorder=2)
        ax.plot([0.09, 0.91], [0.075, 0.075], color="#dddddd", lw=1)
        ax.text(0.09, 0.055, "来源：VCC 2026 官方总结 / 学习笔记 §七",
                fontproperties=FP, fontsize=9.5, color=GREY, va="bottom")
        save(fig, out_dir, i)


def card_end(conclusion, tags, out_dir, ending, idx=5):
    fig, ax = new_canvas(bg=INK)
    ax.text(0.09, 0.91, "CONCLUSION", fontproperties=FP, fontsize=12, color="#9fd8c5", va="top")
    label(ax, 0.09, 0.85, conclusion, size=17, color="white", linesp=1.7)
    ax.plot([0.09, 0.91], [0.20, 0.20], color="#5b6b78", lw=1)
    ax.text(0.09, 0.16, tags, fontproperties=FP, fontsize=11, color="#9fd8c5", va="top")
    ax.text(0.09, 0.055, ending,
            fontproperties=FP, fontsize=10, color="#8fa3b0", va="bottom")
    save(fig, out_dir, idx)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python make_cards_matplotlib.py <小红书正文md>")
    md = os.path.abspath(sys.argv[1])
    if not os.path.isfile(md):
        raise SystemExit("not found: " + md)
    (title, cover, points, conclusion, tags,
     kicker, big, source, ending) = parse(md)
    cat = os.path.basename(os.path.dirname(md))
    slug = os.path.splitext(os.path.basename(md))[0].replace("-正文", "")
    out_dir = os.path.join(ROOT, "output", "xhs-site", "xhs-cards", cat, slug, "notebook-standalone-hd")
    num = re.match(r"^(\d+)", slug)
    assets = None
    if num:
        base = os.path.join(ROOT, "content", "素材", cat)
        for d in os.listdir(base) if os.path.isdir(base) else []:
            if d.startswith(num.group(1) + "-"):
                dpath = os.path.join(base, d)
                cands = sorted(f for f in os.listdir(dpath)
                               if f.startswith("fig2_") and f.endswith(".png"))
                if cands:
                    assets = os.path.join(dpath, cands[0])
                    break
    card_cover(title, cover, out_dir, kicker, big, source)
    card_points(points, out_dir, assets)
    card_end(conclusion, tags, out_dir, ending)
    print("cards ->", out_dir)


if __name__ == "__main__":
    main()
