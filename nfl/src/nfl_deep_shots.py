#!/usr/bin/env python3
"""
Tiro profundo y agresividad del QB: air yards contra EPA — NFL.

Datos: nflverse pbp (CC-BY 4.0). EPA es modelo nflfastR. 2026 en
curso (semanas 1-14 en caché).

Verificación de campos: pbp trae air_yards por intento, epa,
complete_pass, interception, pass_touchdown, cpoe, down/ydstogo,
passer_player_name. Sin personnel ni shift (FTN): cero afirmaciones
de personal; el tiro profundo se mide por air_yards, no por rutas.

Método (propio, declarado)
--------------------------
- REG 2021-2026, pass_attempt=1, air_yards y EPA no nulos (sacks y
  scrambles fuera: son dropbacks sin intento, pieza 74).
- Bandas de air yards: <0/0-4/5-9/10-14/15-19/20-29/30+: EPA/intento,
  completos %, INT %, TD %, éxito (EPA>0), CPOE medio.
- Residuo EPA por banda ajustando por celda down x distancia
  (1º/2º/3º+ x <=3/4-6/7-9/10+), como en la pieza 74: el tiro
  profundo se llama en situaciones distintas.
- Profundo = air_yards>=20 (y >=15 como sensibilidad): cuota por
  año, por down y en 1º down (agresividad sin desesperación).
- QB-temporada (300+ intentos): cuota profunda, aDOT, EPA/intento;
  quintiles de cuota profunda contra EPA; persistencia entre
  temporadas consecutivas (300+ en ambas): correlación de cuota
  profunda, aDOT y EPA. ¿La agresividad es rasgo o contexto?
Límites: air_yards es destino del pase, no separación ni cobertura;
EPA nflfastR; selección situacional solo ajustada por down/distancia;
2026 incompleto; sin personnel/shift.
Uso: python3 nfl/src/nfl_deep_shots.py
Salida: docs/data/nfl_deep.json · Caché: nfl/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2021, 2027))
BANDS = [(-99, 0, "<0"), (0, 5, "0–4"), (5, 10, "5–9"), (10, 15, "10–14"),
         (15, 20, "15–19"), (20, 30, "20–29"), (30, 999, "30+")]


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


def band(v):
    for lo, hi, label in BANDS:
        if lo <= v < hi:
            return label
    return BANDS[-1][2]


def cell(down, ytg):
    d = "1º" if down == 1 else "2º" if down == 2 else "3º+"
    t = "≤3" if ytg <= 3 else "4–6" if ytg <= 6 else "7–9" if ytg <= 9 \
        else "10+"
    return f"{d} · {t}"


def summarise(sel, total):
    n = len(sel)
    if not n:
        return {"n": 0}
    cpoe = [p["cpoe"] for p in sel if p["cpoe"] is not None]
    return {"n": n, "share": round(n / total, 4),
            "epa": round(statistics.mean(p["epa"] for p in sel), 3),
            "epa_resid": round(statistics.mean(p["resid"] for p in sel), 3),
            "comp_pct": round(sum(p["comp"] for p in sel) / n, 4),
            "int_pct": round(sum(p["int"] for p in sel) / n, 4),
            "td_pct": round(sum(p["td"] for p in sel) / n, 4),
            "success_pct": round(sum(p["epa"] > 0 for p in sel) / n, 4),
            "cpoe": round(statistics.mean(cpoe), 2) if cpoe else None,
            "air_mean": round(statistics.mean(p["air"] for p in sel), 1)}


def main():
    plays = []
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz",
                       "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["pass_attempt"] != "1":
                    continue
                air, epa = fnum(r["air_yards"]), fnum(r["epa"])
                if air is None or epa is None:
                    continue
                down = int(r["down"]) if r["down"] else None
                plays.append({
                    "year": year, "qb": r["passer_player_name"] or "?",
                    "team": r["posteam"], "air": air, "epa": epa,
                    "comp": r["complete_pass"] == "1",
                    "int": r["interception"] == "1",
                    "td": r["pass_touchdown"] == "1",
                    "cpoe": fnum(r["cpoe"]), "down": down,
                    "cell": cell(down, fnum(r["ydstogo"]) or 0)
                    if down else "?"})
    total = len(plays)
    cell_epa = {}
    by_cell = defaultdict(list)
    for p in plays:
        by_cell[p["cell"]].append(p["epa"])
    for c, v in by_cell.items():
        cell_epa[c] = statistics.mean(v)
    for p in plays:
        p["resid"] = p["epa"] - cell_epa[p["cell"]]
        p["band"] = band(p["air"])

    by_band = [{"group": label,
                **summarise([p for p in plays if p["band"] == label], total)}
               for _, _, label in BANDS]
    deep = [p for p in plays if p["air"] >= 20]
    mid = [p for p in plays if 15 <= p["air"] < 20]
    short = [p for p in plays if p["air"] < 15]
    comparison = [{"group": g, **summarise(sel, total)} for g, sel in
                  (("Corto (<15)", short), ("Medio (15–19)", mid),
                   ("Profundo (20+)", deep))]
    by_year = []
    for y in YEARS:
        sel = [p for p in plays if p["year"] == y]
        by_year.append({"group": str(y), "n": len(sel),
                        "deep_share": round(
                            sum(p["air"] >= 20 for p in sel) / len(sel), 4),
                        "adot": round(statistics.mean(
                            p["air"] for p in sel), 2),
                        "epa": round(statistics.mean(
                            p["epa"] for p in sel), 3),
                        "deep_epa": round(statistics.mean(
                            p["epa"] for p in sel if p["air"] >= 20), 3)})
    by_down = []
    for d in (1, 2, 3, 4):
        sel = [p for p in plays if p["down"] == d]
        if sel:
            by_down.append({"group": f"{d}º down", "n": len(sel),
                            "deep_share": round(
                                sum(p["air"] >= 20 for p in sel) / len(sel), 4),
                            "deep_epa": round(statistics.mean(
                                p["epa"] for p in sel if p["air"] >= 20), 3)
                            if any(p["air"] >= 20 for p in sel) else None,
                            "epa": round(statistics.mean(
                                p["epa"] for p in sel), 3)})
    # QB-temporada
    qb = defaultdict(list)
    for p in plays:
        qb[(p["qb"], p["year"])].append(p)
    seasons = []
    for (name, year), sel in qb.items():
        if len(sel) < 300:
            continue
        seasons.append({
            "qb": name, "year": year, "att": len(sel),
            "deep_share": round(sum(p["air"] >= 20 for p in sel) / len(sel), 4),
            "deep15_share": round(sum(p["air"] >= 15 for p in sel) / len(sel), 4),
            "adot": round(statistics.mean(p["air"] for p in sel), 2),
            "epa": round(statistics.mean(p["epa"] for p in sel), 3),
            "deep_epa": round(statistics.mean(
                p["epa"] for p in sel if p["air"] >= 20), 3)
            if any(p["air"] >= 20 for p in sel) else None,
            "int_pct": round(sum(p["int"] for p in sel) / len(sel), 4)})
    seasons.sort(key=lambda r: -r["deep_share"])
    # quintiles de cuota profunda
    ordered = sorted(seasons, key=lambda r: r["deep_share"])
    quintiles = []
    for i in range(5):
        chunk = ordered[i * len(ordered) // 5:(i + 1) * len(ordered) // 5]
        quintiles.append({"group": f"Q{i + 1} cuota profunda",
                          "n": len(chunk),
                          "deep_share": round(statistics.mean(
                              r["deep_share"] for r in chunk), 4),
                          "epa": round(statistics.mean(
                              r["epa"] for r in chunk), 3),
                          "int_pct": round(statistics.mean(
                              r["int_pct"] for r in chunk), 4)})
    # persistencia temporadas consecutivas
    idx = {(r["qb"], r["year"]): r for r in seasons}
    pairs = [(r, idx[(r["qb"], r["year"] + 1)]) for r in seasons
             if (r["qb"], r["year"] + 1) in idx]
    persistence = {"pairs": len(pairs),
                   "deep_share_r": corr([(a["deep_share"], b["deep_share"])
                                         for a, b in pairs]),
                   "adot_r": corr([(a["adot"], b["adot"]) for a, b in pairs]),
                   "epa_r": corr([(a["epa"], b["epa"]) for a, b in pairs]),
                   "deep_epa_r": corr([(a["deep_epa"], b["deep_epa"])
                                       for a, b in pairs])}
    out = {"meta": {"source": "nflverse pbp (CC-BY 4.0), EPA nflfastR",
                    "years": YEARS, "attempts": total,
                    "deep_attempts": len(deep),
                    "limit_label": "Solo intentos (sacks/scrambles fuera); air_yards es destino, no separación/cobertura; residuo ajustado solo por down/distancia; 2026 incompleto; sin personnel ni shift.",
                    "method": "Bandas de air_yards con EPA/CPOE/INT/TD; profundo = 20+; QB-temporada 300+ intentos, persistencia año a año."},
           "by_band": by_band, "comparison": comparison,
           "by_year": by_year, "by_down": by_down,
           "quintiles": quintiles, "persistence": persistence,
           "qb_seasons": seasons}
    dest = REPO / "docs/data/nfl_deep.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("attempts", total, "deep", len(deep))
    print("by_band", by_band)
    print("comparison", comparison)
    print("by_year", by_year)
    print("by_down", by_down)
    print("quintiles", quintiles)
    print("persistence", persistence)
    print("qb deep top", seasons[:6], "bottom", seasons[-6:])
    print("->", dest)


if __name__ == "__main__":
    main()
