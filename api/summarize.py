"""POST /api/summarize - compute summarize_window() strictly in UTC on the server."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geomag as gm


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            start_utc = str(body["start_utc"])
            end_utc = str(body["end_utc"])
            bundle = gm.get_month_bundle()
            summary = gm.summarize_window_pure(
                start_utc,
                end_utc,
                bundle["abg_h"],
                bundle["baseline"],
                bundle["kp_rows"],
                bundle["dst"],
                bundle["symh"],
                bundle["qd"],
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(summary).encode("utf-8"))
        except Exception as exc:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
