"use strict";
/* MLB exit velocity. Datos: docs/data/mlb_exit_velocity.json
   (Baseball Savant/Statcast; generado por mlb/src/mlb_exit_velocity.py). */
const $ = (s) => document.querySelector(s);
const avg3 = (v) => v.toFixed(3).replace(/^0/, "");
let DATA = null;
let sortKey = "avg_ev", sortDir = -1;

function bars(elSel, rows, valueKey, fmtVal, noteFn) {
  const hi = Math.max(...rows.map((r) => r[valueKey]));
  $(elSel).innerHTML = rows.map((r) =>
    `<div class="bar-row">
      <span class="bar-name">${r.label}<span class="bar-team">${r.bbe.toLocaleString("es-MX")} BBE</span></span>
      <span class="bar-track"><span class="bar-fill" style="left:0;width:${(100 * r[valueKey]) / hi}%"></span></span>
      <span class="bar-val">${fmtVal(r[valueKey])}</span></div>
     <p class="filter-note" style="margin:2px 0 10px">${noteFn(r)}</p>`).join("");
}

function qualified() {
  return DATA.players.filter((p) => p.bbe >= Number($("#bat-min").value));
}

function renderScatter() {
  const pts = qualified();
  const svg = $("#bat-scatter"), tip = $("#bat-tooltip");
  const W = 1200, H = 640, L = 90, R = 40, T = 40, B = 70;
  const xs = pts.map((p) => p.avg_ev), ys = pts.map((p) => p.barrel_pct);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const X = (v) => L + ((v - x0 + 0.4) / (x1 - x0 + 0.8)) * (W - L - R);
  const Y = (v) => H - B - ((v - y0 + 1) / (y1 - y0 + 2)) * (H - T - B);
  let html = `<rect width="${W}" height="${H}" fill="#ece4d0"/>`;
  for (let i = 0; i <= 4; i++) {
    const xv = x0 + (i / 4) * (x1 - x0), yv = y0 + (i / 4) * (y1 - y0);
    html += `<line x1="${X(xv)}" x2="${X(xv)}" y1="${T}" y2="${H - B}" stroke="#c9bfa4"/>
      <line x1="${L}" x2="${W - R}" y1="${Y(yv)}" y2="${Y(yv)}" stroke="#c9bfa4"/>
      <text x="${X(xv)}" y="${H - B + 28}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${xv.toFixed(1)}</text>
      <text x="${L - 12}" y="${Y(yv) + 5}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${yv.toFixed(0)}%</text>`;
  }
  html += `<text x="${(L + W - R) / 2}" y="${H - 14}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">Velocidad media (mph) →</text>
    <text x="26" y="${(T + H - B) / 2}" text-anchor="middle" transform="rotate(-90 26 ${(T + H - B) / 2})" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">Barrels % →</text>`;
  // Etiqueta solo para los extremos, para no saturar.
  const labelled = new Set([...pts].sort((a, b) => b.avg_ev - a.avg_ev).slice(0, 5)
    .concat([...pts].sort((a, b) => b.barrel_pct - a.barrel_pct).slice(0, 3))
    .map((p) => p.player_id));
  pts.forEach((p, i) => {
    html += `<g class="pt" tabindex="0" role="button" data-i="${i}" aria-label="${p.name}">
      <circle cx="${X(p.avg_ev)}" cy="${Y(p.barrel_pct)}" r="9" fill="#20365e" fill-opacity="0.72" stroke="#1a1712" stroke-width="1.3"/>
      ${labelled.has(p.player_id)
        ? `<text x="${X(p.avg_ev) + 13}" y="${Y(p.barrel_pct) + 5}" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="700" fill="#1a1712">${p.name.split(" ").at(-1)}</text>`
        : ""}</g>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const p = pts[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${p.name}</strong> · ${p.team}<br>EV media ${p.avg_ev} mph · máx ${p.max_ev}` +
        `<br>Hard-hit ${p.hard_hit_pct}% · barrels ${p.barrel_pct}%<br>${p.bbe} BBE · ${p.hr} HR`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(p.avg_ev) / W) * wrap.width + 14)) + "px";
      tip.style.top = Math.max(4, (Y(p.barrel_pct) / H) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function renderTable() {
  const rows = qualified().slice()
    .sort((a, b) => sortDir * ((a[sortKey] ?? -Infinity) - (b[sortKey] ?? -Infinity)));
  $("#bat-note").textContent =
    `${rows.length} bateadores con ${$("#bat-min").value}+ bolas en juego · temporada regular ${DATA.meta.season}.`;
  $("#bat-table tbody").innerHTML = rows.map((p) =>
    `<tr><td class="player">${p.name}</td><td class="team-cell">${p.teams.join("/")}</td>
     <td class="num">${p.bbe}</td><td class="num">${p.avg_ev.toFixed(1)}</td>
     <td class="num">${p.max_ev.toFixed(1)}</td><td class="num">${p.hard_hit_pct.toFixed(1)}%</td>
     <td class="num">${p.barrel_pct.toFixed(1)}%</td><td class="num">${avg3(p.slg_bip)}</td>
     <td class="num">${p.hr}</td></tr>`).join("");
}

function renderAll() {
  $("#bat-min-val").textContent = $("#bat-min").value;
  renderScatter();
  renderTable();
}

fetch("data/mlb_exit_velocity.json")
  .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .then((data) => {
    DATA = data;
    bars("#ev-bars", DATA.ev_bins.map((b) => ({ ...b, label: b.label + " mph" })),
      "slg_bip", (v) => avg3(v) + " SLG",
      (r) => `AVG ${avg3(r.ba_bip)} · jonrón en el ${(100 * r.hr_rate).toFixed(1)}% de los batazos · xwOBA ${avg3(r.xwoba)}`);
    bars("#angle-bars", DATA.angle_bins_hard_hit, "slg_bip", (v) => avg3(v) + " SLG",
      (r) => `AVG ${avg3(r.ba_bip)} · jonrón en el ${(100 * r.hr_rate).toFixed(1)}% · EV media ${r.avg_ev} mph`);
    renderAll();
    $("#bat-min").addEventListener("input", renderAll);
    document.querySelectorAll("#bat-table th.sortable").forEach((th) =>
      th.addEventListener("click", () => {
        if (sortKey === th.dataset.key) sortDir *= -1;
        else { sortKey = th.dataset.key; sortDir = -1; }
        renderTable();
      }));
  })
  .catch((err) => {
    $("#bat-note").textContent =
      "No se pudieron cargar los datos (" + err.message + "). Sirve la carpeta docs/ con un servidor local.";
  });
