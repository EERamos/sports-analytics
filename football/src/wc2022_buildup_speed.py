#!/usr/bin/env python3
"""
Velocidad de construcción y directness — Mundial 2022 (64 partidos).

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido.

Verificación de campos: cada evento trae possession (id de la posesión
StatsBomb), possession_team, timestamp y location; los tiros traen
shot.statsbomb_xg y shot.type (Penalty separable). play_pattern separa
Regular Play / From Counter del balón parado. NO hay tracking: la
velocidad es de la posesión (eventos con balón), no de los jugadores.

Método (propio, declarado)
--------------------------
- Posesión = eventos con balón del equipo poseedor (Pass, Carry,
  Dribble, Ball Receipt*, Miscontrol, Dispossessed, Shot, Foul Won,
  Ball Recovery, Interception, Clearance, 50/50, Duel) con location,
  periodo <5. Duración = último - primer evento con balón.
- Universo principal: inicio x<80 (construcción: excluye posesiones
  que nacen ya en el último tercio, donde "rápido" es otra cosa),
  todos los play_pattern (la duración arranca en el primer evento con
  balón, así que la pausa previa al saque no entra; el córner nace en
  x=120 y queda fuera por la regla x<80). Sensibilidad en el JSON:
  solo juego abierto (Regular Play + From Counter), inicio x<80.
- Tramos de duración 0-5/5-10/10-20/20-30/30-45/45+ s: % con tiro,
  xG sin penal por posesión, xG/tiro, goles sin penal, pases medios,
  avance medio (max x - x inicial) y x inicial media. La x inicial
  media por tramo se muestra para que la confusión por zona se vea.
- Directness por equipo: mediana de duración, pases/posesión,
  velocidad de progresión = (max x - x inicial)/max(duración,1)
  (unidades StatsBomb/s, cancha 120) en posesiones de 3+ s, y
  xG/posesión. Índice directo = velocidad de progresión mediana.
- Corte por zona de inicio (propio <40 / medio 40-80) x rápido
  (<=10 s) vs elaborado (>20 s).
Límites: un torneo; duración incluye pausas dentro de la posesión
(faltas, balón fuera breve) porque StatsBomb no marca reloj detenido;
posesiones que terminan en tiro tienden a durar más por construcción
(el tiro llega al final): asociación, no causalidad; xG de StatsBomb.
Uso: python3 football/src/wc2022_buildup_speed.py
Salida: docs/data/wc2022_buildup.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
ON_BALL = {"Pass", "Carry", "Dribble", "Ball Receipt*", "Miscontrol",
           "Dispossessed", "Shot", "Foul Won", "Ball Recovery",
           "Interception", "Clearance", "50/50", "Duel", "Offside"}
OPEN = {"Regular Play", "From Counter"}
BUCKETS = [(0, 5, "0–5 s"), (5, 10, "5–10 s"), (10, 20, "10–20 s"),
           (20, 30, "20–30 s"), (30, 45, "30–45 s"), (45, 1e9, "45+ s")]


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def bucket(d):
    for lo, hi, label in BUCKETS:
        if lo <= d < hi:
            return label
    return BUCKETS[-1][2]


def summarise(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    shots = sum(p["shots"] for p in sel)
    return {"n": n,
            "shot_pct": round(sum(p["shots"] > 0 for p in sel) / n, 4),
            "xg_per_poss": round(sum(p["xg"] for p in sel) / n, 4),
            "xg_per_shot": round(sum(p["xg"] for p in sel) / shots, 3) if shots else None,
            "goals_per_100": round(100 * sum(p["goals"] for p in sel) / n, 2),
            "passes_mean": round(statistics.mean(p["passes"] for p in sel), 2),
            "duration_med": round(statistics.median(p["duration"] for p in sel), 1),
            "start_x_mean": round(statistics.mean(p["start_x"] for p in sel), 1),
            "advance_mean": round(statistics.mean(p["advance"] for p in sel), 1)}


def main():
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8").read())
    team_matches = Counter()
    poss = []
    for m in matches:
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        team_matches[home] += 1; team_matches[away] += 1
        events = json.loads(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8").read())
        groups = defaultdict(list)
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            groups[e["possession"]].append(e)
        for pid, evs in groups.items():
            team = evs[0]["possession_team"]["name"]
            pattern = evs[0]["play_pattern"]["name"]
            on = [e for e in evs if e["type"]["name"] in ON_BALL
                  and e["team"]["name"] == team and e.get("location")]
            if not on:
                continue
            on.sort(key=secs)
            shots = [e for e in on if e["type"]["name"] == "Shot"
                     and e.get("shot", {}).get("type", {}).get("name") != "Penalty"]
            start_x = on[0]["location"][0]
            max_x = max(e["location"][0] for e in on)
            duration = secs(on[-1]) - secs(on[0])
            poss.append({"team": team, "pattern": pattern,
                         "duration": duration, "start_x": start_x,
                         "advance": max_x - start_x, "max_x": max_x,
                         "passes": sum(e["type"]["name"] == "Pass" for e in on),
                         "shots": len(shots),
                         "xg": sum(e.get("shot", {}).get("statsbomb_xg") or 0.0 for e in shots),
                         "goals": sum(e.get("shot", {}).get("outcome", {}).get("name") == "Goal" for e in shots)})
    open_poss = [p for p in poss if p["pattern"] in OPEN]
    main_sel = [p for p in poss if p["start_x"] < 80]
    by_duration = [{"group": label, **summarise([p for p in main_sel if bucket(p["duration"]) == label])}
                   for _, _, label in BUCKETS]
    by_duration_all = [{"group": label, **summarise([p for p in open_poss if p["start_x"] < 80 and bucket(p["duration"]) == label])}
                       for _, _, label in BUCKETS]
    zones = []
    for zlabel, zlo, zhi in (("Inicio propio (<40)", 0, 40), ("Inicio medio (40–80)", 40, 80)):
        for slabel, pred in (("Rápida ≤10 s", lambda p: p["duration"] <= 10),
                             ("Media 10–20 s", lambda p: 10 < p["duration"] <= 20),
                             ("Elaborada >20 s", lambda p: p["duration"] > 20)):
            sel = [p for p in main_sel if zlo <= p["start_x"] < zhi and pred(p)]
            zones.append({"group": f"{zlabel} · {slabel}", "zone": zlabel,
                          "speed": slabel, **summarise(sel)})
    teams = []
    for team in team_matches:
        sel = [p for p in main_sel if p["team"] == team]
        fast = [p for p in sel if p["duration"] >= 3]
        teams.append({"team": team, "matches": team_matches[team],
                      "poss_per_match": round(len(sel) / team_matches[team], 1),
                      "duration_med": round(statistics.median(p["duration"] for p in sel), 1),
                      "passes_per_poss": round(statistics.mean(p["passes"] for p in sel), 2),
                      "directness": round(statistics.median(p["advance"] / max(p["duration"], 1) for p in fast), 3),
                      "xg_per_poss": round(sum(p["xg"] for p in sel) / len(sel), 4),
                      "shot_pct": round(sum(p["shots"] > 0 for p in sel) / len(sel), 4),
                      "start_x_mean": round(statistics.mean(p["start_x"] for p in sel), 1)})
    teams.sort(key=lambda r: -r["directness"])
    # correlación equipo directness vs xg/posesión (Pearson, 32 equipos)
    def corr(pairs):
        xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
        mx, my = statistics.mean(xs), statistics.mean(ys)
        den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
        return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) if den else None
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches), "possessions_total": len(poss),
                    "possessions_open": len(open_poss),
                    "possessions_buildup": len(main_sel),
                    "corr_directness_xg": corr([(t["directness"], t["xg_per_poss"]) for t in teams]),
                    "corr_duration_xg_team": corr([(t["duration_med"], t["xg_per_poss"]) for t in teams]),
                    "limit_label": "Duración = primer a último evento con balón de la posesión StatsBomb (incluye pausas breves dentro de la posesión, no la previa al saque); inicio x<80, todos los play_pattern (sensibilidad juego abierto en JSON); asociación, no causalidad; periodo 5 excluido; sin tracking.",
                    "method": "Posesión StatsBomb; tramos de duración con xG sin penal/posesión; directness = mediana de avance/max(duración,1) en posesiones 3+ s; corte zona x velocidad."},
           "by_duration": by_duration, "by_duration_all_open": by_duration_all,
           "by_zone_speed": zones, "teams": teams}
    dest = REPO / "docs/data/wc2022_buildup.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("poss", len(poss), "open", len(open_poss), "buildup", len(main_sel))
    for r in by_duration: print(r)
    for r in zones: print(r)
    print("teams direct", teams[:6]); print("teams slow", teams[-6:])
    print("corr", out["meta"]["corr_directness_xg"], out["meta"]["corr_duration_xg_team"])
    print("->", dest)


if __name__ == "__main__":
    main()
