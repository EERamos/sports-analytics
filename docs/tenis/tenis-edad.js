"use strict";
/* Edad y superficie ATP. Datos: data/atp_age_surface.json
   (Sackmann CC BY-NC-SA 4.0; tennis/src/atp_age_surface.py). */
const $ = (s) => document.querySelector(s);
let DATA = null;
const METRICS = {
  residual_per_match: {label: "Residuo vs Elo (victoria − esperado)", fmt: (v) => (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + " /100", zero: true},
  mean_pre_elo: {label: "Elo medio previo al partido", fmt: (v) => Math.round(v), zero: false},
  serve_pct: {label: "% puntos ganados al saque", fmt: (v) => v.toFixed(1) + "%", zero: false},
  return_pct: {label: "% puntos ganados al resto", fmt: (v) => v.toFixed(1) + "%", zero: false},
};
function renderCurve() {
  const key = document.querySelector('input[name="age-metric"]:checked').value;
  const meta = METRICS[key], rows = DATA.age_curve;
  const svg = $("#age-chart"), tip = $("#age-tooltip");
  const W = 1200, H = 620, m = {l: 90, r: 40, t: 46, b: 80};
  const vals = rows.map((r) => r[key]);
  let y0 = Math.min(...vals), y1 = Math.max(...vals);
  if (meta.zero) { y0 = Math.min(y0, 0); y1 = Math.max(y1, 0); }
  const pad = (y1 - y0) * 0.12 || 1; y0 -= pad; y1 += pad;
  const X = (a) => m.l + ((a - 17) / (40 - 17)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<text x="${m.l}" y="30" font-family="IBM Plex Mono,monospace" font-size="18">${meta.label}</text>
    <text x="${W - m.r}" y="${H - 24}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">edad →</text>`;
  if (meta.zero) html += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
  html += `<polyline fill="none" stroke="#c8102e" stroke-width="3.5" points="${
    rows.map((r) => `${X(r.age)},${Y(r[key])}`).join(" ")}"/>`;
  rows.forEach((r, i) => {
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}"
      aria-label="${r.age} años: ${meta.fmt(r[key])}, ${r.player_matches} observaciones">
      <circle cx="${X(r.age)}" cy="${Y(r[key])}" r="${5 + Math.min(9, r.player_matches / 500)}"
        fill="#f4efe3" stroke="#c8102e" stroke-width="3"/></g>
      ${r.age % 4 === 2 ? `<text x="${X(r.age)}" y="${H - 48}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="16">${r.age}</text>` : ""}`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = rows[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${r.age} años</strong> · ${meta.fmt(r[key])}<br>` +
        `${r.player_matches.toLocaleString("es")} obs. · ${r.players} jugadores<br>` +
        `Elo medio ${Math.round(r.mean_pre_elo)} · saque ${r.serve_pct}% · resto ${r.return_pct}%`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(r.age) / W) * wrap.width + 10)) + "px";
      tip.style.top = Math.max(4, (Y(r[key]) / H) * wrap.height - 12) + "px";
    };
    g.addEventListener("mouseenter", show); g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
  $("#age-note").textContent = key === "mean_pre_elo"
    ? "Ojo, supervivencia: el Elo medio sube a los 36–38 porque solo quedan los buenos (49 y 20 jugadores)."
    : "Residuo: victoria menos probabilidad Elo previa. Positivo = mejora que el rating persigue; negativo = declive no capturado.";
}
function renderSpec() {
  const surf = document.querySelector('input[name="spec-surface"]:checked').value;
  const s = DATA.specialists[surf];
  const rows = s.top.concat(s.bottom);
  const vals = rows.map((r) => r.overperf_per_100);
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), span = hi - lo || 1;
  $("#spec-bars").innerHTML =
    `<p class="chart-note">${s.label}: ${s.qualified} cualificados (40+ partidos en la superficie, activos al corte). Arriba, especialistas; abajo, los que más sufren.</p>` +
    rows.map((r) => {
      const v = r.overperf_per_100;
      const left = ((Math.min(0, v) - lo) / span) * 100, width = (Math.abs(v) / span) * 100;
      return `<div class="bar-row"><span class="bar-name">${r.name}<span class="bar-team">${r.matches_surface} part. · Elo ${r.elo}</span></span>
        <span class="bar-track"><span class="bar-fill${v < 0 ? " neg" : ""}" style="left:${left}%;width:${width}%"></span>
        <span class="bar-zero" style="left:${((0 - lo) / span) * 100}%"></span></span>
        <span class="bar-val">${v >= 0 ? "+" : ""}${v.toFixed(1)}</span></div>`;
    }).join("");
}
function renderPeak() {
  $("#peak-table tbody").innerHTML = DATA.peak_players.map((r) => `<tr>
    <td class="player">${r.name}</td><td class="num">${r.peak_elo}</td>
    <td class="num">${r.peak_age.toFixed(1)}</td><td class="mono">${r.peak_date}</td>
    <td class="num">${r.matches}</td></tr>`).join("");
}
fetch("../data/atp_age_surface.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderCurve(); renderSpec(); renderPeak();
  document.querySelectorAll('input[name="age-metric"]').forEach((el) =>
    el.addEventListener("change", renderCurve));
  document.querySelectorAll('input[name="spec-surface"]').forEach((el) =>
    el.addEventListener("change", renderSpec));
}).catch(() => { $("#age-note").textContent = "No se pudieron cargar los datos."; });
