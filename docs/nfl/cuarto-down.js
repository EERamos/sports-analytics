"use strict";
/* Modelo 4º down NFL. Datos: docs/data/nfl_fourth_down.json
   (nflverse/nflfastR; generado por nfl/src/nfl_fourth_down.py). */
const $ = (s) => document.querySelector(s);
let DATA = null;
let sortKey = "avg_ep_left", sortDir = 1;
const COLORS = { go: "#c8102e", fg: "#20365e", punt: "#ece4d0" };
const LABELS = { go: "Ir por él", fg: "Gol de campo", punt: "Despeje" };
const signed = (n) => (n >= 0 ? "+" : "−") + Math.abs(n).toFixed(2);

function renderGrid() {
  const svg = $("#fourth-grid"), tip = $("#fourth-tooltip");
  const W = 1200, H = 760, L = 110, T = 56;
  const cw = (W - L - 30) / 10, ch = (H - T - 30) / DATA.grid.length;
  let html = `<rect width="${W}" height="${H}" fill="#ece4d0"/>`;
  for (let d = 1; d <= 10; d++) {
    html += `<text x="${L + (d - 0.5) * cw}" y="${T - 18}" text-anchor="middle"
      font-family="IBM Plex Mono,monospace" font-size="19" font-weight="700" fill="#1a1712">${d}</text>`;
  }
  html += `<text x="${L + 5 * cw}" y="24" text-anchor="middle" font-family="IBM Plex Mono,monospace"
    font-size="17" fill="#4a4335">YARDAS POR AVANZAR →</text>`;
  DATA.grid.forEach((row, ri) => {
    const y = T + ri * ch;
    html += `<text x="${L - 14}" y="${y + ch / 2 + 6}" text-anchor="end"
      font-family="IBM Plex Mono,monospace" font-size="18" fill="#1a1712">${row.yardline_100}</text>`;
    row.cells.forEach((cell, ci) => {
      html += `<g class="pt" tabindex="0" role="img" data-r="${ri}" data-c="${ci}"
        aria-label="A ${row.yardline_100} yardas, cuarta y ${cell.ydstogo}: ${LABELS[cell.best]}">
        <rect x="${L + ci * cw}" y="${y}" width="${cw}" height="${ch}"
          fill="${COLORS[cell.best]}" stroke="#1a1712" stroke-opacity="0.3"/></g>`;
    });
  });
  html += `<text x="30" y="${T + (H - T) / 2}" text-anchor="middle"
    transform="rotate(-90 30 ${T + (H - T) / 2})" font-family="IBM Plex Mono,monospace"
    font-size="17" fill="#4a4335">YARDAS HASTA LA END ZONE RIVAL</text>`;
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const row = DATA.grid[Number(g.dataset.r)];
    const cell = row.cells[Number(g.dataset.c)];
    const show = () => {
      tip.innerHTML = `<strong>4ª y ${cell.ydstogo} a ${row.yardline_100} yardas</strong><br>` +
        `Ir ${signed(cell.go)} EP · p(convertir) ${(100 * cell.p_conv).toFixed(0)}%<br>` +
        `Gol de campo ${signed(cell.fg)} EP · p(acierto) ${(100 * cell.p_fg).toFixed(0)}%<br>` +
        `Despeje ${signed(cell.punt)} EP<br><strong>Mejor: ${LABELS[cell.best]}</strong>`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 300, Math.max(4, ((L + cell.ydstogo * cw) / W) * wrap.width + 8)) + "px";
      tip.style.top = Math.max(4, ((T + Number(g.dataset.r) * ch) / H) * wrap.height) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function renderComponents() {
  const emp = DATA.components.conversion.empirical;
  $("#conv-bars").innerHTML = emp.map((e) => `<div class="bar-row">
    <span class="bar-name">4ª y ${e.ydstogo}<span class="bar-team">${e.converted}/${e.attempts} intentos</span></span>
    <span class="bar-track"><span class="bar-fill" style="left:0;width:${100 * e.rate}%"></span>
    <span class="bar-zero" style="left:${100 * e.model_p}%" title="modelo"></span></span>
    <span class="bar-val">${(100 * e.rate).toFixed(1)}%</span></div>`).join("");
  const fg = DATA.components.field_goal.empirical;
  const fgTxt = fg.filter((f) => [25, 40, 50, 55].includes(f.distance_band))
    .map((f) => `${f.distance_band}–${f.distance_band + 4} yd: ${(100 * f.rate).toFixed(1)}%`).join(" · ");
  $("#components-note").textContent =
    `Barra = conversión real; marca vertical = curva logística del modelo. Gol de campo real — ${fgTxt}.`;
}

function renderSeasons() {
  const by = DATA.behavior.by_season;
  $("#season-bars").innerHTML = Object.entries(by).map(([season, s]) => `<div class="bar-row">
    <span class="bar-name">${season}<span class="bar-team">${s.n.toLocaleString("es")} decisiones</span></span>
    <span class="bar-track"><span class="bar-fill" style="left:0;width:${100 * s.go_rate_when_model_go}%"></span></span>
    <span class="bar-val">${(100 * s.go_rate_when_model_go).toFixed(1)}%</span></div>`).join("") +
    `<p class="filter-note">% de veces que van cuando el modelo dice ir, por temporada (2026 en curso).</p>`;
}

function renderTeams() {
  const rows = DATA.teams_2024_2026.slice()
    .sort((a, b) => sortDir * (a[sortKey] - b[sortKey]));
  $("#fourth-teams tbody").innerHTML = rows.map((t) => `<tr>
    <td class="player">${t.team}</td><td class="num">${t.n}</td>
    <td class="num">${(100 * t.go_rate).toFixed(1)}%</td>
    <td class="num">${(100 * t.go_rate_when_model_go).toFixed(1)}%</td>
    <td class="num">${t.avg_ep_left.toFixed(3)}</td></tr>`).join("");
}

fetch("../data/nfl_fourth_down.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderGrid(); renderComponents(); renderSeasons(); renderTeams();
  document.querySelectorAll("#fourth-teams th.sortable").forEach((th) =>
    th.addEventListener("click", () => {
      if (sortKey === th.dataset.key) sortDir *= -1;
      else { sortKey = th.dataset.key; sortDir = 1; }
      renderTeams();
    }));
}).catch(() => { const n = document.querySelector(".filter-note"); if (n) n.textContent = "No se pudieron cargar los datos."; });
