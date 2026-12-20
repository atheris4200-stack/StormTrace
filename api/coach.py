"""POST /api/coach - grounded Groq coach & lab tutor with optional Supabase audit log."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _coach as coach
import _supabase as sb


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            mode = "tutor" if body.get("mode") == "tutor" else "coach"
            summary = body.get("summary") or {}
            text = str(body.get("text") or "")[:300]
            label = str(body.get("label") or "")
            history = body.get("history") if isinstance(body.get("history"), list) else []

            res = coach.run_grounded_ai(mode=mode, summary=summary, text=text, label=label, history=history)
            sb.log_coach_audit(mode, res["hash"], res["source"], res["reason_code"], res["model"])

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))
        except Exception:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "text": "Could not reach the coach right now. Compare your residual range directly with GFZ Kp and Kyoto Dst.",
                "source": "template",
                "reason_code": "api_error",
                "model": "",
                "hash": "",
            }).encode("utf-8"))
