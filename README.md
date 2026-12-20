# STORMTRACE — Storm or not?

Interactive geomagnetic storm learning lab for Class 11-12 physics students, built with Python, Streamlit, Plotly, and real May 2024 1-minute magnetometer data from Alibag (`ABG`).

Educational and approximate. **Not** an official geomagnetic index and **not** a storm-prediction tool.

Live URL (repo and URL keep the original name `storm-or-not`):  
https://storm-or-not-lab.streamlit.app/

## What the app does

1. **Pick a May 2024 case** from the 31-day daily `Kp` ruler:
   - `10-11 May` — main extreme storm (`UNEXPLAINED` 11 May Alibag-vs-Dst gap noted)
   - `2 May` — moderate storm
   - `16 May` — short `Kp 6` event
   - `8 May` — normal quiet day (outside the 5-day baseline)
   - `14 May` — storm recovery (quiet by GFZ `Kp`, still depressed in `Dst` and residual)
   - `13 May` — missing in source (`NO DATA IS NOT NO STORM`)
2. **Switch display time zone** between `UTC` and `IST (UTC+05:30)`. All calculations run in UTC; IST is display only.
3. **Peel layers** to separate normal daily variation from disturbance: `Raw H (ABG)` -> `Quiet-day curve (Q1-Q5 mean)` -> `Residual (H - quiet)`, plus optional `SYM-H` (timing check only), `Dst` (hourly steps), and a shared-x `Kp` rail.
4. **Inspect a window**, choose a label (`storm`, `storm recovery`, `quiet day`, `daily variation only`, `instrument artifact`, `cannot tell (no data)`), and write a one-line reason (max 300 characters).
5. **Read computed numbers** from `summarize_window()` (`residual min/max/mean`, largest 1-minute change or refusal note on gaps, `Kp max`, `Dst min`, `SYM-H min`, GFZ day status, `% missing`).
6. **Ask the coach** (Groq via OpenAI-compatible endpoint). The coach receives only the computed summary dictionary, label, and capped reason wrapped in `<student_reason>` delimiters. Every number in the reply is verified against the summary before display; any error, timeout, cap hit, or bad number falls back to deterministic template text.
7. **Reveal case notes** (teaching point and trap) strictly *after* submitting your label and reason.

## Project structure

```text
StormTrace/
  app.py                  # Streamlit layout entry point
  config.py               # Single source of truth for labels, caps, model name, visual tier flags
  requirements.txt        # streamlit, plotly, pandas, numpy, openai, pytest
  .gitignore              # Excludes data/raw/, _unused/, .env, secrets.toml, logs/, *.min, *.cdf
  .streamlit/config.toml  # Base Streamlit theme config (secrets.toml is gitignored)
  src/
    storm_data.py         # Loaders, quiet_baseline, residual, summarize_window, INTERMAGNET fetch
    cases.py              # Six May 2024 teaching cases and run_case()
    data_service.py       # Cached loading (local first, web fallback for ABG) & UTC/IST display
    coach.py              # Grounded Groq coach, number check, policy guard, caching, template fallback
    theme.py              # Layered CSS design tokens (Tiers 1, 2, 3 behind config.py flags)
    artefacts.py          # Inline SVG loader, moire badge, original Voyager-style ABG H-trace disc
    ui.py                 # May ruler, dual-axis Plotly chart, OS headers, metrics, Limits, footer
  assets/svg/             # Original pixel SVG icons and tilted 4deg compass needle sticker
  data/open/              # Tracked: kpdata.txt, QD_days2024.txt (GFZ, CC BY 4.0)
  data/raw/               # GITIGNORED: abg*.min, dst_2024_05.txt, symh_2024_05.txt
  docs/                   # data_log.md, data_log_jitesh.md
  scripts/                # check_storm_data.py
  tests/                  # test_loaders.py, test_summary.py, test_coach.py
  _unused/                # GITIGNORED: archived duplicate downloads (nothing deleted)
```

## Run locally

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pytest -v
.\venv\Scripts\streamlit.exe run app.py
```

Optional AI coach key (local only, never committed): create `.env` in the project root:

```text
GROQ_API_KEY=your_rotated_groq_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

On Streamlit Community Cloud, add `GROQ_API_KEY` and `GROQ_MODEL` in **App Settings -> Secrets** (never in Git).

## Visual tier switches

Any aesthetic layer can be turned off independently in `config.py`:

- `ENABLE_TIER1_ENV` — void `#0C0F14` + film grain, `#EBEBE6` paper chart plate, `Kp >= 7` thermal bloom, `4px` thermal Kp rail, CRT scanlines (off over plotted data, with user toggle).
- `ENABLE_TIER2_TYPE` — `Space Grotesk` / `Newsreader` / `IBM Plex Mono` (`tabular-nums`), `writing-mode: vertical-rl` spine (collapses below `768px`), solid `0px` status stamps, tick-rule dividers, computed main-storm starburst markers.
- `ENABLE_TIER3_ARTEFACTS` — hard-bevel OS title bars, inline pixel SVG icons, pixel-block missing-data hatch, tilted `4deg` compass sticker, and original May 10-11 Alibag `H`-trace disc inside `Help, Method & Honest Limits`.

## Data sources, licences & availability

| Dataset | Source | Status | Licence / Repo policy |
|---|---|---|---|
| Alibag (`ABG`) 1-min `X,Y,Z,F` | Indian Institute of Geomagnetism (IIG) via INTERMAGNET | Reported (provisional, no baseline) | CC BY-NC 4.0 — **gitignored**; public app fetches live from INTERMAGNET (`20 s` chunk timeout, cached) |
| `Kp` 3-hourly & quiet/disturbed days | GFZ Helmholtz Centre for Geosciences | Definitive `Kp` (`D=1`) | CC BY 4.0 — **committed** in `data/open/` |
| `Dst` hourly & `SYM-H` 1-min | WDC for Geomagnetism, Kyoto | Provisional | Non-commercial — **gitignored**; omitted cleanly with notice on public app |

**Required GFZ citations:**
- Matzka, J., Bronkalla, O., Tornow, K., Elger, K., Stolle, C., 2021. *Geomagnetic Kp index. V. 1.0.* GFZ Data Services. https://doi.org/10.5880/Kp.0001
- Matzka, J., Stolle, C., Yamazaki, Y., Bronkalla, O., Morschhauser, A., 2021. *The geomagnetic Kp index and derived indices of geomagnetic activity.* Space Weather. https://doi.org/10.1029/2020SW002641

**INTERMAGNET acknowledgement:** We thank the Indian Institute of Geomagnetism for supporting Alibag observatory operation and INTERMAGNET for promoting high standards of magnetic observatory practice (`www.intermagnet.org`).

## Honest limits

- Alibag May 2024 data is *reported* (variometer, no baseline applied); only differences from a quiet-day curve are used.
- `1 May` and `13 May` are completely missing in the source files. Gaps stay `NaN`, are never interpolated, and minute-to-minute rate of change is refused above `20%` missing.
- `SYM-H` may include Alibag among six mid-latitude stations; treat it as a timing check only, not independent validation.
- On `11 May`, the Alibag residual minimum occurs hours after the `Dst` and `SYM-H` minima; the difference is reported as **unexplained**.
- No equatorial electrojet (`EEJ`) claims (no Tirunelveli data), no storm predictions, and no GPS/satellite/power-grid impact claims.

## Deployment note (Streamlit Community Cloud vs Vercel)

Because Streamlit requires a persistent Python server with WebSockets, Vercel does not natively host Streamlit apps. The repository already deploys to **Streamlit Community Cloud** (`https://storm-or-not-lab.streamlit.app/`). If you want a custom URL on Vercel, host a lightweight landing/redirect page on Vercel pointing to the Streamlit Community Cloud URL.
