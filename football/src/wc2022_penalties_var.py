#!/usr/bin/env python3
"""
Penales (y el hueco del VAR) — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data. Competencia 43, temporada 106; eventos
cacheados en football/cache/ (periodos 1-4; tanda periodo 5 aparte).

Método (propio, declarado)
--------------------------
- Penal en juego = tiro shot.type Penalty en periodos 1-4. Se cruza
  con la falta foul_committed.penalty previa del mismo partido para
  tipo de falta (mano u otra), tarjeta y demora falta->tiro en
  segundos (timestamps del evento). La demora es un PROXY de revisión/
  protesta/organización: NO identifica al VAR.
- BLOQUEO VAR (rotulado): el inventario de tipos de evento de los 64
  partidos no contiene ningún tipo VAR ni corrección arbitral; no se
  puede contar revisiones, overturns ni penales concedidos/retirados
  por VAR desde esta fuente. Cero números VAR inventados.
- Estado del marcador antes del penal (goles de tiro + autogoles en
  orden de eventos), fase, minuto, equipo a favor/en contra, lanzador,
  colocación (end_location y: izquierda <38, centro 38-42, derecha
  >42 en coordenadas StatsBomb, portería centrada en y=40).
- Conversión contra el xG fijo de StatsBomb para penal (0.7835) con
  intervalo de Wilson 95%. Tanda (periodo 5) separada: conversión,
  orden de lanzamiento y ganador de la tanda.

Límites: 23 penales en juego (muestra pequeña; los cortes son
descriptivos). Sin VAR en eventos (arriba). El xG de penal es de
StatsBomb, no propio.

Uso: python3 football/src/wc2022_penalties_var.py [--refresh]
Salida: docs/data/wc2022_penalties.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def fetch_json(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def load(name, remote, refresh):
    dest = CACHE / name
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    data = fetch_json(remote)
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(data, f)
    return data


def secs(ts):
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def wilson(k, n):
    if not n:
        return [None, None]
    p, z = k / n, 1.96
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 3), round(c + h, 3)]


def summ(rows):
    n = len(rows); g = sum(r["goal"] for r in rows)
    return {"pens": n, "goals": g, "conversion": round(g / n, 3) if n else None,
            "wilson95": wilson(g, n)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    matches = load("matches_43_106.json.gz", "matches/43/106.json", args.refresh)
    pens, shootout, types = [], [], Counter()
    total_goals = sum(m["home_score"] + m["away_score"] for m in matches)
    for m in matches:
        ev = load(f"events_{m['match_id']}.json.gz", f"events/{m['match_id']}.json", args.refresh)
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        score = Counter(); fouls = []
        kick_no = Counter()
        for e in ev:
            t = e["type"]["name"]; types[t] += 1
            if t == "Foul Committed" and e.get("foul_committed", {}).get("penalty"):
                fouls.append(e)
            if t == "Own Goal For":
                score[e["team"]["name"]] += 1
            if t != "Shot":
                continue
            shot = e["shot"]; out = shot["outcome"]["name"]
            if e["period"] == 5:
                kick_no[e["team"]["name"]] += 1
                shootout.append({"match_id": m["match_id"], "team": e["team"]["name"],
                                 "taker": e["player"]["name"], "outcome": out,
                                 "goal": out == "Goal", "kick_no_team": kick_no[e["team"]["name"]],
                                 "home": home, "away": away})
                continue
            if shot["type"]["name"] == "Penalty":
                team = e["team"]["name"]; opp = away if team == home else home
                foul = fouls[-1] if fouls else None
                delay = None
                if foul and foul["period"] == e["period"]:
                    delay = round(secs(e["timestamp"]) - secs(foul["timestamp"]), 1)
                y = shot["end_location"][1] if shot.get("end_location") else None
                pens.append({
                    "match_id": m["match_id"], "date": m["match_date"],
                    "stage": m["competition_stage"]["name"], "minute": e["minute"],
                    "team": team, "opp": opp, "taker": e["player"]["name"],
                    "outcome": out, "goal": out == "Goal", "xg": shot["statsbomb_xg"],
                    "score_for": score[team], "score_against": score[opp],
                    "state": "ganando" if score[team] > score[opp] else
                             "perdiendo" if score[team] < score[opp] else "empatado",
                    "foul_type": (foul.get("foul_committed", {}).get("type", {}) or {}).get("name") if foul else None,
                    "foul_card": (foul.get("foul_committed", {}).get("card", {}) or {}).get("name") if foul else None,
                    "delay_s": delay, "end_y": y,
                    "placement": None if y is None else "izquierda" if y < 38 else "derecha" if y > 42 else "centro",
                    "body_part": shot["body_part"]["name"]})
            if out == "Goal":
                score[e["team"]["name"]] += 1
    pens.sort(key=lambda r: (r["date"], r["minute"]))
    def by(key):
        g = defaultdict(list)
        for r in pens: g[r[key]].append(r)
        return [{"group": k, **summ(v)} for k, v in sorted(g.items(), key=lambda kv: -len(kv[1]))]
    minute_bands = []
    for lo, hi, lab in [(0, 30, "0-30"), (30, 60, "30-60"), (60, 90, "60-90"), (90, 999, "90+")]:
        minute_bands.append({"group": lab, **summ([r for r in pens if lo <= r["minute"] < hi])})
    delay_bands = []
    for lo, hi, lab in [(0, 90, "<90 s"), (90, 150, "90-150 s"), (150, 9999, "150+ s")]:
        delay_bands.append({"group": lab, **summ([r for r in pens if r["delay_s"] is not None and lo <= r["delay_s"] < hi])})
    teams = []
    for team in sorted({r["team"] for r in pens} | {r["opp"] for r in pens}):
        f = [r for r in pens if r["team"] == team]; a = [r for r in pens if r["opp"] == team]
        teams.append({"team": team, "for": len(f), "for_goals": sum(r["goal"] for r in f),
                      "against": len(a), "against_goals": sum(r["goal"] for r in a),
                      "net_pens": len(f) - len(a)})
    teams.sort(key=lambda r: (-r["net_pens"], -r["for"]))
    takers = []
    g = defaultdict(list)
    for r in pens: g[r["taker"]].append(r)
    for name, v in g.items():
        takers.append({"taker": name, "team": v[0]["team"], **summ(v)})
    takers.sort(key=lambda r: (-r["pens"], -r["goals"]))
    # Tandas: ganador y primer equipo en lanzar
    so_matches = {}
    for s in shootout:
        so_matches.setdefault(s["match_id"], []).append(s)
    so_first_wins = 0; so_detail = []
    for mid, kicks in so_matches.items():
        goals = Counter(k["team"] for k in kicks if k["goal"])
        winner = max(goals, key=lambda t: goals[t])
        first_team = kicks[0]["team"]
        so_first_wins += winner == first_team
        so_detail.append({"match_id": mid, "home": kicks[0]["home"], "away": kicks[0]["away"],
                          "score": dict(goals), "winner": winner, "first_team": first_team,
                          "kicks": len(kicks)})
    by_kick = []
    for k in range(1, 7):
        v = [s for s in shootout if s["kick_no_team"] == k]
        if v: by_kick.append({"group": f"lanzamiento {k}", **summ(v)})
    delays = sorted(r["delay_s"] for r in pens if r["delay_s"] is not None)
    out = {
        "meta": {"source": "StatsBomb open data (no comercial, con atribución)",
                 "matches": len(matches), "total_goals": total_goals,
                 "pens": len(pens), "pen_goals": sum(r["goal"] for r in pens),
                 "conversion": round(sum(r["goal"] for r in pens) / len(pens), 3),
                 "wilson95": wilson(sum(r["goal"] for r in pens), len(pens)),
                 "pen_xg": pens[0]["xg"], "expected_goals": round(sum(r["xg"] for r in pens), 2),
                 "pen_goal_share": round(sum(r["goal"] for r in pens) / total_goals, 4),
                 "matches_with_pen": len({r["match_id"] for r in pens}),
                 "delay_median_s": statistics.median(delays),
                 "delay_max_s": max(delays),
                 "var_blocker": "Sin tipo de evento VAR en los 64 partidos: no se pueden contar revisiones ni overturns desde StatsBomb open data. La demora falta->tiro es proxy, no identificación VAR.",
                 "event_types": dict(types.most_common())},
        "pens": pens, "by_stage": by("stage"), "by_state": by("state"),
        "by_placement": by("placement"), "by_minute": minute_bands,
        "by_delay": delay_bands, "teams": teams, "takers": takers,
        "shootout": {"kicks": len(shootout), "goals": sum(s["goal"] for s in shootout),
                     "conversion": round(sum(s["goal"] for s in shootout) / len(shootout), 3),
                     "matches": len(so_matches), "first_team_wins": so_first_wins,
                     "by_kick": by_kick, "detail": so_detail,
                     "outcomes": dict(Counter(s["outcome"] for s in shootout))},
    }
    dest = REPO / "docs" / "data" / "wc2022_penalties.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("by_state", out["by_state"]); print("by_delay", delay_bands)
    print("shootout", out["shootout"]["kicks"], out["shootout"]["conversion"], so_first_wins, "/", len(so_matches))


if __name__ == "__main__":
    main()
