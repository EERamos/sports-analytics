"use strict";
/* Edad del QB. Datos: data/nfl_qb_aging.json
   (nflverse; nfl/src/nfl_qb_aging.py). */
const $ = (s) => document.querySelector(s);
let DATA = null;
const METRICS = {
  epa_per_dropback: {label: "EPA por dropback", fmt: (v) => (v >= 0 ? "+" : "") + v.toFixed(3), zero: true},
  scramble_rate: {label: "% de dropbacks que acaban en scramble", fmt: (v) => (100 * v).toFixed(1) + "%", zero: false},
  sack_rate: {label: "% de dropbacks que acaban en sack", fmt: (v) => (100 * v).toFixed(1) + "%", zero: false},
  cpoe: {label: "CPOE (precisión sobre lo esperado)", fmt: (v) => (v >= 0 ? "+" : "") + v.toFixed(2), zero: true},
};
function lineChart(svgSel, tipSel, rows, xKey, yKey, meta, labelFn) {
  const svg = $(svgSel), tip = $(tipSel);
  const W = 1200, H = svg.viewBox.baseVal.height, m = {l: 90, r: 40, t: 46, b: 80};
  const xs = rows.map((r) => r[xKey]), vals = rows.map((r) => r[yKey]);
  const x0 = Math.min(...xs) - 0.6, x1 = Math.max(...xs) + 0.6;
  let y0 = Math.min(...vals), y1 = Math.max(...vals);
  if (meta.zero) { y0 = Math.min(y0, 0); y1 = Math.max(y1, 0); }
  const pad = (y1 - y0) * 0.14 || 1; y0 -= pad; y1 += pad;
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<text x="${m.l}" y="30" font-family="IBM Plex Mono,monospace" font-size="18">${meta.label}</text>`;
  if (meta.zero) html += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
  html += `<polyline fill="none" stroke="#c8102e" stroke-width="3.5" points="${
    rows.map((r) => `${X(r[xKey])},${Y(r[yKey])}`).join(" ")}"/>`;
  rows.forEach((r, i) => {
    const rad = r.dropbacks ? 5 + Math.min(10, Math.sqrt(r.dropbacks) / 12) : 8;
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${labelFn(r)}">
      <circle cx="${X(r[xKey])}" cy="${Y(r[yKey])}" r="${rad}" fill="#f4efe3" stroke="#c8102e" stroke-width="3"/></g>
      <text x="${X(r[xKey])}" y="${H - 48}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="15">${r[xKey]}</text>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = rows[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = labelFn(r, true);
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(r[xKey]) / W) * wrap.width + 10)) + "px";
      tip.style.top = Math.max(4, (Y(r[yKey]) / H) * wrap.height - 12) + "px";
    };
    g.addEventListener("mouseenter", show); g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}
function renderCurve() {
  const key = document.querySelector('input[name="qb-metric"]:checked').value;
  const meta = METRICS[key];
  lineChart("#qb-age-chart", "#qb-age-tooltip", DATA.age_curve, "age", key, meta,
    (r, html) => html
      ? `<strong>${r.age} años</strong> · ${meta.fmt(r[key])}<br>${r.dropbacks.toLocaleString("es")} dropbacks<br>EPA/db ${r.epa_per_dropback >= 0 ? "+" : ""}${r.epa_per_dropback.toFixed(3)} · scramble ${(100 * r.scramble_rate).toFixed(1)}% · sack ${(100 * r.sack_rate).toFixed(1)}%`
      : `${r.age} años: ${meta.fmt(r[key])}, ${r.dropbacks} dropbacks`);
  $("#qb-age-note").textContent = key === "epa_per_dropback"
    ? "Transversal y con supervivencia: a los 44 solo queda Brady (847 dropbacks). La edad mediana del mejor año es 27.8."
    : "El tamaño del punto es la muestra de dropbacks a esa edad.";
}
function renderDelta() {
  const rows = DATA.within_qb_delta;
  const vals = rows.map((r) => r.mean_delta_epa);
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), span = hi - lo || 1;
  $("#qb-delta-bars").innerHTML = rows.map((r) => {
    const v = r.mean_delta_epa;
    const left = ((Math.min(0, v) - lo) / span) * 100, width = (Math.abs(v) / span) * 100;
    return `<div class="bar-row"><span class="bar-name">${r.age} años<span class="bar-team">${r.pairs} pares</span></span>
      <span class="bar-track"><span class="bar-fill${v < 0 ? " neg" : ""}" style="left:${left}%;width:${width}%"></span>
      <span class="bar-zero" style="left:${((0 - lo) / span) * 100}%"></span></span>
      <span class="bar-val">${v >= 0 ? "+" : ""}${v.toFixed(3)}</span></div>`;
  }).join("");
}
function renderTraj() {
  const name = $("#qb-traj-select").value;
  const t = DATA.trajectories.find((x) => x.name === name);
  const rows = t.points.map((p) => ({season: p[0], age: p[1], epa: p[2], dropbacks: p[3]}));
  lineChart("#qb-traj-chart", "#qb-traj-tooltip", rows, "season", "epa",
    {label: name + " · EPA/db por temporada", zero: true},
    (r, html) => html
      ? `<strong>${name} ${r.season}</strong> · EPA/db ${r.epa >= 0 ? "+" : ""}${r.epa.toFixed(3)}<br>edad media ${r.age} · ${r.dropbacks} dropbacks`
      : `${name} ${r.season}: EPA/db ${r.epa}`);
  const best = rows.reduce((a, b) => (b.epa > a.epa ? b : a));
  $("#qb-traj-out").textContent = `Mejor año: ${best.season} (edad ${best.age}, ${best.epa >= 0 ? "+" : ""}${best.epa.toFixed(3)})`;
}
function renderDraft() {
  $("#draft-table tbody").innerHTML = DATA.draft_rounds.map((r) => `<tr>
    <td class="player">${r.round === "Sin draft" ? "Sin draft" : "Ronda " + r.round}</td>
    <td class="num">${r.qbs}</td><td class="num">${r.dropbacks.toLocaleString("es")}</td>
    <td class="num">${r.epa_per_dropback >= 0 ? "+" : ""}${r.epa_per_dropback.toFixed(3)}</td></tr>`).join("");
}
fetch("../data/nfl_qb_aging.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderCurve(); renderDelta(); renderDraft();
  $("#qb-traj-select").innerHTML = DATA.trajectories.map((t) =>
    `<option value="${t.name}">${t.name}</option>`).join("");
  renderTraj();
  document.querySelectorAll('input[name="qb-metric"]').forEach((el) =>
    el.addEventListener("change", renderCurve));
  $("#qb-traj-select").addEventListener("change", renderTraj);
}).catch(() => { $("#qb-age-note").textContent = "No se pudieron cargar los datos."; });
