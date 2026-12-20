"""Run this to check the loaders against the numbers in data_log.md, and to draw an overview plot.
    STORM_DATA_DIR=path/to/raw python check_storm_data.py
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import storm_data as sd

abg = sd.load_abg(); kp = sd.load_kp(); qd = sd.load_quiet_days()
dst = sd.load_dst(); symh = sd.load_symh()
base = sd.quiet_baseline(abg, qd["quiet"][:5]); res = sd.residual(abg, base)

checks = {
    "ABG minutes (expect 44640)": len(abg),
    "ABG missing minutes (expect 2880)": int(abg["H"].isna().sum()),
    "Kp rows (expect 248)": len(kp),
    "Kp flag all 1 (definitive)": bool((kp["flag"] == 1).all()),
    "Quiet list Q1-Q10 (expect 22 28 9 4 25 8 29 20 7 14)": qd["quiet"],
    "Disturbed D1-D5 (expect 11 10 12 2 13)": qd["disturbed"],
    "Dst hours (expect 744)": len(dst),
    "Dst min (expect -406 at 2024-05-11 02:00)": (int(dst.min()), str(dst.idxmin())),
    "SYM-H rows (expect 44640)": len(symh),
    "SYM-H min (expect -518 at 2024-05-11 02:14)": (int(symh.SYMH.min()), str(symh.SYMH.idxmin())),
    "Residual min": (round(float(res.min()), 1), str(res.idxmin())),
}
ok = True
for k_, v in checks.items():
    print(f"{k_}: {v}")
expect = [("ABG minutes", 44640), ("ABG missing", 2880), ("Kp rows", 248), ("Dst hours", 744), ("SYM-H rows", 44640)]
assert len(abg) == 44640 and int(abg["H"].isna().sum()) == 2880
assert len(kp) == 248 and bool((kp["flag"] == 1).all())
assert qd["quiet"] == [22, 28, 9, 4, 25, 8, 29, 20, 7, 14] and qd["disturbed"] == [11, 10, 12, 2, 13]
assert len(dst) == 744 and int(dst.min()) == -406
assert len(symh) == 44640 and int(symh.SYMH.min()) == -518
print("\nAll loader checks passed.\n")

for label, a, b in [("MAIN STORM 10 May 12:00 - 12 May 00:00", "2024-05-10 12:00", "2024-05-12 00:00"),
                    ("QUIET OUTSIDE BASELINE 8 May", "2024-05-08 00:00", "2024-05-08 23:59"),
                    ("MISSING DAY 13 May", "2024-05-13 00:00", "2024-05-13 23:59")]:
    print(label)
    print(json.dumps(sd.summarize_window(a, b, abg, res, kp, dst, symh, qd), indent=1, default=str)[:1800], "\n")

fig, ax = plt.subplots(3, 1, figsize=(11, 9), sharex=False)
ax[0].plot(abg.index, abg["H"], lw=.5, color="C0"); ax[0].set_title("Alibag H, May 2024 (gaps = missing in source: 1 and 13 May)")
ax[0].set_ylabel("H (nT)")
w = slice("2024-05-09", "2024-05-14 23:59")
ax[1].plot(res.loc[w].index, res.loc[w], lw=.6, label="Alibag residual (H minus quiet-day curve)")
ax[1].plot(dst.loc[w].index, dst.loc[w], lw=1.5, label="Dst hourly (provisional)")
ax[1].plot(symh.loc[w].index, symh.loc[w, "SYMH"], lw=.5, alpha=.6, label="SYM-H (timing only)")
ax[1].axhline(0, color="k", lw=.5); ax[1].set_ylabel("nT"); ax[1].legend(fontsize=8); ax[1].set_title("9-14 May 2024, UTC")
ax[2].bar(kp.loc[w].index, kp.loc[w, "kp"], width=.12, align="edge", color="C3"); ax[2].set_ylabel("Kp"); ax[2].set_ylim(0, 9)
ax[2].set_title("Kp (GFZ, definitive)")
fig.text(.01, .005, "Data: INTERMAGNET/IIG (Alibag, reported), GFZ (Kp), WDC Kyoto (Dst, SYM-H; provisional). Educational, unofficial.", fontsize=7)
plt.tight_layout(rect=(0, .02, 1, 1)); plt.savefig("may2024_overview.png", dpi=130)
print("Saved may2024_overview.png")
