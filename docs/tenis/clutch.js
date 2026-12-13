"use strict";
/* Clutch ATP. Datos: data/atp_clutch.json (Sackmann, CC BY-NC-SA 4.0) */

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
const RANKS = {
  tiebreak: {rows: () => DATA.tiebreak_ranking_min60.slice(0, 15), key: "tb_pct",
    fmt: (v) => (100 * v).toFixed(1) + "%", sub: (r) => `${r.tb_w}/${r.tb} tiebreaks`,
    note: "Tiebreak % (mín. 60): Djokovic 67.4% (178/264). Persistencia entre mitades: r = 0.16."},
  deciding: {rows: () => DATA.deciding_ranking_min40.slice(0, 15), key: "dec_pct",
    fmt: (v) => (100 * v).toFixed(1) + "%", sub: (r) => `${r.dec_w}/${r.dec} decisivos`,
    note: "Set decisivo % (mín. 40): Alcaraz 72.4% (71/98). Persistencia: r = 0.34, la mayor de las tres."},
  bp_save: {rows: () => DATA.bp_save_ranking_min300.slice(0, 15), key: "bp_save_pct",
    fmt: (v) => (100 * v).toFixed(1) + "%", sub: (r) => `delta ${r.bp_delta >= 0 ? "+" : ""}${(100 * r.bp_delta).toFixed(1)} pts`,
    note: "BP salvados % (mín. 300): Karlovic 73.5% con delta +0.0 — es el saque, no el momento."},
  bp_delta: {rows: () => DATA.bp_delta_ranking_min500.slice(0, 15), key: "bp_delta",
    fmt: (v) => (v >= 0 ? "+" : "") + (100 * v).toFixed(1) + " pts",
    sub: (r) => `salva ${(100 * r.bp_save_pct).toFixed(1)}% · saque ${(100 * r.serve_pct).toFixed(1)}%`,
    note: "Delta BP vs saque propio (mín. 500 enfrentados): Gaston +2.9 pts. Persistencia: r = 0.18."},
};
function renderRank() {
  const cfg = RANKS[document.querySelector('input[name="clutch-rank"]:checked').value];
  bars("#clutch-bars", cfg.rows(), cfg.key, cfg.fmt, (r) => r.player, cfg.sub);
  document.querySelector("#clutch-note").textContent = cfg.note;
}
function renderPersist() {
  const s = DATA.meta.split_half;
  const rows = [
    {name: "Set decisivo %", corr: s.deciding_pct.corr, n: s.deciding_pct.n_players},
    {name: "Delta break points", corr: s.bp_delta.corr, n: s.bp_delta.n_players},
    {name: "Tiebreak %", corr: s.tiebreak_pct.corr, n: s.tiebreak_pct.n_players},
  ];
  bars("#persist-bars", rows, "corr", (v) => "r = " + v.toFixed(2),
       (r) => r.name, (r) => `${r.n} jugadores en ambas mitades`);
}
function renderTable() {
  const rows = DATA.tiebreak_ranking_min60.slice(0, 20);
  document.querySelector("#clutch-table tbody").innerHTML = rows.map((r) => `<tr>
    <td class="player">${r.player}</td><td class="num">${r.matches}</td>
    <td class="num">${(100 * r.tb_pct).toFixed(1)}%</td><td class="num">${r.tb_w}/${r.tb}</td>
    <td class="num">${r.dec_pct !== null ? (100 * r.dec_pct).toFixed(1) + "%" : "—"}</td>
    <td class="num">${(100 * r.bp_save_pct).toFixed(1)}%</td>
    <td class="num">${r.bp_delta >= 0 ? "+" : ""}${(100 * r.bp_delta).toFixed(1)}</td>
    <td class="num">${(100 * r.serve_pct).toFixed(1)}%</td></tr>`).join("");
}
fetch("../data/atp_clutch.json").then((r) => r.json()).then((d) => {
  DATA = d; renderRank(); renderPersist(); renderTable();
  document.querySelectorAll('input[name="clutch-rank"]').forEach((el) =>
    el.addEventListener("change", renderRank));
}).catch(() => { document.querySelector("#clutch-note").textContent = "No se pudieron cargar los datos."; });
