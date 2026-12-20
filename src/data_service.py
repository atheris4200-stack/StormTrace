"""src/data_service.py - cached data loading and display-time helpers for STORMTRACE.

All timestamps stay UTC inside calculations and summarize_window().
IST (UTC+05:30) is applied ONLY when displaying labels, axes, and hover text.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from config import IST_OFFSET_HOURS, IST_OFFSET_MINUTES, TZ_IST
from src import storm_data as sd

IST_DELTA = pd.Timedelta(hours=IST_OFFSET_HOURS, minutes=IST_OFFSET_MINUTES)


def to_display_time(ts, tz_mode: str):
    """Convert a UTC timestamp or DatetimeIndex to IST for display only."""
    if tz_mode == TZ_IST:
        return ts + IST_DELTA
    return ts


def format_timestamp(ts_str: str | None, tz_mode: str) -> str:
    """Format a UTC timestamp string from summarize_window() into UTC or IST display text."""
    if not ts_str:
        return "n/a"
    ts = pd.Timestamp(ts_str)
    disp = to_display_time(ts, tz_mode)
    label = "IST" if tz_mode == TZ_IST else "UTC"
    return f"{disp:%d %b %H:%M} {label}"


def daily_kp_summary(kp: pd.DataFrame) -> pd.DataFrame:
    """Compute daily maximum Kp for May 1..31 from GFZ kpdata.txt."""
    may = kp.loc["2024-05-01 00:00":"2024-05-31 23:59", "kp"]
    daily = may.groupby(may.index.day).max().reindex(range(1, 32))
    out = pd.DataFrame({"day": range(1, 32), "kp_max": daily.values})
    out["date"] = [f"2024-05-{d:02d}" for d in out["day"]]
    return out


def compute_main_storm_milestones(abg, resid, symh, start: str, end: str) -> list[dict]:
    """Compute milestone annotations directly from the data (never hardcoded)."""
    milestones = []
    if symh is not None:
        s_win = symh.loc[start:end, "SYMH"].dropna()
        if len(s_win):
            peak_ts = s_win.idxmax()
            min_ts = s_win.idxmin()
            if float(s_win.loc[peak_ts]) > 30:
                milestones.append({
                    "time": peak_ts,
                    "label": f"SYM-H peak {int(s_win.loc[peak_ts]):+d} nT",
                    "series": "symh",
                })
            if float(s_win.loc[min_ts]) < -150:
                milestones.append({
                    "time": min_ts,
                    "label": f"SYM-H min {int(s_win.loc[min_ts])} nT",
                    "series": "symh",
                })
    if resid is not None:
        r_win = resid.loc[start:end].dropna()
        if len(r_win) and float(r_win.min()) < -150:
            milestones.append({
                "time": r_win.idxmin(),
                "label": f"ABG residual min {float(r_win.min()):.1f} nT",
                "series": "resid",
            })
    return milestones


@st.cache_data(show_spinner=False, ttl=3600)
def load_all_data() -> dict:
    """Load open GFZ files, local-or-web ABG data, and optional Kyoto Dst/SYM-H files.

    Raises storm_data.ABGUnavailable if ABG cannot be read locally or fetched from INTERMAGNET.
    """
    kp = sd.load_kp()
    qd = sd.load_quiet_days()
    abg = sd.load_abg(source="auto")
    dst = sd.load_dst()
    symh = sd.load_symh()
    baseline = sd.quiet_baseline(abg, qd["quiet"][:5])
    resid = sd.residual(abg, baseline)
    return {
        "abg": abg,
        "kp": kp,
        "qd": qd,
        "dst": dst,
        "symh": symh,
        "baseline": baseline,
        "resid": resid,
        "missing_days": [
            int(day.day)
            for day in pd.date_range("2024-05-01", "2024-05-31", freq="D")
            if abg.loc[f"{day:%Y-%m-%d} 00:00":f"{day:%Y-%m-%d} 23:59", "H"].isna().all()
        ],
    }
