#!/usr/bin/env python3
"""
Porteros y xG post-tiro (PSxG propio) — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data
Competencia 43, temporada 106. Data: StatsBomb open data.

Método (propio, declarado; StatsBomb NO publica PSxG en open data)
------------------------------------------------------------------
- Tiro al arco = outcome Goal / Saved / Saved to Post, periodos 1-4
  (tanda excluida), SIN penales (el penal no trae freeze frame del
  portero y es otro problema: se reporta aparte).
- PSxG propio: regresión logística (gradiente, L2=1.0, variables
  estandarizadas) de gol sí/no sobre: xG pre-tiro de StatsBomb (logit),
  distancia lateral del destino al centro (|y-40|), altura del destino
  (z), distancia lateral destino-portero según el freeze frame
  (|y_destino - y_portero|) y distancia del tiro a portería.
  OJO fuga detectada en auditoría: en tiros parados, end_location es el
  punto de la atajada (x media 117.3), no el cruce de línea (120.0 en
  goles), así que |y_destino - y_portero| crudo «predice» la parada por
  construcción (Brier 0.077, demasiado bueno). Corrección: se proyecta
  la trayectoria tiro -> end_location en línea recta hasta x=120 y se
  usa esa colocación proyectada (y, z) en todas las variables.
  Es un modelo de UN torneo (486 tiros al arco): sirve para ordenar
  dentro del torneo, no es el PSxG de ningún proveedor.
- Validación: 5-fold por partido (folds deterministas por match_id);
  se reportan Brier/log-loss fuera de muestra contra la tasa base y
  contra usar solo el xG pre-tiro reescalado (logit(xG) como único
  predictor, mismo procedimiento).
- Goles evitados = suma PSxG enfrentado - goles encajados (sin penales).
  Portero identificado por el freeze frame (position Goalkeeper, rival).
- También: tiros al arco por partido del equipo, % de tiros rivales que
  van al arco, y penales enfrentados/parados aparte (sin PSxG).

Límites: 3-7 partidos por portero; el PSxG no ve velocidad del tiro ni
desvíos; la colocación media de gol y parada es parecida (|y-40| ~2.4),
así que gran parte de la señal viene del xG pre-tiro y de la distancia
al portero. Muestra corta declarada en la página.

Uso: python3 football/src/wc2022_goalkeepers.py [--refresh]
Salida: docs/data/wc2022_goalkeepers.json · Caché: football/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
ON_TARGET = {"Goal", "Saved", "Saved to Post"}
FEATURES = ["logit_xg", "abs_y_center", "end_z", "abs_y_gk", "shot_dist"]


def fetch_json(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch_events(match_id: int, refresh: bool) -> list[dict]:
    dest = CACHE / f"events_{match_id}.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    events = fetch_json(f"events/{match_id}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(events, f)
    return events


def match_ids() -> list[int]:
    try:
        return sorted(m["match_id"] for m in fetch_json("matches/43/106.json"))
    except Exception:
        ids = sorted(int(p.name.split("_")[1].split(".")[0])
                     for p in CACHE.glob("events_*.json.gz"))
        if len(ids) != 64:
            raise
        print("Sin red para la lista de partidos: uso los 64 de la caché.")
        return ids


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, z))))


def fit_logistic(X: list[list[float]], y: list[int], l2: float = 1.0,
                 iters: int = 4000, lr: float = 0.15):
    """Gradiente descendente con estandarización; devuelve (medias, sds, pesos)."""
    n, d = len(X), len(X[0])
    means = [statistics.mean(X[i][j] for i in range(n)) for j in range(d)]
    sds = [statistics.pstdev([X[i][j] for i in range(n)]) or 1.0 for j in range(d)]
    Z = [[(X[i][j] - means[j]) / sds[j] for j in range(d)] for i in range(n)]
    w = [0.0] * (d + 1)
    for _ in range(iters):
        grad = [0.0] * (d + 1)
        for i in range(n):
            p = sigmoid(w[0] + sum(w[j + 1] * Z[i][j] for j in range(d)))
            err = p - y[i]
            grad[0] += err
            for j in range(d):
                grad[j + 1] += err * Z[i][j]
        w[0] -= lr * grad[0] / n
        for j in range(d):
            w[j + 1] -= lr * (grad[j + 1] / n + l2 * w[j + 1] / n)
    return means, sds, w


def predict(model, x: list[float]) -> float:
    means, sds, w = model
    return sigmoid(w[0] + sum(w[j + 1] * (x[j] - means[j]) / sds[j]
                               for j in range(len(x))))


def brier_logloss(ps, ys):
    brier = statistics.mean((p - y) ** 2 for p, y in zip(ps, ys))
    ll = -statistics.mean(y * math.log(max(p, 1e-12)) +
                           (1 - y) * math.log(max(1 - p, 1e-12))
                           for p, y in zip(ps, ys))
    return round(brier, 4), round(ll, 4)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = match_ids()
    with ThreadPoolExecutor(max_workers=8) as ex:
        all_events = list(ex.map(lambda m: fetch_events(m, args.refresh), ids))

    rows = []            # tiros al arco sin penal con portero identificado
    pens = Counter()     # penales en el partido (sin tanda)
    pen_goals = 0
    team_matches = Counter()
    shots_faced = Counter()      # equipo -> tiros rivales sin penal
    ont_faced = Counter()
    gk_team = {}
    for mid, events in zip(ids, all_events):
        teams = [e["team"]["name"] for e in events
                 if e["type"]["name"] == "Starting XI"]
        if len(teams) != 2:
            teams = sorted({e["team"]["name"] for e in events if e.get("team")})[:2]
        for t in teams:
            team_matches[t] += 1
        rival = {teams[0]: teams[1], teams[1]: teams[0]}
        for e in events:
            if e["type"]["name"] != "Shot" or e["period"] > 4:
                continue
            s = e["shot"]
            if s["type"]["name"] == "Penalty":
                pens["faced"] += 1
                pen_goals += s["outcome"]["name"] == "Goal"
                continue
            shots_faced[rival[e["team"]["name"]]] += 1
            if s["outcome"]["name"] not in ON_TARGET:
                continue
            ont_faced[rival[e["team"]["name"]]] += 1
            gk = next((p for p in (s.get("freeze_frame") or [])
                       if p["position"]["name"] == "Goalkeeper"
                       and not p["teammate"]), None)
            if gk is None or len(s.get("end_location") or []) < 3:
                continue
            xg = min(max(s["statsbomb_xg"], 1e-4), 1 - 1e-4)
            lx, ly = e["location"]
            ex, ey, ez = s["end_location"]
            # Proyección a la línea de gol (ver docstring: fuga en paradas)
            t = (120.0 - lx) / (ex - lx) if ex > lx else 1.0
            end_y = ly + t * (ey - ly)
            end_z = max(0.0, t * ez)  # z del tiro ~0 en el origen
            rows.append({
                "match_id": mid, "gk": gk["player"]["name"],
                "team": rival[e["team"]["name"]], "shooter_team": e["team"]["name"],
                "goal": int(s["outcome"]["name"] == "Goal"), "xg": xg,
                "feats": [math.log(xg / (1 - xg)), abs(end_y - 40.0), end_z,
                          abs(end_y - gk["location"][1]),
                          math.hypot(120.0 - lx, 40.0 - ly)],
            })
            gk_team[gk["player"]["name"]] = rival[e["team"]["name"]]

    X = [r["feats"] for r in rows]; y = [r["goal"] for r in rows]
    # Validación 5-fold por partido
    uniq = sorted({r["match_id"] for r in rows})
    fold_of = {m: i % 5 for i, m in enumerate(uniq)}
    oos, oos_xgonly = [0.0] * len(rows), [0.0] * len(rows)
    for f in range(5):
        tr = [i for i, r in enumerate(rows) if fold_of[r["match_id"]] != f]
        te = [i for i, r in enumerate(rows) if fold_of[r["match_id"]] == f]
        model = fit_logistic([X[i] for i in tr], [y[i] for i in tr])
        model1 = fit_logistic([[X[i][0]] for i in tr], [y[i] for i in tr])
        for i in te:
            oos[i] = predict(model, X[i])
            oos_xgonly[i] = predict(model1, [X[i][0]])
    base = statistics.mean(y)
    model = fit_logistic(X, y)
    for r in rows:
        r["psxg"] = predict(model, r["feats"])

    G = defaultdict(lambda: Counter())
    for r in rows:
        g = G[r["gk"]]
        g["ont"] += 1; g["goals"] += r["goal"]
        g["psxg"] += r["psxg"]; g["xg"] += r["xg"]
    keepers = []
    for name, g in G.items():
        keepers.append({
            "gk": name, "team": gk_team[name],
            "team_matches": team_matches[gk_team[name]],
            "on_target_faced": g["ont"], "goals_conceded": g["goals"],
            "saves": g["ont"] - g["goals"],
            "save_pct": round((g["ont"] - g["goals"]) / g["ont"], 3),
            "xg_faced": round(g["xg"], 2), "psxg_faced": round(g["psxg"], 2),
            "goals_prevented": round(g["psxg"] - g["goals"], 2),
            "goals_prevented_per_10_ont": round(10 * (g["psxg"] - g["goals"]) / g["ont"], 2),
        })
    keepers.sort(key=lambda k: -k["goals_prevented"])
    teams_out = [{
        "team": t, "matches": team_matches[t],
        "shots_faced_nonpen": shots_faced[t], "on_target_faced": ont_faced[t],
        "ont_share": round(ont_faced[t] / shots_faced[t], 3) if shots_faced[t] else None,
        "ont_per_match": round(ont_faced[t] / team_matches[t], 2),
    } for t in sorted(team_matches, key=lambda t: ont_faced[t] / team_matches[t])]

    out = {
        "meta": {
            "source": "StatsBomb open data (uso no comercial, con atribución)",
            "competition": "FIFA World Cup 2022 (43/106)", "matches": 64,
            "cutoff": "2022-12-18 (final)",
            "on_target_nonpen_with_gk": len(rows),
            "goals_nonpen_on_target": sum(y),
            "base_goal_rate_on_target": round(base, 3),
            "penalties_in_match": pens["faced"], "penalty_goals": pen_goals,
            "model": "logística propia: logit(xG), |y-40|, z destino, "
                     "|y destino - y portero| (freeze frame), distancia del tiro; "
                     "L2=1.0, estandarizado",
            "features": FEATURES,
            "coef_standardized": [round(v, 3) for v in model[2][1:]],
            "validation_5fold_by_match": {
                "psxg_brier_logloss": brier_logloss(oos, y),
                "xg_only_brier_logloss": brier_logloss(oos_xgonly, y),
                "base_rate_brier_logloss": brier_logloss([base] * len(y), y),
            },
            "note": "PSxG propio de un torneo (486 tiros); no es PSxG de proveedor. "
                    "Penales y tanda excluidos del modelo.",
        },
        "keepers_by_goals_prevented": keepers,
        "teams_by_ont_per_match": teams_out,
        "shots": [{"gk": r["gk"], "team": r["team"], "goal": r["goal"],
                   "xg": round(r["xg"], 3), "psxg": round(r["psxg"], 3),
                   "abs_y_center": round(r["feats"][1], 2),
                   "end_z": round(r["feats"][2], 2)} for r in rows],
    }
    dest = REPO / "docs" / "data" / "wc2022_goalkeepers.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(rows)} tiros al arco sin penal, {sum(y)} goles, "
          f"tasa base {base:.3f}")
    print("Validación 5-fold:", out["meta"]["validation_5fold_by_match"])
    print("Coeficientes (estandarizados):", dict(zip(FEATURES, out["meta"]["coef_standardized"])))
    for k in keepers[:8]:
        print(f"  {k['gk']} ({k['team']}): {k['on_target_faced']} al arco, "
              f"PSxG {k['psxg_faced']}, goles {k['goals_conceded']}, "
              f"evitados {k['goals_prevented']:+.2f}, paradas {k['save_pct']:.1%}")
    for k in keepers[-4:]:
        print(f"  {k['gk']} ({k['team']}): evitados {k['goals_prevented']:+.2f} "
              f"({k['on_target_faced']} al arco)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
