"""tests/test_loaders.py - pytest checks converted from check_storm_data.py plus new checks.

Run from the project root:
    pytest -v
"""
from __future__ import annotations

import glob
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import storm_data as sd


@pytest.fixture(scope="module")
def loaded_data():
    """Load all May 2024 datasets once for this test module."""
    abg = sd.load_abg()
    kp = sd.load_kp()
    qd = sd.load_quiet_days()
    dst = sd.load_dst()
    symh = sd.load_symh()
    base = sd.quiet_baseline(abg, qd["quiet"][:5])
    res = sd.residual(abg, base)
    return abg, kp, qd, dst, symh, base, res


def test_abg_shape_and_missing(loaded_data):
    abg, *_ = loaded_data
    assert len(abg) == 44640
    # 1 May (1440 min) and 13 May (1440 min) are completely missing in the source.
    assert int(abg["H"].isna().sum()) == 2880
    assert abg.loc["2024-05-01 00:00":"2024-05-01 23:59", "H"].isna().all()
    assert abg.loc["2024-05-13 00:00":"2024-05-13 23:59", "H"].isna().all()


def test_kp_shape_and_definitive_flag(loaded_data):
    _, kp, *_ = loaded_data
    assert len(kp) == 248
    assert bool((kp["flag"] == 1).all())


def test_quiet_and_disturbed_days(loaded_data):
    _, _, qd, *_ = loaded_data
    assert qd["quiet"] == [22, 28, 9, 4, 25, 8, 29, 20, 7, 14]
    assert qd["disturbed"] == [11, 10, 12, 2, 13]


def test_dst_and_symh_values(loaded_data):
    _, _, _, dst, symh, *_ = loaded_data
    assert dst is not None and len(dst) == 744
    assert int(dst.min()) == -406
    assert str(dst.idxmin()) == "2024-05-11 02:00:00"

    assert symh is not None and len(symh) == 44640
    assert int(symh["SYMH"].min()) == -518
    assert str(symh["SYMH"].idxmin()) == "2024-05-11 02:14:00"


def test_dir_defaults_and_override(monkeypatch):
    monkeypatch.delenv("STORM_DATA_DIR", raising=False)
    assert sd._dir(None, kind="open") == "data/open"
    assert sd._dir(None, kind="raw") == "data/raw"
    assert sd._dir("custom/dir", kind="open") == "custom/dir"

    monkeypatch.setenv("STORM_DATA_DIR", "override/dir")
    assert sd._dir(None, kind="open") == "override/dir"
    assert sd._dir(None, kind="raw") == "override/dir"


def test_quiet_baseline_single_month_assert(loaded_data):
    abg, _, qd, *_ = loaded_data
    # Single month works cleanly.
    base = sd.quiet_baseline(abg, qd["quiet"][:5])
    assert len(base) == 1440

    # Spanning two calendar months must fail loudly.
    idx = pd.to_datetime(["2024-04-30 23:59", "2024-05-01 00:00"])
    two_month = pd.DataFrame({"H": [39000.0, 39010.0]}, index=idx)
    with pytest.raises(AssertionError, match="one calendar month"):
        sd.quiet_baseline(two_month, [30, 1])


def test_overlapping_abg_files_agree():
    """Verify every pair of overlapping local ABG files agrees identically (ignoring missing markers)."""
    files = sorted(glob.glob(os.path.join("data/raw", "abg2024*vmin.min")))
    assert len(files) >= 2
    frames = {}
    for f in files:
        df = sd._read_iaga(f, ["X", "Y", "Z", "F"])
        frames[Path(f).name] = df.mask(df >= sd.MISSING_THRESHOLD)

    names = list(frames.keys())
    overlap_pairs_checked = 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = frames[names[i]], frames[names[j]]
            common = a.index.intersection(b.index)
            if len(common) == 0:
                continue
            overlap_pairs_checked += 1
            for col in ["X", "Y", "Z", "F"]:
                sa, sb = a.loc[common, col], b.loc[common, col]
                # Both must agree on where data is missing.
                assert (sa.isna() == sb.isna()).all(), (
                    f"Missing mask mismatch between {names[i]} and {names[j]} on {col}"
                )
                valid = sa.notna()
                if valid.any():
                    max_diff = float((sa[valid] - sb[valid]).abs().max())
                    assert max_diff == 0.0, (
                        f"Value mismatch ({max_diff} nT) between {names[i]} and {names[j]} on {col}"
                    )
    assert overlap_pairs_checked >= 1


def test_fetch_abg_rejects_response_without_date_header(tmp_path):
    """fetch_abg_files must reject non-IAGA payloads instead of caching garbage."""

    class FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"<html><body>Service error - no data</body></html>"

    with patch("urllib.request.urlopen", return_value=FakeResp()):
        with pytest.raises(sd.ABGUnavailable, match="DATE"):
            sd.fetch_abg_files(
                start="2024-05-01",
                end="2024-05-02",
                cache_dir=str(tmp_path),
            )
    assert list(tmp_path.iterdir()) == []
