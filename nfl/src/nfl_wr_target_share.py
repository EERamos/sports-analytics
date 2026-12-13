#!/usr/bin/env python3
"""
NFL: cuota de targets y EPA por target de los WR, 2021-2026.

Datos: nflverse open data (play_by_play 2021-2026 + players), caché en
nfl/cache/ (gitignored). EPA es el modelo de nflfastR, no propio.
2026 en curso (semanas 1-14 en caché al corte de wave 5/6).

Método (propio, declarado)
--------------------------
- Target = pass_attempt=1 con receiver_player_id, temporada regular,
  sin spikes (play_type no_pass fuera por construcción). Incluye
  incompletos e intercepciones lanzadas a ese receptor: el EPA del
  target carga con el resultado de la jugada (declarado: EPA/target
  mezcla QB, cobertura y receptor; no es una métrica pura del WR).
- WR = position_group=WR en players.csv (posición actual del archivo;
  un jugador que cambió de grupo queda en el grupo de hoy: límite).
- Cuota de targets (target share) = targets del jugador / targets de
  su equipo en esa temporada (todos los grupos). También cuota de
  dropbacks del equipo (pass_attempt + sack) como contraste.
- Por temporada-jugador (mín. 80 targets) y ventana completa (mín.
  300): EPA/target, recepción %, yardas/target, aDOT (air_yards medio),
  YAC/recepción, TD/target, explosivo (20+ yd), éxito (EPA>0),
  CPOE medio del target (cpoe de nflfastR, del QB: contexto).
- Concentración: por equipo-temporada, cuota del WR1 y HHI de targets
  entre receptores; correlación con EPA/pase del equipo.
- Persistencia: EPA/target y cuota entre temporadas consecutivas con
  80+ targets en ambas (¿la eficiencia persiste o solo el volumen?).
- Profundidad: EPA/target por cubeta de air_yards (detrás de línea,
  0-9, 10-19, 20+) para toda la liga WR.

Límites: sin ajuste por QB ni cobertura; air_yards falta en algunos
targets (se reporta cobertura); 2026 parcial; posición de hoy.

Uso: python3 nfl/src/nfl_wr_target_share.py
Salida: docs/data/nfl_wr_target_share.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
PBP_URL = ("https://github.com/nflverse/nflverse-data/releases/download/pbp/"
           "play_by_play_{year}.csv.gz")
PLAYERS_URL = ("https://github.com/nflverse/nflverse-data/releases/download/players/"
               "players.csv")
YEARS = list(range(2021, 2027))


def ensure_cache():
    CACHE.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        dest = CACHE / f"play_by_play_{year}.csv.gz"
        if not dest.exists():
            print(f"Descargando pbp {year}…"); urllib.request.urlretrieve(PBP_URL.format(year=year), dest)
    if not (CACHE / "players.csv").exists():
        urllib.request.urlretrieve(PLAYERS_URL, CACHE / "players.csv")


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def finish(c):
    n = c["targets"]
    return {"targets": n, "epa_per_target": round(c["epa"] / n, 3),
            "catch_pct": round(c["catches"] / n, 3),
            "yards_per_target": round(c["yards"] / n, 2),
            "adot": round(c["air"] / c["air_n"], 2) if c["air_n"] else None,
            "air_coverage": round(c["air_n"] / n, 3),
            "yac_per_catch": round(c["yac"] / c["catches"], 2) if c["catches"] else None,
            "td_per_target": round(c["td"] / n, 4),
            "explosive_pct": round(c["explosive"] / n, 3),
            "success_pct": round(c["success"] / n, 3),
            "cpoe": round(c["cpoe"] / c["cpoe_n"], 2) if c["cpoe_n"] else None}


def main():
    ensure_cache()
    players = {}
    with open(CACHE / "players.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            players[r["gsis_id"]] = r
    season_player = defaultdict(Counter)   # (season, id) WR
    career = defaultdict(Counter)
    team_season = Counter()                # (season, team) targets totales
    team_dropbacks = Counter()
    team_pass = defaultdict(Counter)       # EPA por pase del equipo
    receiver_targets_team = defaultdict(Counter)  # (season,team) -> id:targets
    depth = defaultdict(Counter)
    league_wr, league_all = Counter(), Counter()
    dates, weeks_2026 = [], set()
    names, teams_of = {}, {}
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG":
                    continue
                dates.append(r["game_date"])
                if year == 2026:
                    weeks_2026.add(int(r["week"]))
                team = r["posteam"]
                if not team:
                    continue
                if r["pass_attempt"] == "1" or r["sack"] == "1":
                    team_dropbacks[(year, team)] += 1
                if r["pass_attempt"] != "1":
                    continue
                epa = fnum(r["epa"]) or 0.0
                tp = team_pass[(year, team)]; tp["passes"] += 1; tp["epa"] += epa
                rid = r["receiver_player_id"]
                if not rid:
                    continue
                team_season[(year, team)] += 1
                receiver_targets_team[(year, team)][rid] += 1
                is_wr = (players.get(rid) or {}).get("position_group") == "WR"
                yards = fnum(r["yards_gained"]) or 0.0
                air, yac, cpoe = fnum(r["air_yards"]), fnum(r["yards_after_catch"]), fnum(r["cpoe"])
                catch = r["complete_pass"] == "1"
                for store in ([league_all] + ([league_wr] if is_wr else [])):
                    store["targets"] += 1; store["epa"] += epa; store["catches"] += catch
                    store["yards"] += yards; store["td"] += r["touchdown"] == "1"
                    store["explosive"] += yards >= 20; store["success"] += epa > 0
                    if air is not None: store["air"] += air; store["air_n"] += 1
                    if yac is not None and catch: store["yac"] += yac
                    if cpoe is not None: store["cpoe"] += cpoe; store["cpoe_n"] += 1
                if not is_wr:
                    continue
                names[rid] = r["receiver_player_name"]
                teams_of[(year, rid)] = team
                bucket = ("Detrás de la línea (<0)" if air is not None and air < 0 else
                          "Corto (0–9)" if air is not None and air < 10 else
                          "Intermedio (10–19)" if air is not None and air < 20 else
                          "Profundo (20+)" if air is not None else "Sin air_yards")
                for store in (season_player[(year, rid)], career[rid], depth[bucket]):
                    store["targets"] += 1; store["epa"] += epa; store["catches"] += catch
                    store["yards"] += yards; store["td"] += r["touchdown"] == "1"
                    store["explosive"] += yards >= 20; store["success"] += epa > 0
                    if air is not None: store["air"] += air; store["air_n"] += 1
                    if yac is not None and catch: store["yac"] += yac
                    if cpoe is not None: store["cpoe"] += cpoe; store["cpoe_n"] += 1

    seasons = []
    for (year, rid), c in season_player.items():
        if c["targets"] < 80:
            continue
        team = teams_of[(year, rid)]
        seasons.append({"season": year, "player": names[rid], "team": team,
                        "target_share": round(c["targets"] / team_season[(year, team)], 3),
                        "dropback_share": round(c["targets"] / team_dropbacks[(year, team)], 3),
                        **finish(c)})
    career_rows = []
    for rid, c in career.items():
        if c["targets"] < 300:
            continue
        career_rows.append({"player": names[rid], **finish(c)})
    # Concentración equipo-temporada
    concentration = []
    for (year, team), counter in receiver_targets_team.items():
        total = sum(counter.values())
        shares = sorted((v / total for v in counter.values()), reverse=True)
        wr_shares = sorted((v / total for k, v in counter.items()
                            if (players.get(k) or {}).get("position_group") == "WR"), reverse=True)
        tp = team_pass[(year, team)]
        concentration.append({"season": year, "team": team, "targets": total,
                              "wr1_share": round(wr_shares[0], 3) if wr_shares else None,
                              "top_share": round(shares[0], 3),
                              "hhi": round(sum(s * s for s in shares), 3),
                              "team_epa_per_pass": round(tp["epa"] / tp["passes"], 3)})
    conc_corr = {
        "wr1_share_vs_team_epa": corr([c["wr1_share"] for c in concentration],
                                      [c["team_epa_per_pass"] for c in concentration]),
        "hhi_vs_team_epa": corr([c["hhi"] for c in concentration],
                                [c["team_epa_per_pass"] for c in concentration]),
        "team_seasons": len(concentration)}
    # Persistencia temporadas consecutivas 80+
    by_player = defaultdict(dict)
    for s in seasons:
        by_player[s["player"]][s["season"]] = s
    pairs_share, pairs_epa = [], []
    for yrs in by_player.values():
        for y in sorted(yrs):
            if y + 1 in yrs:
                pairs_share.append((yrs[y]["target_share"], yrs[y + 1]["target_share"]))
                pairs_epa.append((yrs[y]["epa_per_target"], yrs[y + 1]["epa_per_target"]))
    share_vs_epa = corr([s["target_share"] for s in seasons],
                        [s["epa_per_target"] for s in seasons])
    out = {
        "meta": {"source": "nflverse/nflfastR (datos abiertos); EPA de nflfastR",
                 "seasons": "2021-2026 REG", "date_range": [min(dates), max(dates)],
                 "weeks_2026": sorted(weeks_2026),
                 "wr_definition": "position_group=WR en players.csv (posición actual)"},
        "league_wr": finish(league_wr), "league_all_targets": finish(league_all),
        "wr_share_of_targets": round(league_wr["targets"] / league_all["targets"], 3),
        "by_depth": [{"bucket": k, **finish(v)} for k, v in depth.items()],
        "seasons_min80": sorted(seasons, key=lambda s: -s["target_share"]),
        "career_min300": sorted(career_rows, key=lambda s: -s["epa_per_target"]),
        "concentration": sorted(concentration, key=lambda c: -c["wr1_share"]),
        "concentration_corr": conc_corr,
        "persistence": {"pairs": len(pairs_share),
                        "target_share_r": corr([a for a, _ in pairs_share], [b for _, b in pairs_share]),
                        "epa_per_target_r": corr([a for a, _ in pairs_epa], [b for _, b in pairs_epa])},
        "share_vs_epa_corr_seasons": share_vs_epa,
    }
    dest = REPO / "docs" / "data" / "nfl_wr_target_share.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("liga WR", out["league_wr"], "cuota targets", out["wr_share_of_targets"])
    print("profundidad", out["by_depth"])
    print("share top", [(s["season"], s["player"], s["target_share"], s["epa_per_target"]) for s in out["seasons_min80"][:8]])
    print("EPA/target top", [(s["season"], s["player"], s["epa_per_target"], s["targets"]) for s in
          sorted(seasons, key=lambda s: -s["epa_per_target"])[:8]])
    print("carrera", [(s["player"], s["epa_per_target"], s["targets"]) for s in out["career_min300"][:8]])
    print("concentración", conc_corr, out["concentration"][:3])
    print("persistencia", out["persistence"], "share-vs-epa", share_vs_epa)
    print(f"OK -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
