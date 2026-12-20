"""api/_geomag.py - zero-dependency pure-Python mirror of src/storm_data.py for Vercel.

Why pure Python (no pandas/numpy)?
- Vercel serverless functions deploy in seconds and stay well under the bundle limit.
- Every calculation matches src/storm_data.py exactly (verified by tests/test_vercel_api.py).
- All timestamps are UTC internally; missing values stay None (never interpolated).
"""
from __future__ import annotations

import glob
import math
import os
import re
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

MISSING_THRESHOLD = 88888.0
BGS_URL = "https://imag-data.bgs.ac.uk/GIN_V1/GINServices"
ROOT = Path(__file__).resolve().parent.parent

LABELS = [
    "storm",
    "storm recovery",
    "quiet day",
    "daily variation only",
    "instrument artifact",
    "cannot tell (no data)",
]

CASES = [
    {
        "id": "main_storm",
        "title": "10-11 May: the big one",
        "start": "2024-05-10 12:00",
        "end": "2024-05-12 00:00",
        "correct": "storm",
        "teaching_point": "Sudden jump at about 17 UT, deep drop by 11 May, and Kp, Dst and SYM-H all agree.",
        "trap": "The deepest Alibag point (about 10 UT on 11 May) is not at the Dst/SYM-H minimum (02 UT). One station and a global index differ in timing and size (unexplained).",
    },
    {
        "id": "moderate_storm",
        "title": "2 May: a smaller storm",
        "start": "2024-05-02 09:00",
        "end": "2024-05-03 03:00",
        "correct": "storm",
        "teaching_point": "Same method, much smaller signal: Kp about 6.7, Dst near -89 nT.",
        "trap": "Students who only look for huge dips will miss it.",
    },
    {
        "id": "short_event",
        "title": "16 May: a short Kp 6 event",
        "start": "2024-05-16 03:00",
        "end": "2024-05-16 15:00",
        "correct": "storm",
        "teaching_point": "A brief disturbance a few days after the main storm.",
        "trap": "Short and moderate: is a bump of this size a storm? Use Kp and Dst to decide.",
    },
    {
        "id": "quiet_day",
        "title": "8 May: a normal quiet day",
        "start": "2024-05-08 00:00",
        "end": "2024-05-08 23:59",
        "correct": "daily variation only",
        "teaching_point": "The quiet-day curve rises and falls by about 69 nT (the 8 May raw H range is about 88 nT). After subtracting the quiet-day curve, almost nothing is left.",
        "trap": "The raw trace still rises and falls by tens of nT. That is the daily variation, not a storm. 8 May is outside the five baseline days, so the flat result is a fair test.",
    },
    {
        "id": "recovery_day",
        "title": "14 May: quiet by Kp, but not back to normal",
        "start": "2024-05-14 00:00",
        "end": "2024-05-14 23:59",
        "correct": "storm recovery",
        "teaching_point": "GFZ ranks 14 May among the ten quietest days and Kp is low, yet daily mean Dst is about -45 nT (min -54 nT) and daily mean residual is about -39 nT (min -50.5 nT).",
        "trap": "A student may call it a new storm. It is the slow tail of the 10-12 May storm. Dst and the residual agree with each other.",
    },
    {
        "id": "missing_day",
        "title": "13 May: no data",
        "start": "2024-05-13 00:00",
        "end": "2024-05-13 23:59",
        "correct": "cannot tell (no data)",
        "teaching_point": "The observatory file has no data for this day (also 1 May). Kp (6.0), Dst and SYM-H show the storm continued.",
        "trap": "No data is not the same as no storm. The app must show the gap and refuse a rate of change.",
    },
]

CASE_MAP = {c["id"]: c for c in CASES}


def _open_dir() -> Path:
    env_dir = os.environ.get("STORM_DATA_DIR")
    if env_dir:
        return Path(env_dir)
    cand = ROOT / "data" / "open"
    if cand.exists():
        return cand
    # Fallback for repo layout where open/ sits at root.
    return ROOT / "open"


def _raw_dir() -> Path:
    env_dir = os.environ.get("STORM_DATA_DIR")
    if env_dir:
        return Path(env_dir)
    return ROOT / "data" / "raw"


def _parse_ts(text: str) -> datetime:
    t = text.strip().replace("T", " ")
    if len(t) == 10:
        t += " 00:00:00"
    elif len(t) == 16:
        t += ":00"
    return datetime.strptime(t[:19], "%Y-%m-%d %H:%M:%S")


def _fmt_ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def load_kp() -> list[dict]:
    path = _open_dir() / "kpdata.txt"
    rows = []
    with open(path, encoding="latin1") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 10:
                continue
            yr, mo, dy = int(parts[0]), int(parts[1]), int(parts[2])
            hr = int(float(parts[3]))
            kp_val = float(parts[7])
            ap_val = float(parts[8])
            flag = int(parts[9])
            rows.append({
                "ts": datetime(yr, mo, dy, hr, 0, 0),
                "kp": None if kp_val < 0 else kp_val,
                "ap": None if ap_val < 0 else ap_val,
                "flag": flag,
            })
    return rows


def load_quiet_days(year: int = 2024, month: int = 5) -> dict:
    path = _open_dir() / f"QD_days{year}.txt"
    abbr = datetime(year, month, 1).strftime("%b")
    with open(path, encoding="latin1") as f:
        for line in f:
            if re.match(rf"\s*{abbr}\s+{year}\b", line):
                toks = re.findall(r"(\d+)([A-Za-z*]?)", line.split(str(year), 1)[1])
                days = [int(d) for d, _ in toks]
                # Flags parsed internally only; NEVER sent to UI or LLM while unconfirmed.
                return {"quiet": days[:10], "disturbed": days[10:15]}
    raise ValueError(f"No row for {abbr} {year} in {path}")


def daily_kp_max(kp_rows: list[dict]) -> list[dict]:
    buckets: dict[int, float] = {}
    for r in kp_rows:
        dt = r["ts"]
        if dt.year == 2024 and dt.month == 5 and r["kp"] is not None:
            buckets[dt.day] = max(buckets.get(dt.day, -1.0), r["kp"])
    return [{"day": d, "kp_max": round(buckets.get(d, 0.0), 3)} for d in range(1, 32)]


def _read_iaga_h(path: Path) -> dict[datetime, float | None]:
    """Read an IAGA-2002 minute file into {UTC datetime: H_nT or None}."""
    out: dict[datetime, float | None] = {}
    started = False
    with open(path, encoding="latin1") as f:
        for line in f:
            if not started:
                if line.startswith("DATE"):
                    started = True
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            try:
                dt = datetime.strptime(f"{parts[0]} {parts[1][:8]}", "%Y-%m-%d %H:%M:%S")
                x = float(parts[3])
                y = float(parts[4])
            except ValueError:
                continue
            if x >= MISSING_THRESHOLD or y >= MISSING_THRESHOLD:
                out[dt] = None
            else:
                out[dt] = math.hypot(x, y)
    return out


def _fetch_bgs_chunk(start_date: str, days: int, cache_dir: Path, timeout: int = 18) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"abg{start_date.replace('-', '')}_{days}d_best-avail.min"
    if path.exists() and path.stat().st_size >= 10_000:
        return path
    q = {
        "Request": "GetData",
        "format": "iaga2002",
        "observatoryIagaCode": "ABG",
        "samplesPerDay": "Minute",
        "publicationState": "best-avail",
        "dataStartDate": start_date,
        "dataDuration": str(days),
    }
    url = BGS_URL + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "storm-or-not-educational/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
    except Exception as exc:
        raise RuntimeError(f"Could not fetch Alibag data from INTERMAGNET ({exc}).") from exc
    lines = data.decode("latin1", errors="replace").splitlines()
    if not any(line.startswith("DATE") for line in lines):
        raise RuntimeError("INTERMAGNET response did not contain an IAGA-2002 DATE header.")
    path.write_bytes(data)
    return path


def load_abg_h(start_str: str = "2024-05-01 00:00", end_str: str = "2024-05-31 23:59") -> dict[datetime, float | None]:
    """Load local ABG .min files first; fall back to INTERMAGNET web chunks on Vercel."""
    local = sorted(glob.glob(str(_raw_dir() / "abg2024*vmin.min")))
    merged: dict[datetime, float | None] = {}
    if local:
        for fp in local:
            for dt, val in _read_iaga_h(Path(fp)).items():
                if dt not in merged:
                    merged[dt] = val
    else:
        cache_dir = Path(tempfile.gettempdir()) / "storm_cache"
        day = _parse_ts(start_str).date()
        last = _parse_ts(end_str).date()
        while day <= last:
            rem = (last - day).days + 1
            n = rem if rem <= 11 else 10
            fp = _fetch_bgs_chunk(day.strftime("%Y-%m-%d"), n, cache_dir)
            for dt, val in _read_iaga_h(fp).items():
                if dt not in merged:
                    merged[dt] = val
            day += timedelta(days=n)

    s_dt = _parse_ts(start_str)
    e_dt = _parse_ts(end_str)
    out: dict[datetime, float | None] = {}
    cur = s_dt
    while cur <= e_dt:
        out[cur] = merged.get(cur, None)
        cur += timedelta(minutes=1)
    return out


def load_dst(year: int = 2024, month: int = 5) -> dict[datetime, int] | None:
    path = _raw_dir() / f"dst_{year}_{month:02d}.txt"
    if not path.exists():
        return None
    rows: dict[datetime, int] = {}
    with open(path, encoding="latin1") as f:
        for line in f:
            m = re.match(r"^\s*(\d{1,2})\s+(.*)$", line.rstrip())
            if m and line.strip()[0].isdigit():
                vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
                if len(vals) == 24:
                    day = int(m.group(1))
                    for h, v in enumerate(vals):
                        rows[datetime(year, month, day, h, 0, 0)] = v
    return rows


def load_symh(year: int = 2024, month: int = 5) -> dict[datetime, int | None] | None:
    path = _raw_dir() / f"symh_{year}_{month:02d}.txt"
    if not path.exists():
        return None
    out: dict[datetime, int | None] = {}
    started = False
    with open(path, encoding="latin1") as f:
        for line in f:
            if not started:
                if line.startswith("DATE"):
                    started = True
                continue
            parts = line.split()
            if len(parts) < 7:
                continue
            try:
                dt = datetime.strptime(f"{parts[0]} {parts[1][:8]}", "%Y-%m-%d %H:%M:%S")
                val = int(round(float(parts[6])))
            except ValueError:
                continue
            out[dt] = None if val >= 8888 else val
    return out


def compute_quiet_baseline(abg_h: dict[datetime, float | None], quiet_days_q5: list[int]) -> list[float | None]:
    """Mean H for each minute of the day (0..1439) over Q1..Q5 within a single month."""
    qset = set(quiet_days_q5)
    buckets: list[list[float]] = [[] for _ in range(1440)]
    for dt, val in abg_h.items():
        if val is not None and dt.day in qset:
            buckets[dt.hour * 60 + dt.minute].append(val)
    return [sum(b) / len(b) if b else None for b in buckets]


def summarize_window_pure(
    start_str: str,
    end_str: str,
    abg_h: dict[datetime, float | None],
    baseline: list[float | None],
    kp_rows: list[dict],
    dst: dict[datetime, int] | None,
    symh: dict[datetime, int | None] | None,
    qd: dict,
    max_missing: float = 0.2,
) -> dict:
    """Exact mirror of storm_data.summarize_window() in pure Python."""
    s = _parse_ts(start_str)
    e = _parse_ts(end_str)

    hs: list[tuple[datetime, float | None]] = []
    resids: list[tuple[datetime, float]] = []
    cur = s
    while cur <= e:
        val = abg_h.get(cur, None)
        hs.append((cur, val))
        b = baseline[cur.hour * 60 + cur.minute]
        if val is not None and b is not None:
            resids.append((cur, val - b))
        cur += timedelta(minutes=1)

    n = len(hs)
    n_miss = sum(1 for _, v in hs if v is None)
    miss = (n_miss / n) if n else 1.0
    out: dict = {
        "start": _fmt_ts(s),
        "end": _fmt_ts(e),
        "minutes": n,
        "fraction_missing": round(miss, 3),
    }

    if n and miss < 1.0 and resids:
        r_min_dt, r_min = min(resids, key=lambda x: x[1])
        r_max = max(v for _, v in resids)
        r_mean = sum(v for _, v in resids) / len(resids)
        out["residual_min_nT"] = round(r_min, 1)
        out["residual_min_time"] = _fmt_ts(r_min_dt)
        out["residual_mean_nT"] = round(r_mean, 1)
        out["residual_max_nT"] = round(r_max, 1)
    else:
        out["note"] = "No observatory data in this window (missing in the source). No data is not the same as no storm."

    if n > 1 and miss <= max_missing:
        max_step = None
        max_step_dt = None
        pairs = 0
        for i in range(1, n):
            prev_v = hs[i - 1][1]
            cur_dt, cur_v = hs[i]
            if prev_v is not None and cur_v is not None:
                pairs += 1
                diff = abs(cur_v - prev_v)
                if max_step is None or diff > max_step:
                    max_step = diff
                    max_step_dt = cur_dt
        out["max_rate_nT_per_min"] = round(max_step, 1) if max_step is not None else None
        out["max_rate_time"] = _fmt_ts(max_step_dt) if max_step_dt is not None else None
        out["rate_pairs_used"] = pairs
    else:
        out["max_rate_nT_per_min"] = None
        out["rate_refused"] = f"{miss:.0%} of the window is missing; no rate of change is computed across gaps."

    s_3h = s.replace(hour=(s.hour // 3) * 3, minute=0, second=0)
    k_in = [(r["ts"], r["kp"]) for r in kp_rows if r["kp"] is not None and s_3h <= r["ts"] <= e]
    if k_in:
        k_dt, k_val = max(k_in, key=lambda x: x[1])
        out["kp_max"] = round(k_val, 3)
        out["kp_max_interval_start"] = _fmt_ts(k_dt)

    if dst is not None:
        s_h = s.replace(minute=0, second=0)
        d_in = [(dt, v) for dt, v in dst.items() if s_h <= dt <= e]
        if d_in:
            d_dt, d_val = min(d_in, key=lambda x: x[1])
            out["dst_min_nT"] = int(d_val)
            out["dst_min_hour_start"] = _fmt_ts(d_dt)

    if symh is not None:
        y_in = [(dt, v) for dt, v in symh.items() if v is not None and s <= dt <= e]
        if y_in:
            y_dt, y_val = min(y_in, key=lambda x: x[1])
            out["symh_min_nT"] = int(y_val)
            out["symh_min_time"] = _fmt_ts(y_dt)
            out["symh_max_nT"] = int(max(v for _, v in y_in))

    status = {}
    d_cur = s.replace(hour=0, minute=0, second=0)
    d_end = e.replace(hour=0, minute=0, second=0)
    while d_cur <= d_end:
        dd = d_cur.day
        key = d_cur.strftime("%Y-%m-%d")
        if dd in qd["quiet"]:
            status[key] = f"on GFZ quiet list (Q{qd['quiet'].index(dd) + 1})"
        elif dd in qd["disturbed"]:
            status[key] = f"on GFZ disturbed list (D{qd['disturbed'].index(dd) + 1})"
        else:
            status[key] = "not on either list"
        d_cur += timedelta(days=1)

    out["gfz_day_status"] = status
    out["baseline_days"] = qd["quiet"][:5]
    out["notes"] = [
        "provisional data",
        "baseline is approximate",
        "SYM-H may include Alibag (timing check only)",
    ]
    return out


# Tiny in-process warm-container cache so repeated clicks on Vercel stay instant.
_CACHE: dict = {}


def get_month_bundle() -> dict:
    """Return cached May 2024 Kp, quiet days, baseline, missing days, and optional Dst/SYM-H."""
    if _CACHE.get("ready"):
        return _CACHE
    kp_rows = load_kp()
    qd = load_quiet_days()
    # Fetch/load only the 5 baseline days + needed days cleanly when online,
    # or the full month when local ABG files exist.
    abg_h = load_abg_h("2024-05-01 00:00", "2024-05-31 23:59")
    baseline = compute_quiet_baseline(abg_h, qd["quiet"][:5])
    dst = load_dst()
    symh = load_symh()
    missing_days = []
    for day in range(1, 32):
        all_missing = all(
            abg_h.get(datetime(2024, 5, day, hh, mm, 0)) is None
            for hh in range(24)
            for mm in range(0, 60, 10)
        )
        if all_missing:
            missing_days.append(day)

    _CACHE.update({
        "ready": True,
        "kp_rows": kp_rows,
        "qd": qd,
        "abg_h": abg_h,
        "baseline": baseline,
        "dst": dst,
        "symh": symh,
        "missing_days": missing_days,
    })
    return _CACHE
