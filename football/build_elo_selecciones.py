#!/usr/bin/env python3
"""Elo de selecciones + simulación Monte Carlo del Mundial 2026.

Datos: martj42/international_results (results.csv), licencia CC0 1.0
(verificado en el archivo LICENSE del repo). Se descarga a
football/cache/international_results.csv si no existe (usa --refresh
para volver a bajarlo).

Corte del Elo: 2026-06-10, el día antes del inicio del Mundial 2026.
Así la simulación es "como se veía antes del torneo" y no filtra el
resultado real (el torneo ya se jugó cuando se publicó esta página).

Salidas:
  docs/futbol/elo-selecciones.html       (página)
  docs/futbol/elo-selecciones-data.js    (window.ELO_DATA = {...})
  docs/futbol/elo-selecciones.js         (render de barras y tabla)

Solo biblioteca estándar.
"""
import csv
import json
import math
import random
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "football" / "cache" / "international_results.csv"
OUT_DIR = ROOT / "docs" / "futbol"
URL = "https://raw.githubusercontent.com/martj42/international_results/master/results.csv"

CUTOFF = "2026-06-10"          # día antes del partido inaugural (2026-06-11)
N_SIMS = 10_000
SEED = 20260611
HOME_ADV = 100                 # puntos Elo al local si la sede no es neutral
HOST_BONUS = 60                # bonus Elo de anfitrión dentro de la simulación
BASE_GOALS = 1.35              # goles esperados por equipo con Elo igualado
GOAL_SCALE = 550.0             # cada ~550 puntos Elo multiplican goles por e

CONTINENTAL = {
    "UEFA Euro", "Copa América", "African Cup of Nations", "AFC Asian Cup",
    "Gold Cup", "OFC Nations Cup", "Confederations Cup",
}

# Grupos reales del Mundial 2026 (sorteo + repechajes de marzo 2026).
# Nombres tal como aparecen en results.csv.
GROUPS = {
    "A": ["Mexico", "South Africa", "South Korea", "Czech Republic"],
    "B": ["Canada", "Bosnia and Herzegovina", "Qatar", "Switzerland"],
    "C": ["Brazil", "Morocco", "Haiti", "Scotland"],
    "D": ["United States", "Paraguay", "Australia", "Turkey"],
    "E": ["Germany", "Curaçao", "Ivory Coast", "Ecuador"],
    "F": ["Netherlands", "Japan", "Sweden", "Tunisia"],
    "G": ["Belgium", "Egypt", "Iran", "New Zealand"],
    "H": ["Spain", "Cape Verde", "Saudi Arabia", "Uruguay"],
    "I": ["France", "Senegal", "Iraq", "Norway"],
    "J": ["Argentina", "Algeria", "Austria", "Jordan"],
    "K": ["Portugal", "DR Congo", "Uzbekistan", "Colombia"],
    "L": ["England", "Croatia", "Ghana", "Panama"],
}
HOSTS = {"Mexico", "United States", "Canada"}

ES = {
    "Spain": "España", "Argentina": "Argentina", "France": "Francia",
    "England": "Inglaterra", "Brazil": "Brasil", "Colombia": "Colombia",
    "Portugal": "Portugal", "Ecuador": "Ecuador", "Netherlands": "Países Bajos",
    "Germany": "Alemania", "Japan": "Japón", "Morocco": "Marruecos",
    "Mexico": "México", "Uruguay": "Uruguay", "Norway": "Noruega",
    "Croatia": "Croacia", "Turkey": "Turquía", "Belgium": "Bélgica",
    "Switzerland": "Suiza", "Italy": "Italia", "Denmark": "Dinamarca",
    "Senegal": "Senegal", "United States": "Estados Unidos",
    "South Korea": "Corea del Sur", "Czech Republic": "Chequia",
    "South Africa": "Sudáfrica", "Canada": "Canadá",
    "Bosnia and Herzegovina": "Bosnia y Herzegovina", "Qatar": "Catar",
    "Haiti": "Haití", "Scotland": "Escocia", "Paraguay": "Paraguay",
    "Australia": "Australia", "Curaçao": "Curazao",
    "Ivory Coast": "Costa de Marfil", "Sweden": "Suecia", "Tunisia": "Túnez",
    "Egypt": "Egipto", "Iran": "Irán", "New Zealand": "Nueva Zelanda",
    "Cape Verde": "Cabo Verde", "Saudi Arabia": "Arabia Saudita",
    "Iraq": "Irak", "Algeria": "Argelia", "Austria": "Austria",
    "Jordan": "Jordania", "DR Congo": "RD del Congo",
    "Uzbekistan": "Uzbekistán", "Ghana": "Ghana", "Panama": "Panamá",
}


def k_factor(tournament):
    """Peso del partido: un Mundial mueve más que un amistoso."""
    if tournament == "FIFA World Cup":
        return 60
    if tournament in CONTINENTAL:
        return 50
    if "qualification" in tournament or "Nations League" in tournament:
        return 40
    if tournament == "Friendly":
        return 20
    return 30


def expected(dr):
    """Resultado esperado (1 = victoria segura, 0.5 = parejo)."""
    return 1.0 / (1.0 + 10.0 ** (-dr / 400.0))


def load_rows(refresh=False):
    if refresh or not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        print(f"descargando {URL}")
        urllib.request.urlretrieve(URL, CACHE)
    with open(CACHE, newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["date"] <= CUTOFF]


def compute_elo(rows):
    rating = defaultdict(lambda: 1500.0)
    played = Counter()
    last = {}
    for r in rows:
        h, a = r["home_team"], r["away_team"]
        hs, as_ = int(r["home_score"]), int(r["away_score"])
        dr = rating[h] - rating[a] + (0 if r["neutral"] == "TRUE" else HOME_ADV)
        score = 1.0 if hs > as_ else 0.5 if hs == as_ else 0.0
        gd = abs(hs - as_)
        # Ganar por goleada suma un poco más (fórmula clásica de eloratings).
        g = 1.0 if gd <= 1 else 1.5 if gd == 2 else (11 + gd) / 8.0
        delta = k_factor(r["tournament"]) * g * (score - expected(dr))
        rating[h] += delta
        rating[a] -= delta
        played[h] += 1
        played[a] += 1
        last[h] = last[a] = r["date"]
    return rating, played, last


def poisson(rng, lam):
    # Knuth; lam es pequeño (< ~4), alcanza.
    limit = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= limit:
            return k
        k += 1


def sim_match(rng, elo, t1, t2):
    """Marcador simulado con goles Poisson según la diferencia de Elo."""
    dr = (elo[t1] + (HOST_BONUS if t1 in HOSTS else 0)) - \
         (elo[t2] + (HOST_BONUS if t2 in HOSTS else 0))
    lam1 = BASE_GOALS * math.exp(dr / GOAL_SCALE)
    lam2 = BASE_GOALS * math.exp(-dr / GOAL_SCALE)
    return poisson(rng, lam1), poisson(rng, lam2), dr


def sim_knockout(rng, elo, t1, t2):
    g1, g2, dr = sim_match(rng, elo, t1, t2)
    if g1 != g2:
        return t1 if g1 > g2 else t2
    # Empate: prórroga y penales se resumen en la probabilidad Elo.
    return t1 if rng.random() < expected(dr) else t2


# Orden de siembra estándar de un cuadro de 32 (1 contra 32, 16 contra 17...)
BRACKET_ORDER = [1, 32, 16, 17, 8, 25, 9, 24, 4, 29, 13, 20, 5, 28, 12, 21,
                 2, 31, 15, 18, 7, 26, 10, 23, 3, 30, 14, 19, 6, 27, 11, 22]


def simulate(rng, elo):
    reach = {t: Counter() for g in GROUPS.values() for t in g}
    for _ in range(N_SIMS):
        winners, runners, thirds = [], [], []
        for teams in GROUPS.values():
            stats = {t: [0, 0, 0] for t in teams}  # puntos, dif. gol, goles
            for i in range(4):
                for j in range(i + 1, 4):
                    t1, t2 = teams[i], teams[j]
                    g1, g2, _ = sim_match(rng, elo, t1, t2)
                    stats[t1][1] += g1 - g2; stats[t1][2] += g1
                    stats[t2][1] += g2 - g1; stats[t2][2] += g2
                    if g1 > g2:
                        stats[t1][0] += 3
                    elif g2 > g1:
                        stats[t2][0] += 3
                    else:
                        stats[t1][0] += 1; stats[t2][0] += 1
            # Desempate: puntos, diferencia, goles y sorteo (sin fair play).
            table = sorted(teams, key=lambda t: (stats[t], rng.random()),
                           reverse=True)
            winners.append((stats[table[0]], table[0]))
            runners.append((stats[table[1]], table[1]))
            thirds.append((stats[table[2]], table[2]))
        # Clasifican 1º y 2º de cada grupo + los 8 mejores terceros.
        thirds.sort(key=lambda x: (x[0], rng.random()), reverse=True)
        qualified = winners + runners + thirds[:8]
        # Siembra simplificada: primero los 12 ganadores de grupo (por su
        # campaña), luego los segundos y luego los terceros. No es la
        # asignación oficial FIFA de terceros a llaves.
        seeded = []
        for tier in (qualified[:12], qualified[12:24], qualified[24:]):
            seeded += [t for _, t in sorted(
                tier, key=lambda x: (x[0], rng.random()), reverse=True)]
        alive = [seeded[s - 1] for s in BRACKET_ORDER]
        for stage in ("r32", "r16", "qf", "sf", "final"):
            for t in alive:
                reach[t][stage] += 1
            alive = [sim_knockout(rng, elo, alive[i], alive[i + 1])
                     for i in range(0, len(alive), 2)]
        reach[alive[0]]["champion"] += 1
    return reach


RENDER_JS = r'''"use strict";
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
'''


def header_html():
    """Reusa la cabecera y navegación de una página existente de la sección."""
    src = (OUT_DIR / "primer-gol.html").read_text(encoding="utf-8")
    header = src[src.index("<header"):src.index("</header>") + len("</header>")]
    import re
    header = re.sub(r'<p class="dateline">.*?</p>',
                    '<p class="dateline">Fútbol · Selecciones · Elo y Mundial 2026 '
                    'simulado 10.000 veces · Publicado</p>', header, flags=re.S)
    return header


def page_html(data):
    top = data["top"]
    champ = sorted(data["teams"], key=lambda r: -r["champion"])
    fav, second, mex = champ[0], champ[1], next(
        r for r in data["teams"] if r["name"] == "México")
    pct = lambda v: f"{100 * v:.1f}%"
    title = "Elo de selecciones y el Mundial 2026 simulado 10.000 veces"
    desc = ("Qué es el Elo explicado simple, el ranking de selecciones antes "
            "del Mundial 2026 y 10.000 simulaciones del torneo de 48 equipos.")
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Sports Analytics</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#f4efe3">
<meta property="og:title" content="{title} · Sports Analytics">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,700;0,9..144,900;1,9..144,400&amp;family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&amp;family=IBM+Plex+Mono:wght@400;500;700&amp;display=swap" rel="stylesheet">
<link rel="canonical" href="https://eeramos.github.io/sports-analytics/futbol/elo-selecciones.html">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../style.css">
</head>
<body>
<a class="skip-link" href="#contenido">Saltar al contenido</a>
{header_html()}
<main id="contenido">
  <section class="lede"><h1 class="small">Un número de fuerza por selección, y el Mundial jugado 10.000 veces.</h1>
    <div class="lede-grid">
      <p class="standfirst">El Elo es un número de fuerza: ganar a un fuerte suma más que ganar a un débil, y perder con un débil resta más que perder con un fuerte. Con {data["matches"]:,} partidos de selecciones desde 1872 calculamos ese número para cada equipo al 10 de junio de 2026, justo antes del Mundial. {top[0]["name"]} llegó como la más fuerte ({top[0]["elo"]}), seguida de {top[1]["name"]} ({top[1]["elo"]}) y {top[2]["name"]} ({top[2]["elo"]}). Después jugamos el torneo de 48 equipos 10.000 veces en la computadora: {fav["name"]} fue campeón en {pct(fav["champion"])} de las simulaciones y {second["name"]} en {pct(second["champion"])}. México, anfitrión, levantó la copa en {pct(mex["champion"])}.</p>
      <aside class="verdict" aria-label="El veredicto"><h2>El veredicto</h2>
      <p>Ni la selección más fuerte gana este torneo mucho más de 1 de cada 4 veces. Son 8 partidos seguidos sin fallar: un mal día, un penal o un empate que se va a la tanda y se acabó. Por eso las probabilidades de campeón se reparten entre muchos, y por eso esto es una simulación para entender el formato, no una predicción ni consejo de apuestas.</p></aside>
    </div></section>
  <dl class="kpi-strip" aria-label="Cifras clave"><div class="kpi"><dt>Elo más alto</dt><dd>{top[0]["elo"]}</dd><p class="kpi-note">{top[0]["name"]}, antes del Mundial</p></div><div class="kpi"><dt>Favorito simulado</dt><dd>{pct(fav["champion"])}</dd><p class="kpi-note">{fav["name"]} campeón en 10.000 torneos</p></div><div class="kpi"><dt>Partidos en el Elo</dt><dd>{data["matches"]:,}</dd><p class="kpi-note">selecciones, 1872–2026</p></div><div class="kpi"><dt>México campeón</dt><dd>{pct(mex["champion"])}</dd><p class="kpi-note">con bonus de anfitrión</p></div></dl>
  <div class="notice" role="note"><strong>Simulación, no predicción:</strong><p>el Elo se cortó el 10 de junio de 2026, antes del primer partido, para no usar el resultado real del torneo (que ya se jugó). El modelo solo sabe la fuerza histórica de cada selección: no sabe de lesiones, convocatorias ni del momento de cada jugador. No es consejo de apuestas.</p></div>
  <section><div class="section-head"><h2>El ranking Elo antes del Mundial</h2>
    <p>Las 20 selecciones con el número más alto. Una diferencia de 100 puntos significa que el favorito gana unas 2 de cada 3 veces que se cruzan (contando el empate como medio punto). De 200, unas 3 de cada 4.</p></div>
    <div id="elo-top"></div></section>
  <section class="controls" aria-label="Vista"><fieldset><legend>Vista</legend><label><input type="radio" name="elo-view" value="champion" checked> Probabilidad de campeón</label><label><input type="radio" name="elo-view" value="final"> Llegar a la final</label><label><input type="radio" name="elo-view" value="sf"> Llegar a semifinales</label></fieldset></section>
  <p class="filter-note" id="elo-view-note" role="status"></p>
  <section><div class="section-head"><h2>El Mundial 2026, jugado 10.000 veces</h2>
    <p>Grupos reales del torneo (12 grupos de 4; pasan los dos primeros y los 8 mejores terceros). Cada partido se simula con goles según la diferencia de Elo.</p></div>
    <div id="elo-bars"></div></section>
  <section><div class="section-head"><h2>Las 48 selecciones</h2>
    <p>Elo antes del torneo y qué tan lejos llegó cada una en la simulación. Ordenable tocando los encabezados.</p></div>
    <div class="table-scroll"><table id="elo-table"><caption class="chart-note">Elo y probabilidades simuladas, Mundial 2026 (10.000 torneos)</caption><thead><tr><th scope="col">Selección</th><th scope="col">Grupo</th><th scope="col" class="num sortable" data-key="elo">Elo</th><th scope="col" class="num sortable" data-key="sf">Semifinal</th><th scope="col" class="num sortable" data-key="final">Final</th><th scope="col" class="num sortable" data-key="champion">Campeón</th></tr></thead><tbody></tbody></table></div></section>
  <section class="reading"><h2>Cómo leerlo</h2><div class="reading-cols"><p><strong>El número manda, pero poco.</strong> {top[0]["name"]} y {top[1]["name"]} llegaron separadas por {top[0]["elo"] - top[1]["elo"]} puntos: si se cruzaban, era casi un volado con leve ventaja. La distancia grande está entre la élite y el resto: del 1º al 20º hay {top[0]["elo"] - top[19]["elo"]} puntos.</p><p><strong>El formato nuevo reparte.</strong> Con 48 equipos y dieciseisavos, el campeón juega 8 partidos. Cada ronda extra es una moneda más que el favorito tiene que ganar, y los mejores terceros le dan segunda vida a selecciones medianas.</p><p><strong>Ser anfitrión ayuda, no alcanza.</strong> México, Estados Unidos y Canadá recibieron un bonus de fuerza en la simulación por jugar en casa. Aun así, ninguno pasa de un dígito bajo como campeón: el bonus mueve partidos, no torneos enteros.</p></div></section>
  <section class="method"><h2>Metodología y límites</h2><ul>
    <li><strong>Datos:</strong> resultados de selecciones masculinas de martj42/international_results (GitHub), licencia CC0 1.0 (dominio público), {data["matches"]:,} partidos entre 1872 y el 10 de junio de 2026. Los partidos del Mundial 2026 quedan fuera a propósito.</li>
    <li><strong>Elo:</strong> todas arrancan en 1.500. Cada partido mueve puntos según lo inesperado del resultado: Mundial pesa 60, torneo continental 50, eliminatoria y Nations League 40, otro torneo 30, amistoso 20; ganar por goleada suma un poco más y jugar de local vale +100 si la sede no es neutral.</li>
    <li><strong>Simulación:</strong> 10.000 torneos con semilla fija (20260611), grupos reales. Los goles de cada partido salen de una distribución de Poisson: con Elo igualado, 1.35 goles esperados por equipo; cada 550 puntos de ventaja multiplican los goles esperados por e (≈2.72) y dividen los del rival. En eliminatoria, si hay empate, avanza quien gane el volado ponderado por Elo (prórroga y penales resumidos). Anfitriones: +60 Elo.</li>
    <li><strong>Simplificaciones declaradas:</strong> el cuadro de dieciseisavos se siembra por campaña en grupos (ganadores, segundos, terceros) y no usa la asignación oficial FIFA de terceros a llaves; el desempate en grupos es puntos, diferencia, goles y sorteo, sin fair play ni duelos directos.</li>
    <li><strong>Reproducible:</strong> <span class="mono">football/build_elo_selecciones.py</span> → esta página y <span class="mono">elo-selecciones-data.js</span>.</li>
    <li><strong>Límite honesto:</strong> el Elo no ve plantillas, lesiones ni forma reciente más allá de los resultados; una selección que cambió de generación puede estar mal medida. Simulación educativa, no predicción ni consejo de apuestas.</li>
  </ul></section>
</main>
<footer>
  <div class="rule-double" aria-hidden="true"></div>
  <p class="foot-name">Sports Analytics — Eduardo Ramos, CFA</p>
  <nav aria-label="Proyectos hermanos">
    <a href="https://github.com/EERamos/sports-analytics">Repositorio en GitHub</a>
    <a href="https://eeramos.github.io/finance-analytics/">Finance Analytics</a>
    <a href="https://eeramos.github.io/sports-finance-analytics/">Sports + Finance</a>
  </nav>
  <p class="foot-note">Datos: martj42/international_results (CC0 1.0, dominio público). Fines educativos; simulación, no es consejo de apuestas.</p>
  <p class="foot-sources">Fuentes y licencias del sitio: StatsBomb open data (no comercial, con atribución) · martj42 international results (CC0) · nflverse (CC-BY 4.0) · Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0) · Baseball Savant / Statcast. Código y datos reproducibles en el repositorio.</p>
</footer>
<script src="../common.js"></script>
<script src="elo-selecciones-data.js"></script>
<script src="elo-selecciones.js"></script>
</body>
</html>
'''


def main():
    rows = load_rows(refresh="--refresh" in sys.argv)
    elo, played, last = compute_elo(rows)
    rng = random.Random(SEED)
    reach = simulate(rng, elo)

    teams = []
    for group, members in GROUPS.items():
        for t in members:
            c = reach[t]
            teams.append({
                "name": ES.get(t, t), "group": group,
                "elo": round(elo[t]),
                "r32": round(c["r32"] / N_SIMS, 4),
                "r16": round(c["r16"] / N_SIMS, 4),
                "qf": round(c["qf"] / N_SIMS, 4),
                "sf": round(c["sf"] / N_SIMS, 4),
                "final": round(c["final"] / N_SIMS, 4),
                "champion": round(c["champion"] / N_SIMS, 4),
            })
    top = [{"name": ES.get(t, t), "elo": round(v), "played": played[t]}
           for t, v in sorted(elo.items(), key=lambda kv: -kv[1])
           if last[t] >= "2024-01-01"][:20]
    data = {"cutoff": CUTOFF, "matches": len(rows), "sims": N_SIMS,
            "seed": SEED, "top": top, "teams": teams}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "elo-selecciones-data.js").write_text(
        "window.ELO_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    (OUT_DIR / "elo-selecciones.js").write_text(RENDER_JS, encoding="utf-8")
    (OUT_DIR / "elo-selecciones.html").write_text(page_html(data),
                                                  encoding="utf-8")

    print(f"partidos hasta {CUTOFF}: {len(rows):,}")
    print("top Elo:", [(r["name"], r["elo"]) for r in top[:10]])
    print("campeón %:", [(r["name"], round(100 * r["champion"], 1))
                          for r in sorted(teams, key=lambda r: -r["champion"])[:10]])
    print("suma campeón:", round(sum(r["champion"] for r in teams), 4),
          "| suma final:", round(sum(r["final"] for r in teams), 4),
          "| suma semifinal:", round(sum(r["sf"] for r in teams), 4))


if __name__ == "__main__":
    main()
