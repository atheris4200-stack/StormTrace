"""tests/test_vercel_api.py - verify pure-Python Vercel API math matches storm_data.py exactly."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))

import _coach as api_coach
import _geomag as gm
from src import cases as case_mod
from src import storm_data as sd


def test_vercel_api_matches_storm_data_on_all_six_cases():
    # Pandas/numpy reference implementation
    abg = sd.load_abg()
    kp = sd.load_kp()
    qd = sd.load_quiet_days()
    dst = sd.load_dst()
    symh = sd.load_symh()
    base = sd.quiet_baseline(abg, qd["quiet"][:5])
    resid = sd.residual(abg, base)

    # Zero-dependency Vercel pure-Python implementation
    b = gm.get_month_bundle()

    for c in case_mod.CASES:
        ref = sd.summarize_window(c["start"], c["end"], abg, resid, kp, dst, symh, qd)
        got = gm.summarize_window_pure(
            c["start"], c["end"], b["abg_h"], b["baseline"], b["kp_rows"], b["dst"], b["symh"], b["qd"]
        )
        assert got["minutes"] == ref["minutes"]
        assert got["fraction_missing"] == ref["fraction_missing"]
        assert got.get("residual_min_nT") == ref.get("residual_min_nT")
        assert got.get("residual_mean_nT") == ref.get("residual_mean_nT")
        assert got.get("residual_max_nT") == ref.get("residual_max_nT")
        assert got.get("max_rate_nT_per_min") == ref.get("max_rate_nT_per_min")
        assert got.get("kp_max") == ref.get("kp_max")
        assert got.get("dst_min_nT") == ref.get("dst_min_nT")
        assert got.get("symh_min_nT") == ref.get("symh_min_nT")
        assert got["gfz_day_status"] == ref["gfz_day_status"]


def test_vercel_coach_number_check_and_fallback():
    summary = {"fraction_missing": 0.0, "residual_min_nT": -464.4, "residual_max_nT": 117.4, "residual_mean_nT": -239.2, "kp_max": 9.0, "dst_min_nT": -406, "symh_min_nT": -518}
    assert api_coach._grounded("Residual min is -464.4 nT and Kp max is 9.0.", summary) is True
    assert api_coach._grounded("Residual min is -999.0 nT.", summary) is False
    assert api_coach._violates_policy("Definitely a storm affecting GPS.") is True
    assert "not the same as no storm" in api_coach.template_tutor("Why is 13 May missing?", summary)
