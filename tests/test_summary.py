"""tests/test_summary.py - verify summarize_window(), cases, labels, and GFZ flag hiding."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import LABELS
from src import cases as case_mod
from src import storm_data as sd


@pytest.fixture(scope="module")
def dataset():
    abg = sd.load_abg()
    kp = sd.load_kp()
    qd = sd.load_quiet_days()
    dst = sd.load_dst()
    symh = sd.load_symh()
    base = sd.quiet_baseline(abg, qd["quiet"][:5])
    res = sd.residual(abg, base)
    return abg, res, kp, dst, symh, qd


def test_labels_single_source_of_truth():
    assert case_mod.LABELS is LABELS
    assert "storm recovery" in LABELS


def test_all_cases_have_valid_correct_label():
    assert len(case_mod.CASES) == 6
    for c in case_mod.CASES:
        assert c["correct"] in LABELS


def test_missing_day_refuses_rate_of_change(dataset):
    abg, res, kp, dst, symh, qd = dataset
    out = sd.summarize_window("2024-05-13 00:00", "2024-05-13 23:59", abg, res, kp, dst, symh, qd)
    assert out["fraction_missing"] == 1.0
    assert out["max_rate_nT_per_min"] is None
    assert "residual_min_nT" not in out
    assert "No data is not the same as no storm" in out["note"]
    assert out["kp_max"] == 6.0


def test_quiet_day_outside_baseline_runs_cleanly(dataset):
    abg, res, kp, dst, symh, qd = dataset
    out = sd.summarize_window("2024-05-08 00:00", "2024-05-08 23:59", abg, res, kp, dst, symh, qd)
    assert out["fraction_missing"] == 0.0
    assert out["max_rate_nT_per_min"] is not None
    assert "2024-05-08" in out["gfz_day_status"]


def test_gfz_day_flags_are_hidden_by_default(dataset):
    """Day 4 has flag 'K' in QD_days2024.txt; it must not appear while SHOW_GFZ_DAY_FLAGS=False."""
    abg, res, kp, dst, symh, qd = dataset
    assert qd["flags"].get(4) == "K"
    out = sd.summarize_window("2024-05-04 00:00", "2024-05-04 23:59", abg, res, kp, dst, symh, qd)
    status_str = out["gfz_day_status"]["2024-05-04"]
    assert status_str == "on GFZ quiet list (Q4)"
    assert "Q4K" not in status_str


def test_optional_dst_and_symh_none(dataset):
    abg, res, kp, _, _, qd = dataset
    out = sd.summarize_window("2024-05-10 12:00", "2024-05-12 00:00", abg, res, kp, None, None, qd)
    assert "dst_min_nT" not in out
    assert "symh_min_nT" not in out
    assert "kp_max" in out
    assert "residual_min_nT" in out
