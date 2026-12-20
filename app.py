"""app.py - STORMTRACE ("Storm or not?") Observatory Console entry point (layout only).

Real Alibag May 2024 data sits front-and-center above the fold.
Includes BOTH:
- Grounded Lab Tutor Q&A chatbot (TUTOR.EXE) for concept & graph questions
- Grounded Reasoning Coach inside 01 CALL (critiques your label + one-line reason)
"""
from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from config import (
    APP_NAME,
    APP_TAGLINE,
    ENABLE_TIER1_ENV,
    ENABLE_TIER2_TYPE,
    LABELS,
    MAX_COACH_CALLS_PER_SESSION,
    MAX_REASON_CHARS,
    STATION_CODE,
    STATION_MONTH_LABEL,
    TZ_IST,
    TZ_UTC,
)
from src import cases as case_mod
from src import coach as coach_mod
from src import storm_data as sd
from src.data_service import daily_kp_summary, load_all_data, to_display_time
from src.theme import inject_theme_css
from src.ui import (
    build_main_figure,
    render_case_feed,
    render_case_title_banner,
    render_coach_box,
    render_command_topbar,
    render_footer,
    render_help_and_limits,
    render_hero_telemetry_panel,
    render_kp_thermal_rail,
    render_may_ruler,
    render_os_window_header,
    render_peel_badge,
    render_summary_metrics,
)

# ---------------------------------------------------------------------------
# Page setup (no emojis)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title=f"{APP_NAME} - {APP_TAGLINE}",
    page_icon=None,
    layout="wide",
)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "active_case_id" not in st.session_state:
    st.session_state.active_case_id = case_mod.CASES[0]["id"]
if "answered_cases" not in st.session_state:
    st.session_state.answered_cases = {}
if "coach_cache" not in st.session_state:
    st.session_state.coach_cache = {}
if "coach_calls_used" not in st.session_state:
    st.session_state.coach_calls_used = 0
if "coach_replies" not in st.session_state:
    st.session_state.coach_replies = {}
if "tutor_history" not in st.session_state:
    st.session_state.tutor_history = []  # [{"role": "user"|"assistant", "content": ..., "note": ...}]
if "scanlines_on" not in st.session_state:
    st.session_state.scanlines_on = True

# ---------------------------------------------------------------------------
# Load data (unchanged backend)
# ---------------------------------------------------------------------------
try:
    with st.spinner("Loading Alibag and GFZ May 2024 data..."):
        data = load_all_data()
except sd.ABGUnavailable as exc:
    inject_theme_css(kp_max=None, scanlines_on=st.session_state.scanlines_on)
    st.title(f"{APP_NAME} — {APP_TAGLINE}")
    st.error("Could not load Alibag (ABG) observatory data right now. Check network or place `.min` files in `data/raw/`.")
    st.caption(f"Details: {exc}")
    render_help_and_limits(abg=None)
    render_footer(False, False)
    st.stop()

abg = data["abg"]
kp = data["kp"]
qd = data["qd"]
dst = data["dst"]
symh = data["symh"]
baseline = data["baseline"]
resid = data["resid"]
missing_days = data["missing_days"]
daily_kp = daily_kp_summary(kp)

case_map = {c["id"]: c for c in case_mod.CASES}
active_case = case_map[st.session_state.active_case_id]

cs = pd.Timestamp(active_case["start"])
ce = pd.Timestamp(active_case["end"])
slider_key = f"win_slider_{active_case['id']}"
ws_pre, we_pre = st.session_state.get(slider_key, (cs, ce))

# Compute real summary strictly in UTC (drives telemetry, bloom, coach, and tutor).
summary = sd.summarize_window(ws_pre, we_pre, abg, resid, kp, dst, symh, qd)
active_kp_max = float(summary.get("kp_max", 0.0))

inject_theme_css(kp_max=active_kp_max, scanlines_on=st.session_state.scanlines_on)

if ENABLE_TIER2_TYPE:
    st.markdown(f'<div class="st-spine">{STATION_CODE} // {STATION_MONTH_LABEL.upper()}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 1. Command Top Bar + May 2024 Kp Ruler
# ---------------------------------------------------------------------------
render_command_topbar(active_case, missing_days)

ctrl_a, ctrl_b, ctrl_c = st.columns([2.2, 0.9, 0.9])
with ctrl_a:
    render_may_ruler(daily_kp, active_case, missing_days)
with ctrl_b:
    tz_mode = st.radio(
        "Time zone",
        options=[TZ_UTC, TZ_IST],
        horizontal=True,
        help="All calculations run in UTC. IST adds +05:30 for display only.",
    )
with ctrl_c:
    if ENABLE_TIER1_ENV:
        st.session_state.scanlines_on = st.checkbox(
            "CRT scanlines",
            value=st.session_state.scanlines_on,
            help="Applied to the outer shell only; off over plotted data.",
        )

# ---------------------------------------------------------------------------
# 2. Primary Workbench Above the Fold:
#    Left: REAL #EBEBE6 Magnetometer Plate + peel toggles + window slider + Lab Tutor Q&A
#    Center: ABG_SPEC.DAT 2-up big-number telemetry + grounded Tutor Q&A log
#    Right: MAY2024.DIR real-waveform sparkline case cards
# ---------------------------------------------------------------------------
main_plate, main_spec, main_feed = st.columns([2.22, 1.05, 0.86], gap="medium")

with main_plate:
    render_case_title_banner(active_case, missing_days)

    if dst is None or symh is None:
        st.info("Dst and SYM-H are not included in the public version.")

    t1, t2, t3 = st.columns(3)
    show_raw = t1.checkbox("Raw H (ABG)", value=True, key="tog_raw")
    show_baseline = t2.checkbox("Quiet-day curve", value=False, key="tog_base")
    show_residual = t3.checkbox("Residual (H - quiet)", value=active_case["id"] != "quiet_day", key="tog_resid")

    t4, t5, t6 = st.columns(3)
    show_symh = t4.checkbox("SYM-H (timing)", value=False, key="tog_symh") if symh is not None else False
    show_dst = t5.checkbox("Dst (steps)", value=False, key="tog_dst") if dst is not None else False
    show_kp = t6.checkbox("Kp rail", value=True, key="tog_kp")

    render_peel_badge(show_baseline, show_residual)

    options_utc = list(pd.date_range(cs, ce, freq="15min"))
    if options_utc[-1] != ce:
        options_utc.append(ce)

    def _fmt_slider(ts: pd.Timestamp) -> str:
        disp = to_display_time(ts, tz_mode)
        return f"{disp:%d %b %H:%M} {tz_mode}"

    fig = build_main_figure(
        case=active_case, abg=abg, baseline=baseline, resid=resid, kp=kp, dst=dst, symh=symh,
        show_raw=show_raw, show_baseline=show_baseline, show_residual=show_residual,
        show_symh=show_symh, show_dst=show_dst, show_kp=show_kp,
        win_start=ws_pre, win_end=we_pre, tz_mode=tz_mode, missing_days=missing_days,
    )

    if ENABLE_TIER1_ENV:
        with st.container(key="plate_bloom"):
            with st.container(key="plate_frame"):
                st.plotly_chart(fig, width="stretch")
        render_kp_thermal_rail(kp, cs, ce, tz_mode)
    else:
        st.plotly_chart(fig, width="stretch")

    win_start, win_end = st.select_slider(
        f"Inspect window ({tz_mode}; calculations stay UTC)",
        options=options_utc,
        value=(options_utc[0], options_utc[-1]),
        format_func=_fmt_slider,
        key=slider_key,
    )

# Refresh summary for the current slider selection.
summary = sd.summarize_window(win_start, win_end, abg, resid, kp, dst, symh, qd)

with main_spec:
    render_hero_telemetry_panel(summary, tz_mode, active_case)

    # Grounded Lab Tutor Q&A Chatbot (TUTOR.EXE)
    render_os_window_header("LAB Q&A", "TUTOR.EXE")

    # Quick 1-click starter questions
    q1, q2 = st.columns(2)
    quick_q = None
    if q1.button("Explain Kp", width="stretch", key="qq_kp"):
        quick_q = "Explain the Kp index in this window."
    if q2.button("Kp vs SYM-H", width="stretch", key="qq_symh"):
        quick_q = "Explain the difference between Kp and SYM-H."
    q3, q4 = st.columns(2)
    if q3.button("Why residual?", width="stretch", key="qq_res"):
        quick_q = "How is the residual computed from the quiet-day curve?"
    if q4.button("13 May gap?", width="stretch", key="qq_gap"):
        quick_q = "Why is 13 May missing, and does that mean no storm?"

    chat_input_q = None
    with st.form("tutor_form", clear_on_submit=True):
        typed_q = st.text_input(
            "Ask the lab tutor",
            max_chars=MAX_REASON_CHARS,
            placeholder="Ask about Kp, Dst, SYM-H...",
            label_visibility="collapsed",
        )
        fc1, fc2 = st.columns([2.2, 1.0])
        send_q = fc1.form_submit_button("Ask tutor", width="stretch")
        clear_q = fc2.form_submit_button("Clear", width="stretch")

    if clear_q:
        st.session_state.tutor_history = []
        st.rerun()
    if send_q and typed_q.strip():
        chat_input_q = typed_q.strip()
    active_q = quick_q or chat_input_q

    if active_q:
        with st.spinner("Thinking (grounded in computed numbers)..."):
            ans = coach_mod.ask_tutor(
                question=active_q,
                summary=summary,
                history=st.session_state.tutor_history,
                cache=st.session_state.coach_cache,
                calls_used=st.session_state.coach_calls_used,
            )
        st.session_state.coach_calls_used = ans["calls_used"]
        src_note = (
            "grounded reply"
            if ans["source"] in ("groq", "cache") and ans.get("reason_code") == "ok"
            else "built-in concept note"
        )
        st.session_state.tutor_history.append({"role": "user", "content": active_q})
        st.session_state.tutor_history.append({"role": "assistant", "content": ans["text"], "note": src_note})
        st.rerun()

    if st.session_state.tutor_history:
        with st.container(height=210):
            for msg in st.session_state.tutor_history[-8:]:
                if msg["role"] == "user":
                    st.markdown(
                        f'<div class="st-chat-user"><span class="st-chat-who" style="color:#8BFF3B;">You</span>'
                        f'{html.escape(msg["content"])}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    note = html.escape(msg.get("note", ""))
                    st.markdown(
                        f'<div class="st-chat-bot"><span class="st-chat-who" style="color:#2BE4DC;">Tutor · {note}</span>'
                        f'{html.escape(msg["content"])}</div>',
                        unsafe_allow_html=True,
                    )
    else:
        st.caption("Ask any question about Kp, Dst, SYM-H, quiet-day curves, or missing data.")

    remaining = max(0, MAX_COACH_CALLS_PER_SESSION - st.session_state.coach_calls_used)
    st.caption(f"AI calls left this session: {remaining}/{MAX_COACH_CALLS_PER_SESSION}")

with main_feed:
    new_case_id = render_case_feed(case_mod.CASES, st.session_state.active_case_id, resid, kp, missing_days)
    if new_case_id != st.session_state.active_case_id:
        st.session_state.active_case_id = new_case_id
        st.rerun()

st.markdown('<div class="st-tick-rule"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# 3. Bottom 3-Module Observatory Dock
# ---------------------------------------------------------------------------
dock_1, dock_2, dock_3 = st.columns(3, gap="medium")

with dock_1:
    render_os_window_header("01 CALL", "CALL.EXE")
    existing = st.session_state.answered_cases.get(active_case["id"])
    default_label_idx = LABELS.index(existing["label"]) if (existing and existing["label"] in LABELS) else 0
    chosen_label = st.selectbox(
        "Classify this window",
        options=LABELS,
        index=default_label_idx,
        key=f"label_{active_case['id']}",
    )
    reason_text = st.text_area(
        f"One-line reason for your label (max {MAX_REASON_CHARS} chars)",
        value=existing["reason"] if existing else "",
        max_chars=MAX_REASON_CHARS,
        height=68,
        placeholder="Cite residual, Kp, Dst, or missing data to support your label.",
        key=f"reason_{active_case['id']}",
    )
    b1, b2 = st.columns(2)
    if b1.button("Check answer", type="primary", width="stretch", key=f"submit_{active_case['id']}"):
        st.session_state.answered_cases[active_case["id"]] = {
            "label": chosen_label,
            "reason": reason_text.strip(),
        }
        st.rerun()
    if b2.button("Coach critique", width="stretch", key=f"coach_btn_{active_case['id']}"):
        with st.spinner("Critiquing your label against computed numbers..."):
            reply = coach_mod.ask_coach(
                summary=summary,
                label=chosen_label,
                reason=reason_text.strip(),
                cache=st.session_state.coach_cache,
                calls_used=st.session_state.coach_calls_used,
            )
        st.session_state.coach_calls_used = reply["calls_used"]
        st.session_state.coach_replies[active_case["id"]] = reply
        st.rerun()

    coach_reply = st.session_state.coach_replies.get(active_case["id"])
    render_coach_box(coach_reply, is_missing_case=(active_case["id"] == "missing_day"))

with dock_2:
    render_os_window_header("02 DATA", "STATS.DAT")
    render_summary_metrics(summary, tz_mode)

with dock_3:
    render_os_window_header("03 NOTES", "NOTES.LOG")
    answered = st.session_state.answered_cases.get(active_case["id"])
    if not answered:
        st.markdown(
            '<div class="st-dock-box"><p style="margin:0;color:#9EABBC;font-family:var(--st-mono);font-size:13px;">'
            'Locked until you submit your label in 01 CALL. Teaching point and trap appear after your answer.</p></div>',
            unsafe_allow_html=True,
        )
    else:
        expected = active_case["correct"]
        if answered["label"] == expected:
            st.success(f"Matches our case label: **{expected}** (Consistent with GFZ Kp and Dst where available).")
        else:
            st.warning(f"You chose **{answered['label']}**. Our case label is **{expected}**.")
        st.markdown(f"**Teaching point:** {active_case['teaching_point']}")
        st.markdown(f"**Trap to watch:** {active_case['trap']}")

render_help_and_limits(abg=abg, expanded=False)
render_footer(dst_available=dst is not None, symh_available=symh is not None)
