/* public/app.js - STORMTRACE ("Storm or not?") Vercel frontend.
 * Zero framework bloat: vanilla JS + Plotly.js talking to Python serverless /api/*.
 * Internal timestamps stay UTC; IST (+05:30) is applied ONLY for display.
 */

const IST_MS = (5 * 60 + 30) * 60 * 1000;
const MAX_AI_CALLS = 14;

const state = {
  bootstrap: null,
  activeCaseId: "main_storm",
  caseData: null,
  summary: null,
  tz: "UTC",
  winStartIdx: 0,
  winEndIdx: 0,
  callsUsed: 0,
  tutorHistory: [],
  voyagerBuilt: false,
  summarizeTimer: null,
};

const $ = (id) => document.getElementById(id);

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function kpColor(kp) {
  if (kp >= 8.0) return "#FF3300";
  if (kp >= 6.5) return "#FF8C00";
  if (kp >= 5.0) return "#FFE600";
  if (kp >= 3.0) return "#00E5D4";
  return "#1B3CFF";
}

function fmtIso(isoUtc, tzMode) {
  if (!isoUtc) return "n/a";
  const norm = isoUtc.includes("T") ? isoUtc : isoUtc.replace(" ", "T") + "Z";
  const d = new Date(Date.parse(norm) + (tzMode === "IST" ? IST_MS : 0));
  if (Number.isNaN(d.getTime())) return isoUtc;
  const mon = d.toLocaleString("en-GB", { month: "short", timeZone: "UTC" });
  const dd = String(d.getUTCDate()).padStart(2, "0");
  const hh = String(d.getUTCHours()).padStart(2, "0");
  const mm = String(d.getUTCMinutes()).padStart(2, "0");
  return `${dd} ${mon} ${hh}:${mm} ${tzMode}`;
}

function toDisplayIso(isoUtc, tzMode) {
  const norm = isoUtc.includes("T") ? isoUtc : isoUtc.replace(" ", "T") + "Z";
  const ms = Date.parse(norm) + (tzMode === "IST" ? IST_MS : 0);
  return new Date(ms).toISOString().slice(0, 19).replace("T", " ");
}

function caseDays(c) {
  const s = new Date(c.start.slice(0, 10) + "T00:00:00Z");
  const e = new Date(c.end.slice(0, 10) + "T00:00:00Z");
  const days = new Set();
  for (let d = new Date(s); d <= e; d.setUTCDate(d.getUTCDate() + 1)) {
    days.add(d.getUTCDate());
  }
  return days;
}

function renderStamps(c, missingDays) {
  const parts = [
    '<span class="stamp">PROVISIONAL</span>',
    '<span class="stamp stamp-lime">OBSERVED</span>',
  ];
  if (c.id === "main_storm") {
    parts.push('<span class="stamp stamp-amber">UNEXPLAINED GAP</span>');
  }
  const ds = caseDays(c);
  if (missingDays.some((md) => ds.has(md))) {
    parts.push('<span class="stamp stamp-lime">NO DATA IS NOT NO STORM</span>');
  }
  $("status-stamps").innerHTML = parts.join("");
}

function renderRuler() {
  const b = state.bootstrap;
  const active = b.cases.find((x) => x.id === state.activeCaseId);
  const actDays = active ? caseDays(active) : new Set();
  const miss = new Set(b.missing_days || [1, 13]);

  $("may-ruler").innerHTML = b.daily_kp
    .map((r) => {
      const isMiss = miss.has(r.day);
      const isAct = actDays.has(r.day);
      const h = isMiss ? 28 : Math.max(4, Math.round(28 * Math.max(0.12, r.kp_max / 9.0)));
      const bg = isMiss ? "" : `background:${kpColor(r.kp_max)};`;
      const cls = `ruler-bar${isMiss ? " missing" : ""}${isAct ? " active" : ""}`;
      const col = isAct ? "color:#8BFF3B;font-weight:700;" : "";
      const tip = isMiss
        ? `May ${r.day}: NO DATA in ABG source (Kp max ${r.kp_max.toFixed(1)})`
        : `May ${r.day}: daily Kp max ${r.kp_max.toFixed(1)}`;
      return `<div class="ruler-day" title="${esc(tip)}"><div class="${cls}" style="height:${h}px;${bg}"></div><span style="margin-top:2px;${col}">${r.day}</span></div>`;
    })
    .join("");
}

function sparkSvg(id, sp) {
  const w = 152, h = 30;
  if (!sp || sp.missing || !sp.points || sp.points.length < 2) {
    return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="26" aria-label="No data hatch">
      <defs><pattern id="gp-${esc(id)}" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="8" height="8" fill="#0C0F14"/><rect width="4" height="4" fill="#3B4552"/><rect x="4" y="4" width="4" height="4" fill="#3B4552"/>
      </pattern></defs>
      <rect width="${w}" height="${h}" fill="url(#gp-${esc(id)})" stroke="#8BFF3B" stroke-width="1"/>
      <text x="${w/2}" y="${h/2+3}" text-anchor="middle" fill="#8BFF3B" font-family="IBM Plex Mono,monospace" font-size="9.5" font-weight="700">NO ABG DATA</text>
    </svg>`;
  }
  const vals = sp.points.filter((v) => v !== null);
  const vmin = Math.min(...vals), vmax = Math.max(...vals);
  const span = Math.max(20, vmax - vmin);
  const pts = sp.points
    .map((v, i) => {
      if (v === null) return null;
      const x = 3 + ((w - 6) * i) / Math.max(1, sp.points.length - 1);
      const y = h - 4 - ((v - vmin) / span) * (h - 8);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .filter(Boolean)
    .join(" ");
  const col = sp.kp_max >= 7 ? "#FF5A1F" : sp.kp_max >= 5 ? "#FFE600" : "#2BE4DC";
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="26" aria-hidden="true">
    <rect width="${w}" height="${h}" fill="#0A0E14" stroke="#2C3542" stroke-width="1"/>
    <polyline points="${pts}" fill="none" stroke="${col}" stroke-width="1.5"/>
  </svg>`;
}

function renderCaseFeed() {
  const b = state.bootstrap;
  const sps = state.caseData ? state.caseData.sparklines : {};
  $("case-feed").innerHTML = b.cases
    .map((c) => {
      const short = c.title.split(":")[0];
      const sp = sps[c.id];
      const isAct = c.id === state.activeCaseId;
      const kpTxt = sp ? `Kp ${sp.kp_max.toFixed(1)}` : "";
      return `<div class="feed-card${isAct ? " active" : ""}" data-case="${esc(c.id)}">
        <div class="feed-top"><span class="feed-name">${esc(short)}</span><span class="feed-kp">${esc(kpTxt)}</span></div>
        ${sparkSvg(c.id, sp)}
        <button class="btn feed-btn${isAct ? " btn-primary" : ""}" data-case="${esc(c.id)}">${isAct ? "Active: " : "Open "}${esc(short)}</button>
      </div>`;
    })
    .join("");

  document.querySelectorAll("[data-case]").forEach((el) => {
    el.addEventListener("click", () => {
      const cid = el.getAttribute("data-case");
      if (cid && cid !== state.activeCaseId) loadCase(cid);
    });
  });
}

function renderTelemetry(s) {
  const c = state.caseData.case;
  $("spec-case-name").textContent = c.title;
  const hasRes = s.residual_min_nT !== undefined;
  $("sp-res").textContent = hasRes ? s.residual_min_nT.toFixed(1) : "NO DATA";
  $("sp-res").style.color = hasRes && s.residual_min_nT < -150 ? "#FF6A3D" : "#F5F6F2";
  $("sp-res-sub").textContent = hasRes ? fmtIso(s.residual_min_time, state.tz) : "100% gap";
  $("sp-kp").textContent = s.kp_max !== undefined ? s.kp_max.toFixed(1) : "n/a";
  $("sp-kp").style.color = (s.kp_max || 0) >= 6.0 ? "#FFE600" : "#8BFF3B";
  $("sp-kp-sub").textContent = s.kp_max_interval_start ? fmtIso(s.kp_max_interval_start, state.tz) : "GFZ";
  $("sp-dst").textContent = s.dst_min_nT !== undefined ? String(s.dst_min_nT) : "n/a";
  $("sp-dst-sub").textContent = s.dst_min_nT !== undefined ? "nT (Kyoto prov.)" : "not public";
  $("sp-symh").textContent = s.symh_min_nT !== undefined ? String(s.symh_min_nT) : "n/a";
  $("sp-symh-sub").textContent = s.symh_min_nT !== undefined ? "nT (timing only)" : "not public";
  $("sp-rate").textContent = s.max_rate_nT_per_min !== null && s.max_rate_nT_per_min !== undefined ? s.max_rate_nT_per_min.toFixed(1) : "REFUSED";
  $("sp-rate-sub").textContent = s.max_rate_nT_per_min !== null && s.max_rate_nT_per_min !== undefined ? "nT / min peak" : "gap > 20%";
  $("sp-miss").textContent = `${Math.round((s.fraction_missing || 0) * 100)}%`;
  $("sp-miss-sub").textContent = `${s.minutes} min window`;

  // Conditional bloom strictly when computed Kp max >= 7.
  $("plate-bloom").classList.toggle("bloom-on", (s.kp_max || 0) >= 7.0);

  // Full 02 DATA panel.
  const rows = [
    ["Window start", fmtIso(s.start, state.tz)],
    ["Window end", fmtIso(s.end, state.tz)],
    ["Minutes", String(s.minutes)],
    ["Missing data", `${((s.fraction_missing || 0) * 100).toFixed(1)}%`],
  ];
  if (hasRes) {
    rows.push(["Residual min", `${s.residual_min_nT.toFixed(1)} nT`]);
    rows.push(["Residual mean", `${s.residual_mean_nT.toFixed(1)} nT`]);
    rows.push(["Residual max", `${s.residual_max_nT.toFixed(1)} nT`]);
  } else {
    rows.push(["Residual", "no ABG data"]);
  }
  rows.push(["Max 1-min jump", s.max_rate_nT_per_min !== null && s.max_rate_nT_per_min !== undefined ? `${s.max_rate_nT_per_min.toFixed(1)} nT/min` : "refused (gap)"]);
  Object.entries(s.gfz_day_status || {}).forEach(([k, v]) => rows.push([`GFZ ${k.slice(5)}`, v.replace("on GFZ ", "")]));
  rows.push(["Baseline days", `May ${(s.baseline_days || []).join(", ")}`]);

  let extra = "";
  if (s.note) extra += `<p style="margin:8px 0 0;color:#8BFF3B;font-size:13px;">${esc(s.note)}</p>`;
  if (s.rate_refused) extra += `<p style="margin:4px 0 0;color:#9EABBC;font-size:12.5px;">${esc(s.rate_refused)}</p>`;
  $("stats-box").innerHTML = `<div class="kv-grid">${rows.map(([k, v]) => `<div class="kv-k">${esc(k)}</div><div class="kv-v">${esc(v)}</div>`).join("")}</div>${extra}`;

  // Show tilted 4deg compass sticker note automatically on 13 May.
  if (c.id === "missing_day" && $("coach-box").hidden) {
    showCoachBox("No data is not no storm. All of 13 May is missing in the Alibag file. Check Kp and Dst before choosing your label.", "");
  }
}

function renderKpRail() {
  const cd = state.caseData;
  $("kp-rail").innerHTML = cd.kp_times
    .map((t, i) => {
      const v = cd.kp_vals[i] ?? 0;
      return `<div class="kp-seg" style="background:${kpColor(v)};" title="Kp ${v.toFixed(2)} (${esc(fmtIso(t, state.tz))})"></div>`;
    })
    .join("");
}

function renderChart() {
  if (!state.caseData || typeof Plotly === "undefined") return;
  const cd = state.caseData;
  const tz = state.tz;
  const x = cd.times.map((t) => toDisplayIso(t, tz));

  const showRaw = $("tog-raw").checked;
  const showBase = $("tog-base").checked;
  const showRes = $("tog-resid").checked;
  const showSym = cd.symh_available && $("tog-symh").checked;
  const showDst = cd.dst_available && $("tog-dst").checked;
  const showKp = $("tog-kp").checked;

  $("peel-badge").hidden = !(showBase || showRes);

  const hasAbs = showRaw || showBase;
  const hasRel = showRes || showSym || showDst;
  const dual = hasAbs && hasRel;
  const traces = [];

  if (showRaw) traces.push({ x, y: cd.raw_h, name: "Alibag H (raw, nT)", mode: "lines", line: { color: "#151C26", width: 1.6 }, connectgaps: false, yaxis: "y" });
  if (showBase) traces.push({ x, y: cd.baseline, name: "Quiet-day curve (Q1-Q5, nT)", mode: "lines", line: { color: "#106B58", width: 1.8, dash: "dot" }, connectgaps: false, yaxis: "y" });
  if (showRes) traces.push({ x, y: cd.residual, name: "Residual (H - quiet, nT)", mode: "lines", line: { color: "#B3261E", width: 1.9 }, connectgaps: false, yaxis: dual ? "y2" : "y" });
  if (showSym) traces.push({ x, y: cd.symh, name: "SYM-H (timing only, nT)", mode: "lines", line: { color: "#7A5900", width: 1.2 }, opacity: 0.85, connectgaps: false, yaxis: dual ? "y2" : "y" });
  if (showDst) traces.push({ x: cd.dst_times.map((t) => toDisplayIso(t, tz)), y: cd.dst_vals, name: "Dst hourly (provisional, nT)", mode: "lines", line: { color: "#1B3CFF", width: 2, shape: "hv" }, connectgaps: false, yaxis: dual ? "y2" : "y" });
  if (showKp) {
    traces.push({
      x: cd.kp_times.map((t) => new Date(Date.parse(t) + 90 * 60000 + (tz === "IST" ? IST_MS : 0)).toISOString().slice(0, 19).replace("T", " ")),
      y: cd.kp_vals,
      type: "bar",
      width: 3 * 3600 * 1000 * 0.9,
      name: "Kp (3-hourly, GFZ)",
      marker: { color: cd.kp_vals.map((v) => kpColor(v || 0)), line: { color: "#14171A", width: 0.6 } },
      yaxis: "y3",
      xaxis: "x",
    });
  }

  const shapes = [];
  const annotations = [];
  const missSet = new Set(cd.missing_days || [1, 13]);
  const cDays = caseDays(cd.case);
  if ([...cDays].some((d) => missSet.has(d))) {
    shapes.push({ type: "rect", xref: "paper", yref: "y domain", x0: 0, x1: 1, y0: 0, y1: 1, fillcolor: "rgba(60,68,78,0.22)", line: { color: "#2A313B", width: 1, dash: "dot" } });
    annotations.push({ xref: "paper", yref: "y domain", x: 0.5, y: 0.5, text: "NO DATA IN SOURCE<br>(not no storm)", showarrow: false, bgcolor: "#EBEBE6", bordercolor: "#14171A", borderwidth: 1, borderpad: 6, font: { family: "IBM Plex Mono, monospace", size: 14, color: "#14171A" } });
  }

  // Highlight selected window.
  if (cd.times.length) {
    shapes.push({
      type: "rect",
      xref: "x",
      yref: "y domain",
      x0: toDisplayIso(cd.times[state.winStartIdx], tz),
      x1: toDisplayIso(cd.times[state.winEndIdx], tz),
      fillcolor: "rgba(27,60,255,0.06)",
      line: { color: "#1B3CFF", width: 1, dash: "dash" },
    });
  }

  const layout = {
    paper_bgcolor: "#EBEBE6",
    plot_bgcolor: "#EBEBE6",
    font: { family: "IBM Plex Mono, Consolas, monospace", size: 12, color: "#14171A" },
    margin: { l: 54, r: dual ? 54 : 18, t: 38, b: 48 },
    hovermode: "x unified",
    showlegend: true,
    legend: { orientation: "h", y: 1.04, x: 0, yanchor: "bottom", font: { size: 11.5 } },
    xaxis: { title: `Time (${tz === "IST" ? "IST UTC+05:30" : "UTC"})`, gridcolor: "#C8C8BE", tickformat: "%d %b<br>%H:%M", nticks: 6 },
    yaxis: { title: hasAbs ? "H (nT)" : "Residual / index (nT)", domain: showKp ? [0.24, 1.0] : [0, 1], gridcolor: "#C8C8BE" },
    yaxis2: dual ? { title: "Residual / index (nT)", overlaying: "y", side: "right", showgrid: false } : undefined,
    yaxis3: showKp ? { title: "Kp", domain: [0, 0.18], range: [0, 9.5], tickvals: [0, 3, 6, 9], gridcolor: "#C8C8BE" } : undefined,
    shapes,
    annotations,
  };
  Plotly.newPlot("main-chart", traces, layout, { responsive: true, displayModeBar: false });
}

function buildVoyagerDisc() {
  if (state.voyagerBuilt || !state.caseData || state.activeCaseId !== "main_storm") return;
  const vals = state.caseData.raw_h.filter((v) => v !== null);
  if (vals.length < 10) return;
  state.voyagerBuilt = true;
  const step = Math.max(1, Math.floor(vals.length / 220));
  const s = vals.filter((_, i) => i % step === 0);
  const vmin = Math.min(...s), vmax = Math.max(...s), span = Math.max(1, vmax - vmin);
  const rPts = s.map((v, i) => {
    const a = (2 * Math.PI * i) / s.length - Math.PI / 2;
    const r = 50 + ((v - vmin) / span) * 34;
    return `${(110 + r * Math.cos(a)).toFixed(1)},${(110 + r * Math.sin(a)).toFixed(1)}`;
  }).join(" ");
  const lPts = s.map((v, i) => `${(36 + (148 * i) / Math.max(1, s.length - 1)).toFixed(1)},${(118 - ((v - vmin) / span) * 18).toFixed(1)}`).join(" ");
  $("voyager-slot").innerHTML = `<svg viewBox="0 0 220 220" width="190" height="190" role="img" aria-label="Gold disc etched from May 10-11 Alibag H">
    <circle cx="110" cy="110" r="106" fill="#06090E" stroke="#D8B65C" stroke-width="2"/>
    <circle cx="110" cy="110" r="97" fill="none" stroke="#8C7129" stroke-width="0.8" stroke-dasharray="2 3"/>
    <circle cx="110" cy="110" r="88" fill="none" stroke="#D8B65C" stroke-width="0.9" opacity="0.55"/>
    <circle cx="110" cy="110" r="46" fill="none" stroke="#D8B65C" stroke-width="0.8" opacity="0.45"/>
    <polyline fill="none" stroke="#F0CF73" stroke-width="1.4" points="${rPts}"/>
    <line x1="36" y1="110" x2="184" y2="110" stroke="#8C7129" stroke-width="0.7" opacity="0.6"/>
    <polyline fill="none" stroke="#2BE4DC" stroke-width="1.1" points="${lPts}"/>
    <circle cx="110" cy="110" r="10" fill="#06090E" stroke="#D8B65C" stroke-width="1.6"/>
    <circle cx="110" cy="110" r="3" fill="#F0CF73"/>
    <text x="110" y="27" text-anchor="middle" fill="#F0CF73" font-family="IBM Plex Mono,monospace" font-size="8.5" letter-spacing="1.4">ABG // 10-11 MAY 2024</text>
    <text x="110" y="200" text-anchor="middle" fill="#D8B65C" font-family="IBM Plex Mono,monospace" font-size="8">REAL H (${Math.round(vmin)}-${Math.round(vmax)} nT)</text>
  </svg><div class="hint" style="margin-top:6px;">Original disc etched from May 10-11 Alibag H</div>`;
}

function showCoachBox(text, note) {
  const box = $("coach-box");
  box.hidden = false;
  box.innerHTML = `<img src="/svg/compass_sticker.svg" width="42" height="42" alt="Compass needle sticker" />
    <div><div>${esc(text)}</div>${note ? `<div class="hint" style="color:#2BE4DC;margin-top:4px;">${esc(note)}</div>` : ""}</div>`;
}

function updateCapNote() {
  $("ai-cap-note").textContent = `AI calls left this session: ${Math.max(0, MAX_AI_CALLS - state.callsUsed)}/${MAX_AI_CALLS}`;
}

function renderTutorLog() {
  if (!state.tutorHistory.length) {
    $("tutor-log").innerHTML = '<div class="hint">Ask any question about Kp, Dst, SYM-H, quiet-day curves, or missing data.</div>';
    return;
  }
  $("tutor-log").innerHTML = state.tutorHistory.slice(-8).map((m) =>
    m.role === "user"
      ? `<div class="chat-user"><span class="chat-who" style="color:#8BFF3B;">You</span>${esc(m.content)}</div>`
      : `<div class="chat-bot"><span class="chat-who" style="color:#2BE4DC;">Tutor &middot; ${esc(m.note || "")}</span>${esc(m.content)}</div>`
  ).join("");
  $("tutor-log").scrollTop = $("tutor-log").scrollHeight;
}

async function askAi(mode, text) {
  if (!state.summary) return null;
  if (state.callsUsed < MAX_AI_CALLS) state.callsUsed += 1;
  updateCapNote();
  const resp = await fetch("/api/coach", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      mode,
      summary: state.summary,
      text,
      label: $("call-label").value,
      history: mode === "tutor" ? state.tutorHistory.slice(-4) : [],
    }),
  });
  return resp.json();
}

async function sendTutor(question) {
  const q = (question || "").trim();
  if (!q) return;
  state.tutorHistory.push({ role: "user", content: q });
  state.tutorHistory.push({ role: "assistant", content: "Checking numbers...", note: "working" });
  renderTutorLog();
  try {
    const res = await askAi("tutor", q);
    const note = res.source === "groq" ? "grounded reply" : "built-in concept note";
    state.tutorHistory[state.tutorHistory.length - 1] = { role: "assistant", content: res.text, note };
  } catch {
    state.tutorHistory[state.tutorHistory.length - 1] = { role: "assistant", content: "Could not reach tutor right now. Compare residual with Kp and Dst.", note: "fallback" };
  }
  renderTutorLog();
}

function updateSliderReadout() {
  if (!state.caseData) return;
  const t = state.caseData.times;
  $("slider-label").textContent = `Inspect window (${state.tz}; calculations stay UTC)`;
  $("slider-readout").textContent = `${fmtIso(t[state.winStartIdx], state.tz)} -> ${fmtIso(t[state.winEndIdx], state.tz)}`;
}

function scheduleSummarize() {
  clearTimeout(state.summarizeTimer);
  state.summarizeTimer = setTimeout(async () => {
    const t = state.caseData.times;
    const resp = await fetch("/api/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ start_utc: t[state.winStartIdx], end_utc: t[state.winEndIdx] }),
    });
    if (resp.ok) {
      state.summary = await resp.json();
      renderTelemetry(state.summary);
    }
  }, 220);
}

async function loadCase(caseId) {
  state.activeCaseId = caseId;
  $("error-banner").hidden = true;
  $("case-title").textContent = "Loading observatory data...";
  $("notes-box").innerHTML = '<p class="hint" style="margin:0;">Locked until you submit your label in 01 CALL. Teaching point and trap appear after your answer.</p>';
  $("coach-box").hidden = true;
  renderRuler();
  try {
    const resp = await fetch(`/api/case_data?case_id=${encodeURIComponent(caseId)}`);
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Could not load case data");
    state.caseData = data;
    state.summary = data.summary;
    state.winStartIdx = 0;
    state.winEndIdx = Math.max(0, data.times.length - 1);

    const [lead, rest] = data.case.title.includes(":") ? data.case.title.split(":") : [data.case.title, ""];
    $("case-title").innerHTML = rest ? `${esc(lead)}: <em>${esc(rest.trim())}</em>` : esc(lead);
    $("public-notice").hidden = data.dst_available && data.symh_available;
    $("wrap-symh").hidden = !data.symh_available;
    $("wrap-dst").hidden = !data.dst_available;
    $("footer-kyoto").textContent = (data.dst_available || data.symh_available)
      ? "Dst and SYM-H loaded locally (provisional, non-commercial)."
      : "Dst and SYM-H are not included in the public version.";

    $("win-start").max = String(state.winEndIdx);
    $("win-end").max = String(state.winEndIdx);
    $("win-start").value = "0";
    $("win-end").value = String(state.winEndIdx);
    $("tog-resid").checked = caseId !== "quiet_day";

    renderStamps(data.case, data.missing_days);
    renderCaseFeed();
    renderKpRail();
    renderTelemetry(data.summary);
    updateSliderReadout();
    renderChart();
    buildVoyagerDisc();
  } catch (err) {
    $("error-banner").hidden = false;
    $("error-banner").textContent = `Could not load Alibag data right now: ${err.message}`;
  }
}

async function init() {
  try {
    const resp = await fetch("/api/bootstrap");
    state.bootstrap = await resp.json();
    $("call-label").innerHTML = state.bootstrap.labels.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join("");
    renderRuler();
    renderCaseFeed();
    await loadCase("main_storm");
  } catch (err) {
    $("error-banner").hidden = false;
    $("error-banner").textContent = `Startup error: ${err.message}`;
  }

  document.querySelectorAll('input[name="tz"]').forEach((r) => {
    r.addEventListener("change", () => {
      state.tz = r.value;
      updateSliderReadout();
      renderKpRail();
      if (state.summary) renderTelemetry(state.summary);
      renderChart();
    });
  });

  $("toggle-scanlines").addEventListener("change", (e) => {
    document.body.classList.toggle("scanlines-on", e.target.checked);
  });

  ["tog-raw", "tog-base", "tog-resid", "tog-symh", "tog-dst", "tog-kp"].forEach((id) => {
    $(id).addEventListener("change", renderChart);
  });

  $("win-start").addEventListener("input", (e) => {
    let v = Number(e.target.value);
    if (v >= state.winEndIdx) { v = Math.max(0, state.winEndIdx - 1); e.target.value = String(v); }
    state.winStartIdx = v;
    updateSliderReadout();
    renderChart();
    scheduleSummarize();
  });

  $("win-end").addEventListener("input", (e) => {
    let v = Number(e.target.value);
    if (v <= state.winStartIdx) { v = Math.min(state.caseData.times.length - 1, state.winStartIdx + 1); e.target.value = String(v); }
    state.winEndIdx = v;
    updateSliderReadout();
    renderChart();
    scheduleSummarize();
  });

  $("btn-submit").addEventListener("click", async () => {
    const label = $("call-label").value;
    const reason = $("call-reason").value.trim();
    const resp = await fetch("/api/submit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ case_id: state.activeCaseId, label, reason }),
    });
    const res = await resp.json();
    if (!resp.ok) return;
    const boxCls = res.matches ? "alert-ok" : "alert-warn";
    const msg = res.matches
      ? `Matches our case label: <strong>${esc(res.correct)}</strong> (Consistent with GFZ Kp and Dst where available).`
      : `You chose <strong>${esc(res.chosen_label)}</strong>. Our case label is <strong>${esc(res.correct)}</strong>.`;
    $("notes-box").innerHTML = `<div class="${boxCls}">${msg}</div>
      <p style="margin:6px 0;"><strong>Teaching point:</strong> ${esc(res.teaching_point)}</p>
      <p style="margin:0;"><strong>Trap to watch:</strong> ${esc(res.trap)}</p>`;
  });

  $("btn-coach").addEventListener("click", async () => {
    const reason = $("call-reason").value.trim();
    showCoachBox("Checking your reasoning against computed numbers...", "");
    const res = await askAi("coach", reason);
    if (res) {
      const note = res.source === "groq" ? "Grounded coach (every number verified)" : "Template feedback from computed numbers";
      showCoachBox(res.text, note);
    }
  });

  $("tutor-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = $("tutor-input").value;
    $("tutor-input").value = "";
    sendTutor(q);
  });

  $("tutor-clear").addEventListener("click", () => {
    state.tutorHistory = [];
    renderTutorLog();
  });

  document.querySelectorAll("[data-qq]").forEach((btn) => {
    btn.addEventListener("click", () => sendTutor(btn.getAttribute("data-qq")));
  });
}

window.addEventListener("DOMContentLoaded", init);
