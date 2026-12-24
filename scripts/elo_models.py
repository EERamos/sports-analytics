#!/usr/bin/env python3
"""Elo propio: NFL + NBA + UFC. Solo biblioteca estándar.

Fuentes licenciadas ya usadas en el repo:
- NFL: nflverse open data (CC BY 4.0), release `schedules` (games.csv),
  resultados y calendario desde 2015.
- NBA: BoxScore Lab (CC BY 4.0), team-game-results 2022-23 a 2026-27.
  Esa fuente no trae calendario futuro: la NBA entra al registro cuando
  haya fixtures licenciados; no se inventan partidos.
- UFC: Cage Nightly UFC Analytics Open Data (CC BY 4.0, DOI
  10.5281/zenodo.24786143). El dataset NO trae historial pelea a pelea,
  así que no existe backtest honesto posible: el Elo UFC arranca el
  2026-12-13 sembrado con el rating publicado por Cage Nightly (atribuido)
  y desde ahí se actualiza con nuestra regla. Las predicciones UFC del
  registro son hacia adelante, sobre las peleas anunciadas en su log.

Parámetros fijados a priori (no optimizados contra el backtest):
- NFL: inicial 1500, K=20, ventaja local +48 (0 en sede neutral),
  regresión de 1/3 hacia 1500 al cambiar de temporada, multiplicador por
  margen tipo FiveThirtyEight ln(|m|+1)*2.2/(2.2+0.001*diff_ganador).
- NBA: inicial 1500, K=20, ventaja local +65, regresión 25% por temporada,
  multiplicador por margen ln(|m|+1)/ln(13) acotado a [0.5, 1.6].
- UFC: semilla = rating Cage Nightly, K=32, x1.25 si la victoria es por
  finalización (KO/TKO o sumisión), x1.0 por decisión, sin ventaja local.

Backtest = walk-forward: cada partido se predice con el Elo previo a ese
partido y luego se actualiza. Nada de mirar el futuro.

Registro público (docs/data/elo_registry.json): predicciones congeladas
antes del evento. Este script solo AGREGA entradas nuevas por id; nunca
reescribe una probabilidad ni un resultado ya registrado.

Uso: python3 scripts/elo_models.py
Salidas: docs/data/elo.json, docs/data/elo_registry.json
Cachés gitignored: nfl/cache/games.csv, nba/cache/, ufc/cache/
"""
from __future__ import annotations

import csv
import io
import json
import math
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Mapping
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
UA = {"User-Agent": "sports-analytics/1.0 (elo)"}

NFL_TEAMS = {
    "ARI": "Arizona Cardinals", "ATL": "Atlanta Falcons", "BAL": "Baltimore Ravens",
    "BUF": "Buffalo Bills", "CAR": "Carolina Panthers", "CHI": "Chicago Bears",
    "CIN": "Cincinnati Bengals", "CLE": "Cleveland Browns", "DAL": "Dallas Cowboys",
    "DEN": "Denver Broncos", "DET": "Detroit Lions", "GB": "Green Bay Packers",
    "HOU": "Houston Texans", "IND": "Indianapolis Colts", "JAX": "Jacksonville Jaguars",
    "KC": "Kansas City Chiefs", "LA": "Los Angeles Rams", "LAC": "Los Angeles Chargers",
    "LV": "Las Vegas Raiders", "MIA": "Miami Dolphins", "MIN": "Minnesota Vikings",
    "NE": "New England Patriots", "NO": "New Orleans Saints", "NYG": "New York Giants",
    "NYJ": "New York Jets", "PHI": "Philadelphia Eagles", "PIT": "Pittsburgh Steelers",
    "SEA": "Seattle Seahawks", "SF": "San Francisco 49ers", "TB": "Tampa Bay Buccaneers",
    "TEN": "Tennessee Titans", "WAS": "Washington Commanders",
}


def fetch_csv(url: str, cache: Path) -> list[dict]:
    if cache.exists():
        text = cache.read_text(encoding="utf-8")
    else:
        req = urllib.request.Request(url, headers=UA)
        text = urllib.request.urlopen(req, timeout=120).read().decode("utf-8")
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(text, encoding="utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def expected(diff: float) -> float:
    return 1.0 / (1.0 + 10 ** (-diff / 400.0))


def score_backtest(rows: list[tuple[float, float]]) -> dict:
    """rows: (prob_local, resultado_local 1/0/0.5)."""
    n = len(rows)
    acc = sum(1.0 if (p > 0.5) == (y > 0.5) else 0.5 if y == 0.5 else 0.0
              for p, y in rows) / n
    brier = sum((p - y) ** 2 for p, y in rows) / n
    ll = -sum(y * math.log(max(p, 1e-9)) + (1 - y) * math.log(max(1 - p, 1e-9))
              for p, y in rows) / n
    return {"n": n, "accuracy": round(acc, 4), "brier": round(brier, 4),
            "log_loss": round(ll, 4)}


# ---------------------------------------------------------------- NFL
RONDAS_NFL = {"WC": "Comodines", "DIV": "Ronda divisional",
              "CON": "Final de conferencia", "SB": "Super Bowl"}


ESTE = ZoneInfo("America/New_York")  # nflverse da los horarios en hora del Este
DIAS_ADELANTE = 14  # el Super Bowl se juega dos semanas después de las finales de conferencia


def inicio_nfl(g: Mapping[str, str]) -> datetime:
    """Hora de inicio del partido. Si todavía no tiene hora, cuenta desde el principio del día."""
    return datetime.fromisoformat(f"{g['gameday']}T{g['gametime'] or '00:00'}").replace(tzinfo=ESTE)


def proxima_jornada_nfl(juegos: Iterable[dict[str, str]], ahora: datetime) -> list[dict[str, str]]:
    """Partidos que toca predecir: los que no han empezado de la semana más próxima.

    Si la semana anterior sigue en juego no devuelve nada, porque sus resultados cambian el modelo.
    Un partido sin marcador un día después de empezar (suspendido o sin capturar) ya no detiene al resto.
    """
    sin_marcador = [g for g in juegos if not g["home_score"]]
    limite = ahora + timedelta(days=DIAS_ADELANTE)
    por_empezar = sorted((g for g in sin_marcador if ahora < inicio_nfl(g) <= limite), key=inicio_nfl)
    if not por_empezar:
        return []
    semana = por_empezar[0]["week"]
    en_juego = [g for g in sin_marcador if ahora - timedelta(days=1) < inicio_nfl(g) <= ahora]
    if any(g["week"] != semana for g in en_juego):
        return []
    return [g for g in por_empezar if g["week"] == semana]


def nfl(ahora: datetime) -> dict:
    games = fetch_csv(
        "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv",
        REPO / "nfl/cache/games.csv")
    games = [g for g in games if int(g["season"]) >= 2015]
    games.sort(key=lambda g: (g["gameday"], g["game_id"]))
    elo: dict[str, float] = defaultdict(lambda: 1500.0)
    season_seen = None
    backtest: dict[str, list] = defaultdict(list)
    home_always: dict[str, list] = defaultdict(list)
    record: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    last_played = None
    for g in games:
        season = int(g["season"])
        if season_seen is not None and season != season_seen:
            for t in list(elo):
                elo[t] = elo[t] * 2 / 3 + 1500.0 / 3
            record.clear()
        season_seen = season
        if not g["home_score"]:
            continue
        home, away = g["home_team"], g["away_team"]
        hs, as_ = int(g["home_score"]), int(g["away_score"])
        hfa = 0.0 if g["location"] == "Neutral" else 48.0
        diff = elo[home] + hfa - elo[away]
        p_home = expected(diff)
        y = 1.0 if hs > as_ else 0.0 if hs < as_ else 0.5
        if season >= 2024:
            backtest[str(season)].append((p_home, y))
            home_always[str(season)].append((1.0, y))
        margin = hs - as_
        winner_diff = diff if margin > 0 else -diff
        mult = math.log(abs(margin) + 1) * 2.2 / (2.2 + 0.001 * winner_diff) if margin else 1.0
        delta = 20.0 * mult * (y - p_home)
        elo[home] += delta
        elo[away] -= delta
        last_played = g["gameday"]
        if season == max(int(x["season"]) for x in games if x["home_score"]):
            for team, gf, ga in ((home, hs, as_), (away, as_, hs)):
                record[team][0 if gf > ga else 1 if gf < ga else 2] += 1
    ratings = sorted(
        ({"team": t, "name": NFL_TEAMS.get(t, t), "elo": round(elo[t]),
          "record": "-".join(map(str, record[t][:2])) + (f"-{record[t][2]}" if record[t][2] else "")}
         for t in NFL_TEAMS),
        key=lambda r: -r["elo"])
    proximos = proxima_jornada_nfl(games, ahora)
    preds = []
    for g in proximos:
        hfa = 0.0 if g["location"] == "Neutral" else 48.0
        diff = elo[g["home_team"]] + hfa - elo[g["away_team"]]
        p = expected(diff)
        preds.append({
            "id": f"nfl-{g['game_id']}", "sport": "NFL", "date": g["gameday"],
            "event": f"{RONDAS_NFL.get(g['game_type'], 'Semana ' + g['week'])} · {g['away_team']} @ {g['home_team']}",
            "matchup": f"{NFL_TEAMS[g['away_team']]} @ {NFL_TEAMS[g['home_team']]}",
            "pick": g["home_team"] if p >= 0.5 else g["away_team"],
            "prob_pick": round(max(p, 1 - p), 4),
            "prob_home": round(p, 4),
            "implied_margin_home": round(diff / 25.0, 1),
        })
    bt = {s: score_backtest(v) for s, v in sorted(backtest.items())}
    bt["2024-2026"] = score_backtest([r for v in backtest.values() for r in v])
    ha = [r for v in home_always.values() for r in v]
    bt["home_always_2024-2026"] = {"n": len(ha),
        "accuracy": round(sum(y for _, y in ha) / len(ha), 4)}
    return {"ratings": ratings, "backtest": bt, "predictions": preds,
            "cutoff": last_played, "pred_week": int(proximos[0]["week"]) if proximos else None,
            "params": {"initial": 1500, "k": 20, "hfa": 48,
                       "season_regression": "1/3 hacia 1500",
                       "margin": "ln(|m|+1)*2.2/(2.2+0.001*diff_ganador)"}}


# ---------------------------------------------------------------- NBA
def nba() -> dict:
    seasons = ["2022-23", "2023-24", "2024-25", "2025-26", "2026-27"]
    elo: dict[str, float] = defaultdict(lambda: 1500.0)
    backtest: dict[str, list] = defaultdict(list)
    record: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    names: dict[str, str] = {}
    last_played = None
    for i, s in enumerate(seasons):
        rows = fetch_csv(f"https://www.boxscorelab.com/downloads/{s}-team-game-results.csv",
                         REPO / f"nba/cache/{s}-team-game-results.csv")
        if i:
            for t in list(elo):
                elo[t] = elo[t] * 0.75 + 1500.0 * 0.25
            record.clear()
        home_rows = sorted((r for r in rows if r["home"] == "True"),
                           key=lambda r: r["game_date"])
        for r in home_rows:
            home, away = r["team"], r["opponent"]
            hs, as_ = int(r["points"]), int(r["opponent_points"])
            diff = elo[home] + 65.0 - elo[away]
            p_home = expected(diff)
            y = 1.0 if hs > as_ else 0.0
            if s in ("2025-26", "2026-27"):
                backtest[s].append((p_home, y))
            mult = min(1.6, max(0.5, math.log(abs(hs - as_) + 1) / math.log(13)))
            delta = 20.0 * mult * (y - p_home)
            elo[home] += delta
            elo[away] -= delta
            last_played = max(last_played or "", r["game_date"])
            if s == seasons[-1]:
                record[home][0 if y else 1] += 1
                record[away][1 if y else 0] += 1
        st = fetch_csv(f"https://www.boxscorelab.com/downloads/{s}-team-standings.csv",
                       REPO / f"nba/cache/{s}-team-standings.csv")
        names.update({r["team"]: r["team_name"] for r in st})
    ratings = sorted(
        ({"team": t, "name": names.get(t, t), "elo": round(elo[t]),
          "record": f"{record[t][0]}-{record[t][1]}"} for t in record),
        key=lambda r: -r["elo"])
    bt = {s: score_backtest(v) for s, v in sorted(backtest.items())}
    bt["2025-2027"] = score_backtest([r for v in backtest.values() for r in v])
    return {"ratings": ratings, "backtest": bt, "predictions": [],
            "cutoff": last_played,
            "params": {"initial": 1500, "k": 20, "hfa": 65,
                       "season_regression": "25% hacia 1500",
                       "margin": "ln(|m|+1)/ln(13), acotado [0.5, 1.6]"}}


# ---------------------------------------------------------------- UFC
def ufc() -> dict:
    base = "https://raw.githubusercontent.com/nightlydata-official/ufc-analytics-open-data/main/data/"
    careers = fetch_csv(base + "careers-fighters.csv", REPO / "ufc/cache/careers-fighters.csv")
    logged = fetch_csv(base + "predictions-logged.csv", REPO / "ufc/cache/predictions-logged.csv")
    seed = {r["name"]: float(r["rating"]) for r in careers}
    ratings = sorted(
        ({"name": r["name"], "division": r["division"], "elo": round(float(r["rating"])),
          "record": f"{r['wins']}-{r['losses']}", "last_fight": r["last_fight"]}
         for r in careers),
        key=lambda r: -r["elo"])[:25]
    preds, excluded = [], 0
    for r in sorted((x for x in logged if x["date"] > TODAY), key=lambda x: x["date"]):
        if r["red"] not in seed or r["blue"] not in seed:
            excluded += 1
            continue
        p_red = expected(seed[r["red"]] - seed[r["blue"]])
        preds.append({
            "id": f"ufc-{r['fight_slug']}", "sport": "UFC", "date": r["date"],
            "event": r["event"],
            "matchup": f"{r['red']} vs {r['blue']}",
            "pick": r["red"] if p_red >= 0.5 else r["blue"],
            "prob_pick": round(max(p_red, 1 - p_red), 4),
            "elo_red": round(seed[r["red"]]), "elo_blue": round(seed[r["blue"]]),
        })
    return {"ratings": ratings, "predictions": preds, "excluded_unseeded": excluded,
            "fighters_n": len(careers),
            "cutoff": max(r["last_fight"] for r in careers),
            "backtest": None,
            "params": {"initial": "rating Cage Nightly al 2026-12-13 (semilla atribuida)",
                       "k": 32, "hfa": 0,
                       "margin": "x1.25 finalización (KO/TKO o sumisión), x1.0 decisión"}}


def main() -> None:
    data = {"generated": TODAY, "nfl": nfl(datetime.now(ESTE)), "nba": nba(), "ufc": ufc()}
    out = REPO / "docs/data/elo.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    reg_path = REPO / "docs/data/elo_registry.json"
    registry = (json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists()
                else {"started": TODAY,
                      "rules": [
                          "Toda predicción se congela antes del evento con su probabilidad; nunca se edita después.",
                          "Si el partido o pelea se cancela o cambia de rival, la entrada queda anulada (void), no borrada.",
                          "La precisión pasada de NFL/NBA es backtest walk-forward, etiquetado como tal; no son predicciones que hiciéramos en su día.",
                          "UFC no tiene backtest: el dataset licenciado no trae historial pelea a pelea. Su prueba es este registro hacia adelante.",
                          "NBA entra al registro cuando la fuente licenciada traiga calendario futuro; hoy no lo trae.",
                      ],
                      "entries": []})
    known = {e["id"] for e in registry["entries"]}
    added = 0
    (REPO / "docs/elo-data.js").write_text(
        "window.ELO_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n"
        "window.ELO_REGISTRY=" + json.dumps(registry, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    for sport in ("nfl", "nba", "ufc"):
        for p in data[sport]["predictions"]:
            if p["id"] not in known:
                registry["entries"].append({**p, "frozen_on": TODAY,
                                            "result": None, "correct": None})
                added += 1
    registry["entries"].sort(key=lambda e: (e["date"], e["id"]))
    reg_path.write_text(json.dumps(registry, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")

    (REPO / "docs/elo-data.js").write_text(
        "window.ELO_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n"
        "window.ELO_REGISTRY=" + json.dumps(registry, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    for sport in ("nfl", "nba", "ufc"):
        d = data[sport]
        top = d["ratings"][0]
        print(sport.upper(), "corte", d["cutoff"], "| Nº1", top.get("name"),
              top["elo"], "| backtest", d["backtest"], "| predicciones",
              len(d["predictions"]))
    print("registro: +", added, "entradas nuevas,", len(registry["entries"]), "total")


if __name__ == "__main__":
    main()
