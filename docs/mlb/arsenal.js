"use strict";
/* Arsenal MLB 2026. Datos: data/mlb_pitch_arsenal.json (Statcast) */

function bars(el, rows, key, fmt, nameFn, subFn) {
  const vals = rows.map((r) => r[key]).filter((v) => v !== null && v !== undefined);
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), span = hi - lo || 1;
  document.querySelector(el).innerHTML = rows.map((r) => {
    const v = r[key];
    const left = ((Math.min(0, v) - lo) / span) * 100;
    const width = (Math.abs(v) / span) * 100;
    return `<div class="bar-row"><span class="bar-name">${nameFn(r)}<span class="bar-team">${subFn(r)}</span></span>
      <span class="bar-track"><span class="bar-fill${v < 0 ? " neg" : ""}" style="left:${left}%;width:${width}%"></span>
      ${lo < 0 ? `<span class="bar-zero" style="left:${((0 - lo) / span) * 100}%"></span>` : ""}</span>
      <span class="bar-val">${fmt(v)}</span></div>`;
  }).join("");
}
function scatter(svgSel, tipSel, rows, xFn, yFn, opts) {
  const svg = document.querySelector(svgSel), tip = document.querySelector(tipSel);
  const W = 1200, H = svg.viewBox.baseVal.height, m = {l: 90, r: 40, t: 44, b: 76};
  const xs = rows.map(xFn), ys = rows.map(yFn);
  let x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const px = (x1 - x0) * 0.06 || 1, py = (y1 - y0) * 0.1 || 1;
  x0 -= px; x1 += px; y0 -= py; y1 += py;
  if (opts.yZero) { y0 = Math.min(y0, 0); y1 = Math.max(y1, 0); }
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<text x="${W - m.r}" y="${H - 22}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">${opts.xLabel}</text>
    <text x="24" y="${m.t - 12}" font-family="IBM Plex Mono,monospace" font-size="17">${opts.yLabel}</text>`;
  if (opts.yZero) html += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
  rows.forEach((r, i) => {
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${opts.label(r)}">
      <circle cx="${X(xFn(r))}" cy="${Y(yFn(r))}" r="${opts.radius ? opts.radius(r) : 8}"
        fill="${opts.fill(r)}" fill-opacity="0.78" stroke="#1a1712"/></g>`;
    if (opts.text && opts.text(r)) html += `<text x="${X(xFn(r)) + 12}" y="${Y(yFn(r)) + 5}" font-size="16.5" font-family="Newsreader,serif">${opts.text(r)}</text>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = rows[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = opts.tip(r);
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(xFn(r)) / W) * wrap.width + 10)) + "px";
      tip.style.top = Math.max(4, (Y(yFn(r)) / H) * wrap.height - 12) + "px";
    };
    g.addEventListener("mouseenter", show); g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}
function sortable(tableSel, rows, render, defaultKey, defaultDir) {
  let key = defaultKey, dir = defaultDir;
  const draw = () => render(rows.slice().sort((a, b) =>
    dir * (((a[key] ?? -Infinity)) - ((b[key] ?? -Infinity)))));
  document.querySelectorAll(tableSel + " th.sortable").forEach((th) => {
    th.addEventListener("click", () => {
      if (key === th.dataset.key) dir *= -1;
      else { key = th.dataset.key; dir = -1; }
      draw();
    });
  });
  draw();
}

let DATA = null;
const FMT = {whiff_pct_w: (v) => v.toFixed(1) + "%", share_pct: (v) => v.toFixed(1) + "%",
             run_value_per_100_w: (v) => (v >= 0 ? "+" : "") + v.toFixed(2),
             woba_w: (v) => v.toFixed(2).replace("0.", ".")};
const NOTES = {
  whiff_pct_w: "Whiff % ponderado por lanzamientos: splitter 34.4%, slider 33.3%, sinker 13.6%. Forkball/nudillos: muestra mínima.",
  share_pct: "% de uso en la liga: recta de 4 costuras 30.8%, sinker 16.7%, slider 13.1%.",
  run_value_per_100_w: "Run value por 100 (negativo = bueno para el lanzador): curva −0.26, sinker +0.30 entre tipos comunes.",
  woba_w: "wOBA permitido ponderado por PA: splitter .260, sweeper y cambio .280, sinker y cutter .360.",
};
function renderLeague() {
  const key = document.querySelector('input[name="pitch-metric"]:checked').value;
  const rows = DATA.league_by_pitch.slice().sort((a, b) =>
    key === "run_value_per_100_w" || key === "woba_w" ? a[key] - b[key] : b[key] - a[key]);
  bars("#pitch-bars", rows, key, FMT[key],
       (r) => r.pitch_name_es, (r) => `${r.share_pct}% uso · ${r.pitches.toLocaleString("es")} lanz.`);
  document.querySelector("#pitch-note").textContent = NOTES[key];
}
function renderScatter() {
  const rows = DATA.arsenals_min1000_all;
  scatter("#arsenal-scatter", "#arsenal-tooltip", rows,
    (r) => r.entropy_bits, (r) => r.run_value_per_100_w, {
      xLabel: "entropía del arsenal (bits) →", yLabel: "run value / 100",
      yZero: true,
      fill: (r) => r.run_value_per_100_w < 0 ? "#c8102e" : "#20365e",
      radius: () => 8,
      text: (r) => ["Seth Lugo", "Mason Miller"].includes(r.pitcher) ? r.pitcher : "",
      label: (r) => `${r.pitcher}: entropía ${r.entropy_bits}, run value ${r.run_value_per_100_w}`,
      tip: (r) => `<strong>${r.pitcher}</strong> (${r.team})<br>${r.total_pitches.toLocaleString("es")} lanz. · ${r.types_10pct} tipos ≥10%<br>entropía ${r.entropy_bits} bits · whiff ${r.whiff_pct_w}%<br>RV/100 ${r.run_value_per_100_w} · principal: ${r.top_pitch} ${r.top_usage_pct}%`,
    });
}
function renderTable(rows) {
  document.querySelector("#pitch-table tbody").innerHTML = rows.slice(0, 40).map((r) => `<tr>
    <td class="player">${r.pitcher}</td><td>${r.pitch_name_es}</td>
    <td class="num">${r.pitches.toLocaleString("es")}</td>
    <td class="num">${r.usage_pct.toFixed(1)}%</td>
    <td class="num">${r.whiff_pct.toFixed(1)}%</td>
    <td class="num">${r.run_value_per_100 >= 0 ? "+" : ""}${r.run_value_per_100.toFixed(1)}</td>
    <td class="num">${r.woba !== null ? r.woba.toFixed(3).replace("0.", ".") : "—"}</td>
    <td class="num">${r.ev_allowed !== null ? r.ev_allowed.toFixed(1) : "—"}</td>
    <td class="num">${r.xwoba_allowed !== null ? r.xwoba_allowed.toFixed(3).replace("0.", ".") : "—"}</td></tr>`).join("");
}
fetch("../data/mlb_pitch_arsenal.json").then((r) => r.json()).then((d) => {
  DATA = d; renderLeague(); renderScatter();
  sortable("#pitch-table", d.pitches_min300, renderTable, "whiff_pct", -1);
  document.querySelectorAll('input[name="pitch-metric"]').forEach((el) =>
    el.addEventListener("change", renderLeague));
}).catch(() => { document.querySelector("#pitch-note").textContent = "No se pudieron cargar los datos."; });
