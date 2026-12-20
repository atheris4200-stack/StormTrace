"""storm_data.py - loaders and numbers for "Storm or Not?" (educational, unofficial).

Reads RAW files from a local folder. Never commit that folder to Git.
Set the folder with the STORM_DATA_DIR environment variable, or pass data_dir=...
All times are UTC. Missing data stays missing (NaN); nothing is interpolated.

Expected files in the folder (names as downloaded):
  abg2024*vmin.min   Alibag 1-minute IAGA-2002 files (reported/provisional)
  kpdata.txt         GFZ Kp, 3-hourly
  QD_days2024.txt    GFZ quiet and disturbed days
  dst_2024_05.txt    Kyoto provisional Dst, hourly, fixed-width
  symh_2024_05.txt   Kyoto SYM-H, 1-minute, IAGA-2002 layout
"""
from __future__ import annotations

import glob
import os
import re
import tempfile
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

# Import shared settings if running from the project root; keep safe defaults otherwise.
try:
    from config import (
        ABG_FETCH_TIMEOUT_SECONDS,
        DATA_MONTH_END,
        DATA_MONTH_START,
        MISSING_RATE_REFUSAL_THRESHOLD,
        SHOW_GFZ_DAY_FLAGS,
    )
except ImportError:
    ABG_FETCH_TIMEOUT_SECONDS = 20
    DATA_MONTH_START = "2024-05-01 00:00"
    DATA_MONTH_END = "2024-05-31 23:59"
    MISSING_RATE_REFUSAL_THRESHOLD = 0.2
    SHOW_GFZ_DAY_FLAGS = False

MISSING_THRESHOLD = 88888.0          # IAGA-2002 "no data" markers are 99999.00 (or 88888.00)
MONTH = (DATA_MONTH_START, DATA_MONTH_END)


def _dir(data_dir, kind="raw"):
    """Resolve data folder.

    - Explicit data_dir argument wins.
    - Otherwise STORM_DATA_DIR environment variable overrides both defaults.
    - Otherwise GFZ open files live in 'data/open' and raw files live in 'data/raw'.
    """
    if data_dir:
        return data_dir
    env_dir = os.environ.get("STORM_DATA_DIR")
    if env_dir:
        return env_dir
    return "data/open" if kind == "open" else "data/raw"


def _read_iaga(path, names):
    """Read an IAGA-2002 text file: the data start after the line beginning 'DATE'."""
    with open(path, encoding="latin1") as f:
        lines = f.read().splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith("DATE")) + 1
    df = pd.read_csv(path, sep=r"\s+", skiprows=first, header=None,
                     usecols=range(3 + len(names)), names=["d", "t", "doy"] + names,
                     engine="python", encoding="latin1")
    df.index = pd.to_datetime(df["d"] + " " + df["t"])
    return df[names]


BGS_URL = "https://imag-data.bgs.ac.uk/GIN_V1/GINServices"   # INTERMAGNET web service (documented at /GIN_V1)


class ABGUnavailable(RuntimeError):
    """Raised when Alibag data can be neither read locally nor fetched from the web service."""


def bgs_url(code, start, days, state="best-avail"):
    """URL of INTERMAGNET's GetData service for 1-minute IAGA-2002 data (max 366 days per request)."""
    q = {"Request": "GetData", "format": "iaga2002", "observatoryIagaCode": code,
         "samplesPerDay": "Minute", "publicationState": state,
         "dataStartDate": start, "dataDuration": str(days)}
    return BGS_URL + "?" + urllib.parse.urlencode(q)


def fetch_abg_files(start="2024-05-01", end="2024-05-31", cache_dir=None, chunk_days=10,
                    state="best-avail", timeout=ABG_FETCH_TIMEOUT_SECONDS):
    """Download Alibag IAGA-2002 files from the INTERMAGNET web service in short chunks
    (a single 31-day request failed on one network, so chunks are safer). Files are cached in a
    temp folder, NOT in the repo. Returns the list of file paths."""
    cache = cache_dir or os.path.join(tempfile.gettempdir(), "storm_cache")
    os.makedirs(cache, exist_ok=True)
    paths, day, last = [], pd.Timestamp(start), pd.Timestamp(end)
    while day <= last:
        remaining = (last - day).days + 1
        n = remaining if remaining <= chunk_days + 1 else chunk_days   # last chunk may be 11 days
        path = os.path.join(cache, f"abg{day:%Y%m%d}_{n}d_{state}.min")
        if not os.path.exists(path) or os.path.getsize(path) < 10_000:
            req = urllib.request.Request(bgs_url("ABG", f"{day:%Y-%m-%d}", n, state),
                                         headers={"User-Agent": "storm-or-not-educational/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = resp.read()
            except Exception as exc:                      # network down, 404 = no data, timeout...
                raise ABGUnavailable(f"Could not fetch Alibag data from INTERMAGNET ({exc}).") from exc
            # Validate that the response is actually an IAGA-2002 file before caching it.
            lines = data.decode("latin1", errors="replace").splitlines()
            if not any(line.startswith("DATE") for line in lines):
                raise ABGUnavailable(
                    f"INTERMAGNET response for {day:%Y-%m-%d} ({n} days) did not contain an IAGA-2002 'DATE' header."
                )
            with open(path, "wb") as f:
                f.write(data)
        paths.append(path)
        day += pd.Timedelta(days=n)
    return paths


def _build_abg(files, start, end):
    df = pd.concat([_read_iaga(f, ["X", "Y", "Z", "F"]) for f in files])
    df = df[~df.index.duplicated(keep="first")].sort_index()   # overlapping files were identical
    df = df.mask(df >= MISSING_THRESHOLD)
    df = df.reindex(pd.date_range(start, end, freq="min"))     # minutes with no row become NaN
    df["H"] = np.hypot(df["X"], df["Y"])
    return df


def load_abg(data_dir=None, start=MONTH[0], end=MONTH[1], source="auto"):
    """Alibag X, Y, Z, F and H = sqrt(X^2 + Y^2), one row per minute from start to end.
    Marker values (99999) become NaN; minutes with no row are NaN too, so gaps stay visible.
    source='local' reads files from the data folder, 'web' fetches from INTERMAGNET,
    'auto' uses local files if present and otherwise the web service (for a hosted app)."""
    local = sorted(glob.glob(os.path.join(_dir(data_dir, kind="raw"), "abg2024*vmin.min")))
    if source in ("local", "auto") and local:
        return _build_abg(local, start, end)
    if source == "local":
        raise ABGUnavailable("No local Alibag files found.")
    files = fetch_abg_files(pd.Timestamp(start).strftime("%Y-%m-%d"), pd.Timestamp(end).strftime("%Y-%m-%d"))
    return _build_abg(files, start, end)


def load_kp(data_dir=None):
    """GFZ Kp, 3-hourly. Index = start of the 3-hour interval. Missing code is -1."""
    path = os.path.join(_dir(data_dir, kind="open"), "kpdata.txt")
    df = pd.read_csv(path, sep=r"\s+", header=None, comment="#",
                     names=["yr", "mo", "dy", "hr", "hr_mid", "days", "days_mid", "kp", "ap", "flag"])
    df.index = pd.to_datetime(dict(year=df.yr, month=df.mo, day=df.dy, hour=df.hr.astype(float).astype(int)))
    df["kp"] = df["kp"].where(df["kp"] >= 0)
    df["ap"] = df["ap"].where(df["ap"] >= 0)
    return df[["kp", "ap", "flag"]]          # flag 1 = Kp definitive (GFZ format file Kp_ap.txt)


def load_quiet_days(data_dir=None, year=2024, month=5):
    """GFZ quiet/disturbed days for one month, exactly as printed.
    Returns {'quiet': [Q1..Q10], 'disturbed': [D1..D5], 'flags': {day: 'K'|'A'|'*'}}."""
    path = os.path.join(_dir(data_dir, kind="open"), f"QD_days{year}.txt")
    abbr = pd.Timestamp(year=year, month=month, day=1).strftime("%b")
    with open(path, encoding="latin1") as f:
        for line in f:
            if re.match(rf"\s*{abbr}\s+{year}\b", line):
                toks = re.findall(r"(\d+)([A-Za-z*]?)", line.split(str(year), 1)[1])
                days = [int(d) for d, _ in toks]
                flags = {int(d): flag for d, flag in toks if flag}
                return {"quiet": days[:10], "disturbed": days[10:15], "flags": flags}
    raise ValueError(f"No row for {abbr} {year} in {path}")


def load_dst(data_dir=None, year=2024, month=5):
    """Kyoto provisional Dst, hourly (nT). Column k of the table is the average for
    (k-1):00-k:00 UT, so the index is the START of each hour. Negative numbers run
    together in the file, so numbers are found with a regular expression."""
    path = os.path.join(_dir(data_dir, kind="raw"), f"dst_{year}_{month:02d}.txt")
    if not os.path.exists(path):
        return None                      # the hosted app may run without Dst
    rows = {}
    with open(path, encoding="latin1") as f:
        for line in f:
            m = re.match(r"^\s*(\d{1,2})\s+(.*)$", line.rstrip())
            if m and line.strip()[0].isdigit():
                vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
                if len(vals) == 24:
                    for h, v in enumerate(vals):
                        rows[pd.Timestamp(year, month, int(m.group(1)), h)] = v
    return pd.Series(rows, name="dst").sort_index()


def load_symh(data_dir=None, year=2024, month=5):
    """Kyoto SYM-H and ASY-H, 1 minute (nT). May include Alibag data: a timing reference only."""
    path = os.path.join(_dir(data_dir, kind="raw"), f"symh_{year}_{month:02d}.txt")
    if not os.path.exists(path):
        return None                      # the hosted app may run without SYM-H (3 MB, terms unclear)
    df = _read_iaga(path, ["ASYD", "ASYH", "SYMD", "SYMH"])
    return df.mask(df >= 8888)


def _minute_of_day(index):
    return index.hour * 60 + index.minute


def quiet_baseline(abg, quiet_days):
    """Mean H for each minute of the day over the given quiet days (the 'daily variation')."""
    assert len(abg) > 0, "quiet_baseline requires non-empty ABG data."
    months = abg.index.to_period("M").unique()
    assert len(months) == 1, f"quiet_baseline expects one calendar month, got {list(months.astype(str))}."
    h = abg.loc[abg.index.day.isin(list(quiet_days)), "H"]
    return h.groupby(_minute_of_day(h.index)).mean()


def residual(abg, baseline):
    """H minus the quiet-day curve for the same minute of the day."""
    mod = pd.Series(_minute_of_day(abg.index), index=abg.index)
    return abg["H"] - mod.map(baseline)


def summarize_window(start, end, abg, resid, kp, dst, symh, qd, max_missing=MISSING_RATE_REFUSAL_THRESHOLD):
    """Numbers the app (and the AI coach) may quote for a student-selected window.
    Everything here is computed from the files; nothing is guessed.
    Rate of change is refused when too much of the window is missing."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    h = abg.loc[s:e, "H"]
    r = resid.loc[s:e]
    n = len(h)
    miss = float(h.isna().mean()) if n else 1.0
    out = {"start": str(s), "end": str(e), "minutes": n, "fraction_missing": round(miss, 3)}

    if n and miss < 1.0:
        out["residual_min_nT"] = round(float(r.min()), 1)
        out["residual_min_time"] = str(r.idxmin())
        out["residual_mean_nT"] = round(float(r.mean()), 1)
        out["residual_max_nT"] = round(float(r.max()), 1)
    else:
        out["note"] = "No observatory data in this window (missing in the source). No data is not the same as no storm."

    if n > 1 and miss <= max_missing:
        step = h.diff().abs()                    # NaN wherever either minute is missing
        out["max_rate_nT_per_min"] = round(float(step.max()), 1)
        out["max_rate_time"] = str(step.idxmax())
        out["rate_pairs_used"] = int(step.notna().sum())
    else:
        out["max_rate_nT_per_min"] = None
        out["rate_refused"] = f"{miss:.0%} of the window is missing; no rate of change is computed across gaps."

    k = kp.loc[s.floor("3h"):e, "kp"].dropna() if kp is not None else []
    if len(k):
        out["kp_max"] = round(float(k.max()), 3)
        out["kp_max_interval_start"] = str(k.idxmax())
    d = dst.loc[s.floor("h"):e].dropna() if dst is not None else []
    if len(d):
        out["dst_min_nT"] = int(d.min())
        out["dst_min_hour_start"] = str(d.idxmin())
    y = symh.loc[s:e, "SYMH"].dropna() if symh is not None else []
    if len(y):
        out["symh_min_nT"] = int(y.min())
        out["symh_min_time"] = str(y.idxmin())
        out["symh_max_nT"] = int(y.max())

    status = {}
    for day in pd.date_range(s.normalize(), e.normalize(), freq="D"):
        dd = day.day
        if dd in qd["quiet"]:
            flag = qd["flags"].get(dd, "") if SHOW_GFZ_DAY_FLAGS else ""
            status[str(day.date())] = f"on GFZ quiet list (Q{qd['quiet'].index(dd) + 1}{flag})"
        elif dd in qd["disturbed"]:
            status[str(day.date())] = f"on GFZ disturbed list (D{qd['disturbed'].index(dd) + 1})"
        else:
            status[str(day.date())] = "not on either list"
    out["gfz_day_status"] = status
    out["baseline_days"] = qd["quiet"][:5]
    out["notes"] = ["provisional data", "baseline is approximate", "SYM-H may include Alibag (timing check only)"]
    return out
