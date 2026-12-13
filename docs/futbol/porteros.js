"use strict";
/* Porteros WC2022, PSxG propio. Datos: data/wc2022_goalkeepers.json */
const ES = {Mexico:"México",Spain:"España",Germany:"Alemania",England:"Inglaterra",
Netherlands:"Países Bajos",Brazil:"Brasil",Denmark:"Dinamarca",Uruguay:"Uruguay",
"Saudi Arabia":"Arabia Saudí",Tunisia:"Túnez","United States":"EE. UU.",Canada:"Canadá",
Croatia:"Croacia",Belgium:"Bélgica",Wales:"Gales","South Korea":"Corea del Sur",
France:"Francia",Switzerland:"Suiza",Morocco:"Marruecos",Cameroon:"Camerún",
Poland:"Polonia",Iran:"Irán",Japan:"Japón",Qatar:"Catar",Ecuador:"Ecuador",
Argentina:"Argentina",Portugal:"Portugal",Senegal:"Senegal",Ghana:"Ghana",
Australia:"Australia","Costa Rica":"Costa Rica"};
const es = (t) => ES[t] || t;
const SHORT = {"Dominik Livaković":"Livaković","Andries Noppert":"Noppert",
"Devis Rogers Epassy Mboka":"Epassy","Hugo Lloris":"Lloris","Shūichi Gonda":"Gonda",
"Wojciech Szczęsny":"Szczęsny","Matthew Charles Turner":"Turner",
"Vanja Milinković Savić":"Milinković Savić","Keylor Navas Gamboa":"Keylor Navas",
"Yassine Bounou":"Bounou","Damián Emiliano Martínez":"Dibu Martínez",
"Francisco Guillermo Ochoa Magaña":"Ochoa","Seyed Hossein Hosseini":"Hosseini",
"Daniel Ward":"Ward","Manuel Neuer":"Neuer","Thibaut Courtois":"Courtois",
"Alisson Ramsés Becker":"Alisson","Jordan Pickford":"Pickford","Yann Sommer":"Sommer",
"Mohammed Khalil Al Owais":"Al Owais","Diogo Meireles Costa":"Diogo Costa",
"Aymen Dahmen":"Dahmen","Edouard Mendy":"Mendy","Mathew Ryan":"Ryan"};
const short = (n) => SHORT[n] || n;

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
const FMT = {goals_prevented: (v) => (v >= 0 ? "+" : "") + v.toFixed(2),
             save_pct: (v) => (100 * v).toFixed(1) + "%",
             psxg_faced: (v) => v.toFixed(2)};
function renderBars() {
  const key = document.querySelector('input[name="gk-metric"]:checked').value;
  const min10 = document.querySelector("#gk-min").checked;
  let rows = DATA.keepers_by_goals_prevented.filter((r) => !min10 || r.on_target_faced >= 10);
  rows = rows.slice().sort((a, b) => b[key] - a[key]);
  bars("#gk-bars", rows, key, FMT[key],
       (r) => short(r.gk), (r) => `${es(r.team)} · ${r.on_target_faced} al arco`);
  document.querySelector("#gk-note").textContent = {
    goals_prevented: "Goles evitados = PSxG enfrentado − goles encajados, sin penales ni tanda. Livaković +2.36; Dibu Martínez −1.24 (sus penales no cuentan aquí).",
    save_pct: "% de paradas sin ajustar por dificultad: Dahmen 90.0% enfrentó solo 1.52 PSxG; Keylor Navas 52.4% enfrentó 10.38.",
    psxg_faced: "PSxG enfrentado: a quién le tiraron más difícil. Keylor Navas 10.38 en 3 partidos; Argentina permitió 1.57 tiros al arco por partido.",
  }[key];
}
function renderScatter() {
  scatter("#gk-scatter", "#gk-tooltip", DATA.shots,
    (r) => r.abs_y_center, (r) => r.end_z, {
      xLabel: "distancia lateral al centro (unidades StatsBomb) →",
      yLabel: "altura proyectada (z)",
      fill: (r) => r.goal ? "#c8102e" : "#20365e",
      radius: () => 6,
      label: (r) => `${r.goal ? "Gol" : "Parada"} contra ${short(r.gk)}: PSxG ${r.psxg}`,
      tip: (r) => `<strong>${r.goal ? "Gol" : "Parada"}</strong> · portero ${short(r.gk)} (${es(r.team)})<br>xG ${r.xg} · PSxG ${r.psxg}<br>|y−centro| ${r.abs_y_center} · z ${r.end_z}`,
    });
}
function renderTable(rows) {
  document.querySelector("#gk-table tbody").innerHTML = rows.map((r) => `<tr>
    <td class="player">${short(r.gk)}</td><td class="team-cell">${es(r.team)}</td>
    <td class="num">${r.on_target_faced}</td><td class="num">${r.goals_conceded}</td>
    <td class="num">${(100 * r.save_pct).toFixed(1)}%</td>
    <td class="num">${r.xg_faced.toFixed(2)}</td><td class="num">${r.psxg_faced.toFixed(2)}</td>
    <td class="num">${r.goals_prevented >= 0 ? "+" : ""}${r.goals_prevented.toFixed(2)}</td></tr>`).join("");
}
fetch("../data/wc2022_goalkeepers.json").then((r) => r.json()).then((d) => {
  DATA = d; renderBars(); renderScatter();
  sortable("#gk-table", d.keepers_by_goals_prevented, renderTable, "goals_prevented", -1);
  document.querySelectorAll('input[name="gk-metric"]').forEach((el) =>
    el.addEventListener("change", renderBars));
  document.querySelector("#gk-min").addEventListener("change", renderBars);
}).catch(() => { document.querySelector("#gk-note").textContent = "No se pudieron cargar los datos."; });
