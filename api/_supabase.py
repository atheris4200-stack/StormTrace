"""api/_supabase.py - optional zero-login Supabase REST logger for STORMTRACE.

Never stores personal data, emails, IP addresses, API keys, or raw student text.
Works silently as a no-op when SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY are absent.
"""
from __future__ import annotations

import json
import os
import urllib.request


def _insert_row(table: str, row: dict) -> bool:
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_ANON_KEY", "")
    if not url or not key:
        return False
    req = urllib.request.Request(
        f"{url}/rest/v1/{table}",
        data=json.dumps(row).encode("utf-8"),
        method="POST",
        headers={
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=3):
            return True
    except Exception:
        return False


def log_anonymous_submission(case_id: str, chosen_label: str, matches_expected: bool) -> bool:
    return _insert_row(
        "anonymous_submissions",
        {
            "case_id": case_id,
            "chosen_label": chosen_label,
            "matches_expected": bool(matches_expected),
        },
    )


def log_coach_audit(mode: str, cache_hash: str, source: str, reason_code: str, model: str) -> bool:
    return _insert_row(
        "coach_audit_events",
        {
            "mode": mode,
            "hash": cache_hash[:12],
            "source": source,
            "reason_code": reason_code,
            "model": model,
        },
    )
