// Elo propio NFL/NBA/UFC: render desde data/elo.json y data/elo_registry.json
(function () {
  const sport = document.body.dataset.sport;
  const pct = p => (p * 100).toFixed(1) + "%";
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function bars(el, rows) {
    const max = Math.max(...rows.map(r => r.elo)), min = Math.min(...rows.map(r => r.elo));
    el.innerHTML = rows.slice(0, 10).map(r => {
      const w = ((r.elo - min) / (max - min) * 100).toFixed(1);
      return `<div class="bar-row"><span class="bar-name">${esc(r.name)}${r.team ? ` <span class="bar-team">${r.team}</span>` : ""}</span>` +
        `<span class="bar-track"><span class="bar-fill" style="left:0;width:${w}%"></span></span>` +
        `<span class="bar-val">${r.elo}</span></div>`;
    }).join("");
  }

  function ratingsTable(el, rows, ufc) {
    const head = ufc ? "<th>#</th><th>Peleador</th><th>División</th><th>Récord</th><th>Última pelea</th><th>Elo</th>"
                     : "<th>#</th><th>Equipo</th><th>Récord</th><th>Elo</th>";
    const body = rows.map((r, i) => ufc
      ? `<tr><td>${i + 1}</td><td>${esc(r.name)}</td><td>${esc(r.division)}</td><td>${r.record}</td><td>${r.last_fight}</td><td><strong>${r.elo}</strong></td></tr>`
      : `<tr><td>${i + 1}</td><td>${esc(r.name)} <span class="mono">${r.team}</span></td><td>${r.record}</td><td><strong>${r.elo}</strong></td></tr>`).join("");
    el.innerHTML = `<div class="table-scroll"><table aria-label="Tabla Elo"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
  }

  function predsTable(el, preds, emptyMsg) {
    if (!preds.length) { el.innerHTML = `<p>${emptyMsg}</p>`; return; }
    el.innerHTML = `<div class="table-scroll"><table aria-label="Tabla Elo"><thead><tr><th>Fecha</th><th>Partido / pelea</th><th>Pick</th><th>Probabilidad</th></tr></thead><tbody>` +
      preds.map(p => `<tr><td>${p.date}</td><td>${esc(p.matchup)}</td><td><strong>${esc(p.pick)}</strong></td><td>${pct(p.prob_pick)}</td></tr>`).join("") +
      `</tbody></table></div>`;
  }


  const d = window.ELO_DATA; {
    const s = d[sport];
    bars(document.getElementById("bars"), s.ratings);
    ratingsTable(document.getElementById("ratings"), s.ratings, sport === "ufc");
    predsTable(document.getElementById("preds"), s.predictions,
      "La fuente licenciada de la NBA (BoxScore Lab) trae resultados, no calendario futuro. Sin fixtures no hay predicción que congelar: la NBA entra al registro en cuanto exista una fuente de calendario con licencia clara. El formato será el mismo de NFL y UFC: fecha, partido, pick y probabilidad congelada antes del juego.");
  }
})();
