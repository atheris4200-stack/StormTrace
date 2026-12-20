"""POST /api/submit - reveal teaching point/trap AFTER submission + optional anonymous Supabase log."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geomag as gm
import _supabase as sb


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            case_id = str(body.get("case_id") or "")
            label = str(body.get("label") or "")
            if case_id not in gm.CASE_MAP or label not in gm.LABELS:
                raise ValueError("Invalid case_id or label.")

            case = gm.CASE_MAP[case_id]
            matches = (label == case["correct"])
            stored = sb.log_anonymous_submission(case_id, label, matches)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "case_id": case_id,
                "chosen_label": label,
                "correct": case["correct"],
                "matches": matches,
                "teaching_point": case["teaching_point"],
                "trap": case["trap"],
                "supabase_logged": stored,
            }).encode("utf-8"))
        except Exception as exc:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
