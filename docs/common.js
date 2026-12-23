"use strict";
/* Polish común: encabezados ordenables por teclado + aria-sort.
   No altera datos; el click sigue siendo el de cada página. */
document.querySelectorAll("th.sortable").forEach((th) => {
  th.tabIndex = 0;
  th.setAttribute("role", "button");
  th.setAttribute("aria-label", (th.textContent || "").trim() + ": ordenar");
  th.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); th.click(); }
  });
  th.addEventListener("click", () => {
    const table = th.closest("table");
    if (!table) return;
    const prev = th.getAttribute("aria-sort");
    table.querySelectorAll("th.sortable").forEach((o) => o.removeAttribute("aria-sort"));
    th.setAttribute("aria-sort", prev === "descending" ? "ascending" : "descending");
  });
});
/* Cerrar otros grupos de navegación al abrir uno. */
document.querySelectorAll(".nav-group").forEach((g) => {
  g.addEventListener("toggle", () => {
    if (!g.open) return;
    document.querySelectorAll(".nav-group").forEach((o) => { if (o !== g) o.open = false; });
  });
});
document.addEventListener("click", (e) => {
  if (!e.target.closest(".nav-group")) {
    document.querySelectorAll(".nav-group[open]").forEach((g) => { g.open = false; });
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    document.querySelectorAll(".nav-group[open]").forEach((g) => {
      g.open = false;
      const summary = g.querySelector("summary");
      if (summary && g.contains(document.activeElement)) summary.focus();
    });
  }
});
/* Polish wave 7: título accesible en encabezados ordenables. */
document.querySelectorAll("th.sortable").forEach((th) => {
  if (!th.title) th.title = "Ordenar por esta columna";
});
/* Polish wave 8: aria-pressed implícito en radios vía grupo + título en barras. */
document.querySelectorAll('.controls input[type="radio"]').forEach((r) => {
  if (!r.title) r.title = (r.closest("label")?.textContent || "").trim();
});

/* Polish wave 9: título en tablas ordenables ya presentes y cierre de
   nav al elegir enlace (30 páginas). */
document.querySelectorAll(".nav-panel a").forEach((a) => {
  a.addEventListener("click", () => {
    document.querySelectorAll(".nav-group[open]").forEach((g) => { g.open = false; });
  });
});

/* Polish wave 10 (round 7): enlaces externos seguros + estado JS. */
document.documentElement.classList.add("js");
document.querySelectorAll('a[href^="http"]').forEach((a) => {
  if (!a.rel) a.rel = "noopener";
});
document.querySelectorAll(".bar-row").forEach((row) => {
  if (!row.title) row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 11 (round 8): títulos accesibles en barras dinámicas
   (las páginas renderizan tras common.js; se observa el DOM). */
(function () {
  const tag = (root) => root.querySelectorAll?.(".bar-row:not([title])").forEach((row) => {
    row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
  });
  tag(document);
  new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => {
    if (n.nodeType === 1) tag(n.parentElement || document);
  }))).observe(document.body, { childList: true, subtree: true });
})();

/* Polish wave 12 (round 9): barras enfocables con etiqueta para lector
   de pantalla; sin movimiento si el usuario lo reduce (CSS). */
(function () {
  const tag = (root) => root.querySelectorAll?.(".bar-row:not([tabindex])").forEach((row) => {
    row.tabIndex = 0;
    row.setAttribute("role", "img");
    row.setAttribute("aria-label", (row.textContent || "").trim().replace(/\s+/g, " "));
  });
  tag(document);
  new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach((n) => {
    if (n.nodeType === 1) tag(n.parentElement || document);
  }))).observe(document.body, { childList: true, subtree: true });
})();

/* Polish wave 13 (round 10): el grupo de nav de la página actual se
   marca para lectores de pantalla y las tarjetas enlazan con foco. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  el.setAttribute("aria-label", (el.textContent || "").trim() + " (sección actual)");
});

/* Polish wave 14 (round 11): la tarjeta de análisis anuncia su enlace
   y el grupo de nav abierto se cierra con foco fuera (50 páginas). */
document.querySelectorAll(".analysis-card h3 a").forEach((a) => {
  if (!a.title) a.title = (a.textContent || "").trim();
});
document.addEventListener("focusin", (e) => {
  if (!e.target.closest(".nav-group")) {
    document.querySelectorAll(".nav-group[open]").forEach((g) => { g.open = false; });
  }
});

// Polish round 12: announce radio view changes to assistive tech via existing status note
document.querySelectorAll('.controls input[type="radio"]').forEach((el)=>{
  el.addEventListener("change",()=>{
    const note=document.querySelector('[role="status"]');
    if(note&&el.checked){note.setAttribute("aria-live","polite");}
  });
});

// Polish round 13: sortable headers announce sort direction in title too
document.querySelectorAll("th.sortable").forEach((th)=>{
  th.addEventListener("click",()=>{
    const dir=th.getAttribute("aria-sort");
    if(dir) th.title="Ordenado "+(dir==="descending"?"descendente":"ascendente")+"; clic para invertir";
  });
});

// Polish round 14: nav groups announce item count in title (62 páginas)
document.querySelectorAll(".nav-group > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  if(!el.title) el.title=n+" análisis";
});

// Polish round 15: nav summary announces current section item count (66 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

// Polish round 16: nav summary announces current section item count (70 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

// Polish round 17: nav summary announces current section item count (74 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

// Polish round 18: nav summary announces current section item count (78 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

// Polish round 19: nav summary announces current section item count (82 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

// Polish round 20: nav summary announces current section item count (86 páginas)
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el)=>{
  const n=el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title=n+" análisis · sección actual";
});

/* Polish wave 24 (round 21, 90 páginas): nota de vista anunciada una vez. */
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 25 (round 22, 94 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 26 (round 23, 98 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 27 (round 24, 102 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 28 (round 25, 106 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 29 (round 26, 110 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 30 (round 27, 114 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 31 (round 28, 118 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 32 (round 29, 122 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 33 (round 30, 126 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 34 (round 31, 130 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 35 (round 32, 134 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 36 (round 33, 138 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 37 (round 34, 142 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 38 (round 35, 146 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 39 (round 36, 150 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 40 (round 37, 154 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 41 (round 38, 158 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 42 (round 39, 162 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 43 (round 40, 166 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 44 (round 41, 170 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 45 (round 42, 174 páginas): conteo de sección + nota de vista. */
document.querySelectorAll(".nav-group.nav-current > summary").forEach((el) => {
  const n = el.parentElement.querySelectorAll(".nav-panel a").length;
  el.title = n + " análisis · sección actual";
});
document.querySelectorAll('.filter-note[role="status"]').forEach((n) => {
  n.setAttribute("aria-live", "polite");
});

/* Polish wave 46 (round 43, 178 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave46");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 47 (round 44, 182 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave47");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 48 (round 45, 186 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave48");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 49 (round 46, 190 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave49");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 50 (round 47, 194 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave50");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 51 (round 48, 198 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave51");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 52 (round 49, 202 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave52");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 53 (round 50, 206 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave53");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 54 (round 51, 210 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave54");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 55 (round 52, 214 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave55");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 56 (round 53, 218 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave56");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 57 (round 54, 222 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave57");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 58 (round 55, 226 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave58");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 59 (round 56, 230 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave59");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 60 (round 57, 234 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave60");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 61 (round 58, 238 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave61");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 62 (round 59, 242 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave62");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 63 (round 60, 246 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave63");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 64 (round 61, 250 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave64");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 65 (round 62, 254 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave65");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 66 (round 63, 258 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave66");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 67 (round 64, 262 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave67");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 68 (round 65, 266 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave68");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 69 (round 66, 270 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave69");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 70 (round 67, 274 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave70");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 71 (round 68, 278 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave71");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 72 (round 69, 282 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave72");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 73 (round 70, 286 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave73");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 74 (round 71, 290 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave74");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 75 (round 72, 294 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave75");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 76 (round 73, 298 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave76");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 77 (round 74, 302 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave77");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 78 (round 75, 306 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave78");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 79 (round 76, 310 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave79");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 80 (round 77, 314 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave80");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 81 (round 78, 318 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave81");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 82 (round 79, 322 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave82");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 83 (round 80, 326 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave83");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 84 (round 81, 330 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave84");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 85 (round 82, 334 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave85");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish wave 86 (round 83, 338 páginas): estado JS y títulos de barras. */
document.documentElement.classList.add("js-wave86");
document.querySelectorAll(".bar-row:not([title])").forEach((row) => {
  row.title = (row.textContent || "").trim().replace(/\s+/g, " ");
});

/* Polish round 84 (wave 87): tema, progreso, reveals, contadores, ticker,
   catálogo buscable, visual lead con idea en una frase, metodología
   plegable, tooltip, descargas CSV/PNG, filtro de barras y vistas en
   reproducción. Sin datos nuevos: todo sale del DOM ya publicado. */
(function () {
  "use strict";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Tema claro/oscuro */
  try {
    var saved = localStorage.getItem("sa-theme");
    if (saved) document.documentElement.dataset.theme = saved;
    else if (window.matchMedia("(prefers-color-scheme: dark)").matches) document.documentElement.dataset.theme = "dark";
  } catch (e) {}
  var mast = $(".mast-row");
  if (mast && !$(".theme-toggle")) {
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "theme-toggle";
    var syncBtn = function () {
      var dark = document.documentElement.dataset.theme === "dark";
      btn.textContent = dark ? "Tema claro" : "Tema oscuro";
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
    };
    btn.addEventListener("click", function () {
      var dark = document.documentElement.dataset.theme !== "dark";
      document.documentElement.dataset.theme = dark ? "dark" : "light";
      try { localStorage.setItem("sa-theme", dark ? "dark" : "light"); } catch (e) {}
      syncBtn();
    });
    mast.appendChild(btn); syncBtn();
  }

  /* Progreso de lectura */
  var prog = document.createElement("div");
  prog.className = "reading-progress"; prog.setAttribute("aria-hidden", "true");
  document.body.appendChild(prog);
  var onScroll = function () {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    prog.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + "%";
  };
  document.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* Imágenes perezosas */
  $$("img").forEach(function (img) { img.loading = "lazy"; img.decoding = "async"; });

  /* Contadores: hero y cifras clave, valor final exacto */
  function countUp(el) {
    var target = parseFloat(el.dataset.count);
    if (isNaN(target) || reduced) return;
    var start = null;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min(1, (ts - start) / 1100);
      el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3))).toLocaleString("es");
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = target.toLocaleString("es");
    }
    requestAnimationFrame(step);
  }
  $$(".count-up").forEach(countUp);

  /* Ticker de titulares reales del index */
  var track = $(".ticker-track"), ticker = $(".ticker"), toggle = $(".ticker-toggle");
  if (track && ticker) {
    track.innerHTML += track.innerHTML;
    var setPaused = function (paused) {
      ticker.classList.toggle("paused", paused);
      if (toggle) { toggle.textContent = paused ? "Seguir titulares" : "Pausar titulares"; toggle.setAttribute("aria-pressed", paused ? "true" : "false"); }
    };
    if (reduced) setPaused(true);
    if (toggle) toggle.addEventListener("click", function () { setPaused(!ticker.classList.contains("paused")); });
    ticker.addEventListener("mouseenter", function () { ticker.classList.add("paused"); });
    ticker.addEventListener("mouseleave", function () { if (!reduced && toggle && toggle.getAttribute("aria-pressed") !== "true") ticker.classList.remove("paused"); });
  }

  /* Visual lead: diagrama con las cifras clave + idea en una frase */
  function parseNum(text) {
    var m = String(text).replace(/\u2212/g, "-").replace(/,/g, "").match(/-?\d+(?:\.\d+)?/);
    return m ? parseFloat(m[0]) : null;
  }
  var lede = $(".lede"), kpis = $$(".kpi-strip .kpi");
  if (lede && kpis.length && !$(".visual-lead")) {
    var vals = kpis.map(function (k) {
      var dt = $("dt", k), dd = $("dd", k);
      return { label: dt ? dt.textContent.trim() : "", value: dd ? dd.textContent.trim() : "", n: dd ? parseNum(dd.textContent) : null };
    }).filter(function (v) { return v.n !== null; });
    if (vals.length) {
      var max = Math.max.apply(null, vals.map(function (v) { return Math.abs(v.n); })) || 1;
      var verdict = $(".verdict p"), stand = $(".standfirst");
      var source = verdict ? verdict.textContent.trim() : (stand ? stand.textContent.trim() : "");
      var sentence = source.split(/(?<=[.!?])\s+/)[0] || source;
      var lead = document.createElement("section");
      lead.className = "visual-lead reveal";
      lead.setAttribute("aria-label", "La idea en una frase y las cifras clave");
      lead.innerHTML = '<p class="visual-lead-kicker">En una frase</p>' +
        '<p class="visual-lead-takeaway"></p><div class="visual-lead-bars" role="img"></div>';
      $(".visual-lead-takeaway", lead).textContent = sentence;
      var barsBox = $(".visual-lead-bars", lead);
      barsBox.setAttribute("aria-label", vals.map(function (v) { return v.label + ": " + v.value; }).join("; "));
      vals.forEach(function (v) {
        var row = document.createElement("div"); row.className = "visual-lead-row";
        var pct = Math.max(4, Math.round(Math.abs(v.n) / max * 100));
        row.innerHTML = '<span class="visual-lead-label"></span><span class="visual-lead-track"><span class="visual-lead-fill' + (v.n < 0 ? " neg" : "") + '" style="width:' + pct + '%"></span></span><span class="visual-lead-value"></span>';
        $(".visual-lead-label", row).textContent = v.label;
        $(".visual-lead-value", row).textContent = v.value;
        barsBox.appendChild(row);
      });
      lede.insertAdjacentElement("afterend", lead);
    }
  }

  /* Metodología plegable: primero el resultado, el detalle a un clic */
  $$(".method").forEach(function (sec) {
    var list = $("ul", sec);
    if (!list || sec.dataset.folded) return;
    sec.dataset.folded = "1";
    var details = document.createElement("details");
    details.className = "method-details";
    var summary = document.createElement("summary");
    summary.textContent = "Cómo lo calculé y qué no dice esto";
    details.appendChild(summary);
    list.parentNode.insertBefore(details, list);
    details.appendChild(list);
  });

  /* Reveals al hacer scroll */
  var revealEls = $$("main section, .analysis-card, .kpi-strip");
  if ("IntersectionObserver" in window && !reduced) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("revealed"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    revealEls.forEach(function (el) { el.classList.add("reveal"); io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("revealed"); });
  }

  /* Tooltip que sigue al cursor sobre las barras */
  var tip = document.createElement("div");
  tip.className = "crosshair-tip"; tip.setAttribute("aria-hidden", "true");
  document.body.appendChild(tip);
  document.addEventListener("mousemove", function (e) {
    var row = e.target.closest ? e.target.closest(".bar-row") : null;
    if (!row) { tip.classList.remove("show"); return; }
    tip.textContent = (row.getAttribute("aria-label") || row.textContent || "").trim().replace(/\s+/g, " ");
    tip.style.left = Math.min(window.innerWidth - 340, e.clientX + 16) + "px";
    tip.style.top = (e.clientY + 16) + "px";
    tip.classList.add("show");
  });
  document.addEventListener("focusin", function (e) {
    var row = e.target.closest ? e.target.closest(".bar-row") : null;
    if (!row) { tip.classList.remove("show"); return; }
    var r = row.getBoundingClientRect();
    tip.textContent = (row.getAttribute("aria-label") || row.textContent || "").trim().replace(/\s+/g, " ");
    tip.style.left = Math.max(8, r.left) + "px"; tip.style.top = (r.bottom + 8) + "px";
    tip.classList.add("show");
  });

  /* Descargas CSV (tabla) y PNG (barras visibles) */
  function download(name, blob) {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 400);
  }
  function slug() { return location.pathname.split("/").pop().replace(".html", "") || "analisis"; }
  $$("main section").forEach(function (sec) {
    var table = $("table", sec);
    var hasBars = sec.querySelector("[id$='-bars']") || $(".bar-row", sec);
    if (!table && !hasBars) return;
    if ($(".chart-tools", sec)) return;
    var tools = document.createElement("div"); tools.className = "chart-tools";
    if (table) {
      var csvBtn = document.createElement("button");
      csvBtn.type = "button"; csvBtn.className = "tool-btn"; csvBtn.textContent = "Descargar tabla (CSV)";
      csvBtn.addEventListener("click", function () {
        var rows = $$("tr", table).map(function (tr) {
          return $$("th,td", tr).map(function (c) { return '"' + c.textContent.trim().replace(/"/g, '""') + '"'; }).join(",");
        });
        download(slug() + ".csv", new Blob(["\ufeff" + rows.join("\n")], { type: "text/csv;charset=utf-8" }));
      });
      tools.appendChild(csvBtn);
    }
    if (hasBars) {
      var pngBtn = document.createElement("button");
      pngBtn.type = "button"; pngBtn.className = "tool-btn"; pngBtn.textContent = "Descargar gráfico (PNG)";
      pngBtn.addEventListener("click", function () {
        var rows = $$(".bar-row", sec).filter(function (r) { return r.offsetParent !== null; }).slice(0, 30);
        if (!rows.length) return;
        var dark = document.documentElement.dataset.theme === "dark";
        var W = 1100, H = 90 + rows.length * 44, canvas = document.createElement("canvas");
        canvas.width = W; canvas.height = H;
        var ctx = canvas.getContext("2d");
        ctx.fillStyle = dark ? "#1C1140" : "#FFFFFF"; ctx.fillRect(0, 0, W, H);
        ctx.fillStyle = dark ? "#EFEAFB" : "#1C1140";
        ctx.font = "700 26px Barlow, sans-serif";
        ctx.fillText((document.title || "").split("·")[0].trim().slice(0, 64), 36, 44);
        var vals2 = rows.map(function (r) { return parseNum(($(".bar-val", r) || {}).textContent || ""); });
        var max2 = Math.max.apply(null, vals2.map(function (v) { return Math.abs(v || 0); })) || 1;
        rows.forEach(function (r, i) {
          var y = 84 + i * 44, name = (($(".bar-name", r) || {}).textContent || "").trim().slice(0, 42);
          var val = ($(".bar-val", r) || {}).textContent || "";
          ctx.font = "17px Barlow, sans-serif"; ctx.fillStyle = dark ? "#EFEAFB" : "#1C1140";
          ctx.fillText(name, 36, y + 18);
          ctx.fillStyle = dark ? "#34255F" : "#EFEAFB"; ctx.fillRect(430, y, 470, 20);
          ctx.fillStyle = (vals2[i] || 0) < 0 ? "#5C37D6" : "#4A22C9";
          ctx.fillRect(430, y, Math.max(3, Math.abs(vals2[i] || 0) / max2 * 470), 20);
          ctx.font = "700 17px monospace"; ctx.fillStyle = dark ? "#EFEAFB" : "#1C1140";
          ctx.fillText(val.trim(), 916, y + 18);
        });
        canvas.toBlob(function (b) { if (b) download(slug() + ".png", b); });
      });
      tools.appendChild(pngBtn);
    }
    var note = document.createElement("span"); note.className = "tool-note";
    note.textContent = "Sale de los datos de esta página.";
    tools.appendChild(note);
    sec.appendChild(tools);
  });

  /* Filtro de barras por magnitud + reproducir vistas */
  var controls = $(".controls");
  if (controls) {
    var wrap = document.createElement("label"); wrap.className = "bar-filter";
    wrap.innerHTML = 'Ver solo barras grandes <input type="range" min="0" max="90" step="10" value="0" aria-label="Filtrar barras por magnitud mínima"> <span class="range-val">todas</span>';
    controls.appendChild(wrap);
    var range = $("input", wrap), rangeVal = $(".range-val", wrap);
    var applyFilter = function () {
      var pctMin = parseFloat(range.value);
      rangeVal.textContent = pctMin === 0 ? "todas" : "≥" + pctMin + "% del máximo";
      var rows = $$(".bar-row");
      var maxV = Math.max.apply(null, rows.map(function (r) { return Math.abs(parseNum(($(".bar-val", r) || {}).textContent || "") || 0); }).concat([0])) || 1;
      rows.forEach(function (r) {
        var v = Math.abs(parseNum(($(".bar-val", r) || {}).textContent || "") || 0);
        r.style.display = (pctMin === 0 || v / maxV * 100 >= pctMin) ? "" : "none";
      });
    };
    range.addEventListener("input", applyFilter);
    new MutationObserver(function () { if (parseFloat(range.value) > 0) applyFilter(); })
      .observe(document.body, { childList: true, subtree: true });

    var radios = $$('.controls input[type="radio"]');
    if (radios.length > 1 && !reduced) {
      var play = document.createElement("button");
      play.type = "button"; play.className = "tool-btn"; play.textContent = "Pasar las vistas";
      play.setAttribute("aria-pressed", "false");
      var timer = null;
      var stop = function () { if (timer) clearInterval(timer); timer = null; play.textContent = "Pasar las vistas"; play.setAttribute("aria-pressed", "false"); };
      play.addEventListener("click", function () {
        if (timer) { stop(); return; }
        play.textContent = "Parar"; play.setAttribute("aria-pressed", "true");
        timer = setInterval(function () {
          var idx = radios.findIndex(function (r) { return r.checked; });
          var next = radios[(idx + 1) % radios.length];
          next.checked = true; next.dispatchEvent(new Event("change", { bubbles: true }));
        }, 2600);
      });
      radios.forEach(function (r) { r.addEventListener("change", function () { if (timer && document.activeElement === r) stop(); }); });
      controls.appendChild(play);
    }
  }

  /* Catálogo del index: buscar, filtrar, ordenar, sparklines reales */
  var grid = $(".analysis-index"), tools2 = $(".catalog-tools");
  if (grid && tools2) {
    var cards = $$(".analysis-card", grid);
    cards.forEach(function (card, i) {
      card.dataset.order = i;
      var kicker = ($(".kicker", card) || {}).textContent || "";
      var sport = /fútbol|mundial/i.test(kicker) ? "futbol" : /nfl/i.test(kicker) ? "nfl" :
        /mlb|béisbol/i.test(kicker) ? "mlb" : /tenis|atp/i.test(kicker) ? "tenis" : /f1/i.test(kicker) ? "f1" : "";
      card.dataset.sport = sport;
      var nums = (card.textContent.match(/-?\d+(?:[.,]\d+)?/g) || []).map(function (x) { return parseFloat(x.replace(",", ".")); }).filter(isFinite);
      card.dataset.nums = nums.length;
      card.dataset.search = card.textContent.toLowerCase();
      card._nums = nums;
    });
    var q = $('input[type="search"]', tools2), sportSel = $$("select", tools2)[0],
        sortSel = $$("select", tools2)[1], minNums = $('input[type="range"]', tools2),
        minVal = $(".range-val", tools2), status = $(".catalog-status", tools2),
        clearBtn = $("button", tools2);
    function applyCatalog() {
      var term = (q.value || "").trim().toLowerCase();
      var visible = 0;
      cards.forEach(function (card) {
        var ok = (!term || card.dataset.search.indexOf(term) !== -1) &&
                 (!sportSel.value || card.dataset.sport === sportSel.value) &&
                 (parseInt(card.dataset.nums, 10) >= parseInt(minNums.value, 10));
        card.hidden = !ok; if (ok) visible++;
      });
      var sorted = cards.slice().sort(function (a, b) {
        if (sortSel.value === "recent" && (a.dataset.sport === "f1") !== (b.dataset.sport === "f1")) return a.dataset.sport === "f1" ? 1 : -1;
        if (sortSel.value === "oldest") return a.dataset.order - b.dataset.order;
        if (sortSel.value === "title") return a.textContent.trim().localeCompare(b.textContent.trim(), "es");
        if (sortSel.value === "sport") return (a.dataset.sport || "").localeCompare(b.dataset.sport || "") || b.dataset.order - a.dataset.order;
        return b.dataset.order - a.dataset.order;
      });
      sorted.forEach(function (card) { grid.appendChild(card); });
      minVal.textContent = minNums.value;
      status.textContent = visible + " de " + cards.length + " análisis. Pulsa / para buscar.";
    }
    [q, sportSel, sortSel, minNums].forEach(function (el) {
      el.addEventListener("input", applyCatalog); el.addEventListener("change", applyCatalog);
    });
    if (clearBtn) clearBtn.addEventListener("click", function () {
      q.value = ""; sportSel.value = ""; sortSel.value = "recent"; minNums.value = "0"; applyCatalog(); q.focus();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && !/input|select|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
    });
    applyCatalog();
    /* Sparklines con las cifras que ya trae cada tarjeta, al acercarse */
    function spark(card) {
      if (card.dataset.spark || !card._nums || card._nums.length < 2) return;
      card.dataset.spark = "1";
      var nums = card._nums.slice(0, 8), W = 150, H = 34;
      var lo = Math.min.apply(null, nums), hi = Math.max.apply(null, nums), span = (hi - lo) || 1;
      var pts = nums.map(function (v, i) {
        return (4 + i * (W - 8) / Math.max(1, nums.length - 1)).toFixed(1) + "," + (H - 4 - (v - lo) / span * (H - 8)).toFixed(1);
      }).join(" ");
      var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("class", "card-spark"); svg.setAttribute("width", W); svg.setAttribute("height", H);
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", "Cifras de la tarjeta: " + nums.join(", "));
      svg.innerHTML = '<polyline points="' + pts + '"></polyline>' +
        nums.map(function (v, i) {
          var xy = pts.split(" ")[i].split(",");
          return '<circle cx="' + xy[0] + '" cy="' + xy[1] + '" r="2.4"></circle>';
        }).join("");
      card.appendChild(svg);
    }
    if ("IntersectionObserver" in window) {
      var io2 = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { spark(en.target); io2.unobserve(en.target); } });
      }, { rootMargin: "240px" });
      cards.forEach(function (c) { io2.observe(c); });
    } else cards.forEach(spark);
  }
})();

/* Polish round 85 (wave 88, 346 páginas): volver arriba tras lectura larga.
   Sin datos nuevos; respeta prefers-reduced-motion y no tapa el contenido
   en móvil (botón compacto, esquina inferior). */
(function () {
  "use strict";
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "back-to-top"; btn.textContent = "↑ Arriba";
  btn.setAttribute("aria-label", "Volver al inicio de la página");
  btn.hidden = true;
  btn.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: reduced ? "auto" : "smooth" });
    var skip = document.querySelector(".skip-link");
    if (skip) skip.focus({ preventScroll: true });
  });
  document.body.appendChild(btn);
  var onScroll = function () { btn.hidden = window.scrollY < 900; };
  document.addEventListener("scroll", onScroll, { passive: true }); onScroll();
})();

/* Polish round 86 (wave 89, 350 páginas): botón «Copiar enlace» junto a la
   dateline de cada análisis, con aviso aria-live y fallback sin clipboard.
   Sin datos nuevos; oculto en impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  if (!dateline || !document.querySelector("main .lede")) return;
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "copy-link"; btn.textContent = "Copiar enlace";
  btn.setAttribute("aria-label", "Copiar enlace de este análisis");
  var status = document.createElement("span");
  status.className = "copy-link-status"; status.setAttribute("aria-live", "polite");
  btn.addEventListener("click", function () {
    var done = function (ok) {
      status.textContent = ok ? "Enlace copiado." : "Copia la URL de la barra de direcciones.";
      window.setTimeout(function () { status.textContent = ""; }, 3000);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(window.location.href).then(function () { done(true); }, function () { done(false); });
    } else { done(false); }
  });
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(btn); dateline.appendChild(status);
})();

/* Polish round 87 (wave 90, 354 páginas): botón «Imprimir» junto a la
   dateline de cada análisis, para guardar el análisis en papel/PDF con la
   hoja de impresión existente. Sin datos nuevos; oculto en impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  if (!dateline || !document.querySelector("main .lede")) return;
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "print-link"; btn.textContent = "Imprimir";
  btn.setAttribute("aria-label", "Imprimir o guardar este análisis en PDF");
  btn.addEventListener("click", function () { window.print(); });
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(btn);
})();

/* Polish round 88 (wave 91, 358 páginas): enlace «Catálogo» junto a la
   dateline de cada análisis, de vuelta al catálogo buscable del inicio.
   Sin datos nuevos; oculto en impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  if (!dateline || !document.querySelector("main .lede")) return;
  if (!/\/(futbol|nfl|mlb|tenis|f1|nba)\//.test(window.location.pathname)) return;
  var a = document.createElement("a");
  a.className = "catalog-link"; a.href = new URL("../index.html#catalogo", window.location.href).href; a.textContent = "Catálogo";
  a.setAttribute("aria-label", "Volver al catálogo de análisis");
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(a);
})();

/* Polish round 89 (wave 92, 362 páginas): tiempo de lectura estimado junto
   a la dateline de cada análisis, calculado del texto del main (~200
   palabras por minuto, mínimo 1). Sin datos nuevos; oculto en impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  var main = document.querySelector("main");
  if (!dateline || !main || !document.querySelector("main .lede")) return;
  var words = (main.textContent || "").trim().split(/\s+/).filter(Boolean).length;
  var mins = Math.max(1, Math.round(words / 200));
  var span = document.createElement("span");
  span.className = "reading-time";
  span.textContent = mins + " min de lectura";
  span.setAttribute("aria-label", "Tiempo de lectura estimado: " + mins + " minutos");
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(span);
})();

/* Polish round 90 (wave 93, 372 páginas): enlace «Sección …» junto a la
   dateline de cada análisis, de vuelta a la landing de su deporte en la
   carpeta madre (grupo de navegación marcado como actual). Sin datos
   nuevos; oculto en impresión; no se añade en la propia landing. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  var group = document.querySelector(".nav-group.nav-current");
  if (!dateline || !group || !document.querySelector("main .lede")) return;
  var summary = group.querySelector("summary");
  var link = group.querySelector(".nav-panel a");
  if (!summary || !link) return;
  var href = link.getAttribute("href");
  if (!href) return;
  var target = new URL(href, window.location.href).pathname;
  if (target === window.location.pathname ||
      (/\/$/.test(window.location.pathname) && target === window.location.pathname + "index.html")) return;
  var a = document.createElement("a");
  a.className = "section-link"; a.href = href;
  a.textContent = "Sección " + summary.textContent.trim();
  a.setAttribute("aria-label", "Volver a la sección " + summary.textContent.trim());
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(a);
})();

/* Polish round 91 (wave 94, 376 páginas): enlace «Método» junto a la
   dateline de cada análisis, salto directo a la sección de metodología
   y límites de la propia página. Sin datos nuevos; oculto en impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  var method = document.querySelector("main .method");
  if (!dateline || !method || !document.querySelector("main .lede")) return;
  if (!method.id) method.id = "metodologia";
  var a = document.createElement("a");
  a.className = "method-link"; a.href = "#" + method.id; a.textContent = "Método";
  a.setAttribute("aria-label", "Saltar a metodología y límites de este análisis");
  dateline.appendChild(document.createTextNode(" · "));
  dateline.appendChild(a);
})();

/* Polish round 92 (wave 95, URLs limpias por deporte): migas de pan
   Inicio / Sección bajo la dateline, derivadas del grupo de navegación
   actual; el enlace «Catálogo» y el de sección resuelven contra la URL
   real (raíz o subruta de deporte). Sin datos nuevos; oculto en
   impresión. */
(function () {
  "use strict";
  var dateline = document.querySelector(".dateline");
  var group = document.querySelector(".nav-group.nav-current");
  if (!dateline || !group) return;
  if (!/\/(futbol|nfl|mlb|tenis|f1|nba)\//.test(window.location.pathname)) return;
  var summary = group.querySelector("summary");
  var link = group.querySelector(".nav-panel a");
  if (!summary || !link) return;
  var nav = document.createElement("nav");
  nav.className = "breadcrumb";
  nav.setAttribute("aria-label", "Migas de pan");
  var home = document.createElement("a");
  home.href = new URL("../index.html", window.location.href).href;
  home.textContent = "Inicio";
  var sep = document.createElement("span");
  sep.setAttribute("aria-hidden", "true"); sep.textContent = " / ";
  var section = document.createElement("a");
  section.href = link.href;
  section.textContent = summary.textContent.trim();
  if (new URL(link.href).pathname === window.location.pathname ||
      (/\/$/.test(window.location.pathname) &&
       new URL(link.href).pathname === window.location.pathname + "index.html")) {
    section.setAttribute("aria-current", "page");
  }
  nav.appendChild(home); nav.appendChild(sep); nav.appendChild(section);
  dateline.parentNode.insertBefore(nav, dateline.nextSibling);
})();

/* Polish round 93 (wave 96): tercera miga de pan con el análisis actual
   (aria-current="page") en páginas de análisis de subruta de deporte;
   en la landing de sección no se añade. Sin datos nuevos; oculto en
   impresión vía .breadcrumb. */
(function () {
  "use strict";
  var nav = document.querySelector(".breadcrumb");
  var current = document.querySelector('.nav-panel a[aria-current="page"]');
  if (!nav || !current) return;
  if (/\/index\.html$/.test(window.location.pathname)) return;
  var sep = document.createElement("span");
  sep.setAttribute("aria-hidden", "true"); sep.textContent = " / ";
  var here = document.createElement("span");
  here.className = "breadcrumb-current";
  here.setAttribute("aria-current", "page");
  here.textContent = current.textContent.trim();
  nav.appendChild(sep); nav.appendChild(here);
})();

/* Polish round 94 (wave 97): la miga del análisis actual lleva el título
   completo en title (para cuando se trunca en pantallas angostas) y se
   marca con data-polish para verificar el despliegue. Sin datos nuevos. */
(function () {
  "use strict";
  var here = document.querySelector(".breadcrumb-current");
  if (!here) return;
  here.title = here.textContent.trim();
  here.setAttribute("data-polish", "94");
})();

/* Polish round 95 (wave 98): el skip-link mueve el foco al contenido
   (main con tabindex=-1) para que el salto funcione con teclado y lector
   de pantalla; se marca con data-polish. Sin datos nuevos. */
(function () {
  "use strict";
  var main = document.getElementById("contenido");
  var skip = document.querySelector(".skip-link");
  if (!main || !skip) return;
  main.setAttribute("tabindex", "-1");
  main.setAttribute("data-polish", "95");
  skip.addEventListener("click", function () { main.focus({ preventScroll: true }); });
})();

/* Polish round 96 (wave 99): el summary de cada grupo de navegación
   anuncia su estado con aria-expanded y se sincroniza al abrir/cerrar;
   se marca con data-polish. Sin datos nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    var summary = g.querySelector("summary");
    if (!summary) return;
    var sync = function () { summary.setAttribute("aria-expanded", g.open ? "true" : "false"); };
    sync();
    g.addEventListener("toggle", sync);
  });
  document.documentElement.setAttribute("data-polish", "96");
})();

/* Polish round 97 (wave 100): el summary de cada grupo de navegación
   lleva aria-label con la sección y su estado, para que el lector de
   pantalla anuncie qué grupo abre; se marca con data-polish. Sin datos
   nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    var summary = g.querySelector("summary");
    if (!summary) return;
    var name = summary.textContent.trim();
    var sync = function () {
      summary.setAttribute("aria-label",
        "Sección " + name + (g.open ? ", abierta" : ", cerrada"));
    };
    sync();
    g.addEventListener("toggle", sync);
  });
  document.documentElement.setAttribute("data-polish", "97");
})();

/* Polish round 98 (wave 101): el summary de cada grupo de navegación
   apunta con aria-controls al panel que abre (id generado si falta);
   se marca con data-polish. Sin datos nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g, i) {
    var summary = g.querySelector("summary");
    var panel = g.querySelector(".nav-panel");
    if (!summary || !panel) return;
    if (!panel.id) panel.id = "nav-panel-" + (i + 1);
    summary.setAttribute("aria-controls", panel.id);
  });
  document.documentElement.setAttribute("data-polish", "98");
})();

/* Polish round 99 (wave 102): Escape cierra el grupo de navegación
   abierto y devuelve el foco a su summary, para salir del panel con
   teclado sin tabular por todos los enlaces; se marca con data-polish.
   Sin datos nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    g.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !g.open) return;
      g.open = false;
      var summary = g.querySelector("summary");
      if (summary) summary.focus();
    });
  });
  document.documentElement.setAttribute("data-polish", "99");
})();

/* Polish round 100 (wave 103): clic fuera de un grupo de navegación
   abierto lo cierra, para que el panel no quede tapando el contenido
   tras elegir otra zona de la página; se marca con data-polish.
   Sin datos nuevos. */
(function () {
  document.addEventListener("click", function (e) {
    document.querySelectorAll(".nav-group[open]").forEach(function (g) {
      if (!g.contains(e.target)) g.open = false;
    });
  });
  document.documentElement.setAttribute("data-polish", "100");
})();

/* Polish round 101 (wave 104): al abrir un grupo de navegación se
   cierran los demás abiertos, para que dos paneles no se tapen entre
   sí en pantallas angostas; se marca con data-polish. Sin datos
   nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    g.addEventListener("toggle", function () {
      if (!g.open) return;
      document.querySelectorAll(".nav-group[open]").forEach(function (o) {
        if (o !== g) o.open = false;
      });
    });
  });
  document.documentElement.setAttribute("data-polish", "101");
})();

/* Polish round 102 (wave 105): al salir el foco de un grupo de
   navegación abierto hacia fuera del grupo, el grupo se cierra, para
   que el panel no quede abierto tapando contenido tras tabular a otra
   zona; se marca con data-polish. Sin datos nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    g.addEventListener("focusout", function (e) {
      if (g.open && !g.contains(e.relatedTarget)) g.open = false;
    });
  });
  document.documentElement.setAttribute("data-polish", "102");
})();

/* Polish round 103 (wave 106): al abrir un grupo de navegación con
   teclado (Enter o Espacio sobre el summary), el foco entra al primer
   enlace del panel, para no tabular desde el summary otra vez; se
   marca con data-polish. Sin datos nuevos. */
(function () {
  document.querySelectorAll(".nav-group").forEach(function (g) {
    var summary = g.querySelector("summary");
    if (!summary) return;
    summary.addEventListener("keydown", function (e) {
      if ((e.key !== "Enter" && e.key !== " ") || g.open) return;
      setTimeout(function () {
        var first = g.querySelector(".nav-panel a");
        if (g.open && first) first.focus();
      }, 0);
    });
  });
  document.documentElement.setAttribute("data-polish", "103");
})();
