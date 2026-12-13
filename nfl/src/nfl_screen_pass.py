#!/usr/bin/env python3
"""
El pase pantalla: valor, YAC y contra quién funciona — NFL 2022-2026.

Datos: nflverse pbp (CC-BY 4.0) + FTN charting 2022-2026. EPA es
modelo nflfastR. 2026 en curso (semanas 1-14 en caché).

Verificación de campos: FTN trae is_screen_pass por jugada (charting;
la pantalla solo aparecía como subconjunto en piezas 26/74). pbp trae
air_yards, yards_after_catch y xyac_mean_yardage/xyac_epa (YAC
esperado del modelo nflfastR, en completos), receiver_player_name,
pass_location, epa, down/ydstogo. Sin personnel ni shift: cero
afirmaciones de personal/bloqueadores.

Método (propio, declarado)
--------------------------
- REG 2022-2026, pass_attempt=1 con fila FTN y EPA (join game+play).
- Grupos: screen FTN / no-screen corto (air_yards<=5) / no-screen
  resto. EPA/intento, residuo por celda down x distancia, completos,
  INT, TD, éxito, yardas, air yards medio, YAC por completo, YAC
  sobre xyac esperado, explosivo 20+, jugada negativa.
- Cortes: down, blitz FTN (n_blitzers>=1) x screen, año, ubicación
  del pase (left/middle/right si viene).
- Equipo-temporada: cuota screen y EPA screen (20+ screens);
  persistencia de cuota entre temporadas. Receptor 30+ targets
  screen; QB 50+ screens.
Límites: screen = definición FTN charting; YAC/xyac solo en
completos; selección situacional ajustada solo por down/distancia;
2026 incompleto; sin personnel/shift.
Uso: python3 nfl/src/nfl_screen_pass.py
Salida: docs/data/nfl_screen.json · Caché: nfl/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2022, 2027))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) *
                    sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) \
        if den else None


def cell(down, ytg):
    d = "1º" if down == 1 else "2º" if down == 2 else "3º+"
    t = "≤3" if ytg <= 3 else "4–6" if ytg <= 6 else "7–9" if ytg <= 9 \
        else "10+"
    return f"{d} · {t}"


def summarise(sel, total):
    n = len(sel)
    if not n:
        return {"n": 0}
    comp = [p for p in sel if p["comp"]]
    yac = [p["yac"] for p in comp if p["yac"] is not None]
    xyac = [(p["yac"], p["xyac"]) for p in comp
            if p["yac"] is not None and p["xyac"] is not None]
    air = [p["air"] for p in sel if p["air"] is not None]
    return {"n": n, "share": round(n / total, 4),
            "epa": round(statistics.mean(p["epa"] for p in sel), 3),
            "epa_resid": round(statistics.mean(p["resid"] for p in sel), 3),
            "comp_pct": round(len(comp) / n, 4),
            "int_pct": round(sum(p["int"] for p in sel) / n, 4),
            "td_pct": round(sum(p["td"] for p in sel) / n, 4),
            "success_pct": round(sum(p["epa"] > 0 for p in sel) / n, 4),
            "yards_mean": round(statistics.mean(p["yards"] for p in sel), 2),
            "air_mean": round(statistics.mean(air), 2) if air else None,
            "yac_per_comp": round(statistics.mean(yac), 2) if yac else None,
            "yac_over_expected": round(
                statistics.mean(a - b for a, b in xyac), 2) if xyac else None,
            "explosive_pct": round(
                sum(p["yards"] >= 20 for p in sel) / n, 4),
            "negative_pct": round(sum(p["yards"] < 0 for p in sel) / n, 4)}


def main():
    ftn = {}
    for year in YEARS:
        with open(CACHE / f"ftn_charting_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn[(r["nflverse_game_id"], r["nflverse_play_id"])] = r
    plays = []
    attempts_no_ftn = 0
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz",
                       "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["pass_attempt"] != "1":
                    continue
                epa = fnum(r["epa"])
                fr = ftn.get((r["game_id"], r["play_id"]))
                if epa is None:
                    continue
                if not fr:
                    attempts_no_ftn += 1
                    continue
                down = int(r["down"]) if r["down"] else None
                blitz = fnum(fr.get("n_blitzers"))
                plays.append({
                    "year": year, "team": r["posteam"],
                    "qb": r["passer_player_name"] or "?",
                    "receiver": r["receiver_player_name"] or "?",
                    "epa": epa, "down": down,
                    "cell": cell(down or 3, fnum(r["ydstogo"]) or 0),
                    "screen": fr.get("is_screen_pass") == "TRUE",
                    "blitz": blitz is not None and blitz >= 1,
                    "air": fnum(r["air_yards"]),
                    "yac": fnum(r["yards_after_catch"]),
                    "xyac": fnum(r["xyac_mean_yardage"]),
                    "comp": r["complete_pass"] == "1",
                    "int": r["interception"] == "1",
                    "td": r["pass_touchdown"] == "1",
                    "yards": fnum(r["yards_gained"]) or 0.0,
                    "location": r.get("pass_location") or "?"})
    total = len(plays)
    by_cell = defaultdict(list)
    for p in plays:
        by_cell[p["cell"]].append(p["epa"])
    cell_epa = {c: statistics.mean(v) for c, v in by_cell.items()}
    for p in plays:
        p["resid"] = p["epa"] - cell_epa[p["cell"]]
    screens = [p for p in plays if p["screen"]]
    short = [p for p in plays if not p["screen"]
             and p["air"] is not None and p["air"] <= 5]
    rest = [p for p in plays if not p["screen"]
            and (p["air"] is None or p["air"] > 5)]
    comparison = [{"group": g, **summarise(sel, total)} for g, sel in
                  (("Screen (FTN)", screens),
                   ("No-screen corto (air ≤5)", short),
                   ("No-screen resto (air >5)", rest))]
    by_down = []
    for d in (1, 2, 3, 4):
        sel_all = [p for p in plays if p["down"] == d]
        sel = [p for p in sel_all if p["screen"]]
        if sel:
            r = {"group": f"{d}º down · screen", **summarise(sel, total)}
            r["screen_share_down"] = round(len(sel) / len(sel_all), 4)
            by_down.append(r)
    blitz_cut = []
    for label, pred in (("Screen vs blitz", lambda p: p["screen"] and p["blitz"]),
                        ("Screen sin blitz", lambda p: p["screen"] and not p["blitz"]),
                        ("Corto no-screen vs blitz",
                         lambda p: not p["screen"] and p["blitz"]
                         and p["air"] is not None and p["air"] <= 5),
                        ("Corto no-screen sin blitz",
                         lambda p: not p["screen"] and not p["blitz"]
                         and p["air"] is not None and p["air"] <= 5)):
        sel = [p for p in plays if pred(p)]
        blitz_cut.append({"group": label, **summarise(sel, total)})
    by_year = []
    for y in YEARS:
        sel_all = [p for p in plays if p["year"] == y]
        sel = [p for p in sel_all if p["screen"]]
        r = {"group": str(y), **summarise(sel, total)}
        r["attempts"] = len(sel_all)
        r["screen_share"] = round(len(sel) / len(sel_all), 4)
        by_year.append(r)
    by_location = []
    for loc in ("left", "middle", "right"):
        sel = [p for p in screens if p["location"] == loc]
        if sel:
            by_location.append({"group": f"Screen · {loc}",
                                **summarise(sel, total)})
    # equipo-temporada
    team_seasons = []
    ts = defaultdict(list); ts_all = defaultdict(list)
    for p in plays:
        ts_all[(p["team"], p["year"])].append(p)
        if p["screen"]:
            ts[(p["team"], p["year"])].append(p)
    for (team, year), sel in ts.items():
        if len(sel) < 20:
            continue
        team_seasons.append({
            "team": team, "year": year, "screens": len(sel),
            "screen_share": round(len(sel) / len(ts_all[(team, year)]), 4),
            "epa": round(statistics.mean(p["epa"] for p in sel), 3),
            "epa_resid": round(statistics.mean(p["resid"] for p in sel), 3),
            "yac_per_comp": summarise(sel, total).get("yac_per_comp"),
            "success_pct": round(sum(p["epa"] > 0 for p in sel) / len(sel), 4)})
    team_seasons.sort(key=lambda r: -r["screen_share"])
    idx = {(r["team"], r["year"]): r for r in team_seasons}
    pairs = [(r, idx[(r["team"], r["year"] + 1)]) for r in team_seasons
             if (r["team"], r["year"] + 1) in idx]
    persistence = {"pairs": len(pairs),
                   "share_r": corr([(a["screen_share"], b["screen_share"])
                                    for a, b in pairs]),
                   "epa_r": corr([(a["epa"], b["epa"]) for a, b in pairs])}
    # receptores y QB
    def people(key, min_n):
        groups = defaultdict(list)
        for p in screens:
            groups[p[key]].append(p)
        out = []
        for name, sel in groups.items():
            if len(sel) < min_n or name == "?":
                continue
            s = summarise(sel, total)
            out.append({key: name, "screens": len(sel),
                        "epa": s["epa"], "epa_resid": s["epa_resid"],
                        "comp_pct": s["comp_pct"],
                        "yards_mean": s["yards_mean"],
                        "yac_per_comp": s["yac_per_comp"],
                        "yac_over_expected": s["yac_over_expected"],
                        "td": sum(p["td"] for p in sel)})
        out.sort(key=lambda r: -r["epa"])
        return out
    receivers = people("receiver", 30)
    qbs = people("qb", 50)
    out = {"meta": {"source": "nflverse pbp + FTN charting (CC-BY 4.0), EPA/xyac nflfastR",
                    "years": YEARS, "attempts_with_ftn": total,
                    "attempts_no_ftn": attempts_no_ftn,
                    "screens": len(screens),
                    "limit_label": "Screen = is_screen_pass FTN charting; YAC/xyac solo en completos; residuo ajustado solo por down/distancia; 2026 incompleto; sin personnel ni shift.",
                    "method": "Intentos REG 2022-2026 con FTN; screen vs corto no-screen vs resto; YAC sobre xyac esperado; cortes down/blitz/año/ubicación."},
           "comparison": comparison, "by_down": by_down,
           "blitz_cut": blitz_cut, "by_year": by_year,
           "by_location": by_location, "team_seasons": team_seasons,
           "persistence": persistence, "receivers": receivers, "qbs": qbs}
    dest = REPO / "docs/data/nfl_screen.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("attempts", total, "no_ftn", attempts_no_ftn, "screens", len(screens))
    print("comparison", comparison)
    print("by_down", by_down)
    print("blitz", blitz_cut)
    print("by_year", by_year)
    print("location", by_location)
    print("teams top", team_seasons[:6], "bottom", team_seasons[-4:])
    print("persistence", persistence)
    print("receivers top", receivers[:6], "bottom", receivers[-4:])
    print("qbs top", qbs[:5], "bottom", qbs[-4:])
    print("->", dest)


if __name__ == "__main__":
    main()
