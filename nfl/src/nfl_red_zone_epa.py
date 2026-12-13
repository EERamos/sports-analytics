#!/usr/bin/env python3
"""
NFL: zona roja (red zone) y EPA, 2021-2026 (nflverse).

Datos: nflverse open data (play_by_play 2021-2026), caché en nfl/cache/
(gitignored). EPA/EP son el modelo de nflfastR, no propio. 2026 en curso.

Método (propio, declarado)
--------------------------
- Jugada de zona roja: REG, yardline_100 <= 20, down 1-4, play_type
  pass/run, sin kneels/spikes. Pase incluye sacks y scrambles de dropback
  (play_type pass de nflfastR); carrera = play_type run.
- Bandas: 16-20, 11-15, 6-10, 1-5 y goal-to-go; por down; pase vs carrera
  en cada banda. EPA/jugada, success (EPA>0), TD%, turnover% (intercepción
  o fumble perdido), sack% en pases.
- Contraste con fuera de zona roja (21-50 y 51+): la compresión del campo
  se ve en EPA y en la cuota de pase.
- Drives: fixed_drive por partido/equipo que llega a yardline<=20 en una
  jugada scrimmage; resultado fixed_drive_result (Touchdown, Field goal,
  Turnover, Downs, ...). Conversión = % TD del drive.
- Equipo-temporada (80+ jugadas RZ) y QB-temporada (80+ pases RZ, por
  passer_player_name); persistencia equipo año a año del EPA/RZ y del
  %TD de drives. 2026 parcial: se rotula, no se anualiza.

Límites: EPA hereda el modelo nflfastR (EP según down/distancia/posición/
reloj); sin charting de cobertura ni personal; el %TD de drive depende de
desde dónde se entra a la zona (declarado, banda de entrada en el JSON).

Uso: python3 nfl/src/nfl_red_zone_epa.py
Salida: docs/data/nfl_red_zone.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
PBP_URL = ("https://github.com/nflverse/nflverse-data/releases/download/pbp/"
           "play_by_play_{year}.csv.gz")
YEARS = list(range(2021, 2027))


def ensure_cache():
    CACHE.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        dest = CACHE / f"play_by_play_{year}.csv.gz"
        if not dest.exists():
            print(f"Descargando pbp {year}…")
            urllib.request.urlretrieve(PBP_URL.format(year=year), dest)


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


def band(yl):
    return "16-20" if yl >= 16 else "11-15" if yl >= 11 else "6-10" if yl >= 6 else "1-5"


def finish(c):
    n = c["n"]
    return {"plays": n,
            "epa_per_play": round(c["epa"] / n, 3) if n else None,
            "success_pct": round(c["success"] / n, 4) if n else None,
            "td_pct": round(c["td"] / n, 4) if n else None,
            "turnover_pct": round(c["to"] / n, 4) if n else None,
            "pass_share": round(c["pass"] / n, 4) if n else None,
            "yards_per_play": round(c["yds"] / n, 2) if n else None}


def add(c, r):
    epa = fnum(r["epa"]) or 0.0
    c["n"] += 1; c["epa"] += epa; c["success"] += epa > 0
    c["td"] += r["touchdown"] == "1"
    c["to"] += r["interception"] == "1" or r["fumble_lost"] == "1"
    c["pass"] += r["play_type"] == "pass"
    c["yds"] += fnum(r["yards_gained"]) or 0
    c["sack"] += r["sack"] == "1"


def main():
    ensure_cache()
    league_rz, outside = Counter(), defaultdict(Counter)
    by_band, by_band_type, by_down, by_year = (defaultdict(Counter) for _ in range(4))
    team_season, qb_season = defaultdict(Counter), defaultdict(Counter)
    drives = {}   # (game, posteam, fixed_drive) -> dict
    dates = []
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG":
                    continue
                yl = fnum(r["yardline_100"])
                if r["posteam"] and r["fixed_drive"] and yl is not None \
                        and r["play_type"] in ("pass", "run"):
                    key = (r["game_id"], r["posteam"], r["fixed_drive"])
                    d = drives.setdefault(key, {"team": r["posteam"], "season": year,
                                                "result": r["fixed_drive_result"],
                                                "min_yl": yl, "entry_yl": None})
                    if yl <= 20 and d["entry_yl"] is None:
                        d["entry_yl"] = yl
                    d["min_yl"] = min(d["min_yl"], yl)
                    if r["fixed_drive_result"]:
                        d["result"] = r["fixed_drive_result"]
                if r["play_type"] not in ("pass", "run") or r["down"] not in ("1", "2", "3", "4") \
                        or r["qb_kneel"] == "1" or r["qb_spike"] == "1" or yl is None:
                    continue
                dates.append(r["game_date"])
                if yl > 20:
                    add(outside["21-50" if yl <= 50 else "51+"], r)
                    continue
                add(league_rz, r)
                b = band(yl)
                for c in (by_band[b], by_band_type[(b, r["play_type"])],
                          by_down[r["down"]], by_year[year],
                          team_season[(r["posteam"], year)]):
                    add(c, r)
                if r["goal_to_go"] == "1":
                    add(by_band["goal_to_go"], r)
                    add(by_band_type[("goal_to_go", r["play_type"])], r)
                if r["play_type"] == "pass" and r["passer_player_name"]:
                    add(qb_season[(r["passer_player_name"], r["posteam"], year)], r)
    rz_drives = [d for d in drives.values() if d["entry_yl"] is not None]
    drive_results = Counter(d["result"] or "?" for d in rz_drives)
    entry_band = defaultdict(Counter)
    team_drives = defaultdict(Counter)
    for d in rz_drives:
        for c in (entry_band[band(d["entry_yl"])], team_drives[(d["team"], d["season"])]):
            c["drives"] += 1; c["td"] += d["result"] == "Touchdown"
            c["fg"] += d["result"] == "Field goal"
            c["empty"] += d["result"] not in ("Touchdown", "Field goal")
    teams = []
    for (t, y), c in team_season.items():
        if c["n"] >= 80:
            dc = team_drives[(t, y)]
            teams.append({"team": t, "season": y, **finish(c),
                          "rz_drives": dc["drives"],
                          "drive_td_pct": round(dc["td"] / dc["drives"], 4) if dc["drives"] else None,
                          "drive_fg_pct": round(dc["fg"] / dc["drives"], 4) if dc["drives"] else None,
                          "drive_empty_pct": round(dc["empty"] / dc["drives"], 4) if dc["drives"] else None})
    teams.sort(key=lambda r: -r["epa_per_play"])
    qbs = [{"qb": q, "team": t, "season": y, **finish(c),
            "sack_pct": round(c["sack"] / c["n"], 4)}
           for (q, t, y), c in qb_season.items() if c["n"] >= 80]
    qbs.sort(key=lambda r: -r["epa_per_play"])
    by_team_year = {(t["team"], t["season"]): t for t in teams}
    pairs = [(v, by_team_year[(k[0], k[1] + 1)]) for k, v in by_team_year.items()
             if (k[0], k[1] + 1) in by_team_year]
    out = {
        "meta": {"seasons": "2021-2026", "date_min": min(dates), "date_max": max(dates),
                 "red_zone_plays": league_rz["n"],
                 "note_2026": "2026 en curso en la caché; no anualizado.",
                 "source": "nflverse/nflfastR (EPA/EP de nflfastR)",
                 "definition": "REG, yardline_100<=20, down 1-4, pass/run, sin kneel/spike. "
                               "Drive RZ = fixed_drive que llega a <=20 en jugada scrimmage."},
        "league_red_zone": finish(league_rz),
        "outside_red_zone": {k: finish(c) for k, c in sorted(outside.items())},
        "by_band": {b: finish(by_band[b]) for b in ("16-20", "11-15", "6-10", "1-5", "goal_to_go")},
        "by_band_and_type": {f"{b}_{t}": finish(by_band_type[(b, t)])
                             for b in ("16-20", "11-15", "6-10", "1-5", "goal_to_go")
                             for t in ("pass", "run")},
        "by_down": {d: finish(by_down[d]) for d in ("1", "2", "3", "4")},
        "by_year": {str(y): finish(by_year[y]) for y in YEARS},
        "drives": {"red_zone_drives": len(rz_drives),
                   "results": dict(drive_results.most_common()),
                   "td_pct": round(drive_results["Touchdown"] / len(rz_drives), 4),
                   "fg_pct": round(drive_results["Field goal"] / len(rz_drives), 4),
                   "by_entry_band": {b: {"drives": c["drives"],
                                         "td_pct": round(c["td"] / c["drives"], 4),
                                         "fg_pct": round(c["fg"] / c["drives"], 4),
                                         "empty_pct": round(c["empty"] / c["drives"], 4)}
                                     for b, c in sorted(entry_band.items())}},
        "team_seasons_min80": teams,
        "qb_seasons_min80_passes": qbs,
        "persistence_team": {
            "pairs": len(pairs),
            "epa_per_play_corr": corr([a["epa_per_play"] for a, _ in pairs],
                                      [b["epa_per_play"] for _, b in pairs]),
            "drive_td_pct_corr": corr([a["drive_td_pct"] for a, _ in pairs],
                                      [b["drive_td_pct"] for _, b in pairs])},
    }
    dest = REPO / "docs" / "data" / "nfl_red_zone.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], indent=1)); print(out["league_red_zone"], out["outside_red_zone"])
    print(out["by_band"]); print(out["by_band_and_type"]); print(out["by_down"])
    print(out["drives"]); print(teams[:5]); print(teams[-3:]); print(qbs[:5])
    print(out["persistence_team"]); print("->", dest)


if __name__ == "__main__":
    main()
