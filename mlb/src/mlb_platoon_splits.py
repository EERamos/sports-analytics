#!/usr/bin/env python3
"""
Platoon splits MLB 2026: mano del bateador x mano del lanzador
(caché BIP).

Datos: Baseball Savant / Statcast, caché de bolas en juego en
mlb/cache/ (temporada regular 2026).

Verificación de campos (declarada): la caché trae stand (mano del
bateador EN ESE turno) y p_throws por bola en juego, más batter id
y player_name (bateador). Un bateador que aparece con stand L y R
es ambidiestro observable en la caché; NO hay un campo "switch
hitter" ni mano natural, así que se identifica por comportamiento
(mín. 30 BIP de cada lado) y se declara como proxy. NO trae
ponches, bases ni tomados: todo es CONDICIONAL A CONTACTO. El
platoon real también vive en ponches/bases, que aquí no se ven;
esta pieza mide solo la calidad del contacto cuando lo hay.

Método (propio, declarado)
--------------------------
- Solo game_type R, sin sac bunts, con launch_speed y xwOBA
  (estimated_woba_using_speedangle) como en piezas anteriores.
- Cuatro celdas stand x p_throws: BIP, xwOBA, EV media, % EV>=95,
  % barrel, HR/100 BIP. Ventaja platoon = celdas de manos opuestas
  (L vs R, R vs L) contra mismo lado (L vs L, R vs R), ponderada.
- Por mano del bateador: brecha vs lanzador zurdo/diestro.
- Bateadores no ambidiestros observables (mín. 200 BIP totales y
  60 contra cada mano de lanzador): xwOBA vs L y vs R, brecha
  encogida hacia la brecha de liga de su mano con prior de 100
  BIP en el lado menor. Los ambidiestros van en su propia tabla.
- Ambidiestros observables (mín. 30 BIP por lado): xwOBA bateando
  zurdo vs diestro; ¿gana su lado "platoon" (opuesto al lanzador)
  contra su propio otro lado?
- Lanzadores por id (sin nombre en caché; player_name es el
  bateador), mín. 300 BIP: xwOBA permitido a zurdos vs diestros,
  brecha encogida prior 100.

Límites: condicional a contacto (arriba); una temporada; la mezcla
de lanzadores no es aleatoria (los zurdos de bullpen entran a por
zurdos: selección declarada); xwOBA de contacto no es wOBA.

Uso: python3 mlb/src/mlb_platoon_splits.py
Salida: docs/data/mlb_platoon.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summ(rs):
    n = len(rs)
    if not n:
        return {"bip": 0}
    return {"bip": n,
            "xwoba": round(statistics.mean(r["xwoba"] for r in rs), 3),
            "ev": round(statistics.mean(r["ev"] for r in rs), 1),
            "ev95_rate": round(sum(r["ev"] >= 95 for r in rs) / n, 4),
            "barrel_rate": round(sum(r["barrel"] for r in rs) / n, 4),
            "hr_per100": round(100 * sum(r["hr"] for r in rs) / n, 2)}


def main():
    rows, dates = [], []
    for p in sorted(glob.glob(str(CACHE / "statcast_2026-*.csv.gz"))):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["game_type"] != "R" or r["events"] == "sac_bunt":
                    continue
                ev, xw = fnum(r["launch_speed"]), fnum(r["estimated_woba_using_speedangle"])
                if ev is None or xw is None or r["stand"] not in "LR" or r["p_throws"] not in "LR":
                    continue
                rows.append({"stand": r["stand"], "throws": r["p_throws"], "ev": ev,
                             "xwoba": xw, "barrel": r["launch_speed_angle"] == "6",
                             "hr": r["events"] == "home_run", "batter": r["batter"],
                             "name": r["player_name"], "pitcher": r["pitcher"]})
                dates.append(r["game_date"])
    cells = []
    for stand in "LR":
        for throws in "LR":
            rs = [r for r in rows if r["stand"] == stand and r["throws"] == throws]
            cells.append({"group": f"Bateador {'zurdo' if stand == 'L' else 'diestro'} "
                                   f"vs lanzador {'zurdo' if throws == 'L' else 'diestro'}",
                          "stand": stand, "throws": throws,
                          "opposite": stand != throws, **summ(rs)})
    opp = [r for r in rows if r["stand"] != r["throws"]]
    same = [r for r in rows if r["stand"] == r["throws"]]
    league = {"opposite": summ(opp), "same_side": summ(same),
              "platoon_edge_xwoba": round(summ(opp)["xwoba"] - summ(same)["xwoba"], 3)}
    by_stand = []
    for stand in "LR":
        vs_l = summ([r for r in rows if r["stand"] == stand and r["throws"] == "L"])
        vs_r = summ([r for r in rows if r["stand"] == stand and r["throws"] == "R"])
        by_stand.append({"stand": stand, "vs_l": vs_l, "vs_r": vs_r,
                         "gap_vs_r_minus_vs_l": round(vs_r["xwoba"] - vs_l["xwoba"], 3)})
    # bateadores
    by_b = defaultdict(list)
    for r in rows:
        by_b[(r["batter"], r["name"])].append(r)
    batters, switch = [], []
    gap_liga = {b["stand"]: b["gap_vs_r_minus_vs_l"] for b in by_stand}
    for (bid, name), rs in by_b.items():
        stands = Counter(r["stand"] for r in rs)
        main_stand = stands.most_common(1)[0][0]
        vs_l = [r for r in rs if r["throws"] == "L"]
        vs_r = [r for r in rs if r["throws"] == "R"]
        if len(rs) >= 200 and len(vs_l) >= 60 and len(vs_r) >= 60 and not (stands.get("L",0)>=30 and stands.get("R",0)>=30):
            raw_gap = summ(vs_r)["xwoba"] - summ(vs_l)["xwoba"]
            n_min = min(len(vs_l), len(vs_r))
            batters.append({"player": name, "stand": main_stand, "bip": len(rs),
                            "bip_vs_l": len(vs_l), "bip_vs_r": len(vs_r),
                            "xwoba_vs_l": summ(vs_l)["xwoba"],
                            "xwoba_vs_r": summ(vs_r)["xwoba"],
                            "gap_raw": round(raw_gap, 3),
                            "gap_shrunk": round(gap_liga[main_stand] +
                                                (raw_gap - gap_liga[main_stand])
                                                * n_min / (n_min + 100), 3)})
        if stands.get("L", 0) >= 30 and stands.get("R", 0) >= 30:
            as_l = [r for r in rs if r["stand"] == "L"]
            as_r = [r for r in rs if r["stand"] == "R"]
            switch.append({"player": name, "bip_as_l": len(as_l), "bip_as_r": len(as_r),
                           "xwoba_as_l": summ(as_l)["xwoba"],
                           "xwoba_as_r": summ(as_r)["xwoba"],
                           "diff_l_minus_r": round(summ(as_l)["xwoba"] - summ(as_r)["xwoba"], 3)})
    batters.sort(key=lambda r: -abs(r["gap_shrunk"]))
    switch.sort(key=lambda r: -(r["bip_as_l"] + r["bip_as_r"]))
    # lanzadores por id
    by_p = defaultdict(list)
    for r in rows:
        by_p[r["pitcher"]].append(r)
    pitchers = []
    for pid, rs in by_p.items():
        vs_l = [r for r in rs if r["stand"] == "L"]
        vs_r = [r for r in rs if r["stand"] == "R"]
        if len(rs) >= 300 and len(vs_l) >= 80 and len(vs_r) >= 80:
            raw = summ(vs_l)["xwoba"] - summ(vs_r)["xwoba"]
            n_min = min(len(vs_l), len(vs_r))
            pitchers.append({"pitcher_id": pid, "throws": Counter(r["throws"] for r in rs).most_common(1)[0][0],
                             "bip": len(rs), "bip_vs_l": len(vs_l), "bip_vs_r": len(vs_r),
                             "xwoba_vs_l": summ(vs_l)["xwoba"],
                             "xwoba_vs_r": summ(vs_r)["xwoba"],
                             "gap_l_minus_r_raw": round(raw, 3),
                             "gap_shrunk": round(raw * n_min / (n_min + 100), 3)})
    pitchers.sort(key=lambda r: -r["gap_shrunk"])
    out = {
        "meta": {"source": "Baseball Savant / Statcast (caché BIP, condicional a contacto)",
                 "season": 2026, "date_min": min(dates), "date_max": max(dates),
                 "bip": len(rows), "league": league,
                 "switch_observable": len(switch),
                 "definition": "Celdas stand x p_throws sobre BIP con xwOBA; ambidiestro observable = 30+ BIP con cada stand (proxy declarado, sin campo en la fuente).",
                 "limits": "Condicional a contacto: sin ponches/bases/tomados el platoon total no se ve; mezcla de lanzadores no aleatoria; una temporada."},
        "cells": cells, "by_stand": by_stand, "batters_min200": batters,
        "switch_hitters": switch, "pitchers_min300": pitchers,
    }
    dest = REPO / "docs" / "data" / "mlb_platoon.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("cells", cells); print("by_stand", by_stand)
    print("batters", batters[:6]); print("switch", switch[:8], len(switch))
    print("pitchers", pitchers[:4], pitchers[-4:], len(pitchers))


if __name__ == "__main__":
    main()
