#!/usr/bin/env python3
"""
QB novato, capital de draft y EPA temprano — NFL 2021-2026.

Datos: nflverse pbp + players (CC-BY 4.0). EPA es modelo nflfastR.
2026 en curso.

Verificación de campos: players.csv trae gsis_id, position,
rookie_season, draft_year/draft_round/draft_pick (vacío = no
drafteado). El join passer_player_id = gsis_id cubre el 100% de los
pases 2021 y 2026 comprobados. El pbp trae qb_dropback, qb_epa,
epa, interception, sack.

Método (propio, declarado)
--------------------------
- Cohortes con carrera observable desde el inicio: rookie_season
  2021-2026 (antes, los años 1-3 quedan fuera del pbp en caché:
  truncamiento declarado, por eso no se usan veteranos).
- Dropback = qb_dropback=1 con passer QB (position en players).
  EPA/dropback con qb_epa (incluye sacks y scrambles del QB según
  nflfastR), éxito EPA>0, INT% y sack% sobre dropbacks.
- Capital: pick 1-10 / 11-32 / 33-64 / 65-105 / 106+ / no drafteado.
  Año de carrera 1, 2, 3 y acumulado 1-3 (solo cohortes con ese año
  observable: 2026 solo aporta año 1, etc.).
- Supervivencia: % de QBs de la cohorte con 50+ dropbacks en año 2/3
  (solo cohortes 2021-2024 para año 3, etc.), y cuota de dropbacks
  del grupo que se concentra en su mejor QB.
- Correlación de Spearman pick vs EPA año 1-3 (QB con 200+ db).
Límites: 6 cohortes, muestras chicas por cubeta; EPA de equipo/QB
mezcla línea y receptores; el pick compra también paciencia (más
dropbacks aunque rinda mal: selección); 2026 incompleto.
Uso: python3 nfl/src/nfl_rookie_qb_draft.py
Salida: docs/data/nfl_rookie_qb_draft.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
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


def spearman(pairs):
    if len(pairs) < 3:
        return None
    def ranks(vals):
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        r = [0.0] * len(vals); i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    xs, ys = ranks([p[0] for p in pairs]), ranks([p[1] for p in pairs])
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def capital(pick):
    if pick is None:
        return "No drafteado"
    return ("Pick 1–10" if pick <= 10 else "Pick 11–32" if pick <= 32 else
            "Pick 33–64" if pick <= 64 else "Pick 65–105" if pick <= 105 else "Pick 106+")


ORDER = ["Pick 1–10", "Pick 11–32", "Pick 33–64", "Pick 65–105", "Pick 106+", "No drafteado"]


def main():
    players = {}
    with open(CACHE / "players.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["position"] != "QB":
                continue
            try:
                rookie = int(r["rookie_season"])
            except (TypeError, ValueError):
                continue
            if not (2021 <= rookie <= 2026):
                continue
            pick = fnum(r["draft_pick"])
            players[r["gsis_id"]] = {"name": r["display_name"], "rookie": rookie,
                                     "pick": int(pick) if pick else None,
                                     "round": r["draft_round"] or None}
    # dropbacks por QB y año de carrera
    per = defaultdict(Counter)   # (pid, career_year)
    total_db = joined_db = 0
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["qb_dropback"] != "1":
                    continue
                pid = r["passer_player_id"]
                if not pid:
                    continue
                total_db += 1
                info = players.get(pid)
                if not info:
                    continue
                joined_db += 1
                cy = year - info["rookie"] + 1
                if cy < 1 or cy > 3:
                    continue
                epa = fnum(r["qb_epa"])
                if epa is None:
                    epa = fnum(r["epa"])
                if epa is None:
                    continue
                c = per[(pid, cy)]
                c["db"] += 1; c["epa"] += epa; c["success"] += epa > 0
                c["int"] += r["interception"] == "1"; c["sack"] += r["sack"] == "1"
                c["td"] += r["pass_touchdown"] == "1"
                c["yds"] += fnum(r["passing_yards"]) or 0

    def agg(sel):
        c = Counter()
        for x in sel:
            c.update(x)
        n = c["db"]
        return {"dropbacks": n,
                "epa_per_db": round(c["epa"] / n, 3) if n else None,
                "success_pct": round(c["success"] / n, 4) if n else None,
                "int_pct": round(c["int"] / n, 4) if n else None,
                "sack_pct": round(c["sack"] / n, 4) if n else None,
                "td_pct": round(c["td"] / n, 4) if n else None}

    groups = []
    for cap in ORDER:
        pids = [pid for pid, i in players.items() if capital(i["pick"]) == cap]
        for cy_label, cys in (("Año 1", (1,)), ("Año 2", (2,)), ("Año 3", (3,)), ("Años 1–3", (1, 2, 3))):
            sel = [per[(pid, cy)] for pid in pids for cy in cys if (pid, cy) in per]
            qbs = len({pid for pid in pids for cy in cys if per.get((pid, cy), Counter())["db"] >= 50})
            groups.append({"group": f"{cap} · {cy_label}", "capital": cap,
                           "career": cy_label, "qbs_50db": qbs, **agg(sel)})
    # supervivencia por capital: cohortes con año observable completo en caché
    survival = []
    for cap in ORDER:
        row = {"group": cap, "capital": cap}
        for cy in (1, 2, 3):
            eligible = [pid for pid, i in players.items()
                        if capital(i["pick"]) == cap and i["rookie"] + cy - 1 <= 2025]
            with50 = [pid for pid in eligible if per.get((pid, cy), Counter())["db"] >= 50]
            row[f"eligible_y{cy}"] = len(eligible)
            row[f"share_50db_y{cy}"] = round(len(with50) / len(eligible), 4) if eligible else None
        survival.append(row)
    # tabla por QB años 1-3, 200+ db
    table = []
    for pid, info in players.items():
        sel = [per[(pid, cy)] for cy in (1, 2, 3) if (pid, cy) in per]
        a = agg(sel)
        if a["dropbacks"] < 200:
            continue
        y1 = agg([per[(pid, 1)]]) if (pid, 1) in per else {"dropbacks": 0, "epa_per_db": None}
        table.append({"player": info["name"], "rookie": info["rookie"],
                      "pick": info["pick"], "capital": capital(info["pick"]),
                      "db_y1": y1["dropbacks"], "epa_y1": y1["epa_per_db"], **a})
    table.sort(key=lambda r: -r["epa_per_db"])
    rho = spearman([(t["pick"], t["epa_per_db"]) for t in table if t["pick"]])
    out = {"meta": {"source": "nflverse pbp + players (CC-BY 4.0), EPA nflfastR",
                    "years": YEARS, "cohorts": "rookie_season 2021-2026",
                    "qbs_in_cohorts": len(players),
                    "dropbacks_total_reg": total_db,
                    "limit_label": "Solo cohortes 2021-2026 (años 1-3 observables; veteranos truncados); el pick compra paciencia (selección de dropbacks); EPA mezcla equipo; 2026 en curso.",
                    "method": "Dropback qb_dropback=1, qb_epa; capital por draft_pick de players.csv; supervivencia 50+ db con año observable hasta 2025."},
           "groups": groups, "survival": survival, "qbs": table,
           "spearman_pick_epa": rho, "spearman_n": len([t for t in table if t["pick"]])}
    dest = REPO / "docs/data/nfl_rookie_qb_draft.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for g in groups:
        if g["career"] in ("Año 1", "Años 1–3"):
            print(g)
    print(survival)
    print("rho", rho, "n", out["spearman_n"], "qbs cohort", len(players))
    print("top", [(t["player"], t["pick"], t["epa_per_db"], t["dropbacks"]) for t in table[:8]])
    print("bottom", [(t["player"], t["pick"], t["epa_per_db"], t["dropbacks"]) for t in table[-6:]])
    print("->", dest)


if __name__ == "__main__":
    main()
