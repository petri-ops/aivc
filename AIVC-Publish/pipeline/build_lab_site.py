#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 AIVC 工作笔记 - 多文件静态站点（多层级侧栏 + 内容居中 + 移动抽屉）。

复刻自 D:/1.WorkDir/RedBook/pipeline/build_lab_site.py，做了三处场景适配：
  1. 去掉外部 bioSkills 分类树依赖：分类与笔记直接从 content/笔记/ 扫描，新增笔记自动进站；
  2. 领域分类法改为 AIVC 的 research / mini-aivc / papers（可扩展）；
  3. 站点标题/文案改为 AIVC 中性工作笔记口吻。

样式与前端脚本原样保留在 pipeline/site_assets.py（STYLE / COPY_JS）。
用法：python pipeline/build_lab_site.py       # 环境变量 AIVC_BASE 可覆盖项目根
产物：output/aivc-site/（整段可重建，先删后建；源绝不放在 output/ 内）
"""
import glob as _glob
import html
import json
import os
import re
import shutil
import subprocess as _sp
from datetime import datetime, timedelta, timezone as _tz

import markdown as _md

from site_assets import STYLE, COPY_JS

BASE = os.environ.get("AIVC_BASE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES_ROOT = os.path.join(BASE, "content", "笔记")
SITE = os.path.join(BASE, "output", "aivc-site")
ASSETS = os.path.join(SITE, "assets")

# ---------- 领域分类法：分类目录 -> 领域（新增目录默认归到「方法与评测」）----------
DOMAIN_META = [
    ("领域研究", "#b5482f"),
    ("代码复现", "#2f7d72"),
    ("论文解读", "#4a7a8c"),
    ("方法与评测", "#8e6f9e"),
]
DOMAIN_OF = {
    "research": "领域研究",
    "mini-aivc": "代码复现",
    "papers": "论文解读",
    "methods": "方法与评测",
}
CAT_CN = {
    "research": "领域研究 · 综述拆解",
    "mini-aivc": "代码复现 · Mini-AIVC",
    "papers": "论文解读 · benchmark",
    "methods": "方法与评测",
}

if not os.path.isdir(NOTES_ROOT):
    raise SystemExit(
        "\n[缺少内容源] 未找到笔记目录：\n    %s\n\n"
        "请先建立 content/笔记/<分类>/ 并放入笔记 md，再重跑本脚本。\n" % NOTES_ROOT)


def git_date(rel):
    """笔记真实更新时间 = git 最后提交时间（东八区）。非 git 环境返回 None，页面优雅降级。"""
    try:
        out = _sp.check_output(["git", "log", "-1", "--format=%cI", "--", rel],
                               cwd=BASE, stderr=_sp.DEVNULL).decode().strip()
        if not out:
            return None
        dt = datetime.fromisoformat(out).astimezone(_tz(timedelta(hours=8)))
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return None


def code(path):
    with open(path, "r", encoding="utf-8") as f:
        return html.escape(f.read().rstrip("\n"))


def _parse_fm(raw):
    """解析 YAML frontmatter 或 META 注释块，返回 (meta, 去元数据正文)。"""
    meta = {}
    m = re.search(r"<!--\s*META(.*?)/META\s*-->", raw, flags=re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"\'')
        return meta, raw[:m.start()] + raw[m.end():]
    if raw.startswith("---"):
        fm = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw, re.S)
        if fm:
            for line in fm.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"\'')
            return meta, raw[fm.end():]
    return meta, raw


def load_note(md_path):
    """读取笔记（单一事实源）-> (html, meta, needed_imgs)。
    图片相对路径改写为 ../assets/<basename> 并收集源文件；表格/代码块扩展。"""
    with open(md_path, "r", encoding="utf-8") as f:
        raw = f.read()
    meta, raw = _parse_fm(raw)
    needed = []

    def repl_img(mm):
        rel = mm.group(2)
        src = os.path.normpath(os.path.join(os.path.dirname(md_path), rel))
        if os.path.exists(src):
            needed.append(src)
            return "![%s](../assets/%s)" % (mm.group(1), os.path.basename(src))
        return mm.group(0)

    raw = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, raw)
    out = _md.markdown(raw, extensions=["tables", "fenced_code"])
    out = out.replace("<pre>", '<div class="codewrap"><pre>').replace("</pre>", "</pre></div>")
    out = re.sub(r"<p>\s*(<img[^>]*>)\s*</p>", r"<figure>\1</figure>", out)
    # masthead 已渲染标题，去掉正文首个 H1 与其后的引导段，避免重复
    if meta.get("标题") or meta.get("title"):
        out = re.sub(r"^<h1>.*?</h1>\s*", "", out, count=1, flags=re.S)
        out = re.sub(r"^<p>.*?</p>\s*(<hr>\s*)?", "", out, count=1, flags=re.S)
    return out, meta, needed


# ---------- 扫描笔记：分类/编号/标题，站点与侧栏共用同一份元数据 ----------
cats = []
notes = {}          # cat -> [(num, slug, title, subtitle, path)]
all_need = []
for name in sorted(os.listdir(NOTES_ROOT)):
    cdir = os.path.join(NOTES_ROOT, name)
    if not os.path.isdir(cdir) or name.startswith("."):
        continue
    items = []
    for p in sorted(_glob.glob(os.path.join(cdir, "*.md"))):
        basename = os.path.basename(p)
        if basename.startswith("_"):             # 模板文件不进站点
            continue
        if "-正文" in basename:                  # 小红书发布稿不进站点
            continue
        raw = open(p, "r", encoding="utf-8").read()
        meta, _ = _parse_fm(raw)
        title = meta.get("标题") or meta.get("title") or ""
        if not title:
            h1 = re.search(r"^#\s+(.+)$", raw, flags=re.M)
            title = h1.group(1).strip() if h1 else os.path.splitext(os.path.basename(p))[0]
        subtitle = meta.get("副标题") or meta.get("subtitle") or ""
        num_match = re.match(r"^(\d+)", os.path.basename(p))
        num = num_match.group(1) if num_match else "000"
        slug = os.path.splitext(os.path.basename(p))[0]
        items.append((num, slug, title, subtitle, p))
    if items:
        cats.append((name, len(items)))
        notes[name] = items

NCAT = len(cats)
NTOTAL = sum(n for _, n in cats)
DONE = set(notes.keys())
NDOMAIN = len({DOMAIN_OF.get(c, "方法与评测") for c, _ in cats})
dmap = {}
for name, n in cats:
    dmap.setdefault(DOMAIN_OF.get(name, "方法与评测"), []).append((name, n))

TREE = {"name": "AIVC", "children": []}
for dname, dcolor in DOMAIN_META:
    TREE["children"].append({
        "name": dname, "color": dcolor,
        "children": [
            {"name": c, "value": n, "done": True,
             "link": "%s/index.html" % c,
             "skills": [s for _, s, _, _, _ in notes.get(c, [])]}
            for c, n in sorted(dmap.get(dname, []))
        ],
    })
TREE_JSON = json.dumps(TREE, ensure_ascii=False)

CAT_MAP = "".join(
    '<span class="chip chip-done" title="%s">%s <b>x%d</b></span>'
    % (CAT_CN.get(name, name), name, n) for name, n in cats)


def sidebar(active, prefix=""):
    s = '<aside class="side" id="side"><div class="brand">AIVC / NOTE</div>'
    s += '<nav class="sidenav" aria-label="站点导航">'
    s += '<a class="%s" href="%sindex.html">笔记首页</a>' % ('cur' if active == 'index' else '', prefix)
    for dname, dcolor in DOMAIN_META:
        items = dmap.get(dname, [])
        if not items:
            continue
        dom_active = any(c == active for c, _ in items)
        dtot = sum(n for _, n in items)
        s += '<details class="navgrp%s" data-key="D:%s"><summary><span class="dot" style="background:%s"></span>%s<span class="cnt">×%d</span></summary>' % (
            ' open' if dom_active else '', dname, dcolor, dname, dtot)
        for cname, cn in items:
            is_active = (cname == active or active.startswith(cname + "/"))
            s += '<details class="navsub%s" data-key="C:%s"><summary class="%s">%s<span class="cnt">×%d</span></summary>' % (
                ' open' if is_active else '', cname, 'cur' if is_active else '', cname, cn)
            for num, slug, title, _sub, _p in notes[cname]:
                key = "%s/%s" % (cname, slug)
                s += '<a class="sub %s" href="%s%s/%s.html">%s · %s</a>' % (
                    'cur' if active == key else '', prefix, cname, slug, num,
                    html.escape(title[:22]))
            s += '</details>'
        s += '</details>'
    s += '</nav></aside>'
    return s


def page(prefix, active, content_html):
    return ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>AIVC · 工作笔记</title>\n'
            '<link rel="stylesheet" href="%sstyle.css">\n'
            '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css">\n'
            '</head>\n<body>\n' % prefix
            + sidebar(active, prefix)
            + '<button class="menubtn" id="menubtn" aria-label="菜单">☰</button>'
            + '<div class="content"><div class="wrap">' + content_html + '</div></div>'
            + '<button class="totop" id="totop">↑</button>' + COPY_JS + '</body></html>')


# ---------- 首页 ----------
idx = '<div class="masthead"><div class="kicker">AIVC / NOTE</div><h1>AI 虚拟细胞 · 工作笔记</h1>'
idx += '<p class="sub">从全景综述到 Mini-AIVC 复现，用证据拆解技术、数据、评测与产业进展</p>'
idx += ('<p class="lead">这不是 AI 生成的演示稿。以 <strong>AIVC 研究进展全景综述</strong>为地图，'
        '以 <strong>Mini-AIVC</strong> 的可复现代码为锚点，以 <strong>三篇评测论文</strong>为参照——'
        '记录什么已经跑通、什么仍是示范、什么只是叙事。中性、证据驱动、可追溯。</p></div>')
idx += '<section id="overview"><div class="sec-kicker">OVERVIEW</div><h2>这个工作台记什么</h2>'
idx += ('<div class="stats"><div class="stat"><div class="v">%d</div><div class="l">个分类</div></div>'
        '<div class="stat"><div class="v">%d</div><div class="l">篇笔记</div></div>'
        '<div class="stat"><div class="v">%d</div><div class="l">个领域</div></div>'
        '<div class="stat"><div class="v">3</div><div class="l">篇评测论文</div></div></div>'
        % (NCAT, NTOTAL, NDOMAIN))
idx += ('<div class="note"><b>立场</b>：AIVC 的价值是「让实验更聪明」，而不是「让实验消失」。'
        'L1 能用、L2 攻关、L3–L4 仍是示范；纯端到端模型暂时没跑赢混合方法。</div>')
idx += ('<p style="margin-top:14px;">方法论：<strong>真实文献 → 真实代码 → 真实数据 → 真实评测 → 写进笔记</strong>。'
        '每篇笔记从 <code>content/笔记/</code> 单一事实源生成；新增 md 后重跑构建脚本即可。从左侧目录进入任意分支。</p></section>')

TREEMAP_JS = """(function(){
  const TREE = %s;
  const tip = document.getElementById('tm-tip');
  const WRAP = document.querySelector('.tm-wrap');
  const W = 920, H = 460, PADTOP = 20, PIN = 3;
  const root = d3.hierarchy(TREE)
    .sum(function(d){ return d.value || 0; })
    .sort(function(a,b){ return b.value - a.value; });
  d3.treemap().size([W, H]).paddingOuter(2).paddingTop(PADTOP).paddingInner(PIN)(root);
  const svg = d3.select('#tm').append('svg')
    .attr('viewBox','0 0 '+W+' '+H).attr('preserveAspectRatio','xMidYMid meet')
    .style('width','100%%').style('height','auto').style('display','block');
  root.children.forEach(function(d){
    svg.append('text').attr('x', d.x0 + 6).attr('y', d.y0 + 14)
      .attr('fill', d.data.color).attr('font-size', 13).attr('font-weight', 700)
      .text(d.data.name + '  ·  ' + d.value);
  });
  root.leaves().forEach(function(leaf){
    const c = leaf.data, d = leaf.parent.data;
    const w = leaf.x1 - leaf.x0, h = leaf.y1 - leaf.y0;
    if (w < 1 || h < 1) return;
    const base = d3.color(d.color);
    const sibs = leaf.parent.children;
    const frac = sibs.length > 1 ? sibs.indexOf(leaf) / (sibs.length - 1) : 0;
    const fill = base.brighter(0.2 + frac * 0.9).formatHex();
    const rect = svg.append('rect')
      .attr('x', leaf.x0).attr('y', leaf.y0).attr('width', w).attr('height', h)
      .attr('fill', fill).attr('stroke', '#fff').attr('stroke-width', 1).attr('rx', 2)
      .attr('stroke', c.done ? '#ef4444' : '#fff')
      .attr('stroke-width', c.done ? 2.5 : 1)
      .style('cursor', c.link ? 'pointer' : 'default');
    if (w > 46 && h > 24){
      svg.append('text').attr('x', leaf.x0 + 5).attr('y', leaf.y0 + (h > 34 ? 16 : h / 2 + 4))
        .attr('fill', '#23211c').attr('font-size', 12).attr('font-weight', 600).text(c.name);
    }
    rect.on('mousemove', function(e){
      const wr = WRAP.getBoundingClientRect();
      tip.style.display = 'block';
      let mx = e.clientX - wr.left + 14, my = e.clientY - wr.top + 14;
      if (mx + 230 > wr.width) mx = wr.width - 230;
      tip.style.left = mx + 'px'; tip.style.top = my + 'px';
      tip.innerHTML = '<b>' + c.name + '</b><br>领域：' + d.name + '<br>笔记数：×' + c.value;
    }).on('mouseleave', function(){ tip.style.display = 'none'; })
      .on('click', function(){ if (c.link) window.location.href = c.link; });
  });
})();""" % TREE_JSON

legend = "".join(
    '<span class="tm-lg"><i style="background:%s"></i>%s <b>%d</b></span>'
    % (color, name, sum(n for c, n in dmap.get(name, [])))
    for name, color in DOMAIN_META if dmap.get(name))
idx += ('<section id="map"><div class="sec-kicker">CATEGORY MAP</div><h2>类别地图 · 领域全景</h2>'
        '<p class="sec-one">%d 个分类、共 %d 篇笔记，归入 <b>%d 个领域</b>。'
        '<b>色块面积 = 笔记数</b>，<b>颜色 = 所属领域</b>；<b>悬停</b>查看明细，点击色块进入分类页。</p>'
        '<div class="tm-wrap"><div id="tm"></div><div class="tm-tip" id="tm-tip"></div></div>'
        '<div class="tm-legend">%s</div>'
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>'
        '<script>%s</script></section>') % (NCAT, NTOTAL, NDOMAIN, legend, TREEMAP_JS)
idx += ('<footer><p>内容基于公开论文 / 预印本 / 公司披露；未同行评议部分已标注。'
        '本页由 <code>pipeline/build_lab_site.py</code> 从 content/笔记/ 全量重建。</p>'
        '<p>AIVC 工作笔记 · 持续更新中</p></footer>')
idx = page("", "index", idx)


def cat_page(cat):
    items = notes.get(cat, [])
    h = '<div class="crumb"><a href="../index.html">笔记首页</a> › %s</div>' % cat
    h += ('<div class="masthead"><div class="sec-kicker">CATEGORY</div><h1>%s</h1>'
          '<p class="sub">%s · %d 篇笔记</p></div>'
          % (CAT_CN.get(cat, cat), CAT_CN.get(cat, cat), len(items)))
    h += '<div class="sklist">'
    for num, slug, title, _sub, _p in items:
        upd = git_date(os.path.relpath(_p, BASE).replace("\\", "/"))
        upd_html = '<span class="upd-inline">更新于 %s</span>' % upd if upd else ''
        h += '<a href="%s.html"><span>%s · %s%s</span><span class="tag tag-done">NOTE %s</span></a>' % (
            slug, num, html.escape(title), upd_html, num)
    h += '</div><div class="todo" style="margin-top:18px;"><p style="margin:0;">'
    h += '新增笔记只需在 <code>content/笔记/%s/</code> 放入 md，重跑构建脚本后本页自动更新。</p></div>' % cat
    h += '<footer><p><a href="../index.html">← 返回笔记首页</a></p></footer>'
    return page("../", cat, h)


def note_page(cat, num, slug, title, subtitle, body_html, updated):
    c = '<div class="crumb"><a href="../index.html">笔记首页</a> › <a href="%s/index.html">%s</a> › %s</div>' % (
        cat, CAT_CN.get(cat, cat), slug)
    c += '<div class="masthead"><div class="sec-kicker">NOTE %s</div><h1>%s</h1><p class="sub">%s</p>' % (
        num, html.escape(title), html.escape(subtitle))
    if updated:
        c += '<p class="upd">更新于 %s</p>' % updated
    c += '</div>' + body_html
    c += '<footer><p><a href="%s/index.html">← 返回 %s</a></p></footer>' % (cat, CAT_CN.get(cat, cat))
    return page("../", "%s/%s" % (cat, slug), c)


# ---------- 写出（先删后建，output/ 为纯产物）----------
built = []
for cat, items in notes.items():
    for num, slug, title, subtitle, p in items:
        body, meta, need = load_note(p)
        all_need += need
        upd = git_date(os.path.relpath(p, BASE).replace("\\", "/"))
        built.append((cat, num, slug, title, subtitle, p, body, upd))

shutil.rmtree(SITE, ignore_errors=True)
os.makedirs(ASSETS)
for cat, _ in cats:
    os.makedirs(os.path.join(SITE, cat))
for _src in sorted(set(all_need)):
    shutil.copy(_src, os.path.join(ASSETS, os.path.basename(_src)))
with open(os.path.join(SITE, "style.css"), "w", encoding="utf-8") as f:
    f.write(STYLE)
with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as f:
    f.write(idx)
for cat, _ in cats:
    with open(os.path.join(SITE, cat, "index.html"), "w", encoding="utf-8") as f:
        f.write(cat_page(cat))
for cat, num, slug, title, subtitle, p, body, upd in built:
    with open(os.path.join(SITE, cat, slug + ".html"), "w", encoding="utf-8") as f:
        f.write(note_page(cat, num, slug, title, subtitle, body, upd))
print("站点已生成 -> " + SITE)
for root, _, files in os.walk(SITE):
    for fn in sorted(files):
        fp = os.path.join(root, fn)
        print("  %s  (%d KB)" % (os.path.relpath(fp, SITE), os.path.getsize(fp) // 1024))
