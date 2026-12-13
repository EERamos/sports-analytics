#!/usr/bin/env python3
"""
Especialización por superficie ATP: residuo contra tu Elo general
(2015-2026).

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (espejo de
archivo; corte 2026-05-25). Caché en tennis/cache/.

Verificación de campos (declarada): cada partido trae surface
(Hard/Clay/Grass; Carpet y vacío se excluyen), ganador/perdedor y
fecha. NO hay punto a punto ni tracking: la especialización se mide
solo en resultados de partido contra la expectativa previa.

Método (propio, declarado)
--------------------------
- Elo general secuencial como en la pieza 6 (inicio 1500, K=32,
  orden tourney_date/tourney_id/match_num; fuera W/O y DEF; RET
  cuenta como jugado). Antes de cada partido se registra la
  probabilidad esperada de cada jugador según su Elo GENERAL (que
  mezcla superficies: es el punto de comparación honesto).
- Residuo por superficie y jugador = victorias - victorias
  esperadas, por 100 partidos en esa superficie. Positivo = rinde
  en esa superficie mejor de lo que su nivel general predice.
- Encogimiento hacia 0 con prior de 50 partidos en la superficie
  (residuo * n/(n+50)); tabla con mínimo 80 partidos en dura/
  arcilla y 40 en hierba (solo 39 jugadores llegan a 40 en hierba
  en 12 años; con 80 quedaba uno solo, verificado).
- Persistencia split-half: residuo 2016-2020 vs 2021-2026 por
  superficie (mín. 40 partidos en cada mitad en dura/arcilla, 20
  en hierba); correlación de Pearson. Si r≈0, la
  "especialización" es ruido de calendario.
- 2015 es año de arranque del Elo (todos parten de 1500): actualiza
  ratings pero NO acumula residuos, para no premiar a quien ya era
  élite en 2015 con residuos de arranque.
- También: residuo medio de liga por superficie (debe ser ≈0 por
  construcción salvo el arranque del Elo en 2015) y dispersión
  (desviación típica del residuo encogido) por superficie: hierba
  tiene menos partidos, así que su dispersión cruda engaña.

Límites: el Elo general ya absorbe parte de la especialización
(quien juega mucho en arcilla lleva su arcilla dentro del general);
el residuo es por tanto una cota inferior del efecto. Calendario y
cuadro no son aleatorios (semillas, wild cards locales). Agregado
por partido, sin estado del marcador.

Uso: python3 tennis/src/atp_surface_specialization.py
Salida: docs/data/atp_surface_specialization.json · Solo stdlib.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
YEARS = list(range(2015, 2027))
SURFACES = ("Hard", "Clay", "Grass")
SURF_ES = {"Hard": "Dura", "Clay": "Arcilla", "Grass": "Hierba"}
K, START = 32.0, 1500.0


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def blank():
    return {"matches": 0, "wins": 0, "expected": 0.0}


def resid(d):
    return 100 * (d["wins"] - d["expected"]) / d["matches"] if d["matches"] else None


def main():
    matches = []
    for y in YEARS:
        with open(CACHE / f"atp_matches_{y}.csv", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["surface"] not in SURFACES:
                    continue
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))
    cutoff = max(r["tourney_date"] for r in matches)
    elo = defaultdict(lambda: START)
    names = {}
    # stats[(player, surface, half)] y stats_all[(player, surface)]
    stats, stats_all = defaultdict(blank), defaultdict(blank)
    league = defaultdict(blank)
    for r in matches:
        w, l, surf = r["winner_id"], r["loser_id"], r["surface"]
        names[w], names[l] = r["winner_name"], r["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        half = 1 if int(r["tourney_date"][:4]) <= 2020 else 2
        burn_in = int(r["tourney_date"][:4]) == 2015
        for pid, won, exp in ((w, 1, ew), (l, 0, 1 - ew)):
            if burn_in:
                continue
            for store, key in ((stats, (pid, surf, half)), (stats_all, (pid, surf))):
                d = store[key]
                d["matches"] += 1; d["wins"] += won; d["expected"] += exp
            d = league[surf]
            d["matches"] += 1; d["wins"] += won; d["expected"] += exp
        elo[w] += K * (1 - ew)
        elo[l] += K * (0 - (1 - ew))
    by_surface = []
    for surf in SURFACES:
        d = league[surf]
        rows = []
        for (pid, s), dd in stats_all.items():
            if s == surf and dd["matches"] >= (40 if surf == "Grass" else 80):
                raw = resid(dd)
                rows.append({"player": names[pid], "matches": dd["matches"],
                             "wins": dd["wins"], "expected_wins": round(dd["expected"], 1),
                             "resid_per100": round(raw, 2),
                             "resid_shrunk": round(raw * dd["matches"] / (dd["matches"] + 50), 2),
                             "win_rate": round(dd["wins"] / dd["matches"], 4)})
        rows.sort(key=lambda r: -r["resid_shrunk"])
        xs, ys = [], []
        for (pid, s, half), dd in stats.items():
            min_half = 20 if surf == "Grass" else 40
            if s != surf or half != 1 or dd["matches"] < min_half:
                continue
            other = stats.get((pid, s, 2))
            if other and other["matches"] >= min_half:
                xs.append(resid(dd)); ys.append(resid(other))
        shrunk = [r["resid_shrunk"] for r in rows]
        by_surface.append({
            "surface": surf, "surface_es": SURF_ES[surf],
            "player_matches": d["matches"], "matches": d["matches"] // 2,
            "league_resid_per100": round(resid(d), 3),
            "qualifiers": len(rows), "min_matches": 40 if surf == "Grass" else 80,
            "sd_resid_shrunk": round(statistics.stdev(shrunk), 2) if len(shrunk) > 2 else None,
            "split_half": {"players": len(xs), "r": corr(xs, ys)},
            "top": rows[:10], "bottom": rows[-5:][::-1], "players": rows})
    # contraste arcilla-hierba y arcilla-dura por jugador (mín. 60 en cada una)
    contrasts = []
    for (pid, s), dd in stats_all.items():
        if s != "Clay" or dd["matches"] < 60:
            continue
        hard = stats_all.get((pid, "Hard"))
        grass = stats_all.get((pid, "Grass"))
        if hard and hard["matches"] >= 60:
            rc = resid(dd) * dd["matches"] / (dd["matches"] + 50)
            rh = resid(hard) * hard["matches"] / (hard["matches"] + 50)
            contrasts.append({"player": names[pid], "clay_matches": dd["matches"],
                              "hard_matches": hard["matches"],
                              "grass_matches": grass["matches"] if grass else 0,
                              "clay_minus_hard_shrunk": round(rc - rh, 2),
                              "clay_shrunk": round(rc, 2), "hard_shrunk": round(rh, 2),
                              "grass_shrunk": round(resid(grass) * grass["matches"] /
                                                    (grass["matches"] + 50), 2)
                              if grass and grass["matches"] >= 30 else None})
    contrasts.sort(key=lambda r: -r["clay_minus_hard_shrunk"])
    out = {
        "meta": {"source": "Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0, espejo de archivo)",
                 "cutoff": f"{cutoff[:4]}-{cutoff[4:6]}-{cutoff[6:]}",
                 "matches": len(matches),
                 "definition": "Residuo = victorias menos esperadas por Elo general previo (K=32), por 100 partidos en la superficie; encogido con prior de 50 partidos.",
                 "limits": "El Elo general absorbe parte de la especialización (cota inferior); calendario/cuadro no aleatorios; agregado por partido sin punto a punto."},
        "by_surface": by_surface,
        "clay_minus_hard": contrasts,
    }
    dest = REPO / "docs" / "data" / "atp_surface_specialization.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    for b in by_surface:
        print(b["surface"], b["matches"], "league", b["league_resid_per100"],
              "sd", b["sd_resid_shrunk"], "split", b["split_half"])
        print(" top", [(r["player"], r["resid_shrunk"], r["matches"]) for r in b["top"][:5]])
        print(" bottom", [(r["player"], r["resid_shrunk"], r["matches"]) for r in b["bottom"][:3]])
    print("clay-hard top", contrasts[:5]); print("clay-hard bottom", contrasts[-5:])


if __name__ == "__main__":
    main()
