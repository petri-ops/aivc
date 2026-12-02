# -*- coding: utf-8 -*-
"""生成小红书发布台 (output/xhs-site/index.html)。
合规定位: 仅做"发布前内容装配", 实际发布由用户本人在官方创作服务平台完成。
不调用任何小红书接口、不模拟登录、不逆向。
仓库外产物(output/ 已 gitignore), 不进库。
"""
import os, re, glob, json

try:
    import markdown as _md
    _HAVE_MD = True
except Exception:
    _HAVE_MD = False

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, "output/xhs-site/xhs-cards")
NOTES = os.path.join(ROOT, "content/笔记")
OUT_DIR = os.path.join(ROOT, "output/xhs-site")
OUT_HTML = os.path.join(OUT_DIR, "index.html")

CATS = ["research", "mini-aivc", "papers", "methods"]
CAT_CN = {"research": "领域研究 research",
          "mini-aivc": "代码复现 mini-aivc",
          "papers": "论文解读 papers",
          "methods": "方法与评测 methods"}


def extract(md_path):
    raw0 = open(md_path, encoding="utf-8").read()
    # 标题建议优先从 META 注释块取（小红书专用短标题，≤20字）；注释稍后被整段删除，须先抓取
    meta_title = None
    m = re.search(r"标题建议:\s*([^\n]+)", raw0)
    if m:
        meta_title = m.group(1).strip()
    raw = re.sub(r"<!--.*?-->", "", raw0, flags=re.S)
    # ---- frontmatter (YAML: --- ... ---) ----
    fm_title, fm_tags = None, []
    fm = re.match(r"^\s*---\s*\n(.*?)\n---\s*\n", raw, re.S)
    if fm:
        for line in fm.group(1).split("\n"):
            km = re.match(r"\s*(title|tags)\s*:\s*(.*)", line)
            if not km:
                continue
            k, v = km.group(1), km.group(2).strip()
            if k == "title":
                fm_title = v.strip().strip('"').strip("'")
            elif k == "tags":
                v = v.strip().strip("[]")
                toks = re.findall(r'"([^"]*)"|\'([^\']*)\'|([^,\s]+)', v)
                fm_tags = [a or b or c for (a, b, c) in toks]
        raw = raw[fm.end():]
    # ---- 兼容 标题建议 以纯文本行（非注释块）出现的情况 ----
    for l in raw.split("\n"):
        mm = re.match(r"\s*标题建议:\s*(.+)", l)
        if mm:
            meta_title = meta_title or mm.group(1).strip()
            break
    lines = [l.rstrip() for l in raw.split("\n")]
    # ---- tags ----
    tags = list(fm_tags)
    if not tags:
        for l in lines:
            s = l.strip()
            if s.startswith("#") and re.search(r"[\u4e00-\u9fffA-Za-z0-9]", s):
                toks = re.findall(r"#[\u4e00-\u9fffA-Za-z0-9_]+", s)
                if toks:
                    tags.extend(toks)
    tags = list(dict.fromkeys(tags))
    tags = [t if t.startswith("#") else "#" + t for t in tags]
    ne = [l for l in lines if l.strip()]
    # 标题优先级：META 标题建议（小红书短标题）> YAML title > 首个 H1 > 首行
    title = meta_title or fm_title
    if not title:
        for l in ne:
            if l.lstrip().startswith("# "):
                title = l.lstrip()[2:].strip()
                break
    if not title and ne:
        title = ne[0].strip()
    body = []
    seen_h1 = False
    for l in ne:
        s = l.strip()
        if title and (s == title or (s.startswith("# ") and s[2:].strip() == title)):
            continue
        # 跳过长笔记的目录编号 H1（如「# 008｜bioSkills ...」），它只是编号标题、不进正文
        if (not seen_h1) and s.startswith("# "):
            seen_h1 = True
            continue
        if s.startswith("封面文案"):
            continue
        if s == "---":
            continue
        # 只跳过 markdown ATX 标题行（# 后紧跟空格，如 "# 标题"/"## 小标题"）；
        # 话题标签行（#生信 #生物信息学… # 后紧跟非空格字符）属于正文，原样保留
        if re.match(r"^#{1,6}\s", s):
            continue
        body.append(l.strip())
    return title or "", "\n\n".join(body).strip(), tags


def _match_num(path, num):
    mm = re.match(r".*?(\d{3})-", os.path.basename(path))
    return bool(mm and mm.group(1) == num)


def find_md(cat, num):
    for m in glob.glob(os.path.join(NOTES, cat, "*小红书*-正文.md")):
        if _match_num(m, num):
            return m
    return None


def find_trial_md(cat, num):
    """出图源稿：真实试用版 md（内容全），不是小红书精简版。"""
    for m in glob.glob(os.path.join(NOTES, cat, "*真实试用*.md")):
        if _match_num(m, num):
            return m
    return None


def strip_frontmatter(text):
    m = re.match(r"^\s*---\s*\n.*?\n---\s*\n", text, re.S)
    if m:
        text = text[m.end():]
    # 去掉 HTML 注释（含 META 标题建议块），避免渲染成可见文字
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return text


def render_md(path):
    """把 md 文档预渲染为 HTML，随数据内嵌（文档视图用）。失败则退化为 <pre>。"""
    if not path:
        return ""
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if not os.path.isfile(p):
        return ""
    try:
        text = open(p, encoding="utf-8").read()
    except Exception:
        return ""
    text = strip_frontmatter(text)
    # 文档视图图片：相对路径 ../../素材/（或 ../素材/）改写为基于仓库根的
    # 绝对 web 路径 /content/素材/，使 http 服务（根=ROOT）能正确伺服素材图。
    # 否则内嵌进 /output/xhs-site/index.html 后浏览器按服务根解析会 404。
    text = re.sub(r'\]\(((?:\.\./)+)素材/', r'](/content/素材/', text)
    if _HAVE_MD:
        try:
            return _md.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        except Exception:
            pass
    return "<pre>" + text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") + "</pre>"


DEFAULT_VARIANT = "notebook-standalone-hd"

records = []
for cat in CATS:
    cat_dir = os.path.join(CARDS, cat)
    if not os.path.isdir(cat_dir):
        continue
    for slug in sorted(os.listdir(cat_dir)):
        slug_dir = os.path.join(cat_dir, slug)
        if not os.path.isdir(slug_dir):
            continue
        # 扫描该 slug 下所有主题变体目录（如 notebook-standalone-hd / minimal-standalone-hd）
        variants = {}
        for v in sorted(os.listdir(slug_dir)):
            vd = os.path.join(slug_dir, v)
            if not os.path.isdir(vd):
                continue
            pngs = sorted(f for f in os.listdir(vd) if f.lower().endswith(".png"))
            if pngs:
                variants[v] = [f"xhs-cards/{cat}/{slug}/{v}/{p}" for p in pngs]
        if not variants:
            continue
        num = slug[:3]
        md = find_md(cat, num)
        trial = find_trial_md(cat, num)
        title, body, tags = extract(md) if md else ("", "", [])
        def_v = DEFAULT_VARIANT if DEFAULT_VARIANT in variants else sorted(variants)[0]
        rel_imgs = variants[def_v]
        # 文档视图：优先渲染「真实试用版」全文档，缺失则退回小红书版
        doc_src = trial if trial else (os.path.relpath(md, ROOT) if md else "")
        md_html = render_md(trial if trial else md)
        records.append({
            "cat": cat, "cat_cn": CAT_CN[cat], "num": num, "slug": slug,
            "title": title, "body": body, "tags": tags,
            "imgs": rel_imgs, "n": len(rel_imgs),
            "variants": variants, "defVariant": def_v,
            "md": os.path.relpath(md, ROOT) if md else "",
            "trial": trial.replace(os.sep, "/") if trial else "",
            "doc_src": doc_src.replace(os.sep, "/") if doc_src else "",
            "md_html": md_html,
            "dir": os.path.join(CARDS, cat, slug, def_v).replace(os.sep, "/"),
        })

records.sort(key=lambda r: (CATS.index(r["cat"]), int(r["num"])))
os.makedirs(OUT_DIR, exist_ok=True)
data_json = json.dumps(records, ensure_ascii=False)
# 防止文档 HTML 中的 </script> 提前闭合本页脚本块
data_json = data_json.replace("</script>", "<\\/script>")

html = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>小红书发布台 · AIVC</title>
<style>
:root{--brick:#b5482f;--celadon:#2f7d72;--ink:#222;--mut:#777;--bg:#f7f5f2;--card:#fff;border:1px solid #e7e2db}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink)}
header{background:linear-gradient(90deg,var(--brick),var(--celadon));color:#fff;padding:14px 20px;display:flex;justify-content:space-between;align-items:center}
header h1{font-size:18px;margin:0}
header .note{font-size:12px;opacity:.9}
.steps{background:#fff7f3;color:var(--brick);font-size:13px;padding:8px 20px;border-bottom:1px solid #e7e2db}
.wrap{display:flex;height:calc(100vh - 100px);position:relative}
.side{width:280px;background:#fff;border-right:1px solid #e7e2db;overflow:auto;padding:10px}
.side h3{font-size:13px;color:var(--celadon);margin:14px 8px 6px}
.item{padding:8px 10px;border-radius:8px;cursor:pointer;font-size:13px;display:flex;justify-content:space-between;gap:10px;align-items:center}
.item:hover{background:#f0ede8}
.item.active{background:#fbeae5;color:var(--brick);font-weight:600}
.item .n{color:var(--mut);font-size:11px;flex:none}
.item .cp{background:none;border:none;cursor:pointer;font-size:13px;padding:1px 5px;color:var(--mut);flex:none;line-height:1}
.item .cp:hover{color:var(--brick)}
.item .tt{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1}
.main{flex:1;overflow:auto;padding:20px}
.panel{max-width:760px;margin:0 auto}
.tabs{display:flex;gap:10px;margin-bottom:14px}
.tab{background:#fff;border:1px solid #e7e2db;border-radius:20px;padding:8px 18px;font-size:13px;font-weight:600;color:var(--mut);cursor:pointer}
.tab.on{background:linear-gradient(90deg,var(--brick),var(--celadon));color:#fff;border-color:transparent}
.view{max-width:760px;margin:0 auto}
.md-doc{font-size:14px;line-height:1.75;color:#2a2a2a}
.md-doc>:first-child{margin-top:0}
.md-doc h1,.md-doc h2,.md-doc h3,.md-doc h4{color:var(--celadon);margin:18px 0 8px;line-height:1.3}
.md-doc h1{font-size:20px}.md-doc h2{font-size:17px;border-left:4px solid var(--brick);padding-left:10px}.md-doc h3{font-size:15px}
.md-doc p{margin:8px 0}
.md-doc ul,.md-doc ol{margin:8px 0 8px 22px;padding:0}
.md-doc li{margin:3px 0}
.md-doc code{background:#f1efec;padding:1px 6px;border-radius:4px;font-family:Consolas,Menlo,monospace;font-size:13px}
.md-doc pre{background:#2b2b2b;color:#e8e8e8;padding:12px 14px;border-radius:8px;overflow:auto;font-size:13px;line-height:1.5}
.md-doc pre code{background:none;color:inherit;padding:0}
.md-doc blockquote{margin:10px 0;padding:6px 14px;border-left:3px solid #ccc;color:#666;background:#faf9f7}
.md-doc table{border-collapse:collapse;margin:10px 0;font-size:13px;width:100%}
.md-doc th,.md-doc td{border:1px solid #e0dcd4;padding:6px 9px;text-align:left}
.md-doc th{background:#f3f0ec}
.md-doc a{color:var(--celadon)}
.md-doc img{max-width:100%;border:1px solid #e0dcd4;border-radius:6px}
.md-doc hr{border:none;border-top:1px solid #e7e2db;margin:14px 0}
.cover{width:300px;border:1px solid #e0dcd4;border-radius:10px;display:block;margin:0 auto 14px;cursor:zoom-in}
.thumbs{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 18px}
.thumbs img{width:84px;height:112px;object-fit:cover;border:1px solid #e0dcd4;border-radius:6px;cursor:pointer}
.thumbs img:hover{border-color:var(--brick)}
.thumbs img.active{border-color:var(--brick);box-shadow:0 0 0 2px var(--brick)}
label{font-size:12px;color:var(--mut);display:block;margin:14px 0 4px}
input.title{width:100%;padding:9px 10px;border:1px solid #ddd;border-radius:8px;font-size:15px}
textarea{width:100%;min-height:230px;padding:10px;border:1px solid #ddd;border-radius:8px;font-size:14px;line-height:1.6;resize:vertical}
.tags{margin:6px 0 0}
.chip{display:inline-block;background:#eef5f3;color:var(--celadon);border:1px solid #cfe5e0;padding:3px 9px;border-radius:14px;font-size:12px;margin:3px 4px 0 0}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0}
button{font-family:inherit;cursor:pointer;border:none;border-radius:8px;padding:9px 14px;font-size:13px;font-weight:600}
.b-copy{background:var(--celadon);color:#fff}
.b-all{background:var(--brick);color:#fff}
.b-go{background:#111;color:#fff}
button:active{transform:translateY(1px)}
.planner{background:#fff;border:1px solid #e7e2db;border-radius:10px;padding:14px;margin-top:22px}
.planner h4{margin:0 0 10px;color:var(--brick)}
.planner .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.planner input{padding:6px 8px;border:1px solid #ddd;border-radius:6px}
.planner ol{margin:8px 0 0;padding-left:20px;font-size:13px;color:#444;max-height:220px;overflow:auto}
.msg{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:#222;color:#fff;padding:10px 18px;border-radius:20px;font-size:13px;opacity:0;transition:.25s;pointer-events:none}
.msg.show{opacity:1}
.empty{color:var(--mut);text-align:center;margin-top:80px}
.grip{position:absolute;top:0;bottom:0;left:280px;width:5px;cursor:col-resize;z-index:5}
.grip:hover{background:var(--brick)}
.lb{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:50}
.lb.show{display:flex}
.lb img{max-width:86vw;max-height:92vh;border-radius:8px;box-shadow:0 12px 48px rgba(0,0,0,.6)}
.lb .nav{position:absolute;top:50%;transform:translateY(-50%);width:46px;height:46px;border-radius:50%;background:rgba(255,255,255,.16);color:#fff;font-size:24px;line-height:44px;text-align:center;cursor:pointer;user-select:none}
.lb .nav:hover{background:var(--brick)}
.lb .prev{left:24px}.lb .next{right:24px}
.lb .cnt{position:absolute;top:18px;left:50%;transform:translateX(-50%);color:#fff;font-size:13px;background:rgba(0,0,0,.45);padding:4px 12px;border-radius:14px}
.sec{background:#fff;border:1px solid #e7e2db;border-radius:10px;padding:14px 16px;margin:0 0 16px}
.sec h4{margin:0 0 10px;font-size:13px;color:var(--celadon);display:flex;align-items:center;gap:7px}
.sec h4 .dot{width:8px;height:8px;border-radius:50%;background:var(--brick);flex:none}
.sec h4 .vtag{font-size:11px;font-weight:600;color:var(--brick);background:#fbeae5;border-radius:10px;padding:2px 8px;margin-left:auto}
.hint{font-size:12px;color:#999;margin-top:5px}
.ai-head .apiset-mini{margin-left:auto;background:#fff;border:1px solid #cfe5e0;color:var(--celadon);border-radius:8px;padding:4px 10px;font-size:11px;font-weight:600;cursor:pointer}
.ai-head .apiset-mini:hover{background:#eef5f3}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;align-items:center;justify-content:center;z-index:60}
.modal.show{display:flex}
.modal .box{background:#fff;border-radius:12px;width:460px;max-width:92vw;padding:20px;box-shadow:0 16px 60px rgba(0,0,0,.4)}
.modal .box h3{margin:0 0 14px;color:var(--brick);font-size:15px}
.fld{margin-bottom:12px}
.fld label{display:block;margin:0 0 4px;font-size:12px;color:var(--mut)}
.fld input{width:100%;padding:8px 10px;border:1px solid #ddd;border-radius:7px;font-size:13px;font-family:inherit}
.modal .acts{display:flex;gap:10px;justify-content:flex-end;margin-top:6px}
.modal .acts button{padding:8px 16px}
.warn{font-size:12px;color:#a0432f;margin-top:4px;line-height:1.5}
.ai-zone{margin-top:16px;background:#fbfaf8;border:1px solid #ece7e0;border-radius:9px;padding:13px 14px}
.ai-zone .ai-head{font-size:12px;color:var(--celadon);font-weight:700;display:flex;align-items:center;gap:6px;margin-bottom:9px}
.ai-bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0 0}
.ai-bar .spacer{flex:1}
.ai-bar select{padding:9px 10px;border:1px solid #ddd;border-radius:8px;font-size:13px;font-family:inherit;background:#fff;min-width:134px}
.b-ai{background:linear-gradient(90deg,var(--brick),var(--celadon));color:#fff;padding:9px 18px}
.b-ai:disabled{opacity:.55;cursor:wait}
.ai-custom{width:100%;padding:11px 12px;border:1px solid #ddd;border-radius:8px;font-size:14px;font-family:inherit}
.result{margin-top:10px;border:1px dashed var(--celadon);border-radius:8px;padding:10px 12px;font-size:13px;line-height:1.65;display:none;max-height:300px;overflow:auto;background:#f6fbfa;color:#333}
.result.show{display:block}
.result-bar{display:flex;justify-content:flex-end;margin-bottom:6px}
.cp-mini{font-size:11px;padding:3px 10px;border:1px solid var(--celadon);background:#fff;color:var(--celadon);border-radius:6px;cursor:pointer}
.cp-mini:hover{background:var(--celadon);color:#fff}
.result-body{white-space:normal;word-break:break-word}
.result-body h1,.result-body h2,.result-body h3{margin:.35em 0 .3em;line-height:1.3;color:var(--brick)}
.result-body h1{font-size:1.15em}.result-body h2{font-size:1.08em}.result-body h3{font-size:1em}
.result-body ul,.result-body ol{margin:.35em 0;padding-left:1.4em}
.result-body li{margin:.15em 0}
.result-body code{background:#eef3f2;padding:1px 5px;border-radius:3px;font-family:Consolas,Menlo,monospace;font-size:.92em}
.result-body blockquote{margin:.35em 0;padding:.2em .8em;border-left:3px solid #cfd9d6;color:#6a7b77}
.result-body a{color:var(--celadon)}
.result-body strong{color:#222}
.theme-state{font-size:12px;margin-top:9px;padding:7px 10px;border-radius:7px;line-height:1.5}
.theme-state.ok{background:#eef5f3;color:var(--celadon)}
.theme-state.miss{background:#fdf3f0;color:var(--brick)}
#regenLog{font-family:Consolas,Menlo,monospace;font-size:12px;line-height:1.55;background:#2b2b2b;color:#d8e8e4;border-color:#444;max-height:190px}
.tgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.tcard{border:1px solid #e0dcd4;border-radius:9px;padding:8px;cursor:pointer;background:#fff;transition:.15s}
.tcard:hover{border-color:var(--celadon)}
.tcard.on{border-color:var(--brick);box-shadow:0 0 0 2px rgba(181,72,47,.18)}
.tpv{height:76px;border-radius:6px;border:1px solid rgba(0,0,0,.08);padding:8px;overflow:hidden;position:relative}
.tpv .tbar{height:7px;width:56%;border-radius:3px;margin-bottom:7px}
.tpv .tl{height:4px;border-radius:2px;margin-bottom:4px;opacity:.5}
.tpv .tchip{position:absolute;left:8px;bottom:8px;height:9px;width:36%;border-radius:3px}
.tpv img{width:100%;height:100%;object-fit:cover;object-position:top center;border-radius:4px;display:block}
.tcard .tn{font-size:12px;font-weight:700;margin-top:7px}
.tcard .th{font-size:11px;color:var(--mut);margin-top:1px}
.tcard .ts{font-size:11px;margin-top:4px;font-weight:600}
.tcard .ts.ok{color:var(--celadon)}
.tcard .ts.no{color:#a9a29a}
</style></head>
<body>
<header><h1>小红书发布台 · AIVC</h1><span class="note">合规半自动：文案+卡片已备好，发布由你本人在官方创作服务平台完成</span></header>
<div class="steps">① 选笔记 → ② 复制标题 / 正文 → ③ 复制图片路径去上传 → ④ 打开发布页粘贴并定时（发布动作由你本人完成）<span id="fileHint"></span></div>
<div class="wrap">
<div class="side" id="side"></div><div class="grip" id="grip" title="拖动调整宽度"></div>
<div class="main"><div class="panel" id="panel">
  <div class="tabs">
    <button class="tab on" id="tabXhs" onclick="switchTab('xhs')">📱 小红书发布</button>
    <button class="tab" id="tabMd" onclick="switchTab('md')">📄 Markdown 文档</button>
  </div>
  <div id="xhsContent"><div class="view"><div class="empty">← 选择左侧一篇笔记</div></div></div>
  <div id="mdContent" style="display:none"></div>
</div></div>
</div>
<div class="msg" id="msg"></div>
<div class="lb" id="lb" onclick="closeLb()"><div class="cnt" id="lbcnt"></div><div class="nav prev" onclick="event.stopPropagation();lbNav(-1)" title="上一张（←）">‹</div><img id="lbimg" src="" onclick="event.stopPropagation()"><div class="nav next" onclick="event.stopPropagation();lbNav(1)" title="下一张（→）">›</div></div>
<div class="modal" id="setModal" onclick="if(event.target===this)closeSettings()">
  <div class="box">
    <h3>⚙ LLM API 设置（仅存本浏览器）</h3>
    <div class="fld"><label>Base URL（OpenAI 兼容，如 https://api.openai.com/v1）</label><input id="setBase" placeholder="https://api.openai.com/v1"></div>
    <div class="fld"><label>API Key（仅存于本机 localStorage，不外传、不入库）</label><input id="setKey" type="password" placeholder="sk-..."></div>
    <div class="fld"><label>模型名（如 gpt-4o-mini / deepseek-chat / qwen 系列）</label><input id="setModel" placeholder="gpt-4o-mini"></div>
    <div class="warn">密钥只留在当前浏览器本地。建议使用专用、低权限的 key。改写请求由本页直接发往你填的 Base URL，不经过任何中间服务器，助手也不会记录 key。</div>
    <div class="acts">
      <button class="b-copy" onclick="closeSettings()">取消</button>
      <button class="b-all" onclick="saveSettings()">保存</button>
    </div>
  </div>
</div>
<script>
const DATA = __DATA__;
const FILE = location.protocol === 'file:';
const side=document.getElementById('side'), panel=document.getElementById('panel'), msg=document.getElementById('msg');
function show(m,t){msg.textContent=t;msg.classList.add('show');setTimeout(()=>msg.classList.remove('show'),1400);}
function copy(t){
  if(!t)return;
  if(navigator.clipboard&&window.isSecureContext){
    navigator.clipboard.writeText(t).then(()=>show('已复制 ✓')).catch(()=>fallbackCopy(t));
  }else{ fallbackCopy(t); }
}
function fallbackCopy(t){
  try{
    const ta=document.createElement('textarea');
    ta.value=t;ta.style.position='fixed';ta.style.top='-9999px';ta.style.opacity='0';
    document.body.appendChild(ta);ta.focus();ta.select();
    const ok=document.execCommand('copy');document.body.removeChild(ta);
    show(ok?'已复制 ✓':'复制失败，请手动选择');
  }catch(e){ show('复制失败，请手动选择'); }
}
function esc(s){return (s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function imgErr(e){if(FILE){e.alt='图片被浏览器拦截，请改用 launch_console.bat 打开';e.style.opacity=.35;}}
let cur=null;
function curDir(){ if(!cur||!cur.dir)return ''; const v=curVariant(); if(!v)return cur.dir; const p=cur.dir.split('/'); p[p.length-1]=v; return p.join('/'); }
function copyPath(){ const d=curDir(); if(d){ copy(d); show('图片路径已复制，粘到资源管理器地址栏直达 ✓'); } }
function copyItem(i){ const r=DATA[i]; if(!r)return; const sep=String.fromCharCode(10)+String.fromCharCode(10); const txt=[r.title||'', r.body||'', r.tags.join(' ')].join(sep); copy(txt); show('已复制整篇文案（标题+正文+标签）✓'); }
function renderList(){
  let html='',last='';
  DATA.forEach((r,i)=>{
    if(r.cat!==last){html+=`<h3>${r.cat_cn}</h3>`;last=r.cat;}
    const t=r.title||r.slug;
    html+=`<div class="item" data-i="${i}"><span class="tt" title="${esc(t)}">${esc(t)}</span><span class="n">${r.n}图</span><button class="cp" title="复制整篇文案（标题+正文+标签）" onclick="event.stopPropagation();copyItem(${i})">📋</button></div>`;
  });
  side.innerHTML=html;
  side.querySelectorAll('.item').forEach(el=>el.onclick=()=>select(+el.dataset.i));
}
const THEME_CN={notebook:'雾松笔记',research:'雾蓝实验室',editorial:'柔光浅紫',minimal:'纯净排版'};
// 配色取自 md2card 源码 src/styles/cards/themes/*.css 的真实 CSS 变量
const THEME_META={
  notebook:{cn:'雾松笔记',hint:'绿色 · 清透',surface:'#f8fcf8',primary:'#356c59',on:'#18352a',container:'#c3eed5'},
  research:{cn:'雾蓝实验室',hint:'蓝色 · 精确',surface:'#f8fcfd',primary:'#17667c',on:'#17343e',container:'#c3eaf4'},
  editorial:{cn:'柔光浅紫',hint:'浅紫 · 现代',surface:'#fcf9ff',primary:'#66558f',on:'#201a2a',container:'#e9ddff'},
  minimal:{cn:'纯净排版',hint:'白底 · 正式',surface:'#ffffff',primary:'#303030',on:'#1f1f1f',container:'#e9e9e9'}
};
function themeGridHtml(){
  return Object.keys(THEME_META).map(id=>{
    const m=THEME_META[id];
    const v=(cur&&cur.variants)?Object.keys(cur.variants).find(k=>k.indexOf(id+'-')===0):null;
    const pv=v
      ? `<div class="tpv"><img src="${cur.variants[v][0]}" alt="真实样张" title="真实样张（已生成 ${cur.variants[v].length} 张）"></div>`
      : `<div class="tpv" style="background:${m.surface}">
           <div class="tbar" style="background:${m.primary}"></div>
           <div class="tl" style="background:${m.on};width:88%"></div>
           <div class="tl" style="background:${m.on};width:70%"></div>
           <div class="tl" style="background:${m.on};width:80%"></div>
           <div class="tchip" style="background:${m.container}"></div>
         </div>`;
    const st=v?`<div class="ts ok">✓ 已生成 ${cur.variants[v].length} 张</div>`:`<div class="ts no">未生成</div>`;
    return `<div class="tcard${themeSel===id?' on':''}" onclick="pickTheme('${id}')">${pv}<div class="tn">${m.cn}</div><div class="th">${m.hint}</div>${st}</div>`;
  }).join('');
}
function pickTheme(id){themeSel=id;try{localStorage.setItem('xhs_theme',id);}catch(e){}if(curIdx>=0)select(curIdx);}
let themeSel='notebook';
try{const t=localStorage.getItem('xhs_theme');if(t&&THEME_CN[t])themeSel=t;}catch(e){}
function curVariant(){if(!cur)return null;return Object.keys(cur.variants||{}).find(v=>v.indexOf(themeSel+'-')===0)||null;}
function curImgs(){const v=curVariant();return (v&&cur.variants[v])||cur.imgs||[];}
function updateThemeState(){
  const el=document.getElementById('themeState'); if(!el||!cur)return;
  const v=curVariant();
  el.className='theme-state '+(v?'ok':'miss');
  el.innerHTML=v?`本篇已生成「${THEME_CN[themeSel]}」· ${cur.variants[v].length} 张，下方展示的就是它`
                :`本篇还没有「${THEME_CN[themeSel]}」主题的卡片，点上方按钮生成`;
}
function missingThemes(){return Object.keys(THEME_META).filter(id=>!(cur&&cur.variants&&Object.keys(cur.variants).some(k=>k.indexOf(id+'-')===0)));}
let pollTimer=null;
async function regen(themes){
  if(!cur)return;
  if(FILE){show('重新生成需本地服务：双击 launch_console.bat 启动');return;}
  if(!cur.trial){show('找不到本篇出图源稿（真实试用版 md）');return;}
  const list=themes&&themes.length?themes:[themeSel];
  const btn=document.getElementById('regenBtn'), box=document.getElementById('regenLog');
  const ab=document.getElementById('allThemeBtn');
  if(!btn||btn.disabled)return;
  btn.disabled=true;if(ab)ab.disabled=true;btn.textContent='生成中…';
  box.classList.add('show');box.textContent='已提交（'+list.length+' 个主题），正在启动 md2card 工作台…';
  try{
    const r=await fetch('/api/regen',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({md:cur.trial,theme:themeSel,themes:list,cover:'standalone',hd:true,out:'output/xhs-site/xhs-cards'})});
    const j=await r.json().catch(()=>({ok:false,error:'响应不是 JSON'}));
    if(!j.ok)throw new Error(j.error||('HTTP '+r.status));
    clearInterval(pollTimer);
    pollTimer=setInterval(async()=>{
      let s; try{s=await (await fetch('/api/progress')).json();}catch(e){return;}
      box.textContent=(s.log||[]).slice(-40).join('\n')||'运行中…';
      box.scrollTop=box.scrollHeight;
      if(!s.busy){
        clearInterval(pollTimer);
        btn.disabled=false;if(ab)ab.disabled=false;
        btn.textContent='🚀 用「'+THEME_CN[themeSel]+'」重新生成本篇';
        if(s.ok){show('生成完成，即将刷新 ✓');setTimeout(()=>location.reload(),900);}
        else{show('生成失败，见日志');}
      }
    },1500);
  }catch(e){
    box.textContent='提交失败：'+e.message+'\n\n提示：必须通过 http://127.0.0.1:8899 打开本页（file:// 无法调用本地接口）。';
    btn.disabled=false;if(ab)ab.disabled=false;
    btn.textContent='🚀 用「'+THEME_CN[themeSel]+'」重新生成本篇';
  }
}
function select(i){
  cur=DATA[i];curIdx=i;mainIdx=0;
  document.querySelectorAll('.item').forEach(e=>e.classList.toggle('active',+e.dataset.i===i));
  const imgs=curImgs().map((u,k)=>`<img src="${u}" class="${k===0?'active':''}" onclick="setMain(${k})" title="第${k+1}张 · 点击切换预览" onerror="imgErr(this)">`).join('');
  const chips=cur.tags.map(t=>`<span class="chip">${t}</span>`).join('');
  const xhs=`<div class="view">
    <div class="sec">
      <h4><span class="dot"></span>图片展示区 <span class="vtag">${THEME_CN[themeSel]}</span></h4>
      <img class="cover" id="cover" src="${curImgs()[0]}" alt="预览" onclick="zoom()" title="点击放大查看" onerror="imgErr(this)">
      <div class="thumbs">${imgs}</div>
      <div class="hint">图片按文件名 01→0n 顺序，发布页按住 Shift 多选上传即可，顺序即发布顺序。</div>
    </div>
    <div class="sec">
      <h4><span class="dot"></span>卡片主题与重新生成 <span class="vtag">点卡片切换</span></h4>
      <div class="tgrid">${themeGridHtml()}</div>
      <div class="ai-bar" id="regenBar">
        ${FILE?`<span style="font-size:12px;color:#a0432f">🔌 重新生成 / 换主题需本地服务：双击 <b>launch_console.bat</b> 启动（会自动打开正确地址）</span>`
          :`${missingThemes().length?`<button class="b-copy" id="allThemeBtn" onclick="regen(missingThemes())">🎨 补齐其余 ${missingThemes().length} 个主题样张</button>`:''}<span class="spacer"></span><button class="b-ai" id="regenBtn" onclick="regen()">🚀 用「${THEME_CN[themeSel]}」重新生成本篇</button>`}
      </div>
      <div class="theme-state" id="themeState"></div>
      <div class="result" id="regenLog"></div>
      <div class="hint">用「真实试用」版正文出图到 <b>&lt;主题&gt;-standalone-hd/</b>，每个主题约 15–40 秒；不影响原文案，也不覆盖其他主题。色卡为 md2card 真实配色，已生成过的主题直接显示真实样张。</div>
    </div>
    <div class="sec">
      <h4><span class="dot"></span>标题 <span class="vtag" id="tLen">0/20</span></h4>
      <input class="title" id="t" value="${(cur.title||'').replace(/"/g,'&quot;')}" oninput="chkTitle()">
      <div class="ai-bar" style="margin-top:8px"><button class="b-copy" onclick="aiRewrite('title')">✨ 客观化标题</button><span class="spacer"></span><span class="hint" style="margin:0">按规范改为客观、平和、简洁的陈述式</span></div>
      <div class="hint" id="tHint">可改，发布时粘贴到「标题」框（小红书上限 20 字）。</div>
    </div>
    <div class="sec">
      <h4><span class="dot"></span>正文</h4>
      <textarea id="b">${cur.body}</textarea>
      <div class="ai-zone">
        <div class="ai-head"><span>✨ AI 改写</span><button class="apiset-mini" onclick="openSettings()">⚙ API 设置</button></div>
        <input id="aiCustom" class="ai-custom" placeholder="改写要求（选填）· 留空则用所选风格，如：更口语 / 加总结 / 100 字内">
        <div class="ai-bar">
          <select id="aiStyle">
            <option value="neutral">小红书中性风</option>
            <option value="objective">客观平和简洁</option>
            <option value="condense">精简压缩</option>
            <option value="demarket">去营销话术</option>
          </select>
          <span class="spacer"></span>
          <button class="b-ai" id="aiBtn" onclick="aiRewrite()">✨ AI 改写</button>
          <button class="b-copy" onclick="applyAi()">应用到正文</button>
        </div>
        <div class="result" id="aiResult">
          <div class="result-bar"><button class="cp-mini" onclick="copyAi()">📋 复制</button></div>
          <div class="result-body" id="aiBody"></div>
        </div>
      </div>
      <div class="hint">可改，粘贴到「正文」框；末尾已含话题标签。</div>
    </div>
    <div class="sec">
      <h4><span class="dot"></span>话题标签</h4>
      <div class="tags">${chips}</div>
    </div>
    <div class="sec">
      <h4><span class="dot"></span>发布操作</h4>
      <div class="btns">
        <button class="b-copy" onclick="copy(document.getElementById('t').value)">① 复制标题</button>
        <button class="b-copy" onclick="copy(document.getElementById('b').value)">② 复制正文</button>
        <button class="b-go" onclick="copyPath()">③ 复制图片路径</button>
        <button class="b-go" onclick="window.open('https://creator.xiaohongshu.com/login','_blank')">④ 打开发布页 →</button>
      </div>
      <div class="hint">复制后去官方创作服务平台粘贴并定时，发布动作由你本人完成。</div>
    </div>
    <details><summary style="cursor:pointer;font-weight:700;color:var(--brick);margin:22px 0 8px">🗓 排期建议（可选 · 官方定时发布最长 30 天）</summary>
    <div class="planner">
      <h4>排期建议</h4>
      <div class="row">
        <span>起始日期</span><input type="date" id="sd">
        <span>每周篇数</span>
        <select id="pw"><option value="2">2 篇</option><option value="3" selected>3 篇</option></select>
        <button class="b-copy" onclick="plan()">生成 24 篇排期</button>
      </div>
      <ol id="plan"></ol>
      <div style="font-size:12px;color:#999;margin-top:8px">流量高峰：早 7:30–8:30 / 午 12:00–13:30 / 晚 19:00–21:30。避免营销违禁词（最好/第一/100%有效/包治等）。</div>
    </div>
    </details>
  </div>`;
  document.getElementById('xhsContent').innerHTML = xhs;
  const docName=(cur.doc_src||'').split('/').pop();
  document.getElementById('mdContent').innerHTML =
    '<div class="view"><div class="sec"><h4><span class="dot"></span>Markdown 文档 <span class="vtag" title="'+esc(cur.doc_src||'')+'">'+esc(docName)+'</span></h4>'+
    '<div class="md-doc">'+(cur.md_html||'<p style="color:#999">本文档暂无可用源稿（真实试用版 md 缺失）</p>')+'</div></div></div>';
  updateThemeState();
  chkTitle();
  try{localStorage.setItem('xhs_last',i);}catch(e){}
  switchTab(viewMode);
}
let viewMode='xhs';
try{const v=localStorage.getItem('xhs_view');if(v==='xhs'||v==='md')viewMode=v;}catch(e){}
function switchTab(m){
  viewMode=m;
  try{localStorage.setItem('xhs_view',m);}catch(e){}
  const x=document.getElementById('xhsContent'), d=document.getElementById('mdContent');
  const tx=document.getElementById('tabXhs'), td=document.getElementById('tabMd');
  if(!x||!d)return;
  const isX = m==='xhs';
  x.style.display = isX?'block':'none';
  d.style.display = isX?'none':'block';
  if(tx)tx.classList.toggle('on', isX);
  if(td)td.classList.toggle('on', !isX);
}
function chkTitle(){
  const el=document.getElementById('t'); if(!el)return;
  const n=el.value.length, tag=document.getElementById('tLen'), hint=document.getElementById('tHint');
  if(tag){tag.textContent=n+'/20'; tag.style.color=n>20?'#a0432f':'';}
  if(hint){
    if(n>20) hint.innerHTML='⚠ 超出 20 字上限，小红书标题会被截断。<a href="javascript:;" onclick="truncTitle()" style="color:#a0432f;font-weight:700">截到 20 字</a>';
    else hint.textContent='可改，发布时粘贴到「标题」框（小红书上限 20 字）。';
  }
}
function truncTitle(){const el=document.getElementById('t');if(el){el.value=el.value.slice(0,20);chkTitle();show('已截断到 20 字 ✓');}}
let lbIdx=0,mainIdx=0,curIdx=-1;
function setMain(k){if(!cur)return;mainIdx=k;const c=document.getElementById('cover');if(c)c.src=curImgs()[k];document.querySelectorAll('.thumbs img').forEach((el,i)=>el.classList.toggle('active',i===k));}
function zoom(k){if(!cur)return;lbIdx=(k===undefined?mainIdx:k);upLb();document.getElementById('lb').classList.add('show');}
function upLb(){const a=curImgs();document.getElementById('lbimg').src=a[lbIdx];document.getElementById('lbcnt').textContent=(lbIdx+1)+' / '+a.length;}
function lbNav(d){if(!cur)return;const a=curImgs();lbIdx=(lbIdx+d+a.length)%a.length;upLb();setMain(lbIdx);}
function closeLb(){document.getElementById('lb').classList.remove('show');}
function plan(){
  const sd=document.getElementById('sd').value; if(!sd){show('先选起始日期');return;}
  const pw=+document.getElementById('pw').value;
  const slots={2:[[2,12,0],[5,19,30]],3:[[1,12,0],[3,19,30],[5,12,0]]};
  const s=slots[pw];
  let d=new Date(sd+'T00:00:00'); const ol=document.getElementById('plan'); ol.innerHTML='';
  for(let i=0;i<DATA.length;i++){
    const wk=Math.floor(i/pw), idx=i%pw;
    const dt=new Date(d); dt.setDate(d.getDate()+wk*7+s[idx][0]-1);
    dt.setHours(s[idx][1],s[idx][2],0,0);
    const li=document.createElement('li');
    const r=DATA[i];
    li.textContent=`${dt.toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'})} — ${r.num} ${r.title||r.slug}（${r.n}图）`;
    ol.appendChild(li);
  }
  show('已生成排期 ✓');
}
const grip=document.getElementById('grip');
let drag=false,lastW=280;
function setSide(w){lastW=Math.max(200,Math.min(480,w));side.style.width=lastW+'px';grip.style.left=lastW+'px';}
try{const sw=+localStorage.getItem('xhs_side_w');if(sw>=200&&sw<=480)setSide(sw);}catch(e){}
grip.addEventListener('mousedown',e=>{drag=true;document.body.style.userSelect='none';e.preventDefault();});
window.addEventListener('mousemove',e=>{if(drag)setSide(e.clientX);});
window.addEventListener('mouseup',()=>{if(drag){drag=false;document.body.style.userSelect='';try{localStorage.setItem('xhs_side_w',lastW);}catch(e){}}});
window.addEventListener('keydown',e=>{if(!document.getElementById('lb').classList.contains('show'))return;if(e.key==='ArrowRight')lbNav(1);else if(e.key==='ArrowLeft')lbNav(-1);else if(e.key==='Escape')closeLb();});
const AI_STYLES={
  neutral:'你是小红书生信科普笔记的改写助手。请把用户给的正文改写为适合小红书发布的正文。要求：简单明了、通俗易懂、口语化但不浮夸；客观平和、证据驱动，不使用营销话术和互动套路（如"姐妹们""家人们""宝藏""神器"）；不编造数据、不夸大；保留原文全部事实、结论与必要的专业术语。直接输出纯文本（plain text）：不要使用任何 markdown 语法（禁止 #、**、-、> 等符号与代码块），用自然的空行分段和短句组织，符合小红书图文正文的阅读习惯。不要解释，不要加标题。',
  condense:'请把用户给的正文精简压缩，保留核心事实与结论，去掉冗余铺垫和重复表述，整体更短，风格中性客观、适合小红书。直接输出纯文本（plain text）：不要使用任何 markdown 语法（禁止 #、**、-、> 等符号与代码块），用自然的空行分段。不要解释。',
  demarket:'请去掉用户给的正文中的营销话术、夸张表述、互动套路与主观煽情，改写为中性客观的小红书正文，保留全部事实与数据。直接输出纯文本（plain text）：不要使用任何 markdown 语法（禁止 #、**、-、> 等符号与代码块），用自然的空行分段。不要解释。'
};
const AI_STYLES_OBJECTIVE='你是小红书生信科普笔记的改写助手。请把用户给的正文改写为客观、平和、简洁的小红书正文。要求：陈述式、事实驱动；不使用教训/警示/夸张口吻（如『别』『会』『必看』『神器』）；不拟人、不主观评判、不煽情；保留原文全部事实、结论与必要术语；语言平实、通俗易懂。直接输出纯文本（plain text）：不要使用任何 markdown 语法（禁止 #、**、-、> 等符号与代码块），用自然的空行分段，符合小红书图文正文的阅读习惯。不要解释。';
const TITLE_OBJECTIVE='你是小红书生信科普笔记的标题优化助手。请把用户给的标题改写为客观、平和、简洁的小红书标题（≤20 字）。要求：陈述式、功能定位与适用范围口吻；不使用教训/警示/夸张口吻（如『别』『会』『必看』『神器』『速收藏』）；不拟人、不主观评判；保留原意与核心信息。直接输出标题，不要解释。';
function mdLite(src){
  const lines=String(src||'').split(/\n/);let html='',inUl=false,inOl=false;
  const closeLists=()=>{if(inUl){html+='</ul>';inUl=false;}if(inOl){html+='</ol>';inOl=false;}};
  const esc=x=>x.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  for(let line of lines){
    if(/^###\s/.test(line)){closeLists();html+='<h3>'+inline(esc(line.slice(4).trim()))+'</h3>';continue;}
    if(/^##\s/.test(line)){closeLists();html+='<h2>'+inline(esc(line.slice(3).trim()))+'</h2>';continue;}
    if(/^#\s/.test(line)){closeLists();html+='<h1>'+inline(esc(line.slice(2).trim()))+'</h1>';continue;}
    if(/^>\s?/.test(line)){closeLists();html+='<blockquote>'+inline(esc(line.replace(/^>\s?/,'')))+'</blockquote>';continue;}
    if(/^[-*]\s+/.test(line)){if(!inUl){closeLists();html+='<ul>';inUl=true;}html+='<li>'+inline(esc(line.replace(/^[-*]\s+/,'')))+'</li>';continue;}
    if(/^\d+\.\s+/.test(line)){if(!inOl){closeLists();html+='<ol>';inOl=true;}html+='<li>'+inline(esc(line.replace(/^\d+\.\s+/,'')))+'</li>';continue;}
    if(line.trim()===''){closeLists();continue;}
    closeLists();html+='<p>'+inline(esc(line))+'</p>';
  }
  closeLists();return html;
}
function inline(t){
  return t.replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>')
          .replace(/\*([^*]+)\*/g,'<em>$1</em>')
          .replace(/`([^`]+)`/g,'<code>$1</code>')
          .replace(/\[([^\]]+)\]\(([^)]+)\)/g,'<a href="$2" target="_blank" rel="noreferrer">$1</a>');
}
function copyAi(){const box=document.getElementById('aiResult');const out=box?box.dataset.out:'';if(!out){show('先改写再复制');return;}copy(out);}
function loadSettings(){try{return JSON.parse(localStorage.getItem('xhs_ai')||'{}')}catch(e){return{}}}
function openSettings(){const s=loadSettings();document.getElementById('setBase').value=s.base||'';document.getElementById('setKey').value=s.key||'';document.getElementById('setModel').value=s.model||'';document.getElementById('setModal').classList.add('show');}
function closeSettings(){document.getElementById('setModal').classList.remove('show');}
function saveSettings(){const s={base:document.getElementById('setBase').value.trim(),key:document.getElementById('setKey').value.trim(),model:document.getElementById('setModel').value.trim()};localStorage.setItem('xhs_ai',JSON.stringify(s));closeSettings();show('API 设置已保存 ✓');}
let aiBusy=false;
async function aiRewrite(target){
  if(aiBusy)return;
  const s=loadSettings();
  const isTitle = target==='title';
  const ta = isTitle ? document.getElementById('t') : document.getElementById('b'); if(!ta)return;
  const text=ta.value.trim();
  if(!text){show(isTitle?'标题为空':'正文为空');return;}
  if(!s.base||!s.key||!s.model){openSettings();show('请先在 AI 改写区右上角 ⚙ API 设置 填好 Base URL / Key / 模型');return;}
  const custom=document.getElementById('aiCustom').value.trim();
  let sys;
  if(custom){
    const note=isTitle?'直接输出标题，不要解释。':'正文改写请保留原文全部事实与数据、不编造，直接输出纯文本（不要使用 markdown 语法、用自然空行分段），不要解释、不要加标题。';
    sys='你是小红书生信科普笔记的改写助手。请按以下用户要求改写'+(isTitle?'标题':'正文')+'：'+custom+'。'+note;
  }else if(isTitle){
    sys=TITLE_OBJECTIVE;
  }else{
    const style=document.getElementById('aiStyle').value;
    sys=AI_STYLES[style]||(style==='objective'?AI_STYLES_OBJECTIVE:AI_STYLES.neutral);
  if(!isTitle){
    sys += '若原文末尾有话题标签（多个 # 开头词连成的那一行），改写后请原样保留在文末，不要新增或删除任何标签。';
  }
  }
  const btn=document.getElementById('aiBtn');
  const box=document.getElementById('aiResult');const body=document.getElementById('aiBody');
  aiBusy=true;btn.disabled=true;btn.textContent='改写中…';box.classList.remove('show');body.textContent='';
  try{
    const r=await fetch(s.base.replace(/\/$/,'')+'/chat/completions',{
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':'Bearer '+s.key},
      body:JSON.stringify({model:s.model,messages:[{role:'system',content:sys},{role:'user',content:text}],temperature:0.7})
    });
    if(!r.ok){const t=await r.text();throw new Error('HTTP '+r.status+' '+(t||'').slice(0,140));}
    const j=await r.json();
    const out=((j.choices&&j.choices[0]&&j.choices[0].message&&j.choices[0].message.content)||'').trim();
    if(!out)throw new Error('API 返回内容为空');
    if(isTitle){
      const tEl=document.getElementById('t'); if(tEl){tEl.value=out.slice(0,20);chkTitle();}
      show('标题已客观化 ✓');
    }else{
      body.innerHTML=mdLite(out);box.dataset.out=out;box.classList.add('show');
      show('改写完成 ✓');
    }
  }catch(e){
    body.textContent='改写失败：'+e.message;box.classList.add('show');
    show('改写失败：'+e.message);
  }finally{aiBusy=false;btn.disabled=false;btn.textContent='✨ AI 改写';}
}
function applyAi(){const box=document.getElementById('aiResult');const out=box.dataset.out;if(!out)return;const ta=document.getElementById('b');if(ta){ta.value=out;}box.classList.remove('show');show('已应用到正文 ✓');}
renderList();
if(FILE){const fh=document.getElementById('fileHint');if(fh)fh.innerHTML=' · <b style="color:#a0432f">当前为本地双击打开，仅浏览可用；「重新生成 / 换主题」需双击 launch_console.bat 启动服务</b>';}
try{const li=+localStorage.getItem('xhs_last');if(li>=0&&li<DATA.length)select(li);}catch(e){}
</script></body></html>"""

html = html.replace("__DATA__", data_json)
open(OUT_HTML, "w", encoding="utf-8").write(html)
print(f"OK -> {OUT_HTML}")
print(f"records: {len(records)}")
for r in records:
    print(f"  {r['num']} [{r['cat']}] imgs={r['n']} title={'有' if r['title'] else '无'} body={'有' if r['body'] else '无'} md={'有' if r['md'] else '缺'}")
