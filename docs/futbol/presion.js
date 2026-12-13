"use strict";
/* Presión y definición WC2022. Datos: data/wc2022_pressing.json
   (StatsBomb open data; football/src/wc2022_pressing_finishing.py). */
const $ = (s) => document.querySelector(s);
let DATA = null, sortKey = "ppda", sortDir = 1;
const ES = {Mexico:"México",Spain:"España",Ecuador:"Ecuador",Serbia:"Serbia",Germany:"Alemania",
England:"Inglaterra",Netherlands:"Países Bajos",Brazil:"Brasil",Denmark:"Dinamarca",Ghana:"Ghana",
Uruguay:"Uruguay",Portugal:"Portugal","Saudi Arabia":"Arabia Saudí",Tunisia:"Túnez",Argentina:"Argentina",
"United States":"EE. UU.",Canada:"Canadá",Croatia:"Croacia",Belgium:"Bélgica",Wales:"Gales",
"South Korea":"Corea del Sur",Australia:"Australia",France:"Francia",Switzerland:"Suiza",
Morocco:"Marruecos",Cameroon:"Camerún",Poland:"Polonia",Iran:"Irán",Japan:"Japón",
Senegal:"Senegal",Qatar:"Catar","Costa Rica":"Costa Rica"};
const es = (t) => ES[t] || t;
const SHORT = {"Kylian Mbappé Lottin":"Mbappé","Julián Álvarez":"Julián Álvarez"};

function bars(el, rows, key, fmt, invert) {
  const vals = rows.map((r) => r[key]);
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals), span = hi - lo || 1;
  $(el).innerHTML = rows.map((r) => {
    const v = r[key];
    const left = ((Math.min(0, v) - lo) / span) * 100;
    const width = (Math.abs(v) / span) * 100;
    const neg = invert ? v > 0 : v < 0;
    return `<div class="bar-row"><span class="bar-name">${es(r.team)}<span class="bar-team">${r.matches} part.</span></span>
      <span class="bar-track"><span class="bar-fill${neg ? " neg" : ""}" style="left:${left}%;width:${width}%"></span>
      ${lo < 0 ? `<span class="bar-zero" style="left:${((0 - lo) / span) * 100}%"></span>` : ""}</span>
      <span class="bar-val">${fmt(v)}</span></div>`;
  }).join("");
}
function renderPress() {
  const key = document.querySelector('input[name="press-metric"]:checked').value;
  const rows = DATA.teams_by_ppda.slice().sort((a, b) =>
    key === "ppda" ? a.ppda - b.ppda : b[key] - a[key]);
  bars("#press-bars", rows, key, (v) => v.toFixed(2), false);
  const notes = {
    ppda: "PPDA: pases rivales en su 60% defensivo por acción defensiva. Menor = más presión. México 8.79; Costa Rica 24.30.",
    pressures_per_match: "Eventos Pressure de StatsBomb por partido. Marruecos 155.0 y Japón 173.0 aprietan mucho, pero lejos del área rival.",
    high_recoveries_per_match: "Recuperaciones en el último tercio por partido (incluye segundas jugadas).",
  };
  $("#press-note").textContent = notes[key];
}
function renderScatter() {
  const svg = $("#press-scatter"), tip = $("#press-tooltip");
  const W = 1200, H = 620, m = {l: 90, r: 40, t: 40, b: 80};
  const xs = DATA.teams_by_ppda.map((r) => r.ppda), ys = DATA.teams_by_ppda.map((r) => r.xg_diff_per_match);
  const x0 = Math.min(...xs) - 1, x1 = Math.max(...xs) + 1;
  const y0 = Math.min(...ys) - 0.3, y1 = Math.max(...ys) + 0.3;
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(0)}" y2="${Y(0)}" stroke="#1a1712" stroke-width="1.5"/>
    <text x="${W - m.r}" y="${H - 24}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">PPDA → (menos presión)</text>
    <text x="26" y="${m.t}" font-family="IBM Plex Mono,monospace" font-size="17">xG dif./partido</text>`;
  DATA.teams_by_ppda.forEach((r, i) => {
    html += `<g class="pt" tabindex="0" role="img" data-i="${i}"
      aria-label="${es(r.team)}: PPDA ${r.ppda}, diferencia de xG ${r.xg_diff_per_match} por partido">
      <circle cx="${X(r.ppda)}" cy="${Y(r.xg_diff_per_match)}" r="${7 + r.matches}"
        fill="${r.xg_diff_per_match >= 0 ? "#c8102e" : "#20365e"}" fill-opacity="0.82" stroke="#1a1712"/>
      <text x="${X(r.ppda) + 14}" y="${Y(r.xg_diff_per_match) + 5}" font-size="16.5"
        font-family="Newsreader,serif">${es(r.team)}</text></g>`;
  });
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = DATA.teams_by_ppda[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${es(r.team)}</strong> · ${r.matches} partidos<br>PPDA ${r.ppda} · presiones/part. ${r.pressures_per_match}` +
        `<br>rec. altas ${r.high_recoveries} (${r.high_recoveries_goal} con gol)` +
        `<br>xG dif./part. ${r.xg_diff_per_match} · goles−xG ${r.goals_minus_xg}`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(r.ppda) / W) * wrap.width + 10)) + "px";
      tip.style.top = Math.max(4, (Y(r.xg_diff_per_match) / H) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show); g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}
function renderFin() {
  bars("#fin-bars", DATA.teams_by_finishing, "goals_minus_xg",
       (v) => (v >= 0 ? "+" : "") + v.toFixed(2), false);
}
function renderTable() {
  const rows = DATA.teams_by_ppda.slice().sort((a, b) => sortDir * (a[sortKey] - b[sortKey]));
  $("#press-table tbody").innerHTML = rows.map((r) => `<tr>
    <td class="player">${es(r.team)}</td><td class="num">${r.matches}</td>
    <td class="num">${r.ppda.toFixed(2)}</td><td class="num">${r.pressures_per_match}</td>
    <td class="num">${r.high_recoveries}</td><td class="num">${r.goals_nonpen}</td>
    <td class="num">${r.xg_nonpen.toFixed(2)}</td>
    <td class="num">${r.goals_minus_xg >= 0 ? "+" : ""}${r.goals_minus_xg.toFixed(2)}</td>
    <td class="num">${r.finishing_z >= 0 ? "+" : ""}${r.finishing_z.toFixed(2)}</td></tr>`).join("");
}
function renderPlayers() {
  $("#fin-players tbody").innerHTML = DATA.players_finishing.slice(0, 15).map((r) => `<tr>
    <td class="player">${SHORT[r.player] || r.player}</td><td class="team-cell">${es(r.team)}</td>
    <td class="num">${r.shots}</td><td class="num">${r.goals}</td>
    <td class="num">${r.xg.toFixed(2)}</td>
    <td class="num">${r.goals_minus_xg >= 0 ? "+" : ""}${r.goals_minus_xg.toFixed(2)}</td>
    <td class="num">${r.z >= 0 ? "+" : ""}${r.z.toFixed(2)}</td></tr>`).join("");
}
fetch("../data/wc2022_pressing.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderPress(); renderScatter(); renderFin(); renderTable(); renderPlayers();
  document.querySelectorAll('input[name="press-metric"]').forEach((el) =>
    el.addEventListener("change", renderPress));
  document.querySelectorAll("#press-table th.sortable").forEach((th) =>
    th.addEventListener("click", () => {
      if (sortKey === th.dataset.key) sortDir *= -1;
      else { sortKey = th.dataset.key; sortDir = th.dataset.key === "ppda" ? 1 : -1; }
      renderTable();
    }));
}).catch(() => { $("#press-note").textContent = "No se pudieron cargar los datos."; });
