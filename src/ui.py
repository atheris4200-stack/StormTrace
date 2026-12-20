"""src/ui.py - Observatory Console UI components for STORMTRACE (UI/UX only).

Spatial structure inspired by the user's observatory mission-overview reference:
  1. Compact Observatory Command Top Bar
  2. Hero Stage: Stippled ABG Geomagnetic Globe + 2-up Telemetry Spec Panel + Real-Sparkline Case Feed
  3. Integrated Coach / Reasoning Bar across the bottom of the hero
  4. Full-Width #EBEBE6 Paper Magnetometer Inspection Plate + 4px Thermal Kp Rail + Window Slider
  5. Three-column bottom Observatory Dock (01 CALL.EXE / 02 STATS.DAT / 03 NOTES.LOG)
  6. Credits-block footer with pixel-block border

Backend, loaders, calculations, and coach grounding are completely untouched.
"""
from __future__ import annotations

import base64
import html

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from config import (
    APP_NAME,
    APP_TAGLINE,
    ENABLE_TIER1_ENV,
    ENABLE_TIER2_TYPE,
    ENABLE_TIER3_ARTEFACTS,
    STATION_CODE,
    STATION_MONTH_LABEL,
    TZ_IST,
)
from src.artefacts import (
    build_case_sparkline_svg,
    build_moire_badge_svg,
    build_voyager_abg_disc_svg,
    load_svg,
)
from src.data_service import (
    compute_main_storm_milestones,
    format_timestamp,
    to_display_time,
)
from src.theme import get_plot_colors, kp_to_thermal_color


def _day_range_for_case(case: dict) -> set[int]:
    s = pd.Timestamp(case["start"]).normalize()
    e = pd.Timestamp(case["end"]).normalize()
    return {int(d.day) for d in pd.date_range(s, e, freq="D")}


def render_os_window_header(title: str, exe_name: str) -> None:
    if ENABLE_TIER3_ARTEFACTS:
        st.markdown(
            f'<div class="st-os-bar">'
            f'<span>{html.escape(exe_name)} // {html.escape(title)}</span>'
            f'<span class="st-os-btns"><span class="st-os-btn">_</span><span class="st-os-btn">□</span></span>'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f'<div style="font-weight:700;margin-bottom:4px;">{html.escape(title)}</div>', unsafe_allow_html=True)


def render_command_topbar(active_case: dict, missing_days: list[int]) -> None:
    """Crisp single-band observatory header (brand + station coords + active status stamps)."""
    icon_globe = load_svg("pixel_globe.svg") if ENABLE_TIER3_ARTEFACTS else ""
    icon_disc = load_svg("pixel_disc.svg") if ENABLE_TIER3_ARTEFACTS else ""
    stamps = ['<span class="st-stamp">PROVISIONAL</span>', '<span class="st-stamp st-stamp-lime">OBSERVED</span>']
    if active_case["id"] == "main_storm":
        stamps.append('<span class="st-stamp st-stamp-amber">UNEXPLAINED GAP</span>')
    if _day_range_for_case(active_case) & set(missing_days):
        stamps.append('<span class="st-stamp st-stamp-lime">NO DATA IS NOT NO STORM</span>')

    st.markdown(
        f'<div class="st-cmdbar">'
        f'<div class="st-brand">'
        f'<span class="st-brand-name">{APP_NAME}</span>'
        f'<span class="st-brand-sub">{APP_TAGLINE}</span>'
        f'</div>'
        f'<div class="st-cmd-meta">'
        f'<span>{icon_globe}{STATION_CODE} · 18.6N, 72.9E</span>'
        f'<span>{icon_disc}{STATION_MONTH_LABEL.upper()}</span>'
        f'<span>{"".join(stamps)}</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_hero_telemetry_panel(summary: dict, tz_mode: str, active_case: dict) -> None:
    """2-up big-number tabular hardware spec readout (mirrors Image 4's 'Code NOARD' panel)."""
    render_os_window_header("TELEMETRY", "ABG_SPEC.DAT")
    res_min = f"{summary['residual_min_nT']:.1f}" if "residual_min_nT" in summary else "NO DATA"
    res_sub = format_timestamp(summary.get("residual_min_time"), tz_mode) if "residual_min_nT" in summary else "100% gap"
    kp_val = f"{summary['kp_max']:.1f}" if "kp_max" in summary else "n/a"
    kp_sub = format_timestamp(summary.get("kp_max_interval_start"), tz_mode) if "kp_max" in summary else "GFZ"
    dst_val = f"{summary['dst_min_nT']}" if "dst_min_nT" in summary else "n/a"
    dst_sub = "nT (Kyoto prov.)" if "dst_min_nT" in summary else "not public"
    sym_val = f"{summary['symh_min_nT']}" if "symh_min_nT" in summary else "n/a"
    sym_sub = "nT (timing only)" if "symh_min_nT" in summary else "not public"
    rate_val = f"{summary['max_rate_nT_per_min']:.1f}" if summary.get("max_rate_nT_per_min") is not None else "REFUSED"
    rate_sub = "nT / min peak" if summary.get("max_rate_nT_per_min") is not None else "gap > 20%"
    miss_val = f"{summary['fraction_missing'] * 100:.0f}%"
    miss_sub = f"{summary['minutes']} min window"

    res_color = "#FF6A3D" if ("residual_min_nT" in summary and summary["residual_min_nT"] < -150) else "#F5F6F2"
    kp_color = "#FFE600" if summary.get("kp_max", 0) >= 6.0 else "#8BFF3B"

    st.markdown(
        f"""
        <div class="st-spec-panel" style="border-top:0;">
          <div style="padding:8px 10px;border-bottom:1px solid #232D3B;background:#090E15;">
            <div class="st-spec-k">ACTIVE CASE</div>
            <div style="font-family:var(--st-serif);font-size:18px;color:#F5F6F2;line-height:1.15;">{html.escape(active_case['title'])}</div>
          </div>
          <div class="st-spec-grid">
            <div class="st-spec-cell">
              <div class="st-spec-k">Residual Min</div>
              <div class="st-spec-v" style="color:{res_color};">{res_min}</div>
              <div class="st-spec-sub">{html.escape(res_sub)}</div>
            </div>
            <div class="st-spec-cell">
              <div class="st-spec-k">GFZ Kp Max</div>
              <div class="st-spec-v" style="color:{kp_color};">{kp_val}</div>
              <div class="st-spec-sub">{html.escape(kp_sub)}</div>
            </div>
            <div class="st-spec-cell">
              <div class="st-spec-k">Dst Min</div>
              <div class="st-spec-v">{dst_val}</div>
              <div class="st-spec-sub">{html.escape(dst_sub)}</div>
            </div>
            <div class="st-spec-cell">
              <div class="st-spec-k">SYM-H Min</div>
              <div class="st-spec-v">{sym_val}</div>
              <div class="st-spec-sub">{html.escape(sym_sub)}</div>
            </div>
            <div class="st-spec-cell">
              <div class="st-spec-k">Max dH/dt</div>
              <div class="st-spec-v">{rate_val}</div>
              <div class="st-spec-sub">{html.escape(rate_sub)}</div>
            </div>
            <div class="st-spec-cell">
              <div class="st-spec-k">Missing Data</div>
              <div class="st-spec-v">{miss_val}</div>
              <div class="st-spec-sub">{html.escape(miss_sub)}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_case_feed(
    cases_list: list[dict],
    active_case_id: str,
    resid: pd.Series,
    kp: pd.DataFrame,
    missing_days: list[int],
) -> str:
    """Right-hand case feed with real May 2024 residual sparkline SVGs (mirrors Image 4)."""
    render_os_window_header("CASES", "MAY2024.DIR")
    selected = active_case_id
    missing_set = set(missing_days)
    for c in cases_list:
        cs, ce = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
        k_slice = kp.loc[cs.floor("3h"):ce, "kp"].dropna()
        kp_max = float(k_slice.max()) if len(k_slice) else 0.0
        is_missing = bool(_day_range_for_case(c) & missing_set)
        spark = build_case_sparkline_svg(c["id"], resid.loc[cs:ce], kp_max, is_missing)
        short = c["title"].split(":", 1)[0]
        is_act = c["id"] == active_case_id
        cls = "st-feed-card active" if is_act else "st-feed-card"
        b64_sp = base64.b64encode(spark.encode("utf-8")).decode("ascii")
        st.markdown(
            f'<div class="{cls}">'
            f'<div class="st-feed-top">'
            f'<span class="st-feed-name">{html.escape(short)}</span>'
            f'<span class="st-feed-kp">Kp {kp_max:.1f}</span>'
            f'</div>'
            f'<img src="data:image/svg+xml;base64,{b64_sp}" style="width:100%;height:26px;display:block;" alt="{html.escape(short)} trace"/>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button(
            f"Open {short}" if not is_act else f"Active: {short}",
            key=f"case_btn_{c['id']}",
            type="primary" if is_act else "secondary",
            width="stretch",
        ):
            selected = c["id"]
    return selected


def render_case_title_banner(active_case: dict, missing_days: list[int]) -> None:
    """Compact serif case title sitting cleanly above the real #EBEBE6 chart plate."""
    if ENABLE_TIER2_TYPE and ":" in active_case["title"]:
        lead, rest = active_case["title"].split(":", 1)
        title_html = f'{html.escape(lead)}: <em style="color:#2BE4DC;font-style:italic;">{html.escape(rest.strip())}</em>'
    else:
        title_html = html.escape(active_case["title"])
    st.markdown(
        f'<h2 style="font-family:var(--st-serif);font-size:26px;font-weight:400;margin:0 0 6px 0;line-height:1.15;color:#F5F6F2;">'
        f'{title_html}</h2>',
        unsafe_allow_html=True,
    )


def render_may_ruler(daily_kp: pd.DataFrame, active_case: dict, missing_days: list[int]) -> None:
    """Slim 31-day May 2024 daily Kp ruler with pixel-block hatch on 1 & 13 May."""
    active_days = _day_range_for_case(active_case)
    missing_set = set(missing_days)
    bars = []
    for _, row in daily_kp.iterrows():
        day = int(row["day"])
        kp_val = float(row["kp_max"]) if pd.notna(row["kp_max"]) else 0.0
        if day in missing_set:
            cls = "st-ruler-bar missing"
            style = "height:28px;"
            tip = f"May {day}: NO DATA in ABG source (Kp max {kp_val:.1f})."
        else:
            bar_h = max(4, int(28 * max(0.12, kp_val / 9.0)))
            bg = kp_to_thermal_color(kp_val) if ENABLE_TIER1_ENV else "#7A8694"
            cls = "st-ruler-bar active" if day in active_days else "st-ruler-bar"
            style = f"height:{bar_h}px;background:{bg};"
            tip = f"May {day}: daily Kp max {kp_val:.1f}"
        d_col = "#8BFF3B;font-weight:700;" if day in active_days else "#9EABBC;"
        bars.append(
            f'<div class="st-ruler-day" title="{html.escape(tip)}">'
            f'<div class="{cls}" style="{style}"></div>'
            f'<span style="margin-top:2px;color:{d_col}">{day}</span></div>'
        )
    st.markdown('<div class="st-ruler-wrap">' + "".join(bars) + '</div>', unsafe_allow_html=True)


def render_kp_thermal_rail(
    kp: pd.DataFrame,
    case_start: pd.Timestamp,
    case_end: pd.Timestamp,
    tz_mode: str,
) -> None:
    if not ENABLE_TIER1_ENV:
        return
    k_slice = kp.loc[case_start.floor("3h"):case_end, "kp"].dropna()
    if not len(k_slice):
        return
    segs = []
    for ts, val in k_slice.items():
        disp = to_display_time(ts, tz_mode)
        color = kp_to_thermal_color(float(val))
        tip = f"Kp {float(val):.2f} ({disp:%d %b %H:%M} {tz_mode})"
        segs.append(f'<div class="st-kp-seg" style="background:{color};" title="{html.escape(tip)}"></div>')
    st.markdown(
        '<div style="display:flex;align-items:center;gap:8px;margin:4px 0 8px 0;">'
        '<span style="font-family:var(--st-mono);font-size:12px;color:#9EABBC;">Kp</span>'
        '<div class="st-kp-rail" style="flex:1;">' + "".join(segs) + '</div></div>',
        unsafe_allow_html=True,
    )


def render_peel_badge(show_baseline: bool, show_residual: bool) -> None:
    if ENABLE_TIER3_ARTEFACTS and (show_baseline or show_residual):
        st.markdown(
            f'<div style="font-family:var(--st-mono);font-size:12.5px;color:#9EABBC;margin-bottom:4px;">'
            f'{build_moire_badge_svg(18)}Quiet-day baseline active (Q1-Q5 mean subtracted)</div>',
            unsafe_allow_html=True,
        )


def build_main_figure(
    case: dict,
    abg: pd.DataFrame,
    baseline: pd.Series,
    resid: pd.Series,
    kp: pd.DataFrame,
    dst: pd.Series | None,
    symh: pd.Series | None,
    show_raw: bool,
    show_baseline: bool,
    show_residual: bool,
    show_symh: bool,
    show_dst: bool,
    show_kp: bool,
    win_start: pd.Timestamp,
    win_end: pd.Timestamp,
    tz_mode: str,
    missing_days: list[int],
) -> go.Figure:
    """Full-width #EBEBE6 paper magnetometer plate with optional shared-x Kp rail."""
    colors = get_plot_colors()
    tz_label = "IST (UTC+05:30)" if tz_mode == TZ_IST else "UTC"
    cs, ce = pd.Timestamp(case["start"]), pd.Timestamp(case["end"])

    has_abs = show_raw or show_baseline
    has_rel = show_residual or (show_symh and symh is not None) or (show_dst and dst is not None)
    use_secondary = has_abs and has_rel

    rows = 2 if show_kp else 1
    row_heights = [0.80, 0.20] if show_kp else [1.0]
    specs = [[{"secondary_y": use_secondary}]]
    if show_kp:
        specs.append([{"secondary_y": False}])
    fig = make_subplots(
        rows=rows, cols=1, shared_xaxes=True,
        vertical_spacing=0.05, row_heights=row_heights, specs=specs,
    )

    h_slice = abg.loc[cs:ce, "H"]
    x_h = to_display_time(h_slice.index, tz_mode)
    mod = pd.Series(h_slice.index.hour * 60 + h_slice.index.minute, index=h_slice.index)
    base_slice = mod.map(baseline)

    # Shade missing source days explicitly.
    missing_set = set(missing_days)
    for d in pd.date_range(cs.normalize(), ce.normalize(), freq="D"):
        if int(d.day) in missing_set:
            g_s = to_display_time(max(cs, d), tz_mode)
            g_e = to_display_time(min(ce, d + pd.Timedelta(hours=23, minutes=59)), tz_mode)
            fig.add_vrect(
                x0=g_s, x1=g_e, fillcolor="rgba(60,68,78,0.22)",
                line_width=1, line_dash="dot", line_color="#2A313B", row=1, col=1,
            )
            fig.add_annotation(
                x=g_s + (g_e - g_s) / 2, y=0.5, xref="x", yref="y domain",
                text="NO DATA IN SOURCE<br>(not no storm)", showarrow=False,
                font=dict(size=14, color=colors["ink"], family=colors["font_family"]),
                bgcolor="#EBEBE6", bordercolor="#14171A", borderwidth=1, borderpad=6,
            )

    # Selected inspection window highlight.
    fig.add_vrect(
        x0=to_display_time(win_start, tz_mode), x1=to_display_time(win_end, tz_mode),
        fillcolor="rgba(27,60,255,0.06)" if ENABLE_TIER1_ENV else "rgba(31,78,121,0.08)",
        line_width=1, line_dash="dash",
        line_color="#1B3CFF" if ENABLE_TIER1_ENV else "#1F4E79",
        row=1, col=1,
    )

    if show_raw:
        fig.add_trace(
            go.Scatter(x=x_h, y=h_slice, name="Alibag H (raw, nT)", mode="lines",
                       line=dict(color=colors["raw_h"], width=1.6), connectgaps=False),
            row=1, col=1, secondary_y=False,
        )
    if show_baseline:
        fig.add_trace(
            go.Scatter(x=x_h, y=base_slice, name="Quiet-day curve (Q1-Q5 mean, nT)", mode="lines",
                       line=dict(color=colors["baseline"], width=1.8, dash="dot"), connectgaps=False),
            row=1, col=1, secondary_y=False,
        )
    if show_residual:
        r_slice = resid.loc[cs:ce]
        fig.add_trace(
            go.Scatter(x=to_display_time(r_slice.index, tz_mode), y=r_slice,
                       name="Residual (H - quiet, nT)", mode="lines",
                       line=dict(color=colors["resid"], width=1.9), connectgaps=False),
            row=1, col=1, secondary_y=use_secondary,
        )
    if show_symh and symh is not None:
        s_slice = symh.loc[cs:ce, "SYMH"]
        fig.add_trace(
            go.Scatter(x=to_display_time(s_slice.index, tz_mode), y=s_slice,
                       name="SYM-H (timing only, nT)", mode="lines",
                       line=dict(color=colors["symh"], width=1.2), connectgaps=False, opacity=0.85),
            row=1, col=1, secondary_y=use_secondary,
        )
    if show_dst and dst is not None:
        d_slice = dst.loc[cs.floor("h"):ce]
        if len(d_slice):
            fig.add_trace(
                go.Scatter(x=to_display_time(d_slice.index, tz_mode), y=d_slice,
                           name="Dst hourly (provisional, nT)", mode="lines",
                           line=dict(color=colors["dst"], width=2.0, shape="hv"), connectgaps=False),
                row=1, col=1, secondary_y=use_secondary,
            )
    if has_rel:
        fig.add_hline(y=0, line_width=1, line_color=colors["ink"], opacity=0.35,
                      row=1, col=1, secondary_y=use_secondary)

    # Computed starburst markers on 10-11 May.
    if ENABLE_TIER2_TYPE and case["id"] == "main_storm":
        for ms in compute_main_storm_milestones(abg, resid, symh, case["start"], case["end"]):
            ts = ms["time"]
            if not ((ms["series"] == "symh" and show_symh and symh is not None) or (ms["series"] == "resid" and show_residual)):
                continue
            y_val = float(symh.loc[ts, "SYMH"]) if ms["series"] == "symh" else float(resid.loc[ts])
            x_ms = to_display_time(ts, tz_mode)
            fig.add_trace(
                go.Scatter(
                    x=[x_ms], y=[y_val], mode="markers", showlegend=False,
                    hovertemplate=f"{ms['label']} ({x_ms:%d %b %H:%M})<extra></extra>",
                    marker=dict(symbol="star-diamond", size=12, color="#FFFFFF", line=dict(color="#0C0F14", width=1.6)),
                ),
                row=1, col=1, secondary_y=use_secondary,
            )
            if ms["series"] == "symh" and y_val > 0:
                ax, ay, xalign, short_txt = 48, -24, "left", f"SI peak {y_val:+.0f} nT<br>{x_ms:%H:%M}"
            elif ms["series"] == "symh":
                ax, ay, xalign, short_txt = -32, 26, "right", f"SYM-H {y_val:.0f} nT<br>{x_ms:%H:%M}"
            else:
                ax, ay, xalign, short_txt = 24, -30, "left", f"ABG min {y_val:.1f} nT<br>{x_ms:%H:%M}"
            fig.add_annotation(
                x=x_ms, y=y_val, xref="x", yref="y2" if use_secondary else "y",
                text=short_txt, showarrow=True, arrowhead=0, arrowwidth=1, arrowcolor="#14171A",
                ax=ax, ay=ay, align=xalign,
                font=dict(size=10.5, color="#14171A", family=colors["font_family"]),
                bgcolor="rgba(235,235,230,0.92)", bordercolor="#14171A", borderwidth=1, borderpad=3,
            )

    if show_kp:
        k_slice = kp.loc[cs.floor("3h"):ce, "kp"].dropna()
        if len(k_slice):
            k_centers = to_display_time(k_slice.index + pd.Timedelta(hours=1, minutes=30), tz_mode)
            bar_ms = 3 * 3600 * 1000 * 0.92
            bar_colors = [kp_to_thermal_color(float(v)) if ENABLE_TIER1_ENV else "#566370" for v in k_slice.values]
            fig.add_trace(
                go.Bar(
                    x=k_centers, y=k_slice.values, width=[bar_ms] * len(k_slice),
                    name="Kp (3-hourly, GFZ)", marker_color=bar_colors,
                    marker_line_color="#14171A", marker_line_width=0.6,
                    hovertemplate="Kp: %{y:.2f}<extra></extra>",
                ),
                row=2, col=1,
            )
            fig.update_yaxes(title_text="Kp", range=[0, 9.5], tickvals=[0, 3, 6, 9], row=2, col=1)

    if use_secondary:
        fig.update_yaxes(title_text="H (nT)", gridcolor=colors["grid"], zerolinecolor=colors["grid"],
                         row=1, col=1, secondary_y=False)
        fig.update_yaxes(title_text="Residual / index (nT)", showgrid=False, row=1, col=1, secondary_y=True)
    else:
        fig.update_yaxes(title_text="H (nT)" if has_abs else "Residual / index (nT)",
                         gridcolor=colors["grid"], zerolinecolor=colors["grid"], row=1, col=1, secondary_y=False)

    fig.update_xaxes(title_text=f"Time ({tz_label})", gridcolor=colors["grid"], tickangle=0, nticks=6,
                     tickformat="%d %b<br>%H:%M", row=rows, col=1)
    fig.update_layout(
        paper_bgcolor=colors["paper_bg"], plot_bgcolor=colors["plot_bg"],
        font=dict(family=colors["font_family"], size=12.5, color=colors["ink"]),
        margin=dict(l=54, r=18, t=40, b=46),
        height=470 if show_kp else 380,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=12, color=colors["ink"])),
        showlegend=True,
    )
    return fig


def render_summary_metrics(summary: dict, tz_mode: str) -> None:
    miss_pct = f"{summary['fraction_missing'] * 100:.1f}%"
    rows = [
        ("Window start", format_timestamp(summary["start"], tz_mode)),
        ("Window end", format_timestamp(summary["end"], tz_mode)),
        ("Minutes", str(summary["minutes"])),
        ("Missing data", miss_pct),
    ]
    if "residual_min_nT" in summary:
        rows.extend([
            ("Residual min", f"{summary['residual_min_nT']:.1f} nT"),
            ("Residual mean", f"{summary['residual_mean_nT']:.1f} nT"),
            ("Residual max", f"{summary['residual_max_nT']:.1f} nT"),
        ])
    else:
        rows.append(("Residual", "no ABG data"))
    if summary.get("max_rate_nT_per_min") is not None:
        rows.append(("Max 1-min jump", f"{summary['max_rate_nT_per_min']:.1f} nT/min"))
    else:
        rows.append(("Max 1-min jump", "refused (gap)"))
    for d_str, status in summary.get("gfz_day_status", {}).items():
        rows.append((f"GFZ {d_str[-5:]}", status.replace("on GFZ ", "")))
    rows.append(("Baseline days", "May " + ", ".join(str(d) for d in summary.get("baseline_days", []))))

    items = "".join(
        f'<div class="st-kv-k">{html.escape(k)}</div><div class="st-kv-v">{html.escape(v)}</div>'
        for k, v in rows
    )
    extra = ""
    if summary.get("note"):
        extra += f"<p style='margin:8px 0 0 0;font-size:13.5px;color:#8BFF3B;'>{html.escape(summary['note'])}</p>"
    if summary.get("rate_refused"):
        extra += f"<p style='margin:4px 0 0 0;font-size:13px;color:#9EABBC;'>{html.escape(summary['rate_refused'])}</p>"
    st.markdown(f'<div class="st-dock-box"><div class="st-kv-grid">{items}</div>{extra}</div>', unsafe_allow_html=True)


def render_coach_box(coach_reply: dict | None, is_missing_case: bool) -> None:
    if not coach_reply and not is_missing_case:
        return
    sticker_svg = load_svg("compass_sticker.svg") if ENABLE_TIER3_ARTEFACTS else ""
    if coach_reply:
        src_note = (
            "Grounded coach (every number verified against summary)"
            if coach_reply["source"] in ("groq", "cache") and coach_reply.get("reason_code") == "ok"
            else "Template feedback built directly from computed numbers"
        )
        body = (
            f'<div style="font-size:13.5px;line-height:1.5;color:#F0F2ED;">{html.escape(coach_reply["text"])}</div>'
            f'<div style="font-size:11.5px;color:#2BE4DC;margin-top:5px;font-family:var(--st-mono);">{html.escape(src_note)}</div>'
        )
    else:
        body = (
            '<div style="font-size:13.5px;line-height:1.5;color:#F0F2ED;">'
            '<strong>No data is not no storm.</strong> All of 13 May is missing in the Alibag file. '
            'Check Kp and Dst before choosing your label.</div>'
        )
    inner = f'<div class="st-compass-row">{sticker_svg}<div style="flex:1;">{body}</div></div>' if sticker_svg else body
    st.markdown(f'<div class="st-dock-box" style="margin-top:8px;">{inner}</div>', unsafe_allow_html=True)


def render_help_and_limits(abg: pd.DataFrame | None = None, expanded: bool = False) -> None:
    with st.expander("Help, Method, Honest Limits & Voyager H-Trace Disc", expanded=expanded):
        col_text, col_disc = st.columns([2.3, 1.0]) if (ENABLE_TIER3_ARTEFACTS and abg is not None) else (st.container(), None)
        with col_text:
            st.markdown(
                """
**What this tool does**
- Educational, unofficial lab for Class 11-12 physics students using May 2024 1-minute data from Alibag (`ABG`).
- Method: subtract a quiet-day curve (minute-by-minute mean of GFZ quiet days Q1-Q5: 22, 28, 9, 4, 25 May) from Alibag `H = sqrt(X^2 + Y^2)`.
- Compare timing and shape with GFZ `Kp` (definitive), Kyoto `Dst` (hourly, provisional), and Kyoto `SYM-H` (1-minute, provisional).

**Honest limits**
- **Provisional data:** Alibag May 2024 is "reported" (variometer) data without an applied baseline; Dst and SYM-H are provisional and may be revised. We use only differences from a quiet-day curve.
- **Missing source data:** All of 1 May and 13 May are missing in the source files. Gaps stay `NaN`, are never interpolated, and rate-of-change is refused above 20% missing.
- **Timing caveat:** `SYM-H` may include Alibag among six mid-latitude stations, so it is a timing check only, not independent validation.
- **11 May unexplained gap:** On 11 May, the Alibag residual minimum occurs hours after the `Dst`/`SYM-H` minimum. The cause is not tested and is reported as unexplained.
- **Scope:** Educational only. Not an official index, no storm predictions, no EEJ claims, and no GPS, satellite, or power-grid impact claims.
                """
            )
        if col_disc is not None and abg is not None:
            disc_svg = build_voyager_abg_disc_svg(abg, size=195)
            if disc_svg:
                with col_disc:
                    st.markdown(
                        f'<div style="text-align:center;padding-top:6px;">{disc_svg}'
                        '<div style="font-family:var(--st-mono);font-size:11.5px;margin-top:6px;color:#9EABBC;">'
                        'Original disc etched from May 10-11 Alibag H</div></div>',
                        unsafe_allow_html=True,
                    )


def render_footer(dst_available: bool, symh_available: bool) -> None:
    kyoto_status = (
        "Dst and SYM-H loaded locally (provisional, non-commercial)."
        if (dst_available or symh_available)
        else "Dst and SYM-H are not included in the public version."
    )
    if ENABLE_TIER3_ARTEFACTS:
        st.markdown('<div class="st-pixel-strip"></div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="st-footer">
          <strong>Sources &amp; licences:</strong>
          Alibag (ABG) 1-minute data (reported, provisional), via INTERMAGNET; Indian Institute of Geomagnetism (IIG) and INTERMAGNET (CC BY-NC 4.0, non-commercial).
          Kp &amp; quiet/disturbed days: GFZ Helmholtz Centre for Geosciences (definitive Kp, CC BY 4.0; Matzka et al., 2021, doi:10.5880/Kp.0001 and doi:10.1029/2020SW002641).
          Dst &amp; SYM-H: World Data Center for Geomagnetism, Kyoto (provisional, non-commercial). {html.escape(kyoto_status)}<br/>
          <strong>Status:</strong> Educational and approximate. Not an official index. All calculations run in UTC; IST (UTC+05:30) is for display only.
        </div>
        """,
        unsafe_allow_html=True,
    )
