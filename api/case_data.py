"""GET /api/case_data?case_id=... - real Alibag H, quiet curve, residual, Kp, optional Dst/SYM-H."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _geomag as gm


def build_case_payload(case_id: str) -> dict:
    case = gm.CASE_MAP.get(case_id, gm.CASES[0])
    bundle = gm.get_month_bundle()
    abg_h = bundle["abg_h"]
    baseline = bundle["baseline"]
    kp_rows = bundle["kp_rows"]
    dst = bundle["dst"]
    symh = bundle["symh"]
    qd = bundle["qd"]

    cs = gm._parse_ts(case["start"])
    ce = gm._parse_ts(case["end"])

    times: list[str] = []
    h_vals: list[float | None] = []
    b_vals: list[float | None] = []
    r_vals: list[float | None] = []
    s_vals: list[int | None] | None = [] if symh is not None else None

    cur = cs
    while cur <= ce:
        times.append(cur.strftime("%Y-%m-%dT%H:%M:%SZ"))
        hv = abg_h.get(cur, None)
        bv = baseline[cur.hour * 60 + cur.minute]
        h_vals.append(round(hv, 2) if hv is not None else None)
        b_vals.append(round(bv, 2) if bv is not None else None)
        r_vals.append(round(hv - bv, 2) if (hv is not None and bv is not None) else None)
        if s_vals is not None:
            s_vals.append(symh.get(cur, None))
        cur += timedelta(minutes=1)

    dst_t: list[str] = []
    dst_v: list[int] = []
    if dst is not None:
        s_h = cs.replace(minute=0, second=0)
        for dt, v in sorted(dst.items()):
            if s_h <= dt <= ce:
                dst_t.append(dt.strftime("%Y-%m-%dT%H:%M:%SZ"))
                dst_v.append(v)

    s_3h = cs.replace(hour=(cs.hour // 3) * 3, minute=0, second=0)
    kp_t: list[str] = []
    kp_v: list[float | None] = []
    for r in kp_rows:
        if s_3h <= r["ts"] <= ce:
            kp_t.append(r["ts"].strftime("%Y-%m-%dT%H:%M:%SZ"))
            kp_v.append(r["kp"])

    summary = gm.summarize_window_pure(
        case["start"], case["end"], abg_h, baseline, kp_rows, dst, symh, qd
    )

    # Sparkline summary for all 6 cases (real data, tiny ~60 pts each).
    sparklines = {}
    for c in gm.CASES:
        c_s, c_e = gm._parse_ts(c["start"]), gm._parse_ts(c["end"])
        c_k = [r["kp"] for r in kp_rows if r["kp"] is not None and c_s.replace(hour=(c_s.hour // 3) * 3, minute=0) <= r["ts"] <= c_e]
        kmax = round(max(c_k), 3) if c_k else 0.0
        pts = []
        tcur = c_s
        step = max(1, int((c_e - c_s).total_seconds() // 60) // 60)
        is_miss = any(d in bundle["missing_days"] for d in range(c_s.day, c_e.day + 1))
        if not is_miss:
            while tcur <= c_e:
                hv = abg_h.get(tcur, None)
                bv = baseline[tcur.hour * 60 + tcur.minute]
                pts.append(round(hv - bv, 1) if (hv is not None and bv is not None) else None)
                tcur += timedelta(minutes=step)
        sparklines[c["id"]] = {"kp_max": kmax, "missing": is_miss, "points": pts}

    return {
        "case": {"id": case["id"], "title": case["title"], "start": case["start"], "end": case["end"]},
        "times": times,
        "raw_h": h_vals,
        "baseline": b_vals,
        "residual": r_vals,
        "symh": s_vals,
        "dst_times": dst_t if dst is not None else None,
        "dst_vals": dst_v if dst is not None else None,
        "kp_times": kp_t,
        "kp_vals": kp_v,
        "missing_days": bundle["missing_days"],
        "dst_available": dst is not None,
        "symh_available": symh is not None,
        "summary": summary,
        "sparklines": sparklines,
    }


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            q = parse_qs(urlparse(self.path).query)
            case_id = q.get("case_id", ["main_storm"])[0]
            payload = build_case_payload(case_id)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "s-maxage=3600, stale-while-revalidate")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode("utf-8"))
        except Exception as exc:
            self.send_response(503)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))
