"""config.py - single source of truth for STORMTRACE settings, labels, caps, and theme flags.

Students: read this file first! It keeps names, limits, and visual switches in one place
so we do not repeat magic numbers or strings across multiple files.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# Project identity
# ---------------------------------------------------------------------------
APP_NAME = "STORMTRACE"
APP_TAGLINE = "Storm or not?"
STATION_CODE = "ABG"
STATION_NAME = "Alibag Magnetic Observatory (IIG)"
STATION_MONTH_LABEL = "May 2024"
DATA_MONTH_START = "2024-05-01 00:00"
DATA_MONTH_END = "2024-05-31 23:59"

# ---------------------------------------------------------------------------
# Time zones (internally ALL timestamps stay UTC)
# ---------------------------------------------------------------------------
TZ_UTC = "UTC"
TZ_IST = "IST"
IST_OFFSET_HOURS = 5
IST_OFFSET_MINUTES = 30

# ---------------------------------------------------------------------------
# Case classification labels (single source of truth, imported by cases.py)
# ---------------------------------------------------------------------------
LABELS = [
    "storm",
    "storm recovery",
    "quiet day",
    "daily variation only",
    "instrument artifact",
    "cannot tell (no data)",
]

# ---------------------------------------------------------------------------
# Student input & AI coach settings
# ---------------------------------------------------------------------------
MAX_REASON_CHARS = 300
MAX_COACH_CALLS_PER_SESSION = 14
COACH_TIMEOUT_SECONDS = 8
COACH_TEMPERATURE = 0.15
COACH_MAX_TOKENS = 600
COACH_LOG_PATH = "logs/coach_log.jsonl"

# Groq uses an OpenAI-compatible chat completions endpoint.
# Confirm the active model name in your Groq console before Phase 3.
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_DEFAULT_MODEL = "openai/gpt-oss-20b"

# ---------------------------------------------------------------------------
# Data loading / fetching limits
# ---------------------------------------------------------------------------
ABG_FETCH_TIMEOUT_SECONDS = 20
MISSING_RATE_REFUSAL_THRESHOLD = 0.20  # refuse dH/dt when >20% missing

# ---------------------------------------------------------------------------
# Feature flags for visual tiers (switch off any tier without touching logic)
# Keep all False during Phases 2-3 (neutral functional theme).
# Enable one tier at a time in Phases 4, 5, and 6.
# ---------------------------------------------------------------------------
ENABLE_TIER1_ENV = True           # void bg, film grain, paper plate, scanlines, Kp bloom/rail
ENABLE_TIER2_TYPE = True          # fonts, vertical spine, serif titles, status stamps, tick rules
ENABLE_TIER3_ARTEFACTS = True     # bevel frames, pixel icons, compass sticker, gap hatch, gold disc
SHOW_GFZ_DAY_FLAGS = False        # keep False until K / * / A flags are confirmed by team
