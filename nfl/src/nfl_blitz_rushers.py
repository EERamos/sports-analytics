#!/usr/bin/env python3
"""
Blitz y número de pass rushers (FTN) — NFL 2022-2026.

Datos: nflverse pbp (CC-BY 4.0) + FTN charting 2022-2026. EPA es
modelo nflfastR. 2026 en curso (semanas 1-14 en caché).

Verificación de campos: FTN SÍ trae n_blitzers y n_pass_rushers por
jugada (conteo charting, no personnel: personnel/shift siguen
ausentes y no se afirma nada de 11/12/21). pbp trae qb_dropback,
passer_player_name, defteam, down/ydstogo, epa, sack, qb_hit,
interception, complete_pass/pass_attempt. Anomalías FTN 2026
(n_blitzers 52/63 en 2 jugadas) excluidas por rango válido.

Método (propio, declarado)
--------------------------
- REG 2022-2026, qb_dropback=1, EPA no nulo, n_pass_rushers 1-8 y
  n_blitzers 0-4 (join game_id+play_id).
- Por rushers (<=3/4/5/6+) y por blitzers (0/1/2+): EPA/dropback,
  sack%, INT%, qb_hit%, completos/intentos, éxito (EPA>0), yardas.
  Blitz FTN = n_blitzers>=1; proxy clásico rushers>=5 se compara.
- Ajuste por contexto: EPA esperado por celda down-grupo x distancia
  (1º/2º/3º+ x <=3/4-6/7-9/10+) de la propia muestra; residuo =
  EPA - esperado de celda, por rushers/blitzers. El blitz se llama
  en situaciones distintas: sin ajuste, la comparación engaña.
- Celdas situación: 3º y 7+, 1º down, etc.: cuota blitz y EPA.
- QB (300+ dropbacks): EPA vs blitz y sin blitz, y residuo vs lo
  esperado por su mezcla de rushers (EPA medio de liga por bucket
  de rushers aplicado a sus jugadas), encogido n_blitz/(n_blitz+100)
  para la diferencia. Defensa (defteam): cuota blitz, EPA permitido.
- Tendencia por año de cuota blitz / rushers medios.
Límites: conteo FTN (definición de blitzer del charting, no oficial);
EPA nflfastR; selección situacional solo ajustada por down/distancia
(no marcador/reloj/rival); 2026 incompleto; sin personnel ni shift.
Uso: python3 nfl/src/nfl_blitz_rushers.py
Salida: docs/data/nfl_blitz.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2022, 2027))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summarise(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    att = [p for p in sel if p["att"]]
    return {"n": n, "share": None,
            "epa": round(statistics.mean(p["epa"] for p in sel), 3),
            "epa_resid": round(statistics.mean(p["resid"] for p in sel), 3),
            "sack_pct": round(sum(p["sack"] for p in sel) / n, 4),
            "int_pct": round(sum(p["int"] for p in sel) / n, 4),
            "hit_pct": round(sum(p["hit"] for p in sel) / n, 4),
            "comp_pct": round(sum(p["comp"] for p in att) / len(att), 4) if att else None,
            "success_pct": round(sum(p["epa"] > 0 for p in sel) / n, 4),
            "yards_mean": round(statistics.mean(p["yards"] for p in sel), 2)}


def rush_bucket(v):
    return "≤3" if v <= 3 else "4" if v == 4 else "5" if v == 5 else "6+"


def blitz_bucket(v):
    return "0" if v == 0 else "1" if v == 1 else "2+"


def cell(down, ytg):
    d = "1º" if down == 1 else "2º" if down == 2 else "3º+"
    t = "≤3" if ytg <= 3 else "4–6" if ytg <= 6 else "7–9" if ytg <= 9 else "10+"
    return f"{d} · {t}"


def main():
    ftn = {}
    anomalies = 0
    for year in YEARS:
        with open(CACHE / f"ftn_charting_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn[(r["nflverse_game_id"], r["nflverse_play_id"])] = r
    plays = []
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["qb_dropback"] != "1":
                    continue
                epa = fnum(r["epa"])
                fr = ftn.get((r["game_id"], r["play_id"]))
                if epa is None or not fr:
                    continue
                rush = fnum(fr["n_pass_rushers"]); blitz = fnum(fr["n_blitzers"])
                if rush is None or blitz is None:
                    continue
                if not (1 <= rush <= 8 and 0 <= blitz <= 4):
                    anomalies += 1
                    continue
                down = int(r["down"]) if r["down"] else None
                ytg = fnum(r["ydstogo"]) or 0
                plays.append({"year": year, "qb": r["passer_player_name"] or "?",
                              "defteam": r["defteam"], "epa": epa,
                              "rush": int(rush), "blitz": int(blitz),
                              "down": down, "ytg": ytg,
                              "cell": cell(down or 3, ytg),
                              "sack": r["sack"] == "1", "int": r["interception"] == "1",
                              "hit": r["qb_hit"] == "1",
                              "att": r["pass_attempt"] == "1",
                              "comp": r["complete_pass"] == "1",
                              "yards": fnum(r["yards_gained"]) or 0.0,
                              "screen": fr.get("is_screen_pass") == "TRUE",
                              "pa": fr.get("is_play_action") == "TRUE"})
    # EPA esperado por celda down x distancia (propia muestra)
    cell_epa = {}
    by_cell = defaultdict(list)
    for p in plays:
        by_cell[p["cell"]].append(p["epa"])
    for k, v in by_cell.items():
        cell_epa[k] = statistics.mean(v)
    for p in plays:
        p["resid"] = p["epa"] - cell_epa[p["cell"]]
    total = len(plays)

    def grouped(key_fn, order):
        rows = []
        for label in order:
            sel = [p for p in plays if key_fn(p) == label]
            r = {"group": label, **summarise(sel)}
            r["share"] = round(len(sel) / total, 4) if total else None
            rows.append(r)
        return rows

    by_rush = grouped(lambda p: rush_bucket(p["rush"]), ["≤3", "4", "5", "6+"])
    by_blitz = grouped(lambda p: blitz_bucket(p["blitz"]), ["0", "1", "2+"])
    definitions = []
    for label, pred in (("Blitz FTN (blitzers ≥1)", lambda p: p["blitz"] >= 1),
                        ("Sin blitz FTN (0)", lambda p: p["blitz"] == 0),
                        ("Proxy clásico rushers ≥5", lambda p: p["rush"] >= 5),
                        ("Rushers ≤4", lambda p: p["rush"] <= 4),
                        ("Blitz + screen", lambda p: p["blitz"] >= 1 and p["screen"]),
                        ("Blitz + play-action", lambda p: p["blitz"] >= 1 and p["pa"]),
                        ("Blitz sin screen ni PA", lambda p: p["blitz"] >= 1 and not p["screen"] and not p["pa"])):
        sel = [p for p in plays if pred(p)]
        r = {"group": label, **summarise(sel)}
        r["share"] = round(len(sel) / total, 4)
        definitions.append(r)
    situations = []
    for label, pred in (("1º down", lambda p: p["down"] == 1),
                        ("2º y 7+", lambda p: p["down"] == 2 and p["ytg"] >= 7),
                        ("3º y ≤3", lambda p: p["down"] == 3 and p["ytg"] <= 3),
                        ("3º y 4–6", lambda p: p["down"] == 3 and 4 <= p["ytg"] <= 6),
                        ("3º y 7+", lambda p: p["down"] == 3 and p["ytg"] >= 7),
                        ("4º down", lambda p: p["down"] == 4)):
        sel = [p for p in plays if pred(p)]
        if not sel:
            continue
        bl = [p for p in sel if p["blitz"] >= 1]
        nb = [p for p in sel if p["blitz"] == 0]
        situations.append({"group": label, "n": len(sel),
                           "blitz_share": round(len(bl) / len(sel), 4),
                           "epa_blitz": round(statistics.mean(p["epa"] for p in bl), 3) if bl else None,
                           "epa_no_blitz": round(statistics.mean(p["epa"] for p in nb), 3) if nb else None,
                           "sack_blitz": round(sum(p["sack"] for p in bl) / len(bl), 4) if bl else None,
                           "sack_no_blitz": round(sum(p["sack"] for p in nb) / len(nb), 4) if nb else None})
    # EPA de liga por bucket de rushers, para residuo QB por mezcla
    rush_epa = {r["group"]: r["epa"] for r in by_rush}
    qbs = []
    by_qb = defaultdict(list)
    for p in plays:
        by_qb[p["qb"]].append(p)
    for qb, sel in by_qb.items():
        if len(sel) < 300 or qb == "?":
            continue
        bl = [p for p in sel if p["blitz"] >= 1]
        nb = [p for p in sel if p["blitz"] == 0]
        if len(bl) < 50:
            continue
        epa_bl = statistics.mean(p["epa"] for p in bl)
        epa_nb = statistics.mean(p["epa"] for p in nb)
        resid_mix = statistics.mean(p["epa"] - rush_epa[rush_bucket(p["rush"])] for p in sel)
        qbs.append({"player": qb, "n": len(sel), "n_blitz": len(bl),
                    "blitz_share": round(len(bl) / len(sel), 4),
                    "epa_blitz": round(epa_bl, 3), "epa_no_blitz": round(epa_nb, 3),
                    "diff": round(epa_bl - epa_nb, 3),
                    "diff_shrunk": round((epa_bl - epa_nb) * len(bl) / (len(bl) + 100), 3),
                    "resid_vs_rush_mix": round(resid_mix, 3),
                    "sack_blitz": round(sum(p["sack"] for p in bl) / len(bl), 4)})
    qbs.sort(key=lambda r: -r["diff_shrunk"])
    defenses = []
    by_def = defaultdict(list)
    for p in plays:
        by_def[p["defteam"]].append(p)
    for team, sel in by_def.items():
        if len(sel) < 500:
            continue
        bl = [p for p in sel if p["blitz"] >= 1]
        defenses.append({"team": team, "n": len(sel),
                         "blitz_share": round(len(bl) / len(sel), 4),
                         "rush_mean": round(statistics.mean(p["rush"] for p in sel), 2),
                         "epa_allowed": round(statistics.mean(p["epa"] for p in sel), 3),
                         "epa_allowed_blitz": round(statistics.mean(p["epa"] for p in bl), 3) if bl else None,
                         "sack_pct": round(sum(p["sack"] for p in sel) / len(sel), 4)})
    defenses.sort(key=lambda r: -r["blitz_share"])
    by_year = []
    for y in YEARS:
        sel = [p for p in plays if p["year"] == y]
        r = {"group": str(y), "year": y,
             "blitz_share": round(sum(p["blitz"] >= 1 for p in sel) / len(sel), 4),
             "rush_mean": round(statistics.mean(p["rush"] for p in sel), 2),
             **summarise(sel)}
        r["share"] = round(len(sel) / total, 4)
        by_year.append(r)
    out = {"meta": {"source": "nflverse play-by-play 2022-2026 (CC-BY 4.0) + FTN charting; EPA nflfastR",
                    "dropbacks": total, "anomalies_excluded": anomalies,
                    "blitz_share": round(sum(p["blitz"] >= 1 for p in plays) / total, 4),
                    "rush5_share": round(sum(p["rush"] >= 5 for p in plays) / total, 4),
                    "qbs_qualified": len(qbs),
                    "limit_label": "n_blitzers/n_pass_rushers son conteo FTN (definición de charting, no oficial); sin personnel ni shift en FTN/pbp. Ajuste solo por down/distancia; 2026 en curso; anomalías de rango excluidas.",
                    "method": "REG qb_dropback, rushers 1-8/blitzers 0-4; EPA/sack/INT/hit por rushers y blitzers; residuo vs EPA de celda down x distancia; QB 300+ con residuo vs mezcla de rushers."},
           "by_rushers": by_rush, "by_blitzers": by_blitz,
           "definitions": definitions, "situations": situations,
           "qbs": qbs, "defenses": defenses, "by_year": by_year}
    dest = REPO / "docs/data/nfl_blitz.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("dropbacks", total, "anomalies", anomalies,
          "blitz%", out["meta"]["blitz_share"], "rush5%", out["meta"]["rush5_share"])
    print(by_rush); print(by_blitz); print(definitions); print(situations)
    print("qbs top", qbs[:8]); print("qbs bottom", qbs[-8:])
    print("def blitz-heavy", defenses[:6]); print("light", defenses[-6:])
    print(by_year); print("->", dest)


if __name__ == "__main__":
    main()
