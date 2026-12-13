"use strict";
const D = window.ELO_DATA;
const pct = v => (100 * v).toFixed(1) + "%";
function bars(el, rows, key) {
  const hi = Math.max(...rows.map(r => r[key])) || 1;
  document.querySelector(el).innerHTML = rows.map(r =>
    `<div class="bar-row"><span class="bar-name">${r.name}<span class="bar-team">Elo ${r.elo} · grupo ${r.group}</span></span>` +
    `<span class="bar-track"><span class="bar-fill" style="left:0;width:${(100 * r[key] / hi).toFixed(1)}%"></span></span>` +
    `<span class="bar-val">${pct(r[key])}</span></div>`).join("");
}
function renderBars() {
  const v = document.querySelector('input[name="elo-view"]:checked').value;
  const rows = D.teams.slice().sort((a, b) => b[v] - a[v]).slice(0, 16);
  bars("#elo-bars", rows, v);
  document.querySelector("#elo-view-note").textContent =
    {champion: "Probabilidad de ser campeón en 10.000 torneos simulados. La favorita gana poco más de 1 de cada 4: así de abierto es un Mundial.",
     final: "Probabilidad de llegar a la final (quedan 2 de 48).",
     sf: "Probabilidad de llegar a semifinales (quedan 4 de 48)."}[v];
}
let sortKey = "champion", sortDir = -1;
function renderTable() {
  const rows = D.teams.slice().sort((a, b) => sortDir * ((a[sortKey] ?? -1) - (b[sortKey] ?? -1)));
  document.querySelector("#elo-table tbody").innerHTML = rows.map(r =>
    `<tr><td class="player">${r.name}</td><td>${r.group}</td><td class="num">${r.elo}</td>` +
    `<td class="num">${pct(r.sf)}</td><td class="num">${pct(r.final)}</td><td class="num"><strong>${pct(r.champion)}</strong></td></tr>`).join("");
}
document.querySelectorAll("#elo-table th.sortable").forEach(th =>
  th.addEventListener("click", () => {
    if (sortKey === th.dataset.key) sortDir *= -1;
    else { sortKey = th.dataset.key; sortDir = -1; }
    renderTable();
  }));
document.querySelectorAll('input[name="elo-view"]').forEach(el =>
  el.addEventListener("change", renderBars));
const eloHi = Math.max(...D.top.map(r => r.elo)), eloLo = Math.min(...D.top.map(r => r.elo));
document.querySelector("#elo-top").innerHTML = D.top.map(r =>
  `<div class="bar-row"><span class="bar-name">${r.name}<span class="bar-team">${r.played.toLocaleString("es")} partidos en el cálculo</span></span>` +
  `<span class="bar-track"><span class="bar-fill" style="left:0;width:${(100 * (r.elo - eloLo + 60) / (eloHi - eloLo + 60)).toFixed(1)}%"></span></span>` +
  `<span class="bar-val">${r.elo}</span></div>`).join("");
renderBars(); renderTable();
