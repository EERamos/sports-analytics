#!/usr/bin/env python3
"""
Motion pre-snap y EPA — NFL 2022-2026 (FTN charting vía nflverse + pbp).

Verificación de campos: el charting FTN (release ftn_charting, desde
2022) trae is_motion e is_no_huddle, qb_location y n_defense_box.
NO trae campo de shift (verificado en cabecera 2022-2026): esta pieza
es motion, no shift — rotulado. Se une al pbp por
(nflverse_game_id, nflverse_play_id) = (game_id, play_id).
EPA es modelo de nflfastR. nflverse CC-BY 4.0. 2026 en curso.

Método (propio, declarado)
--------------------------
- Universo: REG, jugadas pass/run con down 1-4 y fila FTN, sin
  kneel/spike. Cobertura del join reportada.
- Motion vs sin motion: EPA crudo y ajustado por contexto propio
  (EPA menos media de su cubeta down x distancia x zona x tipo de
  jugada, calculada sobre todo el universo), éxito (EPA>0).
- Cortes: tipo (pase/carrera), down, shotgun vs bajo centro (pbp),
  play-action x motion (FTN), temporada, equipo-temporada (uso% y EPA
  ajustado con motion, mín. 400 jugadas) y persistencia del uso por
  equipo año a año.
Límites: charting FTN es juicio humano; motion se elige contra
defensas concretas (selección, no experimento); sin cobertura ni
identidad de quién se mueve en el abierto.
Uso: python3 nfl/src/nfl_motion_epa.py
Salida: docs/data/nfl_motion.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2022, 2027))

def fnum(v):
    try: return float(v)
    except (TypeError, ValueError): return None

def corr(pairs):
    if len(pairs) < 3: return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x, y in zip(xs, ys))/den, 3) if den else None

def bucket(r):
    d = int(r["down"]); ytg = fnum(r["ydstogo"]) or 0; yl = fnum(r["yardline_100"]) or 50
    dist = "1-3" if ytg <= 3 else "4-6" if ytg <= 6 else "7-10" if ytg <= 10 else "11+"
    zone = "red" if yl <= 20 else "mid" if yl <= 50 else "propio"
    return (r["play_type"], d, dist, zone)

def main():
    rows = []; pbp_total = 0; ftn_rows = 0
    for year in YEARS:
        ftn = {}
        with open(CACHE / f"ftn_charting_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn_rows += 1
                ftn[(r["nflverse_game_id"], r["nflverse_play_id"])] = r
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["play_type"] not in ("pass", "run"): continue
                if r["down"] not in ("1", "2", "3", "4"): continue
                if r["qb_kneel"] == "1" or r["qb_spike"] == "1": continue
                if fnum(r["epa"]) is None: continue
                pbp_total += 1
                fr = ftn.get((r["game_id"], r["play_id"]))
                if fr is None: continue
                r["_motion"] = fr["is_motion"] == "TRUE"
                r["_pa"] = fr["is_play_action"] == "TRUE"
                r["_year"] = year
                rows.append(r)
    base = defaultdict(list)
    for r in rows: base[bucket(r)].append(fnum(r["epa"]))
    base_mean = {k: statistics.mean(v) for k, v in base.items()}
    def agg(sel):
        c = Counter()
        for r in sel:
            epa = fnum(r["epa"])
            c["n"] += 1; c["epa"] += epa; c["adj"] += epa - base_mean[bucket(r)]
            c["success"] += epa > 0; c["motion"] += r["_motion"]
            c["yds"] += fnum(r["yards_gained"]) or 0
            c["int"] += r["interception"] == "1"; c["sack"] += r["sack"] == "1"
        n = c["n"]
        return {"plays": n, "motion_share": round(c["motion"]/n, 4) if n else None,
                "epa_per_play": round(c["epa"]/n, 3) if n else None,
                "epa_adj_context": round(c["adj"]/n, 3) if n else None,
                "success_pct": round(c["success"]/n, 4) if n else None,
                "yards_per_play": round(c["yds"]/n, 2) if n else None,
                "int_pct": round(c["int"]/n, 4) if n else None,
                "sack_pct": round(c["sack"]/n, 4) if n else None}
    def pair(label, sel):
        return [{"group": f"{label} · con motion", **agg([r for r in sel if r["_motion"]])},
                {"group": f"{label} · sin motion", **agg([r for r in sel if not r["_motion"]])}]
    groups = []
    groups += pair("Todo", rows)
    groups += pair("Pase", [r for r in rows if r["play_type"] == "pass"])
    groups += pair("Carrera", [r for r in rows if r["play_type"] == "run"])
    groups += pair("Shotgun", [r for r in rows if r["shotgun"] == "1"])
    groups += pair("Bajo centro", [r for r in rows if r["shotgun"] != "1"])
    for d in ("1", "2", "3", "4"):
        groups += pair(f"Down {d}", [r for r in rows if r["down"] == d])
    pa = [r for r in rows if r["play_type"] == "pass"]
    groups += [{"group": "Pase · play-action + motion", **agg([r for r in pa if r["_pa"] and r["_motion"]])},
               {"group": "Pase · play-action sin motion", **agg([r for r in pa if r["_pa"] and not r["_motion"]])},
               {"group": "Pase · sin engaño + motion", **agg([r for r in pa if not r["_pa"] and r["_motion"]])},
               {"group": "Pase · sin engaño sin motion", **agg([r for r in pa if not r["_pa"] and not r["_motion"]])}]
    by_year = [{"group": str(y), **agg([r for r in rows if r["_year"] == y])} for y in YEARS]
    by_ts = defaultdict(list)
    for r in rows: by_ts[(r["_year"], r["posteam"])].append(r)
    team_season = []
    for (y, team), sel in sorted(by_ts.items()):
        if len(sel) < 400: continue
        mot = agg([r for r in sel if r["_motion"]]); allg = agg(sel)
        team_season.append({"team": team, "season": y, "plays": len(sel),
                            "motion_share": allg["motion_share"],
                            "epa_adj_motion": mot["epa_adj_context"],
                            "epa_adj_all": allg["epa_adj_context"]})
    usage = {(t["team"], t["season"]): t["motion_share"] for t in team_season}
    pairs = [(usage[(t, y)], usage[(t, y+1)]) for (t, y) in usage if (t, y+1) in usage]
    team_season.sort(key=lambda t: -t["motion_share"])
    out = {"meta": {"source": "nflverse FTN charting + pbp (CC-BY 4.0), EPA nflfastR",
                    "years": YEARS, "plays_charted": len(rows), "pbp_eligible": pbp_total,
                    "join_coverage": round(len(rows)/pbp_total, 4) if pbp_total else None,
                    "limit_label": "FTN trae is_motion, NO shift; charting humano; selección (no experimento); 2026 en curso.",
                    "method": "REG pass/run down 1-4 con FTN; ajuste propio down x distancia x zona x tipo."},
           "groups": groups, "by_year": by_year,
           "team_season": team_season,
           "usage_persistence_r": corr(pairs), "usage_pairs": len(pairs)}
    dest = REPO / "docs/data/nfl_motion.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for g in groups: print(g["group"], g["plays"], g["epa_per_play"], g["epa_adj_context"], g["success_pct"])
    print(by_year); print("persist uso", out["usage_persistence_r"], len(pairs))
    print("top uso", team_season[:5]); print("bottom uso", team_season[-5:])
    print("coverage", out["meta"]["join_coverage"], len(rows), "->", dest)

if __name__ == "__main__":
    main()
