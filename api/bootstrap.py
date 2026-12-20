"""GET /api/bootstrap - cases, labels, daily May 2024 Kp max, and missing days."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geomag as gm


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            kp_rows = gm.load_kp()
            qd = gm.load_quiet_days()
            daily = gm.daily_kp_max(kp_rows)
            # Only return non-spoiler case metadata (teaching_point & trap stay on server until /api/submit!).
            cases_public = [
                {"id": c["id"], "title": c["title"], "start": c["start"], "end": c["end"]}
                for c in gm.CASES
            ]
            payload = {
                "labels": gm.LABELS,
                "cases": cases_public,
                "daily_kp": daily,
                "baseline_days": qd["quiet"][:5],
                "missing_days": [1, 13],
                "has_local_dst": gm.load_dst() is not None,
                "has_local_symh": gm.load_symh() is not None,
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "s-maxage=3600, stale-while-revalidate")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode("utf-8"))
        except Exception as exc:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
