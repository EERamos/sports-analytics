"use strict";
/* Edad del RB. Datos: data/nfl_rb_aging.json (nflverse) */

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
const METRICS = {
  epa_per_carry: {label: "EPA por acarreo", fmt: (v) => (v >= 0 ? "+" : "") + v.toFixed(3), zero: true,
    note: "EPA/acarreo por edad: −0.016 a los 27, −0.054 a los 28, −0.080 a los 32. El repunte a los 30 es supervivencia."},
  ypc: {label: "Yardas por acarreo", fmt: (v) => v.toFixed(2), zero: false,
    note: "Yardas/acarreo: 4.40 a los 25, 4.02 a los 28. La eficiencia cae antes que el volumen."},
  explosive_rate: {label: "% de acarreos explosivos (10+ yd)", fmt: (v) => (100 * v).toFixed(1) + "%", zero: false,
    note: "Explosivos: 10.5% a los 22, 8.5% a los 28. Lo primero que se va es la jugada grande."},
  stuff_rate: {label: "% de stuffs (≤0 yd)", fmt: (v) => (100 * v).toFixed(1) + "%", zero: false,
    note: "Stuffs: 16.6% a los 27, 19.0% a los 32. Y a los 21, 21.9%: el novato también choca."},
};
function renderCurve() {
  const key = document.querySelector('input[name="rb-metric"]:checked').value;
  const meta = METRICS[key];
  const rows = DATA.age_curve.filter((r) => r.age >= 21);
  const svg = document.querySelector("#rb-chart"), tip = document.querySelector("#rb-tooltip");
  const W = 1200, H = 540, m = {l: 90, r: 40, t: 46, b: 76};
  const vals = rows.map((r) => r[key]);
  let y0 = Math.min(...vals), y1 = Math.max(...vals);
  if (meta.zero) { y0 = Math.min(y0, 0); y1 = Math.max(y1, 0); }
  const pad = (y1 - y0) * 0.15 || 1; y0 -= pad; y1 += pad;
  const X = (v) => m.l + ((v - 20.4) / (33.6 - 20.4)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<text x="${m.l}" y="30" font-family="IBM Plex Mono,monospace" font-size="18">${meta.label} según edad</text>`;
  if (meta.zero) html += `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>`;
  html += `<polyline fill="none" stroke="#c8102e" stroke-width="3.5" points="${rows.map((r) => `${X(r.age)},${Y(r[key])}`).join(" ")}"/>`;
  rows.forEach((r, i) => {
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${r.age} años: ${meta.fmt(r[key])}, ${r.carries} acarreos">
      <circle cx="${X(r.age)}" cy="${Y(r[key])}" r="${5 + Math.min(11, Math.sqrt(r.carries) / 11)}" fill="#f4efe3" stroke="#c8102e" stroke-width="3"/></g>
      <text x="${X(r.age)}" y="${H - 44}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="15">${r.age}</text>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = rows[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${r.age} años</strong> · ${meta.fmt(r[key])}<br>${r.carries.toLocaleString("es")} acarreos<br>EPA/acarr. ${r.epa_per_carry >= 0 ? "+" : ""}${r.epa_per_carry.toFixed(3)} · ${r.ypc} yd/acarr.<br>expl. ${(100 * r.explosive_rate).toFixed(1)}% · stuff ${(100 * r.stuff_rate).toFixed(1)}%`;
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
  document.querySelector("#rb-note").textContent = meta.note;
}
function renderDelta() {
  bars("#rb-delta-bars", DATA.within_rb_delta, "mean_delta_epa",
       (v) => (v >= 0 ? "+" : "") + v.toFixed(3),
       (r) => `Al cumplir ${r.age}`, (r) => `${r.pairs} pares de temporadas`);
}
function renderTable(rows) {
  document.querySelector("#rb-table tbody").innerHTML = rows.slice(0, 40).map((r) => `<tr>
    <td class="player">${r.player}</td><td class="num">${r.season}</td>
    <td class="team-cell">${r.team || ""}</td><td class="num">${r.age.toFixed(1)}</td>
    <td class="num">${r.carries}</td>
    <td class="num">${r.epa_per_carry >= 0 ? "+" : ""}${r.epa_per_carry.toFixed(3)}</td>
    <td class="num">${r.ypc.toFixed(2)}</td>
    <td class="num">${(100 * r.explosive_rate).toFixed(1)}%</td>
    <td class="num">${(100 * r.stuff_rate).toFixed(1)}%</td></tr>`).join("");
}
fetch("../data/nfl_rb_aging.json").then((r) => r.json()).then((d) => {
  DATA = d; renderCurve(); renderDelta();
  sortable("#rb-table", d.seasons_min150, renderTable, "epa_per_carry", -1);
  document.querySelectorAll('input[name="rb-metric"]').forEach((el) =>
    el.addEventListener("change", renderCurve));
}).catch(() => { document.querySelector("#rb-note").textContent = "No se pudieron cargar los datos."; });
