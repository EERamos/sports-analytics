#!/usr/bin/env python3
"""
Valor por tipo de lanzamiento y conteo, AL CONTACTO (MLB 2026, Statcast).

Verificación de campos: la caché BIP trae pitch_type, balls, strikes,
launch_speed y estimated_woba_using_speedangle (xwOBA). Caché SOLO bolas
en juego y SOLO 2026: sin ponches/bases/whiffs, así que todo es
condicional a contacto — un slider que nadie toca no aparece. Rotulado.
El valor total por tipo (con whiff) vive en la pieza 16 (arsenal).

Método (propio, declarado)
--------------------------
- BIP 2026 (sin sac_bunt), xwOBA/EV/HR% por pitch_type (mín. 500) y por
  conteo (balls-strikes, 12 celdas), y matriz tipo x conteo agrupado
  (adelante bateador / parejo / adelante lanzador / dos strikes).
- Residuo por tipo dentro de conteo: xwOBA del tipo menos media de liga
  en ese grupo de conteo, ponderado — separa mezcla de conteos de daño
  al contacto.
Límites: condicional a contacto; selección (el lanzador elige tipo según
conteo/bateador); una temporada; xwOBA de Savant, no propio.

Uso: python3 mlb/src/mlb_pitch_type_count.py
Salida: docs/data/mlb_pitch_type_count.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
NAMES = {"FF": "Recta 4 costuras", "SI": "Sinker", "FC": "Cutter",
         "SL": "Slider", "ST": "Sweeper", "CU": "Curva", "KC": "Knuckle-curve",
         "CH": "Cambio", "FS": "Splitter", "FO": "Forkball", "KN": "Knuckleball",
         "SV": "Slurve", "EP": "Eephus", "SC": "Screwball"}


def agg(rows):
    n = len(rows)
    if not n: return {"n": 0}
    xw = [r["xwoba"] for r in rows if r["xwoba"] is not None]
    ev = [r["ev"] for r in rows if r["ev"] is not None]
    return {"n": n, "xwoba": round(statistics.mean(xw), 3) if xw else None,
            "ev": round(statistics.mean(ev), 1) if ev else None,
            "hr_rate": round(statistics.mean(r["hr"] for r in rows), 4),
            "hard_hit_rate": round(statistics.mean(r["ev"] >= 95 for r in rows if r["ev"] is not None), 4) if ev else None}


def count_group(b, s):
    if s == 2: return "Dos strikes"
    if b > s: return "Adelante el bateador"
    if s > b: return "Adelante el lanzador"
    return "Parejo"


def main():
    rows = []; dates = []
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"] == "sac_bunt" or not r["pitch_type"]:
                    continue
                try:
                    b, s = int(r["balls"]), int(r["strikes"])
                except (ValueError, TypeError):
                    continue
                def num(v):
                    try: return float(v)
                    except (ValueError, TypeError): return None
                rows.append({"type": r["pitch_type"], "balls": b, "strikes": s,
                             "group": count_group(b, s),
                             "xwoba": num(r["estimated_woba_using_speedangle"]),
                             "ev": num(r["launch_speed"]),
                             "hr": 1 if r["events"] == "home_run" else 0})
                dates.append(r["game_date"])
    by_type = []
    types = defaultdict(list)
    for r in rows: types[r["type"]].append(r)
    group_mean = {}
    for g in ("Adelante el bateador", "Parejo", "Adelante el lanzador", "Dos strikes"):
        sub = [r["xwoba"] for r in rows if r["group"] == g and r["xwoba"] is not None]
        group_mean[g] = statistics.mean(sub)
    for t, rs in types.items():
        if len(rs) < 500: continue
        a = agg(rs)
        resid = statistics.mean(
            r["xwoba"] - group_mean[r["group"]] for r in rs if r["xwoba"] is not None)
        by_type.append({"pitch_type": t, "group": f"{NAMES.get(t, t)} ({t})",
                        "share": round(len(rs) / len(rows), 4),
                        "residual_vs_count": round(resid, 3), **a})
    by_type.sort(key=lambda r: -r["xwoba"])
    by_count = []
    for b in range(4):
        for s in range(3):
            sub = [r for r in rows if r["balls"] == b and r["strikes"] == s]
            by_count.append({"group": f"{b}-{s}", **agg(sub)})
    by_group = [{"group": g, **agg([r for r in rows if r["group"] == g])}
                for g in ("Adelante el bateador", "Parejo", "Adelante el lanzador", "Dos strikes")]
    matrix = []
    for t in [r["pitch_type"] for r in by_type]:
        cells = {}
        for g in ("Adelante el bateador", "Parejo", "Adelante el lanzador", "Dos strikes"):
            sub = [r for r in rows if r["type"] == t and r["group"] == g]
            cells[g] = agg(sub)
        matrix.append({"pitch_type": t, "group": NAMES.get(t, t), "cells": cells})
    meta = {"bip": len(rows), "date_range": [min(dates), max(dates)],
            "league": agg(rows),
            "source": "Baseball Savant / Statcast (MLB), caché BIP 2026",
            "limit_label": "Condicional a contacto: caché solo bolas en juego 2026, sin whiffs/ponches/bases; el valor total por tipo está en la pieza 16."}
    out = {"meta": meta, "by_type": by_type, "by_count": by_count,
           "by_group": by_group, "matrix": matrix}
    dest = REPO / "docs" / "data" / "mlb_pitch_type_count.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(by_type); print(by_count); print(by_group)


if __name__ == "__main__":
    main()
