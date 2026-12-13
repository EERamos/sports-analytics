"use strict";
/* Red de pases + progresión. Datos: docs/data/wc2022_pass_network.json
   (StatsBomb open data; generado por football/src/wc2022_pass_network.py).
   La agregación de la red se hace aquí desde la lista pase a pase. */
const COLORS = { Argentina: "#3d7ea6", France: "#20365e" };
const LABELS = { Argentina: "Argentina", France: "Francia" };
const $ = (s) => document.querySelector(s);
let DATA = null;

function pitchSVG(team) {
  const L = "#1a1712";
  const box = (x, y, w, h) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="${L}" stroke-width="2"/>`;
  return `
    <rect x="0" y="0" width="1200" height="800" fill="#ece4d0"/>
    ${box(10, 10, 1180, 780)}
    <line x1="600" y1="10" x2="600" y2="790" stroke="${L}" stroke-width="2"/>
    <circle cx="600" cy="400" r="91.5" fill="none" stroke="${L}" stroke-width="2"/>
    <circle cx="600" cy="400" r="4" fill="${L}"/>
    ${box(10, 159, 165, 482)}${box(1025, 159, 165, 482)}
    ${box(10, 290, 55, 220)}${box(1135, 290, 55, 220)}
    <text x="1170" y="52" text-anchor="end" font-family="IBM Plex Mono,monospace"
      font-size="24" fill="${COLORS[team]}" font-weight="700">${LABELS[team].toUpperCase()} →</text>`;
}

function aggregate(team, period) {
  const passes = DATA.final.passes.filter((p) => p.team === team &&
    (period === "all" || (period === "et" ? p.period >= 3 : p.period === Number(period))));
  const nodes = new Map(), pairs = new Map();
  const node = (name, display) => {
    if (!nodes.has(name)) nodes.set(name, { player: name, display, sx: 0, sy: 0, n: 0, made: 0, received: 0 });
    return nodes.get(name);
  };
  for (const p of passes) {
    const a = node(p.player, p.display), b = node(p.recipient, p.recipient_display);
    a.sx += p.x; a.sy += p.y; a.n += 1; a.made += 1;
    b.sx += p.end_x; b.sy += p.end_y; b.n += 1; b.received += 1;
    const key = p.player + "→" + p.recipient;
    pairs.set(key, (pairs.get(key) || 0) + 1);
  }
  for (const n of nodes.values()) { n.avg_x = n.sx / n.n; n.avg_y = n.sy / n.n; }
  return { passes, nodes, pairs };
}

function renderNetwork() {
  const team = document.querySelector('input[name="net-team"]:checked').value;
  const period = $("#net-period").value;
  const minEdge = Number($("#net-min-edge").value);
  $("#net-min-edge-val").textContent = minEdge;
  const { passes, nodes, pairs } = aggregate(team, period);
  const periodLabel = { all: "todo el partido", 1: "primer tiempo", 2: "segundo tiempo", et: "prórroga" }[period];
  $("#net-note").textContent =
    `${LABELS[team]}, ${periodLabel}: ${passes.length} pases completados · ` +
    `${passes.filter((p) => p.progressive).length} progresivos · ` +
    `enlaces de ${minEdge}+ pases. Ataca hacia la derecha.`;

  const X = (x) => x * 10, Y = (y) => (80 - y) * 10;
  const maxMade = Math.max(1, ...[...nodes.values()].map((n) => n.made));
  let html = pitchSVG(team);
  // Enlaces primero (debajo de los nodos), de menor a mayor grosor.
  const edges = [...pairs.entries()]
    .map(([key, c]) => { const [a, b] = key.split("→"); return { a, b, c }; })
    .filter((e) => e.c >= minEdge && nodes.has(e.a) && nodes.has(e.b))
    .sort((e1, e2) => e1.c - e2.c);
  for (const e of edges) {
    const a = nodes.get(e.a), b = nodes.get(e.b);
    html += `<line x1="${X(a.avg_x)}" y1="${Y(a.avg_y)}" x2="${X(b.avg_x)}" y2="${Y(b.avg_y)}"
      stroke="${COLORS[team]}" stroke-width="${1 + e.c * 0.55}" stroke-opacity="0.38"/>`;
  }
  const shown = [...nodes.values()].filter((n) => n.made + n.received >= 5)
    .sort((a, b) => a.made - b.made);
  shown.forEach((n, i) => {
    const r = 12 + 30 * Math.sqrt(n.made / maxMade);
    html += `<g class="node" tabindex="0" role="img" data-i="${i}"
      aria-label="${n.display}: ${n.made} pases dados, ${n.received} recibidos">
      <circle cx="${X(n.avg_x)}" cy="${Y(n.avg_y)}" r="${r}" fill="${COLORS[team]}"
        fill-opacity="0.82" stroke="#1a1712" stroke-width="1.6"/>
      <text x="${X(n.avg_x)}" y="${Y(n.avg_y) - r - 7}" text-anchor="middle"
        font-family="IBM Plex Mono,monospace" font-size="19" font-weight="700"
        fill="#1a1712">${n.display}</text></g>`;
  });
  const svg = $("#network");
  svg.innerHTML = html;
  const tip = $("#net-tooltip");
  svg.querySelectorAll(".node").forEach((g) => {
    const n = shown[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${n.display}</strong> · ${LABELS[team]}<br>` +
        `Pases dados ${n.made} · recibidos ${n.received}<br>` +
        `Posición media x ${n.avg_x.toFixed(0)} · y ${n.avg_y.toFixed(0)} (cancha 120×80)`;
      const wrap = svg.parentElement.getBoundingClientRect();
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(n.avg_x) / 1200) * wrap.width + 14)) + "px";
      tip.style.top = Math.max(4, (Y(n.avg_y) / 800) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function renderProgression() {
  const rows = DATA.tournament.players.slice(0, 12);
  $("#progression-table tbody").innerHTML = rows.map((p) =>
    `<tr><td class="player">${p.display}</td>
     <td class="team-cell" style="color:${COLORS[p.team]}">${LABELS[p.team]}</td>
     <td class="num">${p.matches}</td><td class="num">${p.progressive_passes}</td>
     <td class="num">${p.progressive_carries}</td><td class="num">${p.progressive_actions}</td>
     <td class="num">${p.final_third_entries_pass}</td></tr>`).join("");
}

fetch("../data/wc2022_pass_network.json")
  .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .then((data) => {
    DATA = data;
    renderNetwork();
    renderProgression();
    document.querySelectorAll('input[name="net-team"], #net-period, #net-min-edge')
      .forEach((el) => el.addEventListener("change", renderNetwork));
    $("#net-min-edge").addEventListener("input", renderNetwork);
  })
  .catch((err) => {
    $("#net-note").textContent =
      "No se pudieron cargar los datos (" + err.message + "). Sirve la carpeta docs/ con un servidor local.";
  });
