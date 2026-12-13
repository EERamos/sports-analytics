// Registro público Elo: render desde elo-data.js (window.ELO_REGISTRY)
(function () {
  const pct = p => (p * 100).toFixed(1) + "%";
  const esc = s => String(s).replace(/[&<>\"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  {
    const reg = window.ELO_REGISTRY; {
      document.getElementById("rules").innerHTML =
        "<ul>" + reg.rules.map(r => `<li>${esc(r)}</li>`).join("") + "</ul>";
      const done = reg.entries.filter(e => e.correct !== null && e.correct !== undefined);
      document.getElementById("summary").textContent = done.length
        ? `${done.filter(e => e.correct).length}/${done.length} aciertos en predicciones ya resueltas.`
        : `Registro abierto el ${reg.started}: ${reg.entries.length} predicciones congeladas, ninguna resuelta todavía. Cuando se jueguen, aquí aparece el acierto o el error, sin editar la probabilidad original.`;
      document.getElementById("entries").innerHTML =
        `<div class="table-scroll"><table aria-label="Tabla Elo"><thead><tr><th>Fecha</th><th>Deporte</th><th>Evento</th><th>Pick</th><th>Prob.</th><th>Congelada</th><th>Resultado</th></tr></thead><tbody>` +
        reg.entries.map(e => `<tr><td>${e.date}</td><td>${e.sport}</td><td>${esc(e.matchup)}</td><td><strong>${esc(e.pick)}</strong></td><td>${pct(e.prob_pick)}</td><td>${e.frozen_on}</td><td>${e.result ? esc(e.result) : "pendiente"}</td></tr>`).join("") +
        `</tbody></table></div>`;
    }
  }
})();
