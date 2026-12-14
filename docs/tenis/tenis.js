"use strict";
/* Tenis ATP Elo + saque/resto. Datos: docs/data/atp_elo.json
   (Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0;
   generado por tennis/src/atp_elo_serve_return.py). */
const $ = (s) => document.querySelector(s);
let DATA = null;
let sortKey = "elo", sortDir = -1;

const SURF = {
  elo: { label: "general", matches: "matches" },
  elo_hard: { label: "dura", matches: "matches_hard" },
  elo_clay: { label: "arcilla", matches: "matches_clay" },
  elo_grass: { label: "hierba", matches: "matches_grass" },
};
const surface = () => document.querySelector('input[name="surface"]:checked').value;

function renderBars() {
  const key = surface();
  const rows = DATA.ranking.slice().sort((a, b) => b[key] - a[key]).slice(0, 15);
  const lo = Math.min(...rows.map((r) => r[key])) - 40;
  const hi = Math.max(...rows.map((r) => r[key]));
  $("#elo-note").textContent =
    `Elo ${SURF[key].label} · activos al corte ${DATA.meta.cutoff_tourney_date} · ` +
    `${DATA.meta.matches_used.toLocaleString("es")} partidos desde 2015.`;
  $("#elo-bars").innerHTML = rows.map((r) => {
    const width = ((r[key] - lo) / (hi - lo)) * 100;
    return `<div class="bar-row">
      <span class="bar-name">${r.name}<span class="bar-team">${r.ioc} · ${r[SURF[key].matches]} part.</span></span>
      <span class="bar-track"><span class="bar-fill" style="left:0;width:${width}%"></span></span>
      <span class="bar-val">${Math.round(r[key])}</span></div>`;
  }).join("");
  renderH2H();
}

function renderScatter() {
  const pts = DATA.serve_return;
  const svg = $("#sr-scatter"), tip = $("#sr-tooltip");
  const W = 1200, H = 640, L = 90, R = 40, T = 40, B = 70;
  const xs = pts.map((p) => p.serve_pct), ys = pts.map((p) => p.return_pct);
  const x0 = Math.floor(Math.min(...xs)) - 1, x1 = Math.ceil(Math.max(...xs)) + 1;
  const y0 = Math.floor(Math.min(...ys)) - 1, y1 = Math.ceil(Math.max(...ys)) + 1;
  const X = (v) => L + ((v - x0) / (x1 - x0)) * (W - L - R);
  const Y = (v) => H - B - ((v - y0) / (y1 - y0)) * (H - T - B);
  let html = `<rect width="${W}" height="${H}" fill="#ece4d0"/>`;
  for (let i = 0; i <= 4; i++) {
    const xv = x0 + (i / 4) * (x1 - x0), yv = y0 + (i / 4) * (y1 - y0);
    html += `<line x1="${X(xv)}" x2="${X(xv)}" y1="${T}" y2="${H - B}" stroke="#c9bfa4"/>
      <line x1="${L}" x2="${W - R}" y1="${Y(yv)}" y2="${Y(yv)}" stroke="#c9bfa4"/>
      <text x="${X(xv)}" y="${H - B + 28}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${xv.toFixed(0)}%</text>
      <text x="${L - 12}" y="${Y(yv) + 5}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="16" fill="#4a4335">${yv.toFixed(0)}%</text>`;
  }
  html += `<text x="${(L + W - R) / 2}" y="${H - 14}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">Puntos ganados con el saque %</text>
    <text x="26" y="${(T + H - B) / 2}" text-anchor="middle" transform="rotate(-90 26 ${(T + H - B) / 2})" font-family="IBM Plex Mono,monospace" font-size="17" fill="#1a1712">Puntos ganados restando %</text>`;
  pts.forEach((p, i) => {
    const top = p.name === "Jannik Sinner" || p.name === "Carlos Alcaraz";
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}" aria-label="${p.name}">
      <circle cx="${X(p.serve_pct)}" cy="${Y(p.return_pct)}" r="${top ? 11 : 7}"
        fill="${top ? "#c8102e" : "#20365e"}" fill-opacity="0.78" stroke="#1a1712" stroke-width="1.4"/>
      ${top ? `<text x="${X(p.serve_pct) + 15}" y="${Y(p.return_pct) + 5}" font-family="IBM Plex Mono,monospace" font-size="17" font-weight="700" fill="#1a1712">${p.name.split(" ").at(-1)}</text>` : ""}</g>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const p = pts[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${p.name}</strong> (${p.ioc})<br>Saque ${p.serve_pct}% · Resto ${p.return_pct}%<br>Elo ${Math.round(p.elo)} · ${p.recent_w}–${p.recent_l} (365d)`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(p.serve_pct) / W) * wrap.width + 14)) + "px";
      tip.style.top = Math.max(4, (Y(p.return_pct) / H) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function renderTable() {
  const rows = DATA.ranking.slice(0, 30)
    .sort((a, b) => sortDir * ((a[sortKey] ?? -1) - (b[sortKey] ?? -1)));
  $("#elo-table tbody").innerHTML = rows.map((r) => `<tr>
    <td class="player">${r.name}</td><td class="team-cell">${r.ioc}</td>
    <td class="num">${Math.round(r.elo)}</td><td class="num">${Math.round(r.elo_hard)}</td>
    <td class="num">${Math.round(r.elo_clay)}</td><td class="num">${Math.round(r.elo_grass)}</td>
    <td class="num">${r.serve_pct ?? "-"}</td><td class="num">${r.return_pct ?? "-"}</td>
    <td class="num">${r.recent_w}–${r.recent_l}</td></tr>`).join("");
}

function renderH2H() {
  const key = surface();
  const a = DATA.ranking.find((r) => r.player_id === $("#h2h-a").value);
  const b = DATA.ranking.find((r) => r.player_id === $("#h2h-b").value);
  if (!a || !b) return;
  const p = 1 / (1 + Math.pow(10, -(a[key] - b[key]) / 400));
  $("#h2h-out").textContent =
    `${a.name.split(" ").at(-1)} ${(100 * p).toFixed(1)}% · ${b.name.split(" ").at(-1)} ${(100 * (1 - p)).toFixed(1)}% (Elo ${SURF[key].label})`;
}

fetch("../data/atp_elo.json").then((r) => r.json()).then((d) => {
  DATA = d;
  const opts = DATA.ranking.slice(0, 40)
    .map((r) => `<option value="${r.player_id}">${r.name}</option>`).join("");
  $("#h2h-a").innerHTML = opts;
  $("#h2h-b").innerHTML = opts;
  $("#h2h-b").selectedIndex = 1;
  renderBars(); renderScatter(); renderTable();
  document.querySelectorAll('input[name="surface"]').forEach((el) =>
    el.addEventListener("change", renderBars));
  $("#h2h-a").addEventListener("change", renderH2H);
  $("#h2h-b").addEventListener("change", renderH2H);
  document.querySelectorAll("#elo-table th.sortable").forEach((th) =>
    th.addEventListener("click", () => {
      if (sortKey === th.dataset.key) sortDir *= -1;
      else { sortKey = th.dataset.key; sortDir = -1; }
      renderTable();
    }));
}).catch(() => { $("#elo-note").textContent = "No se pudieron cargar los datos."; });
