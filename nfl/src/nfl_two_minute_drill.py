#!/usr/bin/env python3
"""
Two-minute drill y EPA (NFL, nflverse 2021-2026).

Datos: nflverse open data (play_by_play, caché en nfl/cache/).
EPA/WPA son modelos de nflfastR, no propios. 2026 en curso.

Método (propio, declarado)
--------------------------
- Ventana two-minute: half_seconds_remaining <= 120 en Q2 o Q4
  (fin de mitad y fin de partido por separado; prórroga fuera).
  Jugadas pass/run REG con EPA; spikes y kneels fuera del EPA pero
  contados aparte (son parte del drill: parar el reloj / quemarlo).
- Contexto: diferencia de marcador del equipo en ataque (perdiendo
  por 9+, 1-8, empatado, ganando), timeouts propios, zona del campo,
  down, reloj en bandas 120-91/90-61/60-31/30-0, no_huddle, shotgun.
- Comparación: misma liga fuera de ventana (>120 s) y banda 121-300 s,
  con ajuste propio por cubetas down x distancia x zona: EPA esperado
  de cada jugada según la media fuera de ventana de su cubeta; el
  exceso two-minute es observado - esperado. No ajusta por rival.
- Drives: fixed_drive con al menos una jugada pass/run en ventana Q4;
  resultado del drive (TD/FG/punt/turnover/turnover on downs/otro) y
  si el equipo iba perdiendo por <=8 al inicio de la ventana.
- QB/equipo: EPA en ventana Q4 perdiendo por <=8 (el drill de verdad),
  agregado 2021-2026, mínimo 60/80 jugadas; muestra corta, se declara.

Límites: EPA premia yardas aunque el reloj muera; WPA complementa.
La selección es extrema (quien va ganando corre y quema reloj: su EPA
no mide lo mismo). Por eso el titular es el subconjunto perdiendo.

Uso: python3 nfl/src/nfl_two_minute_drill.py
Salida: docs/data/nfl_two_minute.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
SEASONS = range(2021, 2027)


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def agg(rows):
    n = len(rows)
    if not n:
        return {"plays": 0}
    return {
        "plays": n,
        "epa_per_play": round(statistics.mean(r["epa"] for r in rows), 3),
        "wpa_per_play": round(statistics.mean(r["wpa"] for r in rows if r["wpa"] is not None), 4),
        "pass_rate": round(sum(r["play_type"] == "pass" for r in rows) / n, 4),
        "success_rate": round(sum(r["success"] for r in rows) / n, 4),
        "no_huddle_rate": round(sum(r["no_huddle"] for r in rows) / n, 4),
        "shotgun_rate": round(sum(r["shotgun"] for r in rows) / n, 4),
        "turnover_rate": round(sum(r["turnover"] for r in rows) / n, 4),
        "td_rate": round(sum(r["touchdown"] for r in rows) / n, 4),
        "out_of_bounds_rate": round(sum(r["oob"] for r in rows) / n, 4),
    }


def bucket(r):
    d = r["down"] or 1
    dist = "corta" if (r["ydstogo"] or 99) <= 3 else ("media" if (r["ydstogo"] or 99) <= 7 else "larga")
    zone = "propia" if (r["yardline_100"] or 50) > 60 else ("media" if (r["yardline_100"] or 50) > 20 else "roja")
    return (d, dist, zone)


def main():
    plays = []; spikes = Counter(); kneels = Counter(); dates = []
    drives = {}
    for season in SEASONS:
        path = CACHE / f"play_by_play_{season}.csv.gz"
        with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["season_type"] != "REG":
                    continue
                half = fnum(r["half_seconds_remaining"])
                if half is None or r["qtr"] not in ("2", "4"):
                    # Fuera de Q2/Q4 solo sirve como base de ajuste si es pass/run
                    if r["play_type"] in ("pass", "run") and fnum(r["epa"]) is not None \
                            and r["qb_spike"] != "1" and r["qb_kneel"] != "1":
                        plays.append(_row(r, season, 9999))
                    continue
                if r["qb_spike"] == "1":
                    spikes["q" + r["qtr"]] += half <= 120
                    spikes["total"] += 1
                    continue
                if r["qb_kneel"] == "1":
                    kneels["q" + r["qtr"]] += half <= 120
                    kneels["total"] += 1
                    continue
                if r["play_type"] not in ("pass", "run") or fnum(r["epa"]) is None:
                    continue
                row = _row(r, season, half)
                plays.append(row)
                if half <= 120:
                    dates.append(r["game_date"])
                    if r["qtr"] == "4":
                        key = (r["game_id"], r["fixed_drive"])
                        d = drives.setdefault(key, {"team": r["posteam"], "season": season,
                                                    "result": r["fixed_drive_result"],
                                                    "diff_first": row["diff"], "plays": 0,
                                                    "epa": 0.0, "start_yardline": row["yardline_100"]})
                        d["plays"] += 1; d["epa"] += row["epa"]
    window = [p for p in plays if p["half"] <= 120]
    q2 = [p for p in window if p["qtr"] == 2]
    q4 = [p for p in window if p["qtr"] == 4]
    near = [p for p in plays if 120 < p["half"] <= 300]
    outside = [p for p in plays if p["half"] > 120]

    # Ajuste por cubetas con base fuera de ventana
    base = defaultdict(list)
    for p in outside:
        base[bucket(p)].append(p["epa"])
    base_mean = {k: statistics.mean(v) for k, v in base.items() if len(v) >= 50}
    overall_out = statistics.mean(p["epa"] for p in outside)
    def excess(rows):
        vals = [p["epa"] - base_mean.get(bucket(p), overall_out) for p in rows]
        return round(statistics.mean(vals), 3) if vals else None

    def diff_group(p):
        d = p["diff"]
        if d is None:
            return "sin_dato"
        if d <= -9:
            return "perdiendo_9mas"
        if d < 0:
            return "perdiendo_1_8"
        if d == 0:
            return "empatado"
        return "ganando"
    clock_bins = [(91, 120, "120-91"), (61, 90, "90-61"), (31, 60, "60-31"), (0, 30, "30-0")]
    drill = [p for p in q4 if p["diff"] is not None and -8 <= p["diff"] < 0]
    drill_q2 = [p for p in q2 if p["diff"] is not None and -8 <= p["diff"] < 0]

    # QB y equipo en el drill Q4 (perdiendo <=8)
    qb = defaultdict(list); team = defaultdict(list)
    for p in drill:
        team[p["team"]].append(p)
        if p["qb"]:
            qb[p["qb"]].append(p)
    qb_rows = [{"qb": k, "seasons": "2021-2026", **agg(v)} for k, v in qb.items() if len(v) >= 60]
    qb_rows.sort(key=lambda r: -r["epa_per_play"])
    team_rows = [{"team": k, "seasons": "2021-2026", **agg(v)} for k, v in team.items() if len(v) >= 80]
    team_rows.sort(key=lambda r: -r["epa_per_play"])

    # Drives Q4 en ventana
    drive_rows = list(drives.values())
    def drive_summary(rows):
        c = Counter(r["result"] or "sin_resultado" for r in rows)
        n = len(rows)
        return {"drives": n,
                "results": {k: {"n": v, "share": round(v / n, 4)} for k, v in c.most_common()},
                "score_share": round(sum(v for k, v in c.items()
                                         if k in ("Touchdown", "Field goal")) / n, 4) if n else None,
                "mean_plays_in_window": round(statistics.mean(r["plays"] for r in rows), 2) if n else None}
    drill_drives = [d for d in drive_rows if d["diff_first"] is not None and -8 <= d["diff_first"] < 0]

    out = {
        "meta": {
            "piece": 34, "sport": "nfl",
            "source": "nflverse open data (play_by_play); EPA/WPA de nflfastR",
            "seasons": "2021-2026 (2026 en curso)",
            "window_plays": len(window), "q2_plays": len(q2), "q4_plays": len(q4),
            "drill_q4_losing_1_8_plays": len(drill),
            "outside_plays": len(outside),
            "spikes_in_window_q2": spikes["q2"], "spikes_in_window_q4": spikes["q4"],
            "kneels_in_window_q2": kneels["q2"], "kneels_in_window_q4": kneels["q4"],
            "first_window_date": min(dates), "last_window_date": max(dates),
            "method": "half_seconds_remaining<=120 en Q2/Q4, pass/run REG sin spikes/kneels; exceso vs cubetas down x distancia x zona fuera de ventana.",
            "limits": "EPA no valora el reloj; selección por marcador extrema; ajuste sin rival; 2026 parcial.",
        },
        "window": {**agg(window), "epa_excess_adjusted": excess(window)},
        "q2": {**agg(q2), "epa_excess_adjusted": excess(q2)},
        "q4": {**agg(q4), "epa_excess_adjusted": excess(q4)},
        "near_121_300": {**agg(near), "epa_excess_adjusted": excess(near)},
        "outside": agg(outside),
        "drill_q4_losing_1_8": {**agg(drill), "epa_excess_adjusted": excess(drill)},
        "drill_q2_losing_1_8": {**agg(drill_q2), "epa_excess_adjusted": excess(drill_q2)},
        "by_diff_q4": [{"group": g, **agg([p for p in q4 if diff_group(p) == g]),
                        "epa_excess_adjusted": excess([p for p in q4 if diff_group(p) == g])}
                       for g in ("perdiendo_9mas", "perdiendo_1_8", "empatado", "ganando")],
        "by_clock_q4": [{"bin": lab, **agg([p for p in q4 if lo <= p["half"] <= hi])}
                        for lo, hi, lab in clock_bins],
        "by_clock_drill": [{"bin": lab, **agg([p for p in drill if lo <= p["half"] <= hi])}
                           for lo, hi, lab in clock_bins],
        "by_timeouts_drill": [{"timeouts": t, **agg([p for p in drill if p["timeouts"] == t])}
                              for t in (0, 1, 2, 3)],
        "by_down_drill": [{"down": d, **agg([p for p in drill if p["down"] == d])}
                          for d in (1, 2, 3, 4)],
        "pass_vs_run_drill": [{"play_type": t, **agg([p for p in drill if p["play_type"] == t])}
                              for t in ("pass", "run")],
        "drives_q4_window": drive_summary(drive_rows),
        "drives_q4_drill": drive_summary(drill_drives),
        "qb_drill_min60": qb_rows[:30],
        "team_drill_min80": team_rows[:30],
    }
    dest = REPO / "docs" / "data" / "nfl_two_minute.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dest}: ventana {len(window)} (Q2 {len(q2)}, Q4 {len(q4)}), drill Q4 {len(drill)}")
    print(" ventana", out["window"], "\n drill", out["drill_q4_losing_1_8"], "\n fuera", out["outside"])
    print(" drives drill", out["drives_q4_drill"])
    print(" QB top", qb_rows[:3])


def _row(r, season, half):
    return {
        "season": season, "half": half, "qtr": int(r["qtr"]) if r["qtr"].isdigit() else None,
        "play_type": r["play_type"], "epa": fnum(r["epa"]), "wpa": fnum(r["wpa"]),
        "diff": fnum(r["score_differential"]), "down": int(fnum(r["down"]) or 0) or None,
        "ydstogo": fnum(r["ydstogo"]), "yardline_100": fnum(r["yardline_100"]),
        "success": r["success"] == "1", "no_huddle": r["no_huddle"] == "1",
        "shotgun": r["shotgun"] == "1", "oob": r["out_of_bounds"] == "1",
        "touchdown": r["touchdown"] == "1",
        "turnover": r["interception"] == "1" or r["fumble_lost"] == "1",
        "timeouts": int(fnum(r["posteam_timeouts_remaining"]) or 0),
        "team": r["posteam"],
        "qb": r["passer_player_name"] or (r["rusher_player_name"] if r["qb_scramble"] == "1" else ""),
    }


if __name__ == "__main__":
    main()
