"use strict";
/* xT Mundial 2022. Datos: docs/data/wc2022_xt.json
   (StatsBomb open data; generado por football/src/wc2022_xt.py). */
const $ = (s) => document.querySelector(s);
let DATA = null;
let sortKey = "xt_positive_per_match", sortDir = -1;

function color(v, max) {
  // papel -> acento, escala raíz para que el campo propio no sea todo blanco
  const t = Math.min(1, Math.sqrt(v / max));
  const from = [236, 228, 208], to = [200, 16, 46];
  const c = from.map((f, i) => Math.round(f + (to[i] - f) * t));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

function renderGrid() {
  const svg = $("#xt-grid"), tip = $("#xt-tooltip");
  const W = 1200, H = 800, cw = W / 16, ch = H / 12;
  const max = Math.max(...DATA.grid_xt.flat());
  let html = "";
  DATA.grid_xt.forEach((row, r) => {
    row.forEach((v, c) => {
      html += `<g class="pt" tabindex="0" role="img" data-r="${r}" data-c="${c}"
        aria-label="Celda columna ${c + 1} fila ${r + 1}, xT ${v}">
        <rect x="${c * cw}" y="${r * ch}" width="${cw}" height="${ch}"
          fill="${color(v, max)}" stroke="#1a1712" stroke-opacity="0.25"/>
        ${v >= 0.05 ? `<text x="${c * cw + cw / 2}" y="${r * ch + ch / 2 + 6}" text-anchor="middle"
          font-family="IBM Plex Mono,monospace" font-size="19" font-weight="700"
          fill="${v > 0.16 ? "#f4efe3" : "#1a1712"}">${v.toFixed(2)}</text>` : ""}
      </g>`;
    });
  });
  // líneas de cancha mínimas: borde, medio campo, áreas
  html += `<rect x="2" y="2" width="${W - 4}" height="${H - 4}" fill="none" stroke="#1a1712" stroke-width="3"/>
    <line x1="${W / 2}" x2="${W / 2}" y1="0" y2="${H}" stroke="#1a1712" stroke-width="2" opacity="0.55"/>
    <rect x="0" y="${H * 0.21}" width="${W * 0.15}" height="${H * 0.58}" fill="none" stroke="#1a1712" stroke-width="2" opacity="0.55"/>
    <rect x="${W * 0.85}" y="${H * 0.21}" width="${W * 0.15}" height="${H * 0.58}" fill="none" stroke="#1a1712" stroke-width="2" opacity="0.55"/>`;
  svg.innerHTML = html;
  svg.querySelectorAll(".pt").forEach((g) => {
    const r = Number(g.dataset.r), c = Number(g.dataset.c);
    const cell = DATA.grid_counts[r][c];
    const show = () => {
      tip.innerHTML = `<strong>xT ${DATA.grid_xt[r][c].toFixed(3)}</strong> · columna ${c + 1}/16<br>` +
        `${cell.actions.toLocaleString("es")} acciones · ${cell.shots} tiros, ${cell.goals} goles<br>` +
        `p(tiro) ${(100 * cell.p_shot).toFixed(1)}% · p(gol|tiro) ${(100 * cell.p_goal).toFixed(1)}%`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, ((c + 1) / 16) * wrap.width + 8)) + "px";
      tip.style.top = Math.max(4, (r / 12) * wrap.height) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

const SHORT = {
  "Lionel Andrés Messi Cuccittini": "Messi",
  "Kylian Mbappé Lottin": "Mbappé",
  "Raphael Dias Belloli": "Raphinha",
  "Vinícius José Paixão de Oliveira Júnior": "Vinícius Júnior",
  "Bruno Miguel Borges Fernandes": "Bruno Fernandes",
};

function renderPlayers() {
  const key = document.querySelector('input[name="xt-metric"]:checked').value;
  const rows = DATA.players.slice().sort((a, b) => b[key] - a[key]).slice(0, 15);
  const lo = Math.min(0, ...rows.map((r) => r[key]));
  const hi = Math.max(...rows.map((r) => r[key]));
  const span = hi - lo || 1;
  $("#xt-players").innerHTML = rows.map((r) => {
    const v = r[key];
    const left = ((Math.min(0, v) - lo) / span) * 100;
    const width = (Math.abs(v) / span) * 100;
    return `<div class="bar-row">
      <span class="bar-name">${SHORT[r.player] || r.player}<span class="bar-team">${r.team} · ${r.moves} mov.</span></span>
      <span class="bar-track"><span class="bar-fill" style="left:${left}%;width:${width}%"></span></span>
      <span class="bar-val">${v.toFixed(2)}</span></div>`;
  }).join("");
}

function renderTeams() {
  const rows = DATA.teams.slice().sort((a, b) => sortDir * (a[sortKey] - b[sortKey]));
  $("#xt-teams tbody").innerHTML = rows.map((t) => `<tr>
    <td class="player">${t.team}</td><td class="num">${t.matches}</td>
    <td class="num">${t.xt_positive_per_match.toFixed(2)}</td>
    <td class="num">${t.xt_net_per_match.toFixed(2)}</td>
    <td class="num">${t.moves.toLocaleString("es")}</td></tr>`).join("");
}

fetch("../data/wc2022_xt.json").then((r) => r.json()).then((d) => {
  DATA = d;
  renderGrid(); renderPlayers(); renderTeams();
  document.querySelectorAll('input[name="xt-metric"]').forEach((el) =>
    el.addEventListener("change", renderPlayers));
  document.querySelectorAll("#xt-teams th.sortable").forEach((th) =>
    th.addEventListener("click", () => {
      if (sortKey === th.dataset.key) sortDir *= -1;
      else { sortKey = th.dataset.key; sortDir = -1; }
      renderTeams();
    }));
}).catch(() => { const n = document.querySelector(".filter-note"); if (n) n.textContent = "No se pudieron cargar los datos."; });
