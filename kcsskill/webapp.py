"""Minimal loopback-only web interface."""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .cli import run

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
PAGE = ROOT / "web" / "index.html"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        data = PAGE.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        expected = f"http://127.0.0.1:{self.server.server_port}"
        if self.path != "/api/search" or self.headers.get("Origin") not in (None, expected):
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > 16_384:
                self.send_error(413)
                return
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("请求内容格式不正确")
            query = str(data.get("query", "")).strip()
            if not query:
                raise ValueError("请输入任务描述")
            project_path = str(data.get("project_root", "")).strip()
            project_root = Path(project_path).expanduser() if project_path else None
            skill_dirs = data.get("skills_dirs", [])
            if not isinstance(skill_dirs, list) or any(not isinstance(item, str) for item in skill_dirs):
                raise ValueError("自定义 Skills 目录格式不正确")
            result = run(query, bool(data.get("online", False)), project_root,
                         str(data.get("agent", "all")), [Path(item) for item in skill_dirs if item.strip()])
            body, status = json.dumps(result, ensure_ascii=False).encode(), 200
        except (ValueError, json.JSONDecodeError) as exc:
            body, status = json.dumps({"error": str(exc)}, ensure_ascii=False).encode(), 400
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_port}/"
    if os.environ.get("KCSSKILL_NO_BROWSER") != "1":
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    print(f"KCSkill 已启动：{url}（按 Ctrl+C 停止）", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
