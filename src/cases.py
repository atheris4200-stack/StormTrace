"""cases.py - the six teaching cases for "Storm or Not?" (May 2024, Alibag).
Each case is a window, the label we consider correct (from the data and GFZ's lists),
and the teaching point. Numbers are NOT stored here: run_case() computes them from the files.
"""
from config import LABELS
from src.storm_data import summarize_window

CASES = [
    {"id": "main_storm", "title": "10-11 May: the big one",
     "start": "2024-05-10 12:00", "end": "2024-05-12 00:00", "correct": "storm",
     "teaching_point": "Sudden jump at about 17 UT, deep drop by 11 May, and Kp, Dst and SYM-H all agree.",
     "trap": "The deepest Alibag point (about 10 UT on 11 May) is not at the Dst/SYM-H minimum (02 UT). One station and a global index differ in timing and size (unexplained)."},
    {"id": "moderate_storm", "title": "2 May: a smaller storm",
     "start": "2024-05-02 09:00", "end": "2024-05-03 03:00", "correct": "storm",
     "teaching_point": "Same method, much smaller signal: Kp about 6.7, Dst near -89 nT.",
     "trap": "Students who only look for huge dips will miss it."},
    {"id": "short_event", "title": "16 May: a short Kp 6 event",
     "start": "2024-05-16 03:00", "end": "2024-05-16 15:00", "correct": "storm",
     "teaching_point": "A brief disturbance a few days after the main storm.",
     "trap": "Short and moderate: is a bump of this size a storm? Use Kp and Dst to decide."},
    {"id": "quiet_day", "title": "8 May: a normal quiet day",
     "start": "2024-05-08 00:00", "end": "2024-05-08 23:59", "correct": "daily variation only",
     "teaching_point": "The quiet-day curve rises and falls by about 69 nT (the 8 May raw H range is about 88 nT). After subtracting the quiet-day curve, almost nothing is left.",
     "trap": "The raw trace still rises and falls by tens of nT. That is the daily variation, not a storm. 8 May is outside the five baseline days, so the flat result is a fair test."},
    {"id": "recovery_day", "title": "14 May: quiet by Kp, but not back to normal",
     "start": "2024-05-14 00:00", "end": "2024-05-14 23:59", "correct": "storm recovery",
     "teaching_point": "GFZ ranks 14 May among the ten quietest days and Kp is low, yet daily mean Dst is about -45 nT (min -54 nT) and daily mean residual is about -39 nT (min -50.5 nT).",
     "trap": "A student may call it a new storm. It is the slow tail of the 10-12 May storm. Dst and the residual agree with each other."},
    {"id": "missing_day", "title": "13 May: no data",
     "start": "2024-05-13 00:00", "end": "2024-05-13 23:59", "correct": "cannot tell (no data)",
     "teaching_point": "The observatory file has no data for this day (also 1 May). Kp (6.0), Dst and SYM-H show the storm continued.",
     "trap": "No data is not the same as no storm. The app must show the gap and refuse a rate of change."},
]


def run_case(case, abg, resid, kp, dst, symh, qd):
    """Return the case plus the computed numbers (what the AI coach may quote)."""
    numbers = summarize_window(case["start"], case["end"], abg, resid, kp, dst, symh, qd)
    return {**case, "numbers": numbers}
