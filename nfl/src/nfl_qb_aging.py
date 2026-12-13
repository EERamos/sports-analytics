#!/usr/bin/env python3
"""
NFL: envejecimiento del QB — EPA por dropback según edad, 2021-2026.

Datos: nflverse open data (releases pbp 2021-2026 + players para fecha
de nacimiento y draft). Descarga directa equivalente a nflreadpy;
caché en nfl/cache/ (gitignored). EPA es modelo de nflfastR, no propio.
2026: temporada en curso (semanas 1-14 en los datos al ejecutar).

Método (declarado)
------------------
- Dropback como en la pieza 4: qb_dropback con pasador + scrambles
  atribuidos al QB que corre; sin spikes/kneels; solo REG.
- Edad exacta el día del partido (game_date - birth_date de players).
- Curva por edad cumplida: EPA/db, success, sack%, scramble%, CPOE.
  SESGO DE SUPERVIVENCIA declarado en la página: a los 38 solo juegan
  los élite; la curva transversal NO es la trayectoria de un QB medio.
- Corrección intra-QB: cambio de EPA/db de una temporada a la siguiente
  (ambas >= 200 dropbacks) según edad de la segunda temporada.
- Edad del mejor año: temporada de máximo EPA/db (mín. 200 db) de QBs
  con 3+ temporadas cualificadas en la ventana.
- Extra: EPA/db por ronda de draft (players.draft_round; sin draft =
  undrafted), dropbacks 2021-2026.

Uso: python3 nfl/src/nfl_qb_aging.py [--refresh]
Salida: docs/data/nfl_qb_aging.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, gzip, json, statistics, sys, urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
RELEASE = "https://github.com/nflverse/nflverse-data/releases/download"
SEASONS = list(range(2021, 2027))
MIN_DB_SEASON = 200


def download(url: str, dest: Path, refresh: bool) -> Path:
    if dest.exists() and not refresh:
        return dest
    CACHE.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=180) as r:
        dest.write_bytes(r.read())
    return dest


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def parse_date(s):
    try:
        y, m, d = s.split("-"); return date(int(y), int(m), int(d))
    except (ValueError, AttributeError):
        return None


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    players = {}
    ppath = download(f"{RELEASE}/players/players.csv", CACHE / "players.csv", args.refresh)
    with open(ppath, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("gsis_id"):
                players[row["gsis_id"]] = {
                    "name": row.get("display_name") or row.get("short_name") or row["gsis_id"],
                    "birth": parse_date(row.get("birth_date") or ""),
                    "draft_round": row.get("draft_round") or "",
                    "draft_pick": row.get("draft_pick") or "",
                }

    by_age = defaultdict(Counter); by_age_epa = defaultdict(float)
    by_age_cpoe = defaultdict(lambda: [0.0, 0])
    qb_season = {}   # (pid, season) -> dict
    draft = defaultdict(lambda: {"db": 0, "epa": 0.0, "qbs": set()})
    games, dates = set(), []
    n_db = n_no_birth = 0

    for season in SEASONS:
        path = download(f"{RELEASE}/pbp/play_by_play_{season}.csv.gz",
                        CACHE / f"play_by_play_{season}.csv.gz", args.refresh)
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG":
                    continue
                games.add(r["game_id"])
                if r["game_date"]:
                    dates.append(r["game_date"])
                if r["qb_spike"] == "1" or r["qb_kneel"] == "1":
                    continue
                epa = num(r["epa"])
                if epa is None:
                    continue
                pid, scramble = None, False
                if r["qb_dropback"] == "1" and r["passer_player_id"]:
                    pid = r["passer_player_id"]
                elif r["qb_scramble"] == "1" and r["play_type"] == "run" and r["rusher_player_id"]:
                    pid, scramble = r["rusher_player_id"], True
                if not pid:
                    continue
                n_db += 1
                info = players.get(pid, {})
                qs = qb_season.setdefault((pid, season), {
                    "player_id": pid, "season": season, "db": 0, "epa": 0.0,
                    "teams": Counter(), "age_days_sum": 0, "age_n": 0})
                qs["db"] += 1; qs["epa"] += epa; qs["teams"][r["posteam"]] += 1

                rnd = info.get("draft_round") or "Sin draft"
                d = draft[rnd]; d["db"] += 1; d["epa"] += epa; d["qbs"].add(pid)

                birth, gd = info.get("birth"), parse_date(r["game_date"])
                if not birth or not gd:
                    n_no_birth += 1; continue
                age_exact = (gd - birth).days / 365.25
                qs["age_days_sum"] += (gd - birth).days; qs["age_n"] += 1
                a = int(age_exact)
                b = by_age[a]
                b["db"] += 1; b["success"] += r["success"] == "1"
                b["sacks"] += r["sack"] == "1"; b["scrambles"] += scramble
                b["td"] += r["pass_touchdown"] == "1"
                b["int"] += r["interception"] == "1"
                by_age_epa[a] += epa
                cpoe = num(r["cpoe"]) if r["pass_attempt"] == "1" else None
                if cpoe is not None:
                    by_age_cpoe[a][0] += cpoe; by_age_cpoe[a][1] += 1

    curve = []
    for a in sorted(by_age):
        b = by_age[a]
        if b["db"] < 200:
            continue
        cs, cn = by_age_cpoe[a]
        curve.append({
            "age": a, "dropbacks": b["db"],
            "epa_per_dropback": round(by_age_epa[a] / b["db"], 3),
            "success_rate": round(b["success"] / b["db"], 3),
            "sack_rate": round(b["sacks"] / b["db"], 3),
            "scramble_rate": round(b["scrambles"] / b["db"], 3),
            "td_rate": round(b["td"] / b["db"], 3),
            "int_rate": round(b["int"] / b["db"], 3),
            "cpoe": round(cs / cn, 2) if cn else None,
        })

    seasons_out = []
    for (pid, season), qs in sorted(qb_season.items()):
        if qs["db"] < MIN_DB_SEASON or not qs["age_n"]:
            continue
        seasons_out.append({
            "player_id": pid, "name": players.get(pid, {}).get("name", pid),
            "season": season, "team": qs["teams"].most_common(1)[0][0],
            "age": round(qs["age_days_sum"] / qs["age_n"] / 365.25, 1),
            "dropbacks": qs["db"],
            "epa_per_dropback": round(qs["epa"] / qs["db"], 3),
        })

    by_qb = defaultdict(list)
    for s in seasons_out:
        by_qb[s["player_id"]].append(s)
    # cambio intra-QB temporada a temporada (consecutivas)
    deltas = defaultdict(list)
    for pid, ss in by_qb.items():
        ss.sort(key=lambda x: x["season"])
        for prev, cur in zip(ss, ss[1:]):
            if cur["season"] == prev["season"] + 1:
                deltas[int(cur["age"])].append(
                    cur["epa_per_dropback"] - prev["epa_per_dropback"])
    delta_curve = [{"age": a, "pairs": len(v),
                    "mean_delta_epa": round(statistics.mean(v), 3),
                    "median_delta_epa": round(statistics.median(v), 3)}
                   for a, v in sorted(deltas.items()) if len(v) >= 3]

    best_ages = []
    for pid, ss in by_qb.items():
        if len(ss) >= 3:
            best = max(ss, key=lambda x: x["epa_per_dropback"])
            best_ages.append({"name": best["name"], "best_age": best["age"],
                              "best_season": best["season"],
                              "best_epa": best["epa_per_dropback"],
                              "seasons_qualified": len(ss)})
    best_ages.sort(key=lambda x: -x["best_epa"])
    ages_sorted = sorted(x["best_age"] for x in best_ages)

    trajectories = []
    for pid, ss in by_qb.items():
        if len(ss) >= 4:
            ss.sort(key=lambda x: x["season"])
            trajectories.append({
                "name": ss[0]["name"],
                "points": [[s["season"], s["age"], s["epa_per_dropback"], s["dropbacks"]]
                           for s in ss]})
    trajectories.sort(key=lambda t: -max(p[2] for p in t["points"]))

    draft_out = [{"round": r, "dropbacks": d["db"], "qbs": len(d["qbs"]),
                  "epa_per_dropback": round(d["epa"] / d["db"], 3)}
                 for r, d in draft.items() if d["db"] >= 200]
    draft_out.sort(key=lambda x: (x["round"] == "Sin draft", x["round"]))

    out = {
        "meta": {
            "source": "nflverse open data (pbp 2021-2026 + players); EPA de nflfastR",
            "seasons": SEASONS, "games_reg": len(games),
            "first_game_date": min(dates), "last_game_date": max(dates),
            "dropbacks": n_db, "dropbacks_without_birthdate": n_no_birth,
            "method": "Dropback = qb_dropback con pasador + scrambles; REG; edad exacta al partido; temporada cualificada >=200 dropbacks.",
            "survivorship": "La curva por edad es transversal: a edades altas solo quedan QBs élite. El cambio intra-QB corrige en parte.",
            "note_2026": "2026 en curso en los datos (último partido en last_game_date).",
        },
        "age_curve": curve,
        "within_qb_delta": delta_curve,
        "best_season_age": {
            "qbs_3plus_seasons": len(best_ages),
            "median_best_age": round(statistics.median(ages_sorted), 1) if ages_sorted else None,
            "rows": best_ages,
        },
        "trajectories": trajectories,
        "qb_seasons": sorted(seasons_out, key=lambda x: -x["epa_per_dropback"]),
        "draft_rounds": draft_out,
    }
    dest = REPO / "docs" / "data" / "nfl_qb_aging.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Partidos REG {len(games)} · dropbacks {n_db} · sin nacimiento {n_no_birth} · "
          f"{min(dates)} a {max(dates)}")
    for c in curve:
        print(f"  {c['age']} años db={c['dropbacks']} EPA/db {c['epa_per_dropback']:+.3f} "
              f"sack {c['sack_rate']:.3f} scramble {c['scramble_rate']:.3f} CPOE {c['cpoe']}")
    print("Delta intra-QB:", [(d["age"], d["pairs"], d["mean_delta_epa"]) for d in delta_curve])
    print("Mediana edad mejor año:", out["best_season_age"]["median_best_age"],
          "QBs:", len(best_ages))
    print("Draft:", draft_out)
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
