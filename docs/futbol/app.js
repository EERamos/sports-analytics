"use strict";
/* Mapa de tiros + carrera de xG. Datos: docs/data/wc2022_final.json
   (StatsBomb open data; generado por football/src/wc2022_final_xg.py). */
const ARG = "Argentina", FRA = "France";
const COLORS = { [ARG]: "#3d7ea6", [FRA]: "#20365e" };
const LABELS = { [ARG]: "Argentina", [FRA]: "Francia" };
const OUTCOMES = { Goal: "Gol", Saved: "Atajado", Blocked: "Bloqueado",
  "Off T": "Fuera", Wayward: "Muy desviado", Post: "Al poste", "Saved to Post": "Atajado al poste" };
const TYPES = { "Open Play": "Juego abierto", Penalty: "Penal", "Free Kick": "Tiro libre",
  Corner: "Córner", "Kick Off": "Saque inicial" };
const $ = (s) => document.querySelector(s);
const fmt = (n, d = 2) => n.toFixed(d);
let DATA = null;

function shortName(name) {
  const parts = name.split(" ");
  return parts.length > 2 ? parts.slice(0, 2).join(" ") + " " + parts[parts.length - 1] : name;
}
function filters() {
  return {
    team: document.querySelector('input[name="team"]:checked').value,
    goalsOnly: $("#goals-only").checked,
    penalties: $("#penalties").checked,
  };
}
function visibleShots() {
  const f = filters();
  return DATA.shots.filter((s) =>
    (f.team === "all" || s.team === f.team) &&
    (!f.goalsOnly || s.goal) &&
    (f.penalties || !s.penalty));
}

/* ---------- Totales ---------- */
function renderTotals() {
  const shots = visibleShots();
  for (const [team, key] of [[ARG, "arg"], [FRA, "fra"]]) {
    const t = shots.filter((s) => s.team === team);
    const xg = t.reduce((a, s) => a + s.xg, 0);
    const op = t.filter((s) => !s.penalty).reduce((a, s) => a + s.xg, 0);
    $("#goals-" + key).textContent = t.filter((s) => s.goal).length;
    $("#xg-" + key).textContent = fmt(xg);
    $("#shots-" + key).textContent = t.length;
    $("#opxg-" + key).textContent = fmt(op);
  }
  const f = filters();
  const parts = [];
  if (f.team !== "all") parts.push("solo " + LABELS[f.team]);
  if (f.goalsOnly) parts.push("solo goles");
  if (!f.penalties) parts.push("sin penales");
  $("#filter-note").textContent = parts.length
    ? "Filtro activo: " + parts.join(" · ") + " — los totales de arriba reflejan el filtro."
    : "Totales del partido completo (periodos 1–4; la tanda va aparte).";
}

/* ---------- Mapa de tiros (SVG, cancha 120×80 escalada ×10) ---------- */
function pitchSVG() {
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
    <circle cx="120" cy="400" r="4" fill="${L}"/><circle cx="1080" cy="400" r="4" fill="${L}"/>
    <path d="M175 330 A91.5 91.5 0 0 1 175 470" fill="none" stroke="${L}" stroke-width="2"/>
    <path d="M1025 330 A91.5 91.5 0 0 0 1025 470" fill="none" stroke="${L}" stroke-width="2"/>
    <text x="30" y="52" font-family="IBM Plex Mono,monospace" font-size="24" fill="#20365e" font-weight="700">FRANCIA →</text>
    <text x="1170" y="52" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="24" fill="#3d7ea6" font-weight="700">← ARGENTINA</text>`;
}
function shotXY(s) {
  /* StatsBomb: ambos atacan hacia x=120. Francia se espeja a la mitad izquierda. */
  const x = s.team === ARG ? s.x * 10 : (120 - s.x) * 10;
  return [x, (80 - s.y) * 10];
}
function renderMap() {
  const svg = $("#pitch");
  const shots = visibleShots().slice().sort((a, b) => b.xg - a.xg);
  let html = pitchSVG();
  shots.forEach((s, i) => {
    const [cx, cy] = shotXY(s);
    const r = 7 + 34 * Math.sqrt(s.xg);
    html += `<g class="shot" tabindex="0" role="img" data-i="${i}"
      aria-label="${shortName(s.player)}, minuto ${s.minute}, xG ${fmt(s.xg)}, ${OUTCOMES[s.outcome] || s.outcome}">
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="${COLORS[s.team]}"
        fill-opacity="${s.goal ? 0.92 : 0.45}"
        stroke="${s.goal ? "#c8102e" : "#1a1712"}" stroke-width="${s.goal ? 4 : 1.4}"/></g>`;
  });
  svg.innerHTML = html;
  const tip = $("#tooltip");
  svg.querySelectorAll(".shot").forEach((g) => {
    const s = shots[Number(g.dataset.i)];
    const show = () => {
      tip.innerHTML = `<strong>${shortName(s.player)}</strong> · ${LABELS[s.team]}<br>` +
        `Min ${s.minute}′ · xG ${fmt(s.xg, 3)} · ${OUTCOMES[s.outcome] || s.outcome}<br>` +
        `${TYPES[s.shot_type] || s.shot_type} · ${s.body_part === "Head" ? "Cabeza" : s.body_part}`;
      const wrap = svg.parentElement.getBoundingClientRect();
      const [cx, cy] = shotXY(s);
      tip.hidden = false;
      tip.style.left = Math.min(wrap.width - 290, Math.max(4, (cx / 1200) * wrap.width + 14)) + "px";
      tip.style.top = Math.max(4, (cy / 800) * wrap.height - 10) + "px";
    };
    g.addEventListener("mouseenter", show);
    g.addEventListener("focus", show);
    g.addEventListener("click", show);
    g.addEventListener("mouseleave", () => { tip.hidden = true; });
    g.addEventListener("blur", () => { tip.hidden = true; });
  });
}

/* ---------- Carrera de xG acumulado ---------- */
function renderRace() {
  const svg = $("#race");
  const W = 1200, H = 460, L = 70, R = 30, T = 34, B = 52;
  const shots = visibleShots().slice().sort((a, b) => a.minute - b.minute || a.second - b.second);
  const maxMin = 125;
  const totals = { [ARG]: 0, [FRA]: 0 };
  shots.forEach((s) => { totals[s.team] += s.xg; });
  const maxY = Math.max(0.5, totals[ARG], totals[FRA]) * 1.12;
  const X = (m) => L + (m / maxMin) * (W - L - R);
  const Y = (v) => H - B - (v / maxY) * (H - T - B);
  let html = `<rect width="${W}" height="${H}" fill="#ece4d0"/>`;
  for (let v = 0; v <= maxY; v += 0.5) {
    html += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="#c9bfa4" stroke-width="1"/>
      <text x="${L - 10}" y="${Y(v) + 5}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17" fill="#4a4335">${fmt(v, 1)}</text>`;
  }
  for (const m of [0, 15, 30, 45, 60, 75, 90, 105, 120]) {
    html += `<text x="${X(m)}" y="${H - 18}" text-anchor="middle" font-family="IBM Plex Mono,monospace" font-size="17" fill="#4a4335">${m}′</text>`;
  }
  for (const [m, lab] of [[45, "descanso"], [90, "90′"], [105, "prórroga"]]) {
    html += `<line x1="${X(m)}" x2="${X(m)}" y1="${T}" y2="${H - B}" stroke="#1a1712" stroke-width="1" stroke-dasharray="4 5" opacity="0.45"/>
      <text x="${X(m) + 6}" y="${T + 4}" font-family="IBM Plex Mono,monospace" font-size="15" fill="#4a4335">${lab}</text>`;
  }
  const series = {};
  for (const team of [ARG, FRA]) {
    let cum = 0; const pts = [[0, 0]];
    shots.filter((s) => s.team === team).forEach((s) => {
      pts.push([s.minute, cum]); cum += s.xg; pts.push([s.minute, cum]);
      if (s.goal) pts.goalMarks = (pts.goalMarks || []).concat([[s.minute, cum, s]]);
    });
    pts.push([maxMin, cum]);
    series[team] = pts;
    const d = pts.map((p, i) => (i ? "L" : "M") + X(p[0]).toFixed(1) + " " + Y(p[1]).toFixed(1)).join(" ");
    html += `<path d="${d}" fill="none" stroke="${COLORS[team]}" stroke-width="4"/>`;
    (pts.goalMarks || []).forEach(([m, v]) => {
      html += `<circle cx="${X(m)}" cy="${Y(v)}" r="8" fill="${COLORS[team]}" stroke="#c8102e" stroke-width="3.5"/>`;
    });
    html += `<text x="${X(maxMin) - 6}" y="${Y(cum) - 12}" text-anchor="end"
      font-family="IBM Plex Mono,monospace" font-weight="700" font-size="21" fill="${COLORS[team]}">
      ${LABELS[team].toUpperCase()} ${fmt(cum)}</text>`;
  }
  html += `<line id="race-cursor" y1="${T}" y2="${H - B}" stroke="#c8102e" stroke-width="2" hidden/>
    <rect id="race-overlay" x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="transparent"/>`;
  svg.innerHTML = html;

  const tip = $("#race-tooltip"), cursor = svg.querySelector("#race-cursor");
  const cumAt = (team, minute) =>
    shots.filter((s) => s.team === team && s.minute <= minute).reduce((a, s) => a + s.xg, 0);
  const move = (evt) => {
    const rect = svg.getBoundingClientRect();
    const px = ((evt.clientX - rect.left) / rect.width) * W;
    const minute = Math.max(0, Math.min(maxMin, Math.round(((px - L) / (W - L - R)) * maxMin)));
    cursor.removeAttribute("hidden");
    cursor.setAttribute("x1", X(minute)); cursor.setAttribute("x2", X(minute));
    tip.hidden = false;
    tip.innerHTML = `<strong>Min ${minute}′</strong><br>Argentina xG ${fmt(cumAt(ARG, minute))}` +
      `<br>Francia xG ${fmt(cumAt(FRA, minute))}`;
    tip.style.left = Math.min(rect.width - 200, Math.max(4, (X(minute) / W) * rect.width + 14)) + "px";
    tip.style.top = "18px";
  };
  const overlay = svg.querySelector("#race-overlay");
  overlay.addEventListener("mousemove", move);
  overlay.addEventListener("click", move);
  overlay.addEventListener("mouseleave", () => { tip.hidden = true; cursor.setAttribute("hidden", ""); });
}

/* ---------- Tabla de tiradores ---------- */
function renderTable() {
  const rows = DATA.summary.top_shooters.filter((p) => p.shots > 0);
  $("#shooters tbody").innerHTML = rows.map((p) =>
    `<tr><td class="player">${shortName(p.player)}</td>
     <td class="team-cell" style="color:${COLORS[p.team]}">${LABELS[p.team]}</td>
     <td class="num">${p.shots}</td><td class="num">${fmt(p.xg)}</td>
     <td class="num">${p.goals}</td></tr>`).join("");
}

function renderAll() { renderTotals(); renderMap(); renderRace(); }

fetch("../data/wc2022_final.json")
  .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .then((data) => {
    DATA = data;
    renderTable();
    renderAll();
    document.querySelectorAll(".controls input").forEach((el) =>
      el.addEventListener("change", renderAll));
  })
  .catch((err) => {
    $("#filter-note").textContent =
      "No se pudieron cargar los datos (" + err.message + "). Sirve la carpeta docs/ con un servidor local.";
  });

/* ---------- Torneo completo (segunda pieza) ---------- */
fetch("../data/wc2022_tournament.json")
  .then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
  .then((data) => {
    const rows = data.players.slice(0, 10);
    document.querySelector("#tournament-table tbody").innerHTML = rows.map((p) =>
      `<tr><td class="player">${shortName(p.player)}</td>
       <td class="team-cell" style="color:${COLORS[p.team]}">${LABELS[p.team]}</td>
       <td class="num">${p.shots}</td><td class="num">${fmt(p.xg)}</td>
       <td class="num">${fmt(p.open_play_xg)}</td><td class="num">${p.goals}</td>
       <td class="num">${p.goals_minus_xg >= 0 ? "+" : ""}${fmt(p.goals_minus_xg)}</td></tr>`).join("");
  })
  .catch(() => { /* la sección queda vacía si el JSON no carga; el resto funciona */ });
