#!/usr/bin/env python3
"""
Prórroga NFL y primera posesión (2021-2026, nflverse).

Datos: nflverse/nflfastR play-by-play, caché en nfl/cache/
(2026 en curso). EPA/WP son modelos de nflfastR, no propios.

Método (propio, declarado)
--------------------------
- Partido en prórroga = jugadas con qtr>=5. Primera posesión = equipo
  (posteam) del primer drive de la prórroga (fixed_drive); resultado
  del partido desde `result` (margen del local).
- BLOQUEO MONEDA (rotulado): el play-by-play no trae ganador del
  sorteo ni la elección (recibir/patear/lado). Se mide la PRIMERA
  POSESIÓN como proxy observable; deferir y ganar el sorteo quedan
  fuera. Cero afirmaciones sobre la moneda misma.
- Eras de regla (declaradas, verificadas contra drives observados):
  2021 (TD en primer drive termina, también playoffs), 2022-2024
  (playoffs: ambos poseen; regular: TD inicial termina), 2025-2026
  (ambos poseen también en regular). Se reporta si el primer drive
  con TD cerró el partido, por era y tipo.
- Expectativa al inicio de la prórroga: home_wp de nflfastR en la
  primera jugada, convertido a prob. del equipo con primera posesión;
  observado (empates = 0.5) contra esperado.
- Cortes: resultado del primer drive, era, REG/POST, local/visitante
  con primera posesión, nº de drives, puntos en prórroga.

Límites: 102 prórrogas en 6 temporadas (muestra pequeña; intervalos
anchos). Primera posesión no es moneda (arriba). WP es de nflfastR.

Uso: python3 nfl/src/nfl_overtime_coin_toss.py
Salida: docs/data/nfl_overtime.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"


def wilson(k, n):
    if not n:
        return [None, None]
    p, z = k / n, 1.96
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(c - h, 3), round(c + h, 3)]


def era(season):
    return "2021" if season == 2021 else "2022-24" if season <= 2024 else "2025-26"


def summ(rows):
    n = len(rows)
    if not n:
        return {"n": 0}
    wins = sum(r["fp_win"] for r in rows); ties = sum(r["tie"] for r in rows)
    return {"n": n, "fp_wins": wins, "ties": ties,
            "fp_win_rate": round(wins / n, 3),
            "fp_win_rate_no_ties": round(wins / (n - ties), 3) if n > ties else None,
            "wilson95_no_ties": wilson(wins, n - ties),
            "obs_score": round((wins + 0.5 * ties) / n, 3),
            "exp_wp": round(statistics.mean(r["fp_wp"] for r in rows), 3)}


def main():
    games = defaultdict(list); columns = set(); last_date = ""
    for p in sorted(glob.glob(str(CACHE / "play_by_play_*.csv.gz"))):
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            rd = csv.DictReader(fh); columns.update(rd.fieldnames or [])
            for r in rd:
                if r["qtr"] and int(r["qtr"]) >= 5:
                    games[r["game_id"]].append(r)
                    last_date = max(last_date, r["game_date"])
    rows = []
    for gid, plays in games.items():
        plays.sort(key=lambda r: int(r["play_id"]))
        first = next(r for r in plays if r["posteam"])
        fp, home, away = first["posteam"], first["home_team"], first["away_team"]
        result = float(first["result"] or 0)
        winner = home if result > 0 else away if result < 0 else "TIE"
        # Drives ofensivos: fixed_drive con alguna jugada pass/run
        # (el kickoff/PAT posterior a un TD crea un fixed_drive del
        # rival que NO es posesión ofensiva; contarlos inflaba drives)
        off = {r["fixed_drive"] for r in plays if r["play_type"] in ("pass", "run")}
        drives = []
        seen = {}
        for r in plays:
            if r["posteam"] and r["fixed_drive"] in off and r["fixed_drive"] not in seen:
                seen[r["fixed_drive"]] = r; drives.append(r)
        home_wp = float(first["home_wp"]) if first["home_wp"] else 0.5
        ot_points = abs(int(plays[-1]["total_home_score"] or 0) - int(first["total_home_score"] or 0)) + \
                    abs(int(plays[-1]["total_away_score"] or 0) - int(first["total_away_score"] or 0))
        rows.append({
            "game_id": gid, "date": first["game_date"], "season": int(first["season"]),
            "era": era(int(first["season"])), "season_type": first["season_type"],
            "home": home, "away": away, "first_poss": fp, "fp_home": fp == home,
            "winner": winner, "tie": winner == "TIE", "fp_win": winner == fp,
            "first_drive_result": first["fixed_drive_result"],
            "drives": len(drives), "both_possessed": len({d["posteam"] for d in drives}) > 1,
            "fp_wp": home_wp if fp == home else 1 - home_wp,
            "start_yardline_100": int(first["yardline_100"]) if first["yardline_100"] else None,
            "ot_plays": len([r for r in plays if r["play_type"] in ("pass", "run")]),
            "result": result})
    rows.sort(key=lambda r: r["date"])
    def by(key, order=None):
        g = defaultdict(list)
        for r in rows: g[r[key]].append(r)
        keys = order or sorted(g, key=lambda k: -len(g[k]))
        return [{"group": str(k), **summ(g[k])} for k in keys if k in g]
    td_first = [r for r in rows if r["first_drive_result"] == "Touchdown"]
    td_walkoff = []
    for e in ("2021", "2022-24", "2025-26"):
        for st in ("REG", "POST"):
            v = [r for r in td_first if r["era"] == e and r["season_type"] == st]
            if v:
                td_walkoff.append({"era": e, "season_type": st, "n": len(v),
                                   "ended_immediately": sum(r["drives"] == 1 for r in v),
                                   "fp_wins": sum(r["fp_win"] for r in v)})
    out = {
        "meta": {"source": "nflverse/nflfastR play-by-play 2021-2026 (2026 en curso)",
                 "last_ot_date": last_date, "ot_games": len(rows),
                 "overall": summ(rows),
                 "coin_toss_blocker": "El play-by-play no trae ganador del sorteo ni elección; se mide primera posesión (proxy observable), no la moneda.",
                 "has_coin_toss_column": any("coin" in c or "toss" in c for c in columns),
                 "home_first_poss_rate": round(statistics.mean(r["fp_home"] for r in rows), 3),
                 "both_possessed_rate": round(statistics.mean(r["both_possessed"] for r in rows), 3),
                 "mean_drives": round(statistics.mean(r["drives"] for r in rows), 2),
                 "mean_start_yardline_100": round(statistics.mean(
                     r["start_yardline_100"] for r in rows if r["start_yardline_100"]), 1)},
        "by_era": by("era", ["2021", "2022-24", "2025-26"]),
        "by_season_type": by("season_type", ["REG", "POST"]),
        "by_first_drive": by("first_drive_result"),
        "by_fp_home": [{"group": "local recibe primero", **summ([r for r in rows if r["fp_home"]])},
                       {"group": "visitante recibe primero", **summ([r for r in rows if not r["fp_home"]])}],
        "td_first_walkoff": td_walkoff,
        "drives_dist": dict(sorted(Counter(r["drives"] for r in rows).items())),
        "games": rows,
    }
    dest = REPO / "docs" / "data" / "nfl_overtime.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("era", out["by_era"]); print("first drive", out["by_first_drive"])
    print("td walkoff", td_walkoff)


if __name__ == "__main__":
    main()
