"""src/theme.py - Burn-In Lab observatory console CSS tokens for STORMTRACE.

UI-only redesign: zero backend or data logic lives here.
All three visual tier flags remain independently switchable in config.py.
"""
from __future__ import annotations

import streamlit as st

from config import ENABLE_TIER1_ENV, ENABLE_TIER2_TYPE, ENABLE_TIER3_ARTEFACTS

NEUTRAL_TOKENS = {
    "bg_shell": "#F7F7F5",
    "bg_panel": "#FFFFFF",
    "bg_muted": "#ECECE8",
    "plate_bg": "#FFFFFF",
    "plate_grid": "#DFE2E6",
    "ink_primary": "#1A1D21",
    "ink_secondary": "#4B525A",
    "border": "#C5C9CE",
    "font_mono": "'Consolas', 'Courier New', monospace",
}

LAB_TOKENS = {
    "bg_shell": "#06090E",
    "bg_panel": "#0C1118",
    "bg_muted": "#121923",
    "plate_bg": "#EBEBE6",
    "plate_grid": "#C8C8BE",
    "ink_primary": "#F0F2ED",
    "ink_secondary": "#9EABBC",
    "plate_ink": "#14171A",
    "border": "#283240",
    "acid_lime": "#8BFF3B",
    "solaris_cyan": "#2BE4DC",
    "amber": "#FFE600",
    "thermal_blue": "#1B3CFF",
    "thermal_cyan": "#00E5D4",
    "thermal_yellow": "#FFE600",
    "thermal_red": "#FF451A",
}

GRAIN_DATA_URI = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140'>"
    "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/></filter>"
    "<rect width='140' height='140' filter='url(%23n)' opacity='0.045'/>"
    "</svg>"
)


def get_plot_colors() -> dict:
    """High-contrast chart plate styling matching the active visual tier."""
    if ENABLE_TIER1_ENV:
        return {
            "paper_bg": LAB_TOKENS["plate_bg"],
            "plot_bg": LAB_TOKENS["plate_bg"],
            "ink": LAB_TOKENS["plate_ink"],
            "grid": LAB_TOKENS["plate_grid"],
            "raw_h": "#151C26",
            "baseline": "#106B58",
            "resid": "#B3261E",
            "dst": "#1B3CFF",
            "symh": "#7A5900",
            "font_family": "IBM Plex Mono, Consolas, monospace" if ENABLE_TIER2_TYPE else "Consolas, monospace",
        }
    return {
        "paper_bg": NEUTRAL_TOKENS["plate_bg"],
        "plot_bg": NEUTRAL_TOKENS["plate_bg"],
        "ink": NEUTRAL_TOKENS["ink_primary"],
        "grid": NEUTRAL_TOKENS["plate_grid"],
        "raw_h": "#1F2933",
        "baseline": "#1F6F5F",
        "resid": "#B23A2B",
        "dst": "#1F4E79",
        "symh": "#8A6D1D",
        "font_family": "Consolas, monospace",
    }


def kp_to_thermal_color(kp_val: float) -> str:
    """Map GFZ Kp (0..9) onto the Burn-In Lab thermal sweep."""
    if kp_val >= 8.0:
        return "#FF3300"
    if kp_val >= 6.5:
        return "#FF8C00"
    if kp_val >= 5.0:
        return "#FFE600"
    if kp_val >= 3.0:
        return "#00E5D4"
    return "#1B3CFF"


def inject_theme_css(kp_max: float | None = None, scanlines_on: bool = True) -> None:
    """Inject Burn-In Lab observatory CSS scoped cleanly so Streamlit icons stay intact."""
    parts = []
    if ENABLE_TIER2_TYPE:
        parts.append(
            "@import url('https://fonts.googleapis.com/css2?"
            "family=IBM+Plex+Mono:wght@400;500;600;700&"
            "family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&"
            "family=Silkscreen:wght@400;700&"
            "family=Space+Grotesk:wght@600;700&display=swap');"
        )

    if not ENABLE_TIER1_ENV:
        parts.append("""
        :root {
          --st-bg: #F7F7F5; --st-panel: #FFFFFF; --st-muted: #ECECE8;
          --st-ink: #1A1D21; --st-ink-2: #4B525A; --st-border: #C5C9CE;
          --st-mono: 'Consolas', monospace; --st-serif: Georgia, serif;
          --st-display: system-ui, sans-serif; --st-titlebar: 'Consolas', monospace;
        }
        .stApp { background: var(--st-bg); color: var(--st-ink); font-size: 14px; }
        .block-container { padding-top: 2.2rem; max-width: 1460px; }
        """)
        st.markdown("<style>\n" + "\n".join(parts) + "\n</style>", unsafe_allow_html=True)
        return

    bloom_on = (kp_max is not None) and (kp_max >= 7.0)
    bloom_bg = (
        "background: radial-gradient(ellipse 68% 60% at 24% 44%, rgba(75,43,133,0.34) 0%, transparent 72%), "
        "radial-gradient(ellipse 52% 46% at 76% 52%, rgba(255,69,26,0.22) 0%, transparent 70%); padding: 12px;"
        if bloom_on
        else "padding: 4px;"
    )
    scan_css = (
        """
        .stApp::before {
          content: "";
          position: fixed;
          inset: 0;
          pointer-events: none;
          z-index: 80;
          background: repeating-linear-gradient(
            to bottom,
            rgba(0,0,0,0.20) 0px,
            rgba(0,0,0,0.20) 1px,
            transparent 1px,
            transparent 4px
          );
          opacity: 0.25;
        }
        @media (prefers-reduced-motion: reduce) {
          .stApp::before { opacity: 0.10; }
        }
        """
        if scanlines_on
        else ""
    )

    parts.append(f"""
    :root {{
      --st-bg: #06090E;
      --st-panel: #0C1118;
      --st-panel-2: #101722;
      --st-plate: #EBEBE6;
      --st-ink: #F0F2ED;
      --st-ink-2: #9EABBC;
      --st-border: #283240;
      --st-cyan: #2BE4DC;
      --st-lime: #8BFF3B;
      --st-amber: #FFE600;
      --st-hot: #FF451A;
      --st-mono: 'IBM Plex Mono', 'Consolas', monospace;
      --st-serif: 'Newsreader', 'Georgia', serif;
      --st-display: 'Space Grotesk', system-ui, sans-serif;
      --st-titlebar: 'Silkscreen', 'IBM Plex Mono', monospace;
    }}

    .stApp {{
      background-color: #06090E;
      background-image:
        radial-gradient(ellipse 90% 42% at 32% 0%, rgba(27, 60, 255, 0.14) 0%, transparent 65%),
        radial-gradient(circle, rgba(43, 228, 220, 0.045) 1px, transparent 1px),
        url("{GRAIN_DATA_URI}");
      background-size: 100% 100%, 24px 24px, 140px 140px;
      color: var(--st-ink);
      font-family: var(--st-display);
      font-size: 14px;
    }}
    {scan_css}

    .block-container {{
      padding-top: 2.5rem !important;
      padding-bottom: 1.8rem !important;
      max-width: 1480px !important;
      position: relative;
      z-index: 82;
    }}

    /* Clean opaque top header strip; hide Deploy button; keep menu accessible */
    .stDeployButton, [data-testid="stAppDeployButton"] {{ display: none !important; }}
    [data-testid="stHeader"] {{
      background: rgba(6, 9, 14, 0.94) !important;
      backdrop-filter: none !important;
      height: 2.2rem;
    }}
    [data-testid="stToolbar"] button {{ color: #DCE3EC !important; }}

    /* Safe text colours (do NOT overwrite Material icon fonts inside expander/buttons) */
    .stApp p, .stApp li,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] strong {{
      color: #E8ECE7;
    }}
    [data-testid="stCaptionContainer"] p {{
      color: #9EABBC !important;
      font-family: var(--st-mono) !important;
      font-size: 13px !important;
    }}
    .stApp h1, .stApp h2, .stApp h3 {{ color: #F5F6F2; }}

    /* Tooltip & Help '?' readability (keep '?' stroke hollow) */
    [data-testid="stTooltipHoverTarget"] svg,
    [data-testid="stTooltipIcon"] svg {{
      color: #9EABBC !important;
      stroke: #9EABBC !important;
    }}
    [data-baseweb="tooltip"] > div, [role="tooltip"] {{
      background: #101722 !important;
      color: #F5F6F2 !important;
      border: 1px solid #2BE4DC !important;
      border-radius: 0 !important;
      font-family: var(--st-mono) !important;
      font-size: 12.5px !important;
    }}

    /* Left vertical spine (true writing-mode: vertical-rl; collapses < 768px) */
    .st-spine {{
      position: fixed;
      left: 0; top: 0; bottom: 0;
      width: 28px;
      writing-mode: vertical-rl;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: var(--st-display);
      font-weight: 700;
      letter-spacing: 0.18em;
      font-size: 11px;
      color: #2BE4DC;
      background:
        radial-gradient(circle, rgba(43, 228, 220, 0.22) 1px, transparent 1px) 0 0 / 6px 6px,
        #05070B;
      border-right: 1px solid #202A38;
      z-index: 98;
      pointer-events: none;
    }}
    @media (min-width: 769px) {{
      .block-container {{ padding-left: 2.9rem !important; }}
    }}
    @media (max-width: 768px) {{
      .st-spine {{ display: none; }}
      .block-container {{ padding-left: 0.7rem !important; padding-right: 0.7rem !important; }}
    }}

    /* Observatory command top bar */
    .st-cmdbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      border-top: 2px solid #EBEBE6;
      border-bottom: 1px solid #283240;
      background: rgba(10, 14, 20, 0.96);
      padding: 8px 14px;
      margin-bottom: 0.65rem;
    }}
    .st-brand {{
      display: flex;
      align-items: baseline;
      gap: 12px;
    }}
    .st-brand-name {{
      font-family: var(--st-display);
      font-size: 26px;
      font-weight: 700;
      letter-spacing: -0.03em;
      color: #F5F6F2;
      margin: 0;
      line-height: 1;
    }}
    .st-brand-sub {{
      font-family: var(--st-serif);
      font-style: italic;
      font-size: 16px;
      color: #2BE4DC;
    }}
    .st-cmd-meta {{
      font-family: var(--st-mono);
      font-size: 12.5px;
      color: #9EABBC;
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .st-cmd-meta svg {{ image-rendering: pixelated; vertical-align: middle; }}

    /* 0px solid status stamps */
    .st-stamp {{
      display: inline-block;
      font-family: var(--st-mono);
      font-size: 12.5px;
      font-weight: 700;
      letter-spacing: 0.04em;
      padding: 2px 8px;
      margin-right: 6px;
      border-radius: 0;
      color: #06090E !important;
      background: #2BE4DC;
    }}
    .st-stamp-lime {{ background: #8BFF3B; }}
    .st-stamp-amber {{ background: #FFE600; }}

    /* Hero Observatory Frame (center globe + right telemetry + sparkline strip) */
    .st-hero-shell {{
      border-top: 2px solid #EBEBE6;
      border-left: 2px solid #EBEBE6;
      border-right: 2px solid #040608;
      border-bottom: 2px solid #040608;
      background: #06090E;
      padding: 2px;
      box-shadow: -1px 0 0 rgba(255,69,26,0.38), 1px 0 0 rgba(43,228,220,0.38);
      margin-bottom: 0.55rem;
    }}

    /* 2-up Telemetry Spec Panel (mirrors reference's "Code NOARD / 92 min / LEO" block) */
    .st-spec-panel {{
      border-top: 2px solid #D9DDE2;
      border-left: 2px solid #D9DDE2;
      border-right: 2px solid #05070B;
      border-bottom: 2px solid #05070B;
      background: #0E141D;
      padding: 0;
      margin-bottom: 0.5rem;
    }}
    .st-os-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      background: #1C315E;
      color: #FFFFFF;
      padding: 4px 8px;
      font-family: var(--st-titlebar);
      font-size: 11px;
      letter-spacing: 0.03em;
      border-bottom: 1px solid #05070B;
      white-space: nowrap;
    }}
    .st-os-btns {{ display: inline-flex; gap: 2px; flex-shrink: 0; }}
    .st-os-btn {{
      display: inline-block;
      background: #C8CBCF;
      color: #06090E;
      border-top: 1px solid #FFFFFF;
      border-left: 1px solid #FFFFFF;
      border-right: 1px solid #05070B;
      border-bottom: 1px solid #05070B;
      font-family: var(--st-mono);
      font-size: 10px;
      font-weight: 700;
      line-height: 1;
      padding: 1px 4px;
    }}
    .st-spec-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1px;
      background: #232D3B;
    }}
    .st-spec-cell {{
      background: #0C121B;
      padding: 10px 10px 9px 10px;
    }}
    .st-spec-k {{
      font-family: var(--st-mono);
      font-size: 11px;
      color: #93A2B5;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      margin-bottom: 3px;
    }}
    .st-spec-v {{
      font-family: var(--st-mono);
      font-variant-numeric: tabular-nums;
      font-size: 21px;
      font-weight: 700;
      color: #F5F6F2;
      line-height: 1.05;
    }}
    .st-spec-sub {{
      font-family: var(--st-mono);
      font-size: 11px;
      color: #2BE4DC;
      margin-top: 3px;
    }}

    /* Case feed mini cards (compact so all 6 fit above the 1440x900 fold) */
    .st-feed-card {{
      border: 1px solid #283240;
      background: #0B1017;
      padding: 4px 6px;
      margin-bottom: 2px;
    }}
    .st-feed-card.active {{
      border: 1px solid #2BE4DC;
      background: #101A26;
      box-shadow: -2px 0 0 #8BFF3B;
    }}
    .st-feed-top {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-family: var(--st-mono);
      font-size: 12px;
      margin-bottom: 3px;
    }}
    .st-feed-name {{ color: #F0F2ED; font-weight: 700; }}
    .st-feed-kp {{ color: #9EABBC; font-variant-numeric: tabular-nums; }}

    /* Magnetogram tick-rule divider */
    .st-tick-rule {{
      height: 8px;
      width: 100%;
      margin: 0.5rem 0 0.65rem 0;
      background:
        repeating-linear-gradient(to right, #3C4757 0px, #3C4757 1px, transparent 1px, transparent 16px),
        linear-gradient(to bottom, transparent 4px, #2A3340 4px, #2A3340 5px, transparent 5px);
    }}

    /* Paper off-white data inspection plate (scanlines OFF over plotted data) */
    .st-key-plate_bloom {{
      position: relative;
      z-index: 90;
      {bloom_bg}
    }}
    .st-key-plate_frame {{
      background: #EBEBE6;
      border: 2px solid #EBEBE6;
      box-shadow: -1px 0 0 rgba(255,69,26,0.45), 1px 0 0 rgba(0,229,212,0.45);
      padding: 4px;
      position: relative;
      z-index: 92;
    }}

    /* 4px thermal Kp rail below the chart */
    .st-kp-rail {{
      display: flex;
      width: 100%;
      height: 6px;
      border: 1px solid #283240;
      overflow: hidden;
    }}
    .st-kp-seg {{ flex: 1; height: 100%; }}

    /* May 2024 daily ruler */
    .st-ruler-wrap {{
      display: grid;
      grid-template-columns: repeat(31, minmax(0, 1fr));
      gap: 2px;
      border: 1px solid #283240;
      background: #0B0F16;
      padding: 6px 6px 4px 6px;
      margin-bottom: 0.35rem;
    }}
    .st-ruler-day {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      height: 44px;
      font-family: var(--st-mono);
      font-size: 10.5px;
    }}
    .st-ruler-bar {{ width: 100%; min-height: 3px; }}
    .st-ruler-bar.active {{ outline: 2px solid #EBEBE6; }}
    .st-ruler-bar.missing {{
      height: 28px !important;
      background: repeating-conic-gradient(#0C0F14 0% 25%, #EBEBE6 0% 50%) 0 0 / 6px 6px !important;
      border: 1px solid #8BFF3B !important;
    }}
    @media (max-width: 768px) {{
      .st-ruler-wrap {{ grid-template-columns: repeat(16, minmax(0, 1fr)); row-gap: 4px; }}
      .st-spec-v {{ font-size: 17px; }}
    }}

    /* Dock cards (bottom 3 modules echoing Image 4's bottom dock) */
    .st-dock-box {{
      border: 1px solid #283240;
      background: #0C1118;
      padding: 0.75rem 0.9rem;
      margin-top: 0.3rem;
    }}
    .st-kv-grid {{
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 4px 10px;
      font-family: var(--st-mono);
      font-variant-numeric: tabular-nums;
      font-size: 13.5px;
      line-height: 1.45;
    }}
    .st-kv-k {{ color: #9EABBC; }}
    .st-kv-v {{ color: #F0F2ED; font-weight: 600; text-align: right; }}

    /* Sharp hardware buttons (incl. st.form_submit_button) */
    .stButton > button,
    [data-testid="stFormSubmitButton"] > button,
    button[data-testid="stBaseButton-secondary"],
    button[data-testid="stBaseButton-secondaryFormSubmit"] {{
      border-radius: 0 !important;
      border: 1px solid #445061 !important;
      background-color: #111822 !important;
      color: #F0F2ED !important;
      font-family: var(--st-mono) !important;
      font-size: 13px !important;
      padding: 0.35rem 0.5rem !important;
      transition: none !important;
    }}
    .stButton > button p, .stButton > button span,
    [data-testid="stFormSubmitButton"] > button p,
    [data-testid="stFormSubmitButton"] > button span,
    button[data-testid="stBaseButton-secondary"] p,
    button[data-testid="stBaseButton-secondary"] span,
    button[data-testid="stBaseButton-secondaryFormSubmit"] p,
    button[data-testid="stBaseButton-secondaryFormSubmit"] span {{
      color: #F0F2ED !important;
    }}
    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover,
    button[data-testid="stBaseButton-secondary"]:hover,
    button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {{
      border-color: #2BE4DC !important;
      background-color: #1A2433 !important;
      box-shadow: -1px 0 0 #FF451A, 1px 0 0 #2BE4DC !important;
    }}
    .stButton > button[kind="primary"],
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {{
      border-radius: 0 !important;
      background-color: #EBEBE6 !important;
      color: #06090E !important;
      border: 1px solid #EBEBE6 !important;
      font-weight: 700 !important;
    }}
    .stButton > button[kind="primary"] p, .stButton > button[kind="primary"] span,
    button[data-testid="stBaseButton-primary"] p,
    button[data-testid="stBaseButton-primary"] span,
    button[data-testid="stBaseButton-primaryFormSubmit"] p,
    button[data-testid="stBaseButton-primaryFormSubmit"] span {{
      color: #06090E !important;
      font-weight: 700 !important;
    }}

    /* Inputs & expander */
    .stSelectbox div[data-baseweb="select"] > div,
    .stTextArea textarea,
    .stTextInput input {{
      border-radius: 0 !important;
      background: #0B1017 !important;
      color: #F5F6F2 !important;
      border: 1px solid #445061 !important;
      font-family: var(--st-mono) !important;
      font-size: 13.5px !important;
    }}
    .stTextArea textarea::placeholder, .stTextInput input::placeholder {{
      color: #8F9CAE !important;
      opacity: 1 !important;
    }}
    [data-testid="stCheckbox"] label p,
    [data-testid="stRadio"] label p {{
      color: #E8ECE7 !important;
      font-size: 13.5px !important;
      white-space: nowrap;
    }}
    [data-testid="stExpander"] {{
      border-radius: 0 !important;
      border: 1px solid #2C3847 !important;
      background: #0C1118 !important;
    }}
    [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] p {{
      color: #E8ECE7 !important;
      font-family: var(--st-mono) !important;
      font-size: 13.5px !important;
      font-weight: 600 !important;
    }}
    [data-testid="stExpander"] summary svg {{
      fill: #2BE4DC !important;
      color: #2BE4DC !important;
    }}
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] strong {{ color: #14171A !important; }}

    /* Compass sticker coach box */
    .st-compass-row {{ display: flex; align-items: flex-start; gap: 10px; }}
    .st-compass-row svg {{ flex-shrink: 0; }}

    /* Sharp grounded Lab Tutor chat bubbles (0px radius, zero pill bloat) */
    .st-chat-user {{
      border-left: 2px solid #8BFF3B;
      background: #111822;
      padding: 6px 8px;
      margin: 0 0 6px 0;
      font-size: 13px;
      color: #F0F2ED;
      line-height: 1.45;
    }}
    .st-chat-bot {{
      border-left: 2px solid #2BE4DC;
      background: #0A1018;
      padding: 6px 8px;
      margin: 0 0 6px 0;
      font-size: 13px;
      color: #E2E7E2;
      line-height: 1.45;
    }}
    .st-chat-who {{
      font-family: var(--st-mono);
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      margin-bottom: 2px;
      display: block;
    }}

    /* Slim pixel footer strip + halftone footer vignette */
    .st-pixel-strip {{
      height: 6px;
      width: 100%;
      margin-top: 1.2rem;
      background: repeating-linear-gradient(
        to right,
        #2BE4DC 0px, #2BE4DC 10px,
        #06090E 10px, #06090E 14px,
        #8BFF3B 14px, #8BFF3B 20px,
        #06090E 20px, #06090E 28px
      );
    }}
    .st-footer {{
      background:
        radial-gradient(circle, rgba(43, 228, 220, 0.14) 1px, transparent 1.2px) right bottom / 7px 7px no-repeat,
        #0A0E14;
      border-top: 1px solid #283240;
      padding: 0.8rem 1rem;
      font-size: 13.5px;
      color: #9EABBC;
      line-height: 1.5;
    }}
    """)

    st.markdown("<style>\n" + "\n".join(parts) + "\n</style>", unsafe_allow_html=True)
