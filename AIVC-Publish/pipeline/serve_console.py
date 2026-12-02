# -*- coding: utf-8 -*-
"""小红书发布台本地服务器。

- 静态伺服仓库根 ROOT（content/ 素材与 output/xhs-site/ 均可达）
- /api/state    服务器与任务状态
- /api/progress 重新生成进度与日志
- /api/regen    后台线程跑 md2card 重新出图，成功后自动重建 index.html

用法：python pipeline/serve_console.py [port]   （默认 8899）
仓库外产物(output/ 已 gitignore)，不进库。
"""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output")
PATCH = os.path.join(ROOT, "pipeline", "md2card_patch.py")
BUILDER = os.path.join(ROOT, "pipeline", "build_xhs_console.py")
MD2CARD = os.path.join(ROOT, "content/库/md2card")
# 用运行本脚本的解释器：依赖装在当前环境即可，不绑定固定的 managed venv
VENV_PY = sys.executable
MD2CARD_URL = "http://localhost:5173/app/"

JOB = {"busy": False, "ok": None, "error": "", "stage": "", "log": []}
_lock = threading.Lock()
_md2card_proc = None


def log(s):
    with _lock:
        JOB["log"].append(str(s).rstrip())
        JOB["log"] = JOB["log"][-300:]


def md2card_up():
    try:
        with urllib.request.urlopen(MD2CARD_URL, timeout=2) as r:
            return r.status < 500
    except Exception:
        return False


def ensure_md2card():
    global _md2card_proc
    if md2card_up():
        return True
    log("[*] md2card 工作台未运行，正在启动 (npm run dev)…")
    try:
        _md2card_proc = subprocess.Popen(
            "npm run dev", cwd=MD2CARD, shell=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        log(f"[!] 启动失败: {e}")
        return False
    for _ in range(90):
        time.sleep(1)
        if md2card_up():
            log("[OK] md2card 工作台已就绪")
            return True
    log("[!] md2card 启动超时（90s）")
    return False


def run_regen(args):
    md = args.get("md", "")
    theme = args.get("theme", "notebook")
    themes = args.get("themes") or [theme]
    if isinstance(themes, str):
        themes = [themes]
    cover = args.get("cover", "standalone")
    hd = bool(args.get("hd", True))
    out = args.get("out", "output/xhs-site/xhs-cards")
    try:
        if not md or not os.path.isfile(md):
            raise RuntimeError(f"出图源稿不存在: {md}")
        with _lock:
            JOB["stage"] = "md2card"
        if not ensure_md2card():
            raise RuntimeError("md2card 工作台起不来，请在 content/库/md2card 手动 npm run dev")
        total = len(themes)
        for idx, th in enumerate(themes, 1):
            with _lock:
                JOB["stage"] = f"render {idx}/{total}"
            log(f"===== 主题 {idx}/{total}: {th} =====")
            cmd = [VENV_PY, PATCH, md, "--theme", th, "--cover", cover,
                   "--out", out, "--url", MD2CARD_URL]
            if hd:
                cmd.append("--hd")
            log("$ " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
            p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=900)
            for line in (p.stdout or "").splitlines():
                if line.strip():
                    log(line)
            for line in (p.stderr or "").splitlines()[-15:]:
                if line.strip():
                    log(line)
            if p.returncode != 0:
                raise RuntimeError(f"主题 {th} 出图失败（退出码 {p.returncode}）")
        with _lock:
            JOB["stage"] = "rebuild"
        log("[*] 出图完成，重建发布台数据…")
        b = subprocess.run([VENV_PY, BUILDER], cwd=ROOT,
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=180)
        if b.returncode != 0:
            raise RuntimeError("重建发布台失败: " + ((b.stderr or "")[-400:]))
        log("[*] " + (b.stdout or "").strip().splitlines()[0])
        with _lock:
            JOB.update(busy=False, ok=True, stage="done")
        log("[OK] 完成")
    except Exception as e:
        with _lock:
            JOB.update(busy=False, ok=False, error=str(e), stage="error")
        log("[!] " + str(e))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/state") or self.path.startswith("/api/progress"):
            with _lock:
                j = dict(JOB)
            j["md2card_up"] = md2card_up()
            return self._json(j)
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/regen"):
            n = int(self.headers.get("Content-Length") or 0)
            try:
                args = json.loads(self.rfile.read(n) or b"{}")
            except Exception as e:
                return self._json({"ok": False, "error": "bad json: %s" % e}, 400)
            with _lock:
                if JOB["busy"]:
                    return self._json({"ok": False, "error": "已有任务在运行"}, 409)
                JOB.update(busy=True, ok=None, error="", log=[], stage="queued")
            threading.Thread(target=run_regen, args=(args,), daemon=True).start()
            return self._json({"ok": True})
        return self._json({"ok": False, "error": "not found"}, 404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"发布台服务器: http://127.0.0.1:{port}/output/xhs-site/index.html")
    print(f"静态根: {ROOT}  (含 content/ 与 xhs-site/)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
