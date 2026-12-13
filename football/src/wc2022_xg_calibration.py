#!/usr/bin/env python3
"""
Calibración del xG de StatsBomb — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data. Eventos cacheados en football/cache/
(periodos 1-4; tanda periodo 5 excluida).

Verificación de campos (declarada): cada tiro trae shot.statsbomb_xg,
shot.outcome, shot.body_part, shot.type y shot.technique. Los goles
del torneo fueron 172 según el marcador, pero solo 169 son tiros con
outcome "Goal": los otros 3 son autogoles (eventos Own Goal, sin tiro
ni xG). La calibración se hace sobre los 1,453 tiros; los autogoles
quedan fuera y se declara, no se les inventa un xG.

Método (propio, declarado)
--------------------------
- Universo principal: tiros sin penal (1,430; 152 goles). Los penales
  (23; xG fijo ≈0.78) se reportan aparte: mezclarlos infla la
  calibración aparente.
- Deciles de xG (grupos de igual n ordenando por xG): goles
  observados vs xG esperado por decil, con error estándar binomial
  sqrt(sum(p(1-p))) para juzgar si la desviación es ruido.
- Puntuaciones propias: Brier y log-loss del xG contra el resultado,
  comparadas con la tasa base constante (goles/tiros) como predictor
  nulo. ECE (error medio absoluto ponderado por decil).
- Recalibración logística propia (Newton, stdlib): logit(P) =
  a + b*logit(xG). a≈0 y b≈1 = bien calibrado en este torneo.
- Cortes: parte del cuerpo, tipo de tiro y técnica (obs vs esp con
  su SE). Equipos: residuo goles-xG por tiro encogido hacia 0 con
  prior de 50 tiros (residuo * n/(n+50)); jugadores mín. 12 tiros.

Límites: un solo torneo y 152 goles sin penal: la calibración por
decil tiene SE de ±2-4 goles; cualquier "sesgo" menor que eso es
ruido compatible. El xG es de StatsBomb, no propio; calibrar en el
mismo torneo que se evalúa no valida el modelo fuera de muestra.

Uso: python3 football/src/wc2022_xg_calibration.py
Salida: docs/data/wc2022_xg_calibration.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def scores(shots):
    n = len(shots)
    base = sum(s["goal"] for s in shots) / n
    brier = sum((s["xg"] - s["goal"]) ** 2 for s in shots) / n
    brier0 = sum((base - s["goal"]) ** 2 for s in shots) / n
    ll = -sum(s["goal"] * math.log(max(s["xg"], 1e-9)) +
              (1 - s["goal"]) * math.log(max(1 - s["xg"], 1e-9)) for s in shots) / n
    ll0 = -(base * math.log(base) + (1 - base) * math.log(1 - base))
    return {"shots": n, "goals": sum(s["goal"] for s in shots),
            "xg": round(sum(s["xg"] for s in shots), 2),
            "base_rate": round(base, 4), "brier": round(brier, 4),
            "brier_base": round(brier0, 4),
            "brier_skill": round(1 - brier / brier0, 4),
            "log_loss": round(ll, 4), "log_loss_base": round(ll0, 4)}


def summ(shots, label):
    n = len(shots)
    if not n:
        return {"group": label, "shots": 0}
    g = sum(s["goal"] for s in shots)
    xg = sum(s["xg"] for s in shots)
    se = math.sqrt(sum(s["xg"] * (1 - s["xg"]) for s in shots))
    return {"group": label, "shots": n, "goals": g, "xg": round(xg, 2),
            "obs_minus_exp": round(g - xg, 2), "se": round(se, 2),
            "z": round((g - xg) / se, 2) if se else None,
            "goal_rate": round(g / n, 4), "xg_per_shot": round(xg / n, 4)}


def recalibrate(shots):
    """Logística logit(P)=a+b*logit(xG) por Newton 2x2."""
    X = [(1.0, math.log(min(max(s["xg"], 1e-6), 1 - 1e-6) /
                        (1 - min(max(s["xg"], 1e-6), 1 - 1e-6)))) for s in shots]
    y = [s["goal"] for s in shots]
    beta = [0.0, 1.0]
    for _ in range(60):
        g = [0.0, 0.0]; H = [[0.0, 0.0], [0.0, 0.0]]
        for xi, yi in zip(X, y):
            p = sigmoid(beta[0] * xi[0] + beta[1] * xi[1])
            w = max(p * (1 - p), 1e-9)
            for a in range(2):
                g[a] += (yi - p) * xi[a]
                for b in range(2):
                    H[a][b] += w * xi[a] * xi[b]
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        d = [(g[0] * H[1][1] - g[1] * H[0][1]) / det,
             (H[0][0] * g[1] - H[1][0] * g[0]) / det]
        beta = [beta[i] + d[i] for i in range(2)]
        if max(abs(v) for v in d) < 1e-12:
            break
    return {"intercept_a": round(beta[0], 3), "slope_b": round(beta[1], 3)}


def main():
    matches = json.load(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8"))
    shots, own_goals = [], 0
    for m in matches:
        ev = json.load(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8"))
        for e in ev:
            if e["period"] == 5:
                continue
            if e["type"]["name"] == "Own Goal For":
                own_goals += 1
            if e["type"]["name"] != "Shot":
                continue
            sh = e["shot"]
            shots.append({"team": e["team"]["name"], "player": e["player"]["name"],
                          "xg": sh["statsbomb_xg"],
                          "goal": 1 if sh["outcome"]["name"] == "Goal" else 0,
                          "body": sh["body_part"]["name"], "type": sh["type"]["name"],
                          "technique": sh.get("technique", {}).get("name", "?")})
    pen = [s for s in shots if s["type"] == "Penalty"]
    nonpen = [s for s in shots if s["type"] != "Penalty"]
    ordered = sorted(nonpen, key=lambda s: s["xg"])
    deciles = []
    for i in range(10):
        part = ordered[i * len(ordered) // 10:(i + 1) * len(ordered) // 10]
        d = summ(part, f"Decil {i + 1}")
        d["xg_min"] = round(part[0]["xg"], 3)
        d["xg_max"] = round(part[-1]["xg"], 3)
        deciles.append(d)
    ece = sum(d["shots"] * abs(d["goal_rate"] - d["xg_per_shot"]) for d in deciles) / len(nonpen)
    body_es = {"Right Foot": "Pie derecho", "Left Foot": "Pie izquierdo",
               "Head": "Cabeza", "Other": "Otra parte"}
    by_body = [summ([s for s in nonpen if s["body"] == b], body_es[b])
               for b in ("Right Foot", "Left Foot", "Head", "Other")]
    type_es = {"Open Play": "Juego abierto", "Free Kick": "Tiro libre",
               "Corner": "Directo de córner", "Penalty": "Penal"}
    by_type = [summ([s for s in shots if s["type"] == t], type_es[t])
               for t in ("Open Play", "Free Kick", "Corner", "Penalty")]
    tech_es = {"Normal": "Normal", "Half Volley": "Media volea", "Volley": "Volea",
               "Diving Header": "Cabeza en plancha", "Lob": "Globo",
               "Overhead Kick": "Chilena", "Backheel": "Tacón"}
    by_tech = sorted((summ([s for s in nonpen if s["technique"] == t], tech_es.get(t, t))
                      for t in Counter(s["technique"] for s in nonpen)),
                     key=lambda r: -r["shots"])
    teams = []
    for team in sorted({s["team"] for s in nonpen}):
        rs = [s for s in nonpen if s["team"] == team]
        r = summ(rs, team)
        r["team"] = team
        r["resid_per_shot_shrunk"] = round((r["obs_minus_exp"] / len(rs))
                                           * len(rs) / (len(rs) + 50), 4)
        teams.append(r)
    teams.sort(key=lambda r: -r["resid_per_shot_shrunk"])
    players = []
    by_p = defaultdict(list)
    for s in nonpen:
        by_p[(s["player"], s["team"])].append(s)
    for (player, team), rs in by_p.items():
        if len(rs) >= 12:
            r = summ(rs, player)
            players.append({"player": player, "team": team, "shots": len(rs),
                            "goals": r["goals"], "xg": r["xg"],
                            "obs_minus_exp": r["obs_minus_exp"],
                            "resid_shrunk": round(r["obs_minus_exp"] * len(rs) / (len(rs) + 50), 2)})
    players.sort(key=lambda r: -r["resid_shrunk"])
    out = {
        "meta": {"source": "StatsBomb open data (no comercial, con atribución)",
                 "matches": len(matches), "shots": len(shots),
                 "shot_goals": sum(s["goal"] for s in shots),
                 "own_goals_no_shot": own_goals,
                 "tournament_goals_scoreboard": sum(s["goal"] for s in shots) + own_goals,
                 "nonpen": scores(nonpen), "penalties": summ(pen, "Penal"),
                 "all_shots": scores(shots), "ece_deciles_nonpen": round(ece, 4),
                 "recalibration_nonpen": recalibrate(nonpen),
                 "definition": "Calibración sobre tiros sin penal; deciles de igual n por xG; SE binomial sqrt(sum(p(1-p))); residuo de equipo encogido con prior de 50 tiros.",
                 "limits": "152 goles sin penal en un torneo: desviaciones de ±2-4 goles por decil son ruido; autogoles sin xG excluidos; calibración dentro de muestra."},
        "deciles_nonpen": deciles, "by_body": by_body, "by_type": by_type,
        "by_technique": by_tech, "teams": teams, "players_min12": players,
    }
    dest = REPO / "docs" / "data" / "wc2022_xg_calibration.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("deciles", deciles); print("body", by_body); print("type", by_type)
    print("tech", by_tech); print("teams", teams[:4], teams[-4:])
    print("players", players[:5], players[-3:])


if __name__ == "__main__":
    main()
