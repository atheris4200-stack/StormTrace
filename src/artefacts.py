"""src/artefacts.py - original inline SVG artefacts for STORMTRACE ("Burn-In Lab").

Every graphic here is generated mathematically in Python or read from assets/svg/.
Zero stock artwork, zero NASA/OS logos copied, zero AI-generated bitmaps.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

SVG_DIR = Path(__file__).resolve().parent.parent / "assets" / "svg"


def load_svg(filename: str) -> str:
    """Read one of our local SVG icons from assets/svg/."""
    path = SVG_DIR / filename
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


def build_moire_badge_svg(size: int = 20) -> str:
    """Small concentric moire swirl badge for the 'peeling the baseline' state."""
    rings = "".join(
        f'<circle cx="16" cy="16" r="{r}" fill="none" stroke="#8BFF3B" stroke-width="0.9" opacity="{0.95 - idx * 0.14:.2f}"/>'
        for idx, r in enumerate([3, 5.5, 8, 10.5, 13])
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="{size}" height="{size}" '
        f'style="vertical-align:middle;margin-right:6px;" aria-hidden="true">'
        f'<circle cx="16" cy="16" r="15" fill="#070A0F" stroke="#2BE4DC" stroke-width="1"/>'
        f"{rings}"
        f'<circle cx="16" cy="16" r="1.5" fill="#2BE4DC"/>'
        f"</svg>"
    )


def build_case_sparkline_svg(
    case_id: str,
    resid_slice: pd.Series,
    kp_max: float,
    is_missing: bool,
) -> str:
    """Build a crisp real-data SVG sparkline card thumbnail for each May 2024 case."""
    w, h = 152, 40
    if is_missing or resid_slice.dropna().empty:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="36" '
            f'aria-label="No observatory data hatch">'
            f'<defs><pattern id="gap-{case_id}" width="8" height="8" patternUnits="userSpaceOnUse">'
            f'<rect width="8" height="8" fill="#0C0F14"/><rect width="4" height="4" fill="#3B4552"/>'
            f'<rect x="4" y="4" width="4" height="4" fill="#3B4552"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#gap-{case_id})" stroke="#8BFF3B" stroke-width="1"/>'
            f'<text x="{w/2:.0f}" y="{h/2 + 4:.0f}" text-anchor="middle" fill="#8BFF3B" '
            f'font-family="IBM Plex Mono, monospace" font-size="10" font-weight="700">NO ABG DATA</text>'
            f'</svg>'
        )

    vals = resid_slice.dropna().to_numpy(dtype=float)
    step = max(1, len(vals) // 68)
    s = vals[::step]
    vmin, vmax = float(np.min(s)), float(np.max(s))
    span = max(20.0, vmax - vmin)
    pts = []
    for i, v in enumerate(s):
        x = 3.0 + (w - 6.0) * (i / max(1, len(s) - 1))
        y = (h - 5.0) - ((v - vmin) / span) * (h - 10.0)
        pts.append(f"{x:.1f},{y:.1f}")

    # Zero line if inside range.
    zero_y = (h - 5.0) - ((0.0 - vmin) / span) * (h - 10.0)
    zero_line = (
        f'<line x1="0" y1="{zero_y:.1f}" x2="{w}" y2="{zero_y:.1f}" stroke="#44505E" stroke-width="0.8" stroke-dasharray="2 2"/>'
        if 2 <= zero_y <= h - 2
        else ""
    )
    stroke = "#FF5A1F" if kp_max >= 7.0 else ("#FFE600" if kp_max >= 5.0 else "#2BE4DC")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="36" aria-hidden="true">'
        f'<rect width="{w}" height="{h}" fill="#0A0E14" stroke="#2C3542" stroke-width="1"/>'
        f'{zero_line}'
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'
        f'</svg>'
    )


def build_voyager_abg_disc_svg(abg: pd.DataFrame, size: int = 200) -> str:
    """Generate an original gold-on-obsidian disc plotting the real May 10-11 Alibag H trace."""
    h_slice = abg.loc["2024-05-10 12:00":"2024-05-12 00:00", "H"].dropna()
    if len(h_slice) < 10:
        return ""

    step = max(1, len(h_slice) // 240)
    vals = h_slice.iloc[::step].to_numpy(dtype=float)
    v_min, v_max = float(np.nanmin(vals)), float(np.nanmax(vals))
    span = max(1.0, v_max - v_min)
    norm = (vals - v_min) / span

    cx = cy = 110.0
    radial_pts = []
    for i, nv in enumerate(norm):
        angle = (2.0 * math.pi * i / len(norm)) - (math.pi / 2.0)
        r = 50.0 + nv * 34.0
        radial_pts.append(f"{cx + r * math.cos(angle):.1f},{cy + r * math.sin(angle):.1f}")

    line_pts = [
        f"{36.0 + (148.0 * i / max(1, len(norm) - 1)):.1f},{118.0 - nv * 18.0:.1f}"
        for i, nv in enumerate(norm)
    ]

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 220" width="{size}" height="{size}" role="img" aria-label="Original gold disc etched from May 10-11 Alibag H data">
  <circle cx="110" cy="110" r="106" fill="#06090E" stroke="#D8B65C" stroke-width="2"/>
  <circle cx="110" cy="110" r="97" fill="none" stroke="#8C7129" stroke-width="0.8" stroke-dasharray="2 3"/>
  <circle cx="110" cy="110" r="88" fill="none" stroke="#D8B65C" stroke-width="0.9" opacity="0.55"/>
  <circle cx="110" cy="110" r="46" fill="none" stroke="#D8B65C" stroke-width="0.8" opacity="0.45"/>
  <polyline fill="none" stroke="#F0CF73" stroke-width="1.4" points="{' '.join(radial_pts)}"/>
  <line x1="36" y1="110" x2="184" y2="110" stroke="#8C7129" stroke-width="0.7" opacity="0.6"/>
  <polyline fill="none" stroke="#2BE4DC" stroke-width="1.1" points="{' '.join(line_pts)}"/>
  <circle cx="110" cy="110" r="10" fill="#06090E" stroke="#D8B65C" stroke-width="1.6"/>
  <circle cx="110" cy="110" r="3" fill="#F0CF73"/>
  <text x="110" y="27" text-anchor="middle" fill="#F0CF73" font-family="IBM Plex Mono, monospace" font-size="8.5" letter-spacing="1.4">ABG // 10-11 MAY 2024</text>
  <text x="110" y="200" text-anchor="middle" fill="#D8B65C" font-family="IBM Plex Mono, monospace" font-size="8" letter-spacing="1.1">REAL H TRACE ({v_min:.0f}-{v_max:.0f} nT)</text>
</svg>
""".strip()
