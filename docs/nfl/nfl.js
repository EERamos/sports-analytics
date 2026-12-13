"use strict";
/* NFL EPA. Datos: docs/data/nfl_qb_epa.json
   (nflverse/nflfastR; generado por nfl/src/nfl_qb_epa.py). */
const $ = (s) => document.querySelector(s);
const signed = (n, d = 3) => (n >= 0 ? "+" : "−") + Math.abs(n).toFixed(d);
let DATA = null;
let sortKey = "epa_per_dropback", sortDir = -1;

const METRICS = {
  epa_per_dropback: { label: "EPA por dropback", fmt: (v) => signed(v) },
  cpoe: { label: "CPOE", fmt: (v) => signed(v, 1) },
  success_rate: { label: "Tasa de éxito", fmt: (v) => (100 * v).toFixed(1) + "%" },
};

function qualified() {
  const min = Number($("#qb-min").value);
  return DATA.qbs.filter((q) => q.dropbacks >= min);
}

function renderBars() {
  const metric = $("#qb-metric").value;
  const min = Number($("#qb-min").value);
  $("#qb-min-val").textContent = min;
  const rows = qualified().filter((q) => q[metric] !== null)
    .slice().sort((a, b) => b[metric] - a[metric]).slice(0, 15);
  $("#qb-note").textContent =
    `${qualified().length} QBs con ${min}+ dropbacks · ${METRICS[metric].label} · ` +
    `semanas ${DATA.meta.weeks_included[0]}–${DATA.meta.weeks_included.at(-1)} de ${DATA.meta.season}.`;
  const lo = Math.min(0, ...rows.map((q) => q[metric]));
  const hi = Math.max(0, ...rows.map((q) => q[metric]));
  const span = hi - lo || 1;
  $("#qb-bars").innerHTML = rows.map((q) => {
    const v = q[metric];
    const left = ((Math.min(0, v) - lo) / span) * 100;
    const width = (Math.abs(v) / span) * 100;
    const zero = ((0 - lo) / span) * 100;
    return `<div class="bar-row">
      <span class="bar-name">${q.name}<span class="bar-team">${q.team} · ${q.dropbacks} db</span></span>
      <span class="bar-track"><span class="bar-zero" style="left:${zero}%"></span>
      <span class="bar-fill${v < 0 ? " neg" : ""}" style="left:${left}%;width:${width}%"></span></span>
      <span class="bar-val">${METRICS[metric].fmt(v)}</span></div>`;
  }).join("");
}

function scatter(svgSel, tipSel, points, xKey, yKey, xLabel, yLabel, labelKey, fmtPoint) {
  const svg = $(svgSel), tip = $(tipSel);
  const W = 1200, H = 640, L = 90, R = 40, T = 40, B = 70;
  const xs = points.map((p) => p[xKey]), ys = points.map((p) => p[yKey]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const padX = (x1 - x0) * 0.08 || 1, padY = (y1 - y0) * 0.1 || 1;
  const X = (v) => L + ((v - (x0 - padX)) / (x1 - x0 + 2 * padX)) * (W - L - R);
  const Y = (v) => H - B - ((v - (y0 - padY)) / (y1 - y0 + 2 * padY)) * (H - T - B);
  let html = `<rect width="${W}" height="${H}" fill="#ece4d0"/>`;
  for (let i = 0; i <= 4; i++) {
    const xv = x0 + (i / 4) * (x1 - x0), yv = y0 + (i / 4) * (y1 - y0);
    html += `<line x1="${X(xv)}" x2="${X(xv)}" y1="${T}" y2="${H - B}" stroke="#c9bfa4"/>
      <line x1="${L}" x2="${W - R}" y1="${Y(yv)}" y2="${Y(yv)}" stroke="#c9bfa4"/>
      <text x="${X(xv)}" y="${H - B + 28}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${xv.toFixed(2)}</text>
      <text x="${L - 12}" y="${Y(yv) + 5}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${yv.toFixed(2)}</text>`;
  }
  if (x0 < 0 && x1 > 0) html += `<line x1="${X(0)}" x2="${X(0)}" y1="${T}" y2="${H - B}" stroke="#1a1712" stroke-dasharray="4 5" opacity="0.5"/>`;
  if (y0 < 0 && y1 > 0) html += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-dasharray="4 5" opacity="0.5"/>`;
  html += `<text x="${(L + W - R) / 2}" y="${H - 14}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">${xLabel}</text>
    <text x="26" y="${(T + H - B) / 2}" text-anchor="middle" transform="rotate(-90 26 ${(T + H - B) / 2})" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">${yLabel}</text>`;
  points.forEach((p, i) => {
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${p[labelKey]}">
      <circle cx="${X(p[xKey])}" cy="${Y(p[yKey])}" r="10" fill="#20365e" fill-opacity="0.78" stroke="#1a1712" stroke-width="1.4"/>
      <text x="${X(p[xKey]) + 14}" y="${Y(p[yKey]) + 5}" font-family="IBM Plex Mono,monospace" font-size="16" font-weight="700" fill="#1a1712">${p[labelKey]}</text></g>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const p = points[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = fmtPoint(p);
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(p[xKey]) / W) * wrap.width + 14)) + "px";
      tip.style.top = Math.max(4, (Y(p[yKey]) / H) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function renderScatter() {
  const pts = qualified().filter((q) => q.cpoe !== null)
    .map((q) => ({ ...q, label: q.name.split(" ").at(-1) }));
  scatter("#qb-scatter", "#qb-tooltip", pts, "cpoe", "epa_per_dropback",
    "CPOE →", "EPA por dropback →", "label",
    (q) => `<strong>${q.name}</strong> · ${q.team}<br>EPA/db ${signed(q.epa_per_dropback)} · CPOE ${signed(q.cpoe, 1)}<br>${q.dropbacks} dropbacks · ${q.pass_td} TD · ${q.interceptions} INT`);
}

function renderTable() {
  const rows = qualified().slice()
    .sort((a, b) => sortDir * ((a[sortKey] ?? -Infinity) - (b[sortKey] ?? -Infinity)));
  $("#qb-table tbody").innerHTML = rows.map((q) =>
    `<tr><td class="player">${q.name}</td><td class="team-cell">${q.teams.join("/")}</td>
     <td class="num">${q.dropbacks}</td><td class="num">${signed(q.epa_per_dropback)}</td>
     <td class="num">${(100 * q.success_rate).toFixed(1)}%</td>
     <td class="num">${q.cpoe === null ? "—" : signed(q.cpoe, 1)}</td>
     <td class="num">${q.pass_td}</td><td class="num">${q.interceptions}</td>
     <td class="num">${q.sacks}</td></tr>`).join("");
}

function renderTeams() {
  // Eje Y invertido vía negación: arriba = permite menos EPA.
  const pts = DATA.teams.map((t) => ({ ...t, def_neg: -t.def_epa_per_play_allowed, label: t.team }));
  scatter("#team-scatter", "#team-tooltip", pts, "off_epa_per_play", "def_neg",
    "EPA ofensivo por jugada →", "Defensa: −EPA permitido →", "label",
    (t) => `<strong>${t.team}</strong><br>Ofensiva ${signed(t.off_epa_per_play)} EPA/jugada<br>` +
           `Defensa permite ${signed(t.def_epa_per_play_allowed)}<br>Diferencia ${signed(t.epa_diff_per_play)}`);
}

function renderFourth() {
  $("#fourth-bars").innerHTML = DATA.fourth_down.map((r) =>
    `<div class="bar-row">
      <span class="bar-name">4ª y ${r.yards_to_go}<span class="bar-team">${r.decisions} decisiones</span></span>
      <span class="bar-track"><span class="bar-fill" style="left:0;width:${100 * r.go_rate}%"></span></span>
      <span class="bar-val">${(100 * r.go_rate).toFixed(0)}% va</span></div>
     <p class="filter-note" style="margin:2px 0 10px">Convierte el ${(100 * r.conversion_rate).toFixed(0)}% ` +
    `de las veces que va (${r.converted}/${r.go}) · despeja ${r.punt} · gol de campo ${r.field_goal}</p>`).join("");
}

function renderAll() { renderBars(); renderScatter(); renderTable(); }

fetch("../data/nfl_qb_epa.json")
  .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .then((data) => {
    DATA = data;
    renderAll();
    renderTeams();
    renderFourth();
    $("#qb-min").addEventListener("input", renderAll);
    $("#qb-metric").addEventListener("change", renderBars);
    document.querySelectorAll("#qb-table th.sortable").forEach((th) =>
      th.addEventListener("click", () => {
        if (sortKey === th.dataset.key) sortDir *= -1;
        else { sortKey = th.dataset.key; sortDir = -1; }
        renderTable();
      }));
  })
  .catch((err) => {
    $("#qb-note").textContent =
      "No se pudieron cargar los datos (" + err.message + "). Sirve la carpeta docs/ con un servidor local.";
  });
