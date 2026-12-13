#!/usr/bin/env python3
"""
Transición / contraataque — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data. Eventos cacheados en football/cache/
(periodos 1-4; tanda periodo 5 excluida).

Método (propio, declarado)
--------------------------
- Posesión = id `possession` de StatsBomb dentro de cada partido.
  Inicio de posesión = timestamp del primer evento de la posesión
  (mismo periodo; los timestamps se reinician por periodo).
- RECUPERACIÓN (regain) transparente: posesión cuyo play_pattern es
  "Regular Play" o "From Counter" Y cuyo equipo difiere del equipo de
  la posesión anterior del mismo periodo. Se excluyen posesiones que
  nacen de saque inicial, córner, falta, saque de banda, saque de
  portería o penal (play_pattern distinto), porque no son una
  recuperación en juego abierto. La primera posesión de cada periodo
  no cuenta como recuperación (sin posesión anterior comparable).
- Tiro de transición = tiro (sin penales) en una posesión-recuperación
  a <=X s del inicio de la posesión. Ventana principal X=10 s;
  sensibilidad X=5/8/15/20 s en el JSON.
- Comparación: tiros de transición vs tiros "asentados" (posesión-
  recuperación con >15 s, o posesión no-recuperación en juego abierto
  Regular Play/From Counter). xG de StatsBomb, no propio.
- También por posesión: % de recuperaciones que acaban en tiro <=10 s
  y xG por recuperación, por equipo (mín. 150 recuperaciones).
- Altura de la recuperación: x del primer evento con location
  (tercio defensivo/medio/ataque), declarado como proxy de zona.

Límites: un solo torneo (64 partidos); la definición de recuperación
depende de la segmentación de posesiones de StatsBomb (un despeje que
cae a un rival puede abrir posesión sin "robo"); sin tracking no hay
velocidad de ataque ni número de defensores superados. Descriptivo.

Uso: python3 football/src/wc2022_transitions.py
Salida: docs/data/wc2022_transitions.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
OPEN = {"Regular Play", "From Counter"}


def secs(ts):
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def summ(shots):
    n = len(shots)
    if not n:
        return {"shots": 0}
    xg = sum(s["xg"] for s in shots)
    g = sum(s["goal"] for s in shots)
    return {"shots": n, "goals": g, "xg": round(xg, 2),
            "xg_per_shot": round(xg / n, 4), "goal_rate": round(g / n, 4),
            "xg_per_goal": round(xg / g, 2) if g else None}


def main():
    matches = json.load(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8"))
    shots, possessions = [], []
    patterns = Counter()
    for m in matches:
        ev = json.load(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8"))
        poss = {}
        order = []
        for e in ev:
            if e["period"] == 5:
                continue
            pid = e["possession"]
            if pid not in poss:
                poss[pid] = {"match_id": m["match_id"], "period": e["period"],
                             "team": e["possession_team"]["name"],
                             "pattern": e["play_pattern"]["name"],
                             "start": secs(e["timestamp"]), "first_x": None,
                             "shots": []}
                order.append(pid)
            p = poss[pid]
            if p["first_x"] is None and e.get("location"):
                p["first_x"] = e["location"][0]
            if e["type"]["name"] == "Shot" and e["shot"]["type"]["name"] != "Penalty":
                s = {"team": e["team"]["name"], "xg": e["shot"]["statsbomb_xg"],
                     "goal": e["shot"]["outcome"]["name"] == "Goal",
                     "minute": e["minute"], "pattern": e["play_pattern"]["name"],
                     "secs_since_poss_start": round(secs(e["timestamp"]) - p["start"], 1),
                     "poss_id": pid, "match_id": m["match_id"]}
                p["shots"].append(s)
                shots.append(s)
        prev = None
        for pid in order:
            p = poss[pid]
            patterns[p["pattern"]] += 1
            p["regain"] = bool(prev and prev["period"] == p["period"]
                               and prev["team"] != p["team"] and p["pattern"] in OPEN)
            possessions.append(p)
            prev = p
    poss_by_id = {(p["match_id"], id(p)): p for p in possessions}
    # enlazar tiros con su posesión
    shot_poss = {}
    for p in possessions:
        for s in p["shots"]:
            s["regain"] = p["regain"]
            s["poss_pattern"] = p["pattern"]
            s["regain_x"] = p["first_x"]
    regains = [p for p in possessions if p["regain"]]
    open_shots = [s for s in shots if s["poss_pattern"] in OPEN]
    windows = []
    for w in (5, 8, 10, 15, 20):
        tr = [s for s in open_shots if s["regain"] and s["secs_since_poss_start"] <= w]
        settled = [s for s in open_shots if not (s["regain"] and s["secs_since_poss_start"] <= 15)]
        windows.append({"window_s": w, "transition": summ(tr), "settled_gt15_or_nonregain": summ(settled)})
    main_tr = [s for s in open_shots if s["regain"] and s["secs_since_poss_start"] <= 10]
    settled = [s for s in open_shots if not (s["regain"] and s["secs_since_poss_start"] <= 15)]
    bands = []
    for lo, hi, lab in [(0, 5, "0–5 s"), (5, 10, "5–10 s"), (10, 15, "10–15 s"),
                        (15, 30, "15–30 s"), (30, 9999, "30+ s")]:
        bands.append({"group": lab, **summ([s for s in open_shots if s["regain"]
                                            and lo <= s["secs_since_poss_start"] < hi])})
    bands.append({"group": "No recuperación (juego abierto)",
                  **summ([s for s in open_shots if not s["regain"]])})
    zones = []
    for lo, hi, lab in [(0, 40, "Tercio defensivo (x<40)"), (40, 80, "Tercio medio (40–80)"),
                        (80, 121, "Tercio de ataque (x≥80)")]:
        rs = [p for p in regains if p["first_x"] is not None and lo <= p["first_x"] < hi]
        tr = [s for s in main_tr if s["regain_x"] is not None and lo <= s["regain_x"] < hi]
        zones.append({"group": lab, "regains": len(rs),
                      "shot_le10_rate": round(sum(1 for p in rs if any(
                          x["secs_since_poss_start"] <= 10 for x in p["shots"])) / len(rs), 4) if rs else None,
                      "xg_per_regain_le10": round(sum(s["xg"] for s in tr) / len(rs), 4) if rs else None,
                      **{f"tr_{k}": v for k, v in summ(tr).items()}})
    teams = []
    for team in sorted({p["team"] for p in regains}):
        rs = [p for p in regains if p["team"] == team]
        tr = [s for s in main_tr if s["team"] == team]
        st = [s for s in settled if s["team"] == team]
        teams.append({"team": team, "regains": len(rs),
                      "shot_le10_rate": round(sum(1 for p in rs if any(
                          x["secs_since_poss_start"] <= 10 for x in p["shots"])) / len(rs), 4),
                      "tr_shots": len(tr), "tr_goals": sum(s["goal"] for s in tr),
                      "tr_xg": round(sum(s["xg"] for s in tr), 2),
                      "tr_xg_per_shot": round(sum(s["xg"] for s in tr) / len(tr), 3) if tr else None,
                      "xg_per_regain_le10": round(sum(s["xg"] for s in tr) / len(rs), 4),
                      "settled_xg_per_shot": round(sum(s["xg"] for s in st) / len(st), 3) if st else None})
    teams.sort(key=lambda r: -r["xg_per_regain_le10"])
    out = {
        "meta": {"source": "StatsBomb open data (no comercial, con atribución)",
                 "matches": len(matches), "possessions": len(possessions),
                 "regains": len(regains), "open_play_shots_no_pen": len(open_shots),
                 "all_shots_no_pen": len(shots),
                 "possession_patterns": dict(patterns.most_common()),
                 "definition": "Recuperación = posesión Regular Play/From Counter con equipo distinto a la posesión anterior del mismo periodo; transición = tiro sin penal ≤10 s del inicio de esa posesión.",
                 "transition_le10": summ(main_tr), "settled": summ(settled),
                 "regain_shot_le10_rate": round(sum(1 for p in regains if any(
                     x["secs_since_poss_start"] <= 10 for x in p["shots"])) / len(regains), 4),
                 "xg_per_regain_le10": round(sum(s["xg"] for s in main_tr) / len(regains), 4)},
        "windows": windows, "bands": bands, "zones": zones, "teams": teams,
    }
    dest = REPO / "docs" / "data" / "wc2022_transitions.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("bands", bands); print("zones", zones); print("teams top", teams[:5])


if __name__ == "__main__":
    main()
