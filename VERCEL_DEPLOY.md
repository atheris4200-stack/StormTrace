# Deploying STORMTRACE on Vercel + Supabase

Zero Streamlit needed. Pure static Burn-In Lab frontend (`public/`) + zero-dependency Python serverless API (`api/`) + optional zero-login Supabase logging (`supabase/schema.sql`).

## 1. Upload safe files to GitHub (`atheris4200-stack/storm-or-not`, `main`)

Make sure **these are in your repo**:
- `vercel.json`, `requirements.txt` (lean Vercel version — Streamlit deps moved to `requirements-streamlit.txt`), `.vercelignore`, `.gitignore`
- `public/` (`index.html`, `style.css`, `app.js`, `svg/*.svg`)
- `api/` (`_geomag.py`, `_coach.py`, `_supabase.py`, `bootstrap.py`, `case_data.py`, `summarize.py`, `coach.py`, `submit.py`)
- `data/open/` (`kpdata.txt`, `QD_days2024.txt`) — **Note:** move them out of `open/` into `data/open/` (the API checks both, and `data/open/` keeps the layout clean).
- `supabase/schema.sql`, `README.md`, `ai_log.md`

**Never upload:** `.env`, `data/raw/`, `_unused/`, `logs/`, `venv/`, `__pycache__/`, `.pytest_cache/`.

## 2. Create Supabase tables (optional, ~1 minute)

No login or personal data is collected. Only anonymous aggregate classifications (`case_id`, `chosen_label`, `matches_expected`) and coach audit status (`mode`, short hash, `source`, `reason_code`, `model`).

1. Open your Supabase project -> **SQL Editor** -> paste and run **`supabase/schema.sql`**.
2. Go to **Project Settings -> API** and copy:
   - **Project URL** (`SUPABASE_URL`)
   - **service_role secret key** (`SUPABASE_SERVICE_ROLE_KEY`) — server-side only, never exposed to browser JS!

## 3. Deploy on Vercel (~2 minutes)

1. Go to **vercel.com -> Add New -> Project** and import **`atheris4200-stack/storm-or-not`**.
2. Framework Preset: **Other** (leave Build Command empty; `vercel.json` sets `outputDirectory: "public"`).
3. Add **Environment Variables** in Vercel:
   - `GROQ_API_KEY` = *(your rotated Groq API key)*
   - `GROQ_MODEL` = `openai/gpt-oss-20b`
   - `SUPABASE_URL` = *(from Step 2, optional)*
   - `SUPABASE_SERVICE_ROLE_KEY` = *(from Step 2, optional)*
4. Click **Deploy**.

## 4. Verify in an Incognito window

- Opens instantly with no login.
- All 6 May 2024 cases render real Alibag data (fetched live from INTERMAGNET on Vercel, cached in `/tmp/storm_cache`).
- Public notice `"Dst and SYM-H are not included in the public version."` displays cleanly when Kyoto files are absent.
- `13 May` shows pixel-block hatch and `NO DATA IS NOT NO STORM`.
- `TUTOR.EXE // LAB Q&A` and `CALL.EXE -> Coach critique` return grounded replies (or built-in fallback text).
- Clicking `Check answer` unlocks `NOTES.LOG` and inserts an anonymous row into Supabase `anonymous_submissions` (when Supabase keys are configured).

## Local preview

```powershell
.\venv\Scripts\python.exe scripts/dev_vercel_server.py
```
Open `http://localhost:8000`.
