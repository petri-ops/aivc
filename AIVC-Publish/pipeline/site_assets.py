# -*- coding: utf-8 -*-
# 站点样式与前端脚本：从 RedBook/build_lab_site.py 原样提取，供 AIVC 站点生成器 import。
STYLE = """/* 文档站：墨色多层级侧栏 + 暖白内容(居中) + 砖红强调(编辑部风) */
:root{ --bg:#faf9f6; --side:#23211c; --side2:#322e27; --side-text:#d6d1c6; --side-dim:#9b948a;
  --ink:#2b2823; --ink-soft:#5e584e; --muted:#8d867a; --line:#e8e3d8; --accent:#b5482f; --accent-d:#8f3522;
  --accent-soft:#f4e9e4; --card:#ffffff; --green:#4a7a52; }
*{box-sizing:border-box;}
html{scroll-behavior:smooth;}
body{margin:0;background:linear-gradient(180deg,#fcfbf8 0%,#f5f3ee 100%);color:var(--ink);
  font-family:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;line-height:1.75;}
.side{position:fixed;top:0;left:0;width:264px;height:100vh;overflow-y:auto;background:linear-gradient(168deg,#2a2722 0%,#211e19 60%,#1a1813 100%);border-right:1px solid rgba(181,72,47,.25);padding:22px 12px 40px;z-index:70;}
.brand{font:700 16px/1 "Courier New",monospace;letter-spacing:.18em;color:#e3b6aa;margin:4px 8px 18px;}
.sidenav{display:flex;flex-direction:column;gap:2px;font-size:14px;}
.sidenav>a{color:var(--side-text);text-decoration:none;padding:8px 12px;border-radius:6px;}
.sidenav>a:hover{background:var(--side2);color:#fff;}
.sidenav>a.cur{background:rgba(181,72,47,.20);color:#e3b6aa;font-weight:600;}
.navgrp{margin:4px 0;}
.navgrp>summary{list-style:none;cursor:pointer;padding:8px 12px;border-radius:6px;color:#cbd5e1;font-weight:600;font-size:14px;user-select:none;}
.navgrp>summary::-webkit-details-marker{display:none;}
.navgrp>summary::before{content:"▸";display:inline-block;margin-right:8px;font-size:10px;transition:transform .15s;color:var(--accent);}
.navgrp[open]>summary::before{transform:rotate(90deg);}
.navgrp>summary:hover{background:var(--side2);}
.navgrp>summary.cur{color:#e3b6aa;}
.sub{display:block;padding:7px 12px 7px 32px;font-size:13px;color:var(--side-dim);text-decoration:none;border-radius:6px;}
.sub:hover{background:var(--side2);color:#fff;}
.sub.cur{background:rgba(181,72,47,.20);color:#e3b6aa;font-weight:600;}
.nav-dis{display:block;padding:6px 12px 6px 32px;font-size:13px;color:#566072;opacity:.55;}
.cnt{color:#4b5563;font-weight:400;}
.navgrp>summary{display:flex;align-items:center;}
.navgrp>summary .dot{flex:none;width:9px;height:9px;border-radius:50%;margin-right:9px;}
.navgrp>summary .cnt{margin-left:auto;margin-right:4px;}
.navsub{margin:2px 0 3px 8px;border-left:2px solid var(--side2);}
.navsub>summary{list-style:none;cursor:pointer;display:flex;align-items:center;padding:6px 12px 6px 14px;font-size:13px;color:#cbd5e1;border-radius:6px;user-select:none;}
.navsub>summary::-webkit-details-marker{display:none;}
.navsub>summary::before{content:"▸";display:inline-block;margin-right:6px;font-size:9px;transition:transform .15s;color:var(--accent);}
.navsub[open]>summary::before{transform:rotate(90deg);}
.navsub>summary.cur{color:#e3b6aa;font-weight:600;}
.navsub>summary:hover{background:var(--side2);}
.navsub>summary .cnt{margin-left:auto;margin-right:2px;}
.navsub .sub{padding-left:20px;font-size:12.5px;}
.navcat{display:flex;align-items:center;padding:6px 12px 6px 14px;font-size:13px;color:var(--side-dim);}
.navcat .dot{flex:none;width:7px;height:7px;border-radius:50%;margin-right:9px;opacity:.6;}
.navcat .cnt{margin-left:auto;margin-right:2px;}
.content{margin-left:264px;}
.wrap{max-width:760px;margin:0 auto;padding:38px 28px 90px;}
.menubtn{display:none;position:fixed;top:12px;left:12px;z-index:90;width:42px;height:42px;border:none;border-radius:8px;
  background:var(--accent);color:#fff;font-size:18px;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.2);}
.crumb{font-size:13px;color:var(--muted);margin:0 0 18px;}
.crumb a{color:var(--accent);text-decoration:none;}
.masthead{border-bottom:2px solid var(--accent);padding:0 0 22px;margin-bottom:10px;}
.kicker{font:600 12px/1 "Courier New",monospace;letter-spacing:.3em;color:var(--accent);text-transform:uppercase;}
h1{font-family:"Songti SC","SimSun",serif;font-size:33px;font-weight:700;margin:10px 0 6px;color:#23211c;line-height:1.25;}
h2{font-family:"Songti SC","SimSun",serif;font-size:25px;font-weight:700;margin:8px 0 4px;color:#23211c;scroll-margin-top:24px;}
.sub{color:var(--muted);font-size:15px;margin:0;}
.lead{margin:18px 0 0;font-size:16px;color:var(--ink-soft);}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0;}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;text-align:center;box-shadow:0 1px 2px rgba(0,0,0,.03);}
.stat .v{font:700 26px/1 "Courier New",monospace;color:var(--accent-d);}
.stat .l{color:var(--muted);font-size:12px;margin-top:6px;}
.map{display:flex;flex-wrap:wrap;gap:7px;margin:16px 0;}
.chip{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:5px 11px;font-size:12.5px;color:var(--muted);}
.chip b{color:#475569;font-weight:700;}
.chip-done{background:var(--accent);border-color:var(--accent);color:#fff;}
.chip-done b{color:#f6e3dd;font-weight:700;}
.tm-wrap{position:relative;margin:18px 0;}
#tm svg{display:block;}
.tm-tip{position:absolute;display:none;pointer-events:none;z-index:6;background:#23211c;color:#e6e0d4;font-size:12.5px;line-height:1.55;padding:8px 11px;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.28);max-width:220px;}
.tm-tip b{color:#fff;}
.tm-legend{display:flex;flex-wrap:wrap;gap:8px 16px;margin:14px 0 2px;}
.tm-lg{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--ink-soft);}
.tm-lg i{width:12px;height:12px;border-radius:3px;display:inline-block;}
.tm-lg b{color:#23211c;font-family:"Courier New",monospace;}
.sklist{border:1px solid var(--line);background:var(--card);border-radius:12px;overflow:hidden;margin:18px 0;}
.sklist a,.sklist div{padding:12px 16px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;text-decoration:none;color:var(--ink);}
.sklist a:last-child,.sklist div:last-child{border-bottom:none;}
.sklist a:hover{background:var(--accent-soft);}
.tag{display:inline-block;font:600 11px/1 "Courier New",monospace;padding:3px 8px;border-radius:4px;letter-spacing:.05em;}
.tag-done{background:var(--accent);color:#fff;}
.tag-use{background:var(--green);color:#fff;}
.tag-todo{background:#e2e8f0;color:#64748b;}
section{border-top:1px solid var(--line);margin-top:42px;padding-top:28px;scroll-margin-top:24px;}
.sec-kicker{font:600 12px/1 "Courier New",monospace;letter-spacing:.28em;color:var(--accent);text-transform:uppercase;}
.sec-one{color:var(--muted);font-size:15px;margin:0 0 18px;}
h3{font-size:17px;margin:26px 0 8px;color:#23211c;scroll-margin-top:24px;}
p{margin:10px 0;color:var(--ink-soft);}
ul{margin:8px 0;padding-left:22px;} li{margin:5px 0;color:var(--ink-soft);}
.tree{background:#26231d;color:#d6d1c6;font:13px/1.6 "Courier New",monospace;padding:14px 16px;border-radius:8px;overflow-x:auto;white-space:pre;}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0;}
.card{border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--card);box-shadow:0 1px 2px rgba(0,0,0,.03);}
.card .n{font:700 22px/1 "Courier New",monospace;color:var(--accent-d);}
.card .t{font-weight:600;margin:6px 0 4px;color:#23211c;}
.card .d{color:var(--muted);font-size:13px;margin:0;}
figure{margin:22px 0;text-align:center;}
figure img, .content img{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.05);cursor:zoom-in;transition:filter .2s ease, transform .2s ease;}
figure:hover img{filter:brightness(1.03);}
figcaption{color:var(--muted);font-size:12.5px;margin-top:8px;}
.codewrap{position:relative;margin:12px 0;}
pre{margin:0;border-radius:8px;}
pre code{font:13px/1.55 "Courier New",monospace;padding:14px 16px;display:block;border-radius:8px;}
.copy{position:absolute;top:8px;right:8px;z-index:3;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;background:rgba(35,33,28,.78);color:#fff;border:none;border-radius:7px;cursor:pointer;opacity:0;transition:opacity .15s ease, background .15s ease;backdrop-filter:blur(2px);}
.codewrap:hover .copy,.tbl-wrap:hover .copy{opacity:1;}
.copy:hover{background:var(--accent-d);}
.copy.ok{background:var(--green);}
@media (hover:none){ .codewrap .copy,.tbl-wrap .copy{opacity:1;} }
.tbl-wrap{position:relative;margin:16px 0;overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card);}
.tbl-wrap table{width:100%;border-collapse:collapse;font-size:14px;margin:0;}
.tbl-wrap th,.tbl-wrap td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left;color:var(--ink-soft);}
.tbl-wrap th{background:var(--accent-soft);color:var(--accent-d);font-weight:600;}
.tbl-wrap tr:last-child td{border-bottom:none;}
.res{border:1px solid var(--line);background:var(--accent-soft);border-radius:12px;padding:13px 16px;font-size:14px;color:var(--ink);}
.res b{color:var(--accent-d);}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;padding:13px 16px;font-size:14px;color:var(--ink-soft);}
.todo{border:1px dashed var(--accent);border-radius:12px;padding:16px 18px;background:#fdf8f5;}
footer{margin-top:60px;border-top:1px solid var(--line);padding-top:22px;color:var(--muted);font-size:13px;}
.upd{color:var(--muted);font-size:12.5px;margin:14px 0 0;font-family:"Courier New",monospace;letter-spacing:.02em;}
.sklist .upd-inline{color:var(--muted);font-size:12px;font-family:"Courier New",monospace;margin-left:10px;font-weight:400;}
.totop{position:fixed;right:22px;bottom:22px;z-index:60;width:42px;height:42px;border-radius:50%;border:none;background:var(--accent);color:#fff;font-size:18px;cursor:pointer;display:none;box-shadow:0 2px 10px rgba(0,0,0,.18);}
/* (modal 弹窗样式已随回退移除) */
.lb{position:fixed;inset:0;z-index:200;background:rgba(35,33,28,.82);display:none;align-items:center;justify-content:center;padding:24px;cursor:zoom-out;backdrop-filter:blur(3px);}
.lb.open{display:flex;}
.lb img{max-width:94vw;max-height:92vh;border-radius:10px;box-shadow:0 30px 80px rgba(0,0,0,.5);background:#fff;}
@media(max-width:900px){
  .side{transform:translateX(-100%);transition:transform .22s ease;box-shadow:4px 0 24px rgba(0,0,0,.3);}
  .side.open{transform:none;}
  .content{margin-left:0;}
  .wrap{padding:64px 18px 80px;}
  .stats{grid-template-columns:repeat(2,1fr);}
  .cards{grid-template-columns:1fr;}
  .menubtn{display:block;}
}
"""
COPY_JS = """<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>
  hljs.highlightAll();
  var COPY_ICON='<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>';
  var OK_ICON='<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>';
  function mkCopy(){
    var b=document.createElement('button');
    b.type='button'; b.className='copy'; b.setAttribute('aria-label','复制'); b.innerHTML=COPY_ICON;
    return b;
  }
  function bindCopy(btn, getText){
    btn.addEventListener('click', function(e){
      e.stopPropagation();
      navigator.clipboard.writeText(getText()).then(function(){
        btn.innerHTML=OK_ICON; btn.classList.add('ok');
        setTimeout(function(){ btn.innerHTML=COPY_ICON; btn.classList.remove('ok'); }, 1400);
      });
    });
  }
  // 代码块：图标复制按钮
  document.querySelectorAll('pre code').forEach(function(block){
    var wrap=block.parentNode, btn=mkCopy();
    bindCopy(btn, function(){ return block.textContent; });
    wrap.appendChild(btn);
  });
  // 表格：图标复制按钮（复制为 TSV，可直接贴入 Excel）
  document.querySelectorAll('table').forEach(function(tbl){
    var wrap=document.createElement('div'); wrap.className='tbl-wrap';
    tbl.parentNode.insertBefore(wrap, tbl); wrap.appendChild(tbl);
    var btn=mkCopy();
    bindCopy(btn, function(){
      return [].slice.call(tbl.querySelectorAll('tr')).map(function(tr){
        return [].slice.call(tr.children).map(function(td){ return td.innerText.replace(/\\t/g,' ').replace(/\\n/g,' '); }).join('\\t');
      }).join('\\n');
    });
    wrap.appendChild(btn);
  });
  // 图片点击放大（lightbox）
  var lb=document.createElement('div'); lb.className='lb'; lb.innerHTML='<img alt="放大图">';
  document.body.appendChild(lb);
  var lbImg=lb.querySelector('img');
  document.querySelectorAll('.content img').forEach(function(im){
    im.addEventListener('click', function(){ lbImg.src=im.src; lb.classList.add('open'); });
  });
  lb.addEventListener('click', function(){ lb.classList.remove('open'); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') lb.classList.remove('open'); });
  // 回到顶部 / 移动抽屉 / 侧栏展开状态持久化
  var tb=document.getElementById('totop');
  window.addEventListener('scroll',function(){tb.style.display=window.scrollY>600?'block':'none';});
  tb.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
  var mb=document.getElementById('menubtn'), sd=document.getElementById('side');
  if(mb){ mb.addEventListener('click',function(){ sd.classList.toggle('open'); }); }
  document.querySelectorAll('.sidenav a').forEach(function(a){ a.addEventListener('click',function(){ sd.classList.remove('open'); }); });
  (function(){
    var KEY='bioLabNavState';
    function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ return {}; } }
    function save(st){ try{ localStorage.setItem(KEY, JSON.stringify(st)); }catch(e){} }
    var st = load();
    var defs = document.querySelectorAll('.sidenav details[data-key]');
    defs.forEach(function(d){
      if (d.querySelector('.cur')) { d.open = true; return; }
      var k = d.getAttribute('data-key');
      if (k in st) { d.open = st[k]; }
    });
    defs.forEach(function(d){
      d.addEventListener('toggle', function(){
        var k = d.getAttribute('data-key');
        st[k] = d.open;
        save(st);
      });
    });
  })();
</script>"""

