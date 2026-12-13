#!/usr/bin/env python3
"""
Play-action y EPA — NFL 2022-2026 (FTN charting vía nflverse + pbp).

Datos: nflverse open data. El play-by-play estándar NO trae play-action
(verificado: sin columna en 2021-2026); el charting FTN que nflverse
publica en el release `ftn_charting` sí (`is_play_action`), desde 2022.
Se descarga a nfl/cache/ (gitignored) y se une al pbp por
(nflverse_game_id, nflverse_play_id) = (game_id, play_id).
EPA/CPOE son modelos de nflfastR, no propios. 2026 en curso.

Método (propio, declarado)
--------------------------
- Universo: REG, jugadas de pase chartadas (play_type pass, down 1-4,
  sin kneel/spike) con fila FTN. Cobertura del join se reporta.
- Comparación cruda play-action vs pase sin engaño: EPA/jugada, éxito
  (EPA>0), CPOE, air yards, sack%, INT%, TD%, shotgun vs bajo centro.
- Ajuste propio por contexto: EPA observado menos EPA medio de su
  cubeta (down x distancia 1-3/4-6/7-10/11+ x zona de campo) calculado
  sobre todos los pases; el ajuste no incluye rival ni marcador.
- Cortes: por down, por formación (shotgun/bajo centro), por temporada,
  equipo-temporada (uso% y EPA, mín. 150 pases) y QB-temporada
  (mín. 100 pases chartados). Persistencia equipo del uso y del EPA
  play-action año a año.
- RPO y screen se cuentan aparte (FTN): no se mezclan con play-action.

Límites: charting FTN es juicio humano publicado por nflverse; la
selección de cuándo engañar responde a la defensa y al marcador (no es
experimento). Sin datos de cobertura en el abierto.

Uso: python3 nfl/src/nfl_play_action_epa.py
Salida: docs/data/nfl_play_action.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2022, 2027))
FTN_URL = ("https://github.com/nflverse/nflverse-data/releases/download/"
           "ftn_charting/ftn_charting_{year}.csv")
PBP_URL = ("https://github.com/nflverse/nflverse-data/releases/download/pbp/"
           "play_by_play_{year}.csv.gz")


def ensure_cache():
    CACHE.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        for name, url in ((f"ftn_charting_{year}.csv", FTN_URL),
                          (f"play_by_play_{year}.csv.gz", PBP_URL)):
            dest = CACHE / name
            if not dest.exists():
                print(f"Descargando {name}…")
                urllib.request.urlretrieve(url.format(year=year), dest)


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def bucket(r):
    d = int(r["down"]); ytg = fnum(r["ydstogo"]) or 0; yl = fnum(r["yardline_100"]) or 50
    dist = "1-3" if ytg <= 3 else "4-6" if ytg <= 6 else "7-10" if ytg <= 10 else "11+"
    zone = "red" if yl <= 20 else "mid" if yl <= 50 else "propio"
    return (d, dist, zone)


def add(c, r, pa, adj):
    epa = fnum(r["epa"]) or 0.0
    c["n"] += 1; c["epa"] += epa; c["adj"] += adj; c["success"] += epa > 0
    c["sack"] += r["sack"] == "1"; c["int"] += r["interception"] == "1"
    c["td"] += r["pass_touchdown"] == "1"; c["pa"] += pa
    c["shotgun"] += r["shotgun"] == "1"
    ay = fnum(r["air_yards"])
    if ay is not None:
        c["air"] += ay; c["air_n"] += 1
    cpoe = fnum(r["cpoe"])
    if cpoe is not None:
        c["cpoe"] += cpoe; c["cpoe_n"] += 1
    c["yds"] += fnum(r["yards_gained"]) or 0


def finish(c):
    n = c["n"]
    return {"plays": n, "pa_share": round(c["pa"] / n, 4) if n else None,
            "epa_per_play": round(c["epa"] / n, 3) if n else None,
            "epa_adj_context": round(c["adj"] / n, 3) if n else None,
            "success_pct": round(c["success"] / n, 4) if n else None,
            "sack_pct": round(c["sack"] / n, 4) if n else None,
            "int_pct": round(c["int"] / n, 4) if n else None,
            "td_pct": round(c["td"] / n, 4) if n else None,
            "shotgun_share": round(c["shotgun"] / n, 4) if n else None,
            "air_yards_mean": round(c["air"] / c["air_n"], 2) if c["air_n"] else None,
            "cpoe_mean": round(c["cpoe"] / c["cpoe_n"], 2) if c["cpoe_n"] else None,
            "yards_per_play": round(c["yds"] / n, 2) if n else None}


def main():
    ensure_cache()
    rows = []  # pases chartados
    pbp_passes = 0; ftn_rows = 0; dates = []
    for year in YEARS:
        ftn = {}
        with open(CACHE / f"ftn_charting_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ftn_rows += 1
                ftn[(r["nflverse_game_id"], r["nflverse_play_id"])] = r
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["play_type"] != "pass" \
                        or r["down"] not in ("1", "2", "3", "4") \
                        or r["qb_kneel"] == "1" or r["qb_spike"] == "1":
                    continue
                pbp_passes += 1
                ch = ftn.get((r["game_id"], r["play_id"]))
                if ch is None:
                    continue
                r["_pa"] = ch["is_play_action"] == "TRUE"
                r["_rpo"] = ch["is_rpo"] == "TRUE"
                r["_screen"] = ch["is_screen_pass"] == "TRUE"
                r["_year"] = year
                rows.append(r); dates.append(r["game_date"])
    # medias por cubeta de contexto (todos los pases chartados)
    bsum = defaultdict(Counter)
    for r in rows:
        b = bucket(r); bsum[b]["n"] += 1; bsum[b]["epa"] += fnum(r["epa"]) or 0
    bmean = {b: c["epa"] / c["n"] for b, c in bsum.items()}
    groups = {k: Counter() for k in ("play_action", "no_play_action", "rpo", "screen", "all")}
    by_down = defaultdict(Counter); by_formation = defaultdict(Counter)
    by_year = defaultdict(Counter); team_season = defaultdict(Counter)
    team_season_pa = defaultdict(Counter); qb_season_pa = defaultdict(Counter)
    for r in rows:
        pa = r["_pa"]; adj = (fnum(r["epa"]) or 0) - bmean[bucket(r)]
        add(groups["all"], r, pa, adj)
        add(groups["play_action" if pa else "no_play_action"], r, pa, adj)
        if r["_rpo"]:
            add(groups["rpo"], r, pa, adj)
        if r["_screen"]:
            add(groups["screen"], r, pa, adj)
        key = "pa" if pa else "no_pa"
        add(by_down[(r["down"], key)], r, pa, adj)
        add(by_formation[("shotgun" if r["shotgun"] == "1" else "bajo_centro", key)], r, pa, adj)
        add(by_year[(r["_year"], key)], r, pa, adj)
        add(team_season[(r["posteam"], r["_year"])], r, pa, adj)
        if pa:
            add(team_season_pa[(r["posteam"], r["_year"])], r, pa, adj)
            if r["passer_player_name"]:
                add(qb_season_pa[(r["passer_player_name"], r["posteam"], r["_year"])], r, pa, adj)
    ts_rows = []
    for (team, year), c in team_season.items():
        if c["n"] >= 150:
            pa_c = team_season_pa[(team, year)]
            ts_rows.append({"team": team, "season": year, **finish(c),
                            "pa_epa_per_play": round(pa_c["epa"] / pa_c["n"], 3) if pa_c["n"] else None,
                            "pa_plays": pa_c["n"]})
    ts_rows.sort(key=lambda r: -r["pa_share"])
    qb_rows = [{"qb": q, "team": t, "season": y, **finish(c)}
               for (q, t, y), c in qb_season_pa.items() if c["n"] >= 60]
    qb_rows.sort(key=lambda r: -r["epa_per_play"])
    # persistencia equipo año a año
    by_team = defaultdict(dict)
    for r in ts_rows:
        by_team[r["team"]][r["season"]] = r
    share_pairs = [(d[y]["pa_share"], d[y + 1]["pa_share"]) for d in by_team.values()
                   for y in d if y + 1 in d]
    epa_pairs = [(d[y]["pa_epa_per_play"], d[y + 1]["pa_epa_per_play"]) for d in by_team.values()
                 for y in d if y + 1 in d and d[y]["pa_epa_per_play"] is not None
                 and d[y + 1]["pa_epa_per_play"] is not None]
    out = {
        "meta": {"source": "nflverse: FTN charting (is_play_action) + play_by_play; EPA/CPOE nflfastR",
                 "seasons": YEARS, "date_min": min(dates), "date_max": max(dates),
                 "pbp_pass_plays_reg": pbp_passes, "charted_pass_plays": len(rows),
                 "join_coverage": round(len(rows) / pbp_passes, 4),
                 "ftn_rows_total": ftn_rows,
                 "note_2026": "temporada 2026 en curso en la caché",
                 "limits": "charting humano FTN; selección no experimental; ajuste por down/distancia/zona, sin rival ni marcador"},
        "groups": {k: finish(c) for k, c in groups.items()},
        "by_down": {f"{d}_{k}": finish(c) for (d, k), c in sorted(by_down.items())},
        "by_formation": {f"{f}_{k}": finish(c) for (f, k), c in sorted(by_formation.items())},
        "by_year": {f"{y}_{k}": finish(c) for (y, k), c in sorted(by_year.items())},
        "team_seasons_min150": ts_rows,
        "qb_seasons_pa_min60": qb_rows,
        "persistence_team": {"pa_share_corr": corr([a for a, _ in share_pairs], [b for _, b in share_pairs]),
                             "pa_share_pairs": len(share_pairs),
                             "pa_epa_corr": corr([a for a, _ in epa_pairs], [b for _, b in epa_pairs]),
                             "pa_epa_pairs": len(epa_pairs)},
    }
    dest = REPO / "docs" / "data" / "nfl_play_action.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest} charted={len(rows)}/{pbp_passes} ({out['meta']['join_coverage']}) {min(dates)}..{max(dates)}")
    for k, v in out["groups"].items():
        print(k, v)
    print("down", {k: (v["plays"], v["epa_per_play"], v["epa_adj_context"]) for k, v in out["by_down"].items()})
    print("form", {k: (v["plays"], v["epa_per_play"]) for k, v in out["by_formation"].items()})
    print("year pa share", {y: out["by_year"][f"{y}_pa"]["plays"] for y in YEARS})
    print("teams uso top", [(r["team"], r["season"], r["pa_share"], r["pa_epa_per_play"]) for r in ts_rows[:5]])
    print("teams uso bottom", [(r["team"], r["season"], r["pa_share"]) for r in ts_rows[-3:]])
    print("qb pa top", [(r["qb"], r["season"], r["plays"], r["epa_per_play"]) for r in qb_rows[:5]])
    print("persist", out["persistence_team"])


if __name__ == "__main__":
    main()
