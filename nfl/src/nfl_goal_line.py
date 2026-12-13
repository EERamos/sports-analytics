#!/usr/bin/env python3
"""
Goal-line (dentro de la 3): carrera vs pase — NFL 2021-2026.

Datos: nflverse pbp (CC-BY 4.0) + FTN charting 2022-2026. EPA es
modelo nflfastR. 2026 en curso (semanas 1-14 en caché).

Verificación de campos: pbp trae yardline_100, down, ydstogo,
goal_to_go, play_type, epa, touchdown, interception, fumble_lost,
shotgun, run_location/run_gap, pass_location. NO hay personnel
(11/12/21...) ni en pbp ni en FTN: cero afirmaciones de personnel.
FTN sí trae qb_location, n_offense_backfield, n_defense_box,
is_qb_sneak e is_play_action (join por game_id+play_id): se usan como
proxy de formación, rotulado como proxy.

Método (propio, declarado)
--------------------------
- REG 2021-2026, yardline_100<=3, play_type run/pass, sin kneel/spike
  (qb_kneel/qb_spike). ~5,700 jugadas.
- Carrera vs pase: n, cuota, EPA/jugada, TD%, éxito (EPA>0),
  turnover% (INT o fumble perdido), yardas medias.
- Celdas down x yarda (1/2/3) x tipo: el corte que controla la
  selección (en 1ª y gol de la 1 casi todo es carrera por diseño).
- Subtipos: QB sneak (FTN), carrera shotgun vs under center,
  play-action (FTN), pase corto al centro/lateral (pass_location),
  backfield FTN (0/1/2+) y box defensivo (<=6/7/8+), todo proxy.
- Equipos (100+ jugadas): cuota de carrera, EPA carrera/pase.
- 4º down dentro de la 3: ir (run/pass) vs gol de campo, por yarda.
Límites: EPA de nflfastR; selección situacional fuerte (marcador,
reloj y rival no ajustados salvo celdas down/yarda); FTN 2022+ y
proxy sin personnel; 2026 incompleto.
Uso: python3 nfl/src/nfl_goal_line.py
Salida: docs/data/nfl_goal_line.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2021, 2027))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summarise(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    return {"n": n,
            "epa": round(statistics.mean(r["epa"] for r in sel), 3),
            "td_pct": round(sum(r["td"] for r in sel) / n, 4),
            "success_pct": round(sum(r["epa"] > 0 for r in sel) / n, 4),
            "turnover_pct": round(sum(r["to"] for r in sel) / n, 4),
            "yards_mean": round(statistics.mean(r["yards"] for r in sel), 2)}


def main():
    ftn = {}
    for year in range(2022, 2027):
        with open(CACHE / f"ftn_charting_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn[(r["nflverse_game_id"], r["nflverse_play_id"])] = r
    plays = []
    fourth = Counter()
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG":
                    continue
                yl = fnum(r["yardline_100"])
                if yl is None or yl > 3 or yl < 1:
                    continue
                if r["down"] == "4":
                    if r["play_type"] in ("run", "pass"):
                        fourth[(int(yl), "ir")] += 1
                    elif r["play_type"] == "field_goal":
                        fourth[(int(yl), "fg")] += 1
                if r["play_type"] not in ("run", "pass"):
                    continue
                if r["qb_kneel"] == "1" or r["qb_spike"] == "1":
                    continue
                epa = fnum(r["epa"])
                if epa is None:
                    continue
                fr = ftn.get((r["game_id"], r["play_id"]), {})
                plays.append({
                    "year": year, "team": r["posteam"], "type": r["play_type"],
                    "down": int(r["down"]) if r["down"] else None,
                    "yardline": int(yl), "epa": epa,
                    "td": r["touchdown"] == "1",
                    "to": r["interception"] == "1" or r["fumble_lost"] == "1",
                    "yards": fnum(r["yards_gained"]) or 0.0,
                    "shotgun": r["shotgun"] == "1",
                    "run_gap": r["run_gap"] or None,
                    "pass_loc": r["pass_location"] or None,
                    "sneak": fr.get("is_qb_sneak") == "TRUE",
                    "play_action": fr.get("is_play_action") == "TRUE",
                    "ftn": bool(fr),
                    "backfield": fr.get("n_offense_backfield") or None,
                    "box": fr.get("n_defense_box") or None,
                    "qb_loc": fr.get("qb_location") or None,
                })
    by_type = [{"group": "Carrera" if t == "run" else "Pase", "key": t,
                "share": round(sum(p["type"] == t for p in plays) / len(plays), 4),
                **summarise([p for p in plays if p["type"] == t])}
               for t in ("run", "pass")]
    cells = []
    for down in (1, 2, 3, 4):
        for yl in (1, 2, 3):
            for t in ("run", "pass"):
                sel = [p for p in plays if p["down"] == down and p["yardline"] == yl and p["type"] == t]
                if sel:
                    cells.append({"group": f"{down}ª y gol · yarda {yl} · {'carrera' if t == 'run' else 'pase'}",
                                  "down": down, "yardline": yl, "key": t, **summarise(sel)})
    by_yard = [{"group": f"Yarda {yl} · {'carrera' if t == 'run' else 'pase'}",
                "yardline": yl, "key": t,
                **summarise([p for p in plays if p["yardline"] == yl and p["type"] == t])}
               for yl in (1, 2, 3) for t in ("run", "pass")]
    ftn_plays = [p for p in plays if p["ftn"]]
    subtypes = []
    def add_sub(label, sel):
        if len(sel) >= 30:
            subtypes.append({"group": label, **summarise(sel)})
    add_sub("QB sneak (FTN)", [p for p in ftn_plays if p["sneak"]])
    add_sub("Carrera sin sneak (FTN)", [p for p in ftn_plays if p["type"] == "run" and not p["sneak"]])
    add_sub("Play-action (FTN)", [p for p in ftn_plays if p["type"] == "pass" and p["play_action"]])
    add_sub("Pase sin play-action (FTN)", [p for p in ftn_plays if p["type"] == "pass" and not p["play_action"]])
    add_sub("Carrera shotgun", [p for p in plays if p["type"] == "run" and p["shotgun"]])
    add_sub("Carrera under center", [p for p in plays if p["type"] == "run" and not p["shotgun"]])
    add_sub("Pase shotgun", [p for p in plays if p["type"] == "pass" and p["shotgun"]])
    add_sub("Pase under center", [p for p in plays if p["type"] == "pass" and not p["shotgun"]])
    for bf in ("0", "1", "2"):
        add_sub(f"Backfield FTN {bf} (proxy, sin personnel)",
                [p for p in ftn_plays if (p["backfield"] == bf if bf != "2"
                                          else (p["backfield"] or "0") >= "2")])
    for label, pred in (("Box defensivo ≤6 (FTN)", lambda p: p["box"] and int(p["box"]) <= 6),
                        ("Box defensivo 7 (FTN)", lambda p: p["box"] == "7"),
                        ("Box defensivo 8+ (FTN)", lambda p: p["box"] and int(p["box"]) >= 8)):
        add_sub(label, [p for p in ftn_plays if pred(p)])
        add_sub(label + " · carrera", [p for p in ftn_plays if pred(p) and p["type"] == "run"])
    teams = []
    for team in sorted(set(p["team"] for p in plays)):
        sel = [p for p in plays if p["team"] == team]
        if len(sel) < 100:
            continue
        run = [p for p in sel if p["type"] == "run"]
        pas = [p for p in sel if p["type"] == "pass"]
        teams.append({"team": team, "n": len(sel),
                      "run_share": round(len(run) / len(sel), 4),
                      "epa_run": round(statistics.mean(p["epa"] for p in run), 3) if run else None,
                      "epa_pass": round(statistics.mean(p["epa"] for p in pas), 3) if pas else None,
                      "td_pct": round(sum(p["td"] for p in sel) / len(sel), 4)})
    teams.sort(key=lambda r: -r["run_share"])
    by_year = [{"group": str(y), "year": y,
                "run_share": round(sum(p["type"] == "run" for p in plays if p["year"] == y) /
                                   max(1, sum(p["year"] == y for p in plays)), 4),
                **summarise([p for p in plays if p["year"] == y])} for y in YEARS]
    fourth_rows = [{"group": f"4ª · yarda {yl}", "yardline": yl,
                    "go": fourth[(yl, "ir")], "fg": fourth[(yl, "fg")],
                    "go_pct": round(fourth[(yl, "ir")] / max(1, fourth[(yl, "ir")] + fourth[(yl, "fg")]), 4)}
                   for yl in (1, 2, 3)]
    out = {"meta": {"source": "nflverse play-by-play 2021-2026 (CC-BY 4.0) + FTN charting 2022-2026; EPA nflfastR",
                    "plays": len(plays), "ftn_plays": len(ftn_plays),
                    "limit_label": "Sin personnel en pbp ni FTN (cero afirmaciones 11/12/21): backfield/box/qb_location FTN son proxy de formación. Selección situacional: celdas down x yarda para comparar; 2026 en curso.",
                    "method": "REG, yardline_100<=3, run/pass sin kneel/spike; EPA/TD/éxito/turnover; celdas down x yarda; subtipos FTN; 4ª ir vs FG."},
           "by_type": by_type, "by_yard": by_yard, "cells": cells,
           "subtypes": subtypes, "teams": teams, "by_year": by_year,
           "fourth_down": fourth_rows}
    dest = REPO / "docs/data/nfl_goal_line.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("plays", len(plays), "ftn", len(ftn_plays))
    print(by_type); print(by_yard)
    for c in cells: print(c)
    for s in subtypes: print(s)
    print("teams run-heavy", teams[:5]); print("pass-heavy", teams[-5:])
    print(by_year); print(fourth_rows)
    print("->", dest)


if __name__ == "__main__":
    main()
