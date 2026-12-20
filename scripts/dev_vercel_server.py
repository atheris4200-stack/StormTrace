"""scripts/dev_vercel_server.py - zero-dependency local preview server matching Vercel routes.

Run from the project root:
    python scripts/dev_vercel_server.py
Then open http://localhost:8000
"""
from __future__ import annotations

import mimetypes
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
sys.path.insert(0, str(ROOT / "api"))

import bootstrap as ep_bootstrap
import case_data as ep_case_data
import coach as ep_coach
import submit as ep_submit
import summarize as ep_summarize

ROUTES = {
    "/api/bootstrap": ep_bootstrap.handler,
    "/api/case_data": ep_case_data.handler,
    "/api/summarize": ep_summarize.handler,
    "/api/coach": ep_coach.handler,
    "/api/submit": ep_submit.handler,
}


class DevRouter(ep_bootstrap.BaseHTTPRequestHandler):
    def _dispatch(self, method: str) -> bool:
        path = urlparse(self.path).path
        cls = ROUTES.get(path)
        if cls is None:
            return False
        fn = getattr(cls, f"do_{method}", None)
        if fn is None:
            self.send_response(405)
            self.end_headers()
            return True
        fn(self)
        return True

    def do_GET(self):
        if self._dispatch("GET"):
            return
        rel = urlparse(self.path).path.lstrip("/") or "index.html"
        target = (PUBLIC_DIR / rel).resolve()
        if not str(target).startswith(str(PUBLIC_DIR.resolve())) or not target.is_file():
            target = PUBLIC_DIR / "index.html"
        ctype, _ = mimetypes.guess_type(str(target))
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.end_headers()
        self.wfile.write(target.read_bytes())

    def do_POST(self):
        if not self._dispatch("POST"):
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt, *args):
        print(f"[vercel-dev] {fmt % args}")


if __name__ == "__main__":
    port = 8000
    print(f"STORMTRACE Vercel preview running at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), DevRouter).serve_forever()
