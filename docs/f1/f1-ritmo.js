"use strict";
/* Simulador ILUSTRATIVO del método de ritmo corregido.
   Sin datos de F1: todas las entradas las mueve el lector.
   Método real: f1/src/corrected_pace.py (bloqueado por autenticación). */
const $ = (s) => document.querySelector(s);
const IDS = ["base", "total", "lap", "fuel", "deg", "tyre", "traffic"];
function vals() {
  const v = {};
  IDS.forEach((id) => { v[id] = Number($("#sim-" + id).value); });
  return v;
}
function render() {
  const v = vals();
  const lapEl = $("#sim-lap");
  lapEl.max = v.total;
  if (v.lap > v.total) { lapEl.value = v.total; v.lap = v.total; }
  $("#sim-base-v").textContent = v.base.toFixed(1) + " s";
  $("#sim-total-v").textContent = v.total;
  $("#sim-lap-v").textContent = v.lap;
  $("#sim-fuel-v").textContent = v.fuel.toFixed(3);
  $("#sim-deg-v").textContent = v.deg.toFixed(2);
  $("#sim-tyre-v").textContent = v.tyre;
  $("#sim-traffic-v").textContent = v.traffic.toFixed(1) + " s";
  const fuelLeft = v.total - v.lap;
  const observed = v.base + v.fuel * fuelLeft + v.deg * v.tyre + v.traffic;
  const corrected = observed - v.fuel * fuelLeft - v.deg * v.tyre - v.traffic;
  $("#sim-out").textContent =
    `Vuelta ${v.lap} ilustrativa: observada ${observed.toFixed(3)} s → corregida ` +
    `(tanque vacío, neumático nuevo, sin tráfico) ${corrected.toFixed(3)} s`;
  // Curvas del stint: edad del neumático crece con la vuelta.
  const svg = $("#sim-chart"), tip = $("#sim-tooltip");
  const W = 1200, H = 560, m = {l: 90, r: 40, t: 54, b: 76};
  const tyreStart = Math.max(0, v.tyre - (v.lap - 2));
  const pts = [];
  for (let lap = 2; lap <= v.total; lap++) {
    const tyreAge = tyreStart + (lap - 2);
    const obs = v.base + v.fuel * (v.total - lap) + v.deg * tyreAge + v.traffic;
    const corr = obs - v.fuel * (v.total - lap) - v.deg * tyreAge - v.traffic;
    pts.push({lap, obs, corr, tyreAge});
  }
  const all = pts.flatMap((p) => [p.obs, p.corr]);
  let y0 = Math.min(...all), y1 = Math.max(...all);
  const pad = (y1 - y0) * 0.15 || 1; y0 -= pad; y1 += pad;
  const X = (lap) => m.l + ((lap - 2) / Math.max(1, v.total - 2)) * (W - m.l - m.r);
  const Y = (t) => H - m.b - ((t - y0) / (y1 - y0)) * (H - m.t - m.b);
  let html = `<text x="${m.l}" y="30" font-family="IBM Plex Mono,monospace" font-size="18" fill="#c8102e">ILUSTRATIVO — sin datos de F1</text>
    <text x="${W - m.r}" y="${H - 22}" text-anchor="end" font-family="IBM Plex Mono,monospace" font-size="17">vuelta →</text>
    <polyline fill="none" stroke="#20365e" stroke-width="3.5" points="${pts.map((p) => `${X(p.lap)},${Y(p.obs)}`).join(" ")}"/>
    <polyline fill="none" stroke="#c8102e" stroke-width="3.5" stroke-dasharray="9 6" points="${pts.map((p) => `${X(p.lap)},${Y(p.corr)}`).join(" ")}"/>
    <text x="${m.l + 6}" y="${Y(pts[0].obs) - 14}" font-family="IBM Plex Mono,monospace" font-size="17" fill="#20365e">observada</text>
    <text x="${m.l + 6}" y="${Y(pts[0].corr) + 30}" font-family="IBM Plex Mono,monospace" font-size="17" fill="#c8102e">corregida</text>`;
  const cur = pts.find((p) => p.lap === v.lap) || pts[pts.length - 1];
  html += `<g class="pt" tabindex="0" role="img"
      aria-label="Vuelta ${cur.lap} ilustrativa: observada ${cur.obs.toFixed(3)} segundos, corregida ${cur.corr.toFixed(3)}">
      <circle cx="${X(cur.lap)}" cy="${Y(cur.obs)}" r="11" fill="#20365e" stroke="#f4efe3" stroke-width="3"/>
      <circle cx="${X(cur.lap)}" cy="${Y(cur.corr)}" r="11" fill="#c8102e" stroke="#f4efe3" stroke-width="3"/></g>`;
  svg.innerHTML = html;
  const g = svg.querySelector(".pt");
  const show = () => {
    tip.innerHTML = `<strong>Vuelta ${cur.lap} (ilustrativa)</strong><br>observada ${cur.obs.toFixed(3)} s<br>` +
      `corregida ${cur.corr.toFixed(3)} s<br>neumático ${cur.tyreAge} vueltas · combustible restante ${v.total - cur.lap}`;
    const wrap = svg.parentElement.getBoundingClientRect();
    tip.hidden = false;
    tip.style.left = Math.min(wrap.width - 290, Math.max(4, (X(cur.lap) / W) * wrap.width + 10)) + "px";
    tip.style.top = Math.max(4, (Y(cur.obs) / H) * wrap.height - 12) + "px";
  };
  g.addEventListener("mouseenter", show); g.addEventListener("focus", show);
  g.addEventListener("click", show);
  g.addEventListener("mouseleave", () => { tip.hidden = true; });
  g.addEventListener("blur", () => { tip.hidden = true; });
}
IDS.forEach((id) => $("#sim-" + id).addEventListener("input", render));
render();
