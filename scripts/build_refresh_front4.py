#!/usr/bin/env python3
"""Refresco Front 4 (español): NFL semana más reciente, NBA, cierre F1.

Fuentes gratuitas, sin credenciales:
- NFL: caché local de nflverse (play-by-play nflfastR) que deja
  scripts/refresh_nfl_epa.py. EPA es el modelo de nflfastR, no propio.
  La semana en curso puede estar incompleta (domingo por la tarde):
  se cuentan los partidos que ya entraron y se dice, sin fingir cierre.
- NBA: BoxScore Lab, CSV CC BY 4.0 (boxscorelab.com/downloads).
- F1: docs/f1/f1-data.js ya refrescado por f1/build_f1.py desde
  Jolpica-F1 (CC BY-NC-SA 4.0, uso no comercial). Aquí solo se deriva
  el resumen de temporada; no se vuelve a pedir a la API.

Escribe docs/actualizacion-data.js. Uso:
  .venv/bin/python scripts/refresh_nfl_epa.py   # primero, baja nflverse
  python3 scripts/build_refresh_front4.py
"""
from __future__ import annotations
import csv, gzip, io, json, urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "sports-analytics/1.0"}


def nfl_block() -> dict:
    pbp = ROOT / "nfl/cache/play_by_play_2026.csv.gz"
    if not pbp.exists():
        raise SystemExit("Falta la caché NFL: corre scripts/refresh_nfl_epa.py")
    rows = [r for r in csv.DictReader(gzip.open(pbp, "rt", encoding="utf-8"))
            if r["season_type"] == "REG"]
    weeks = sorted({int(r["week"]) for r in rows})
    latest = weeks[-1]
    games = {}
    for r in rows:
        if int(r["week"]) == latest:
            games[r["game_id"]] = (r["game_date"], r["away_team"], r["home_team"])
    # EPA por equipo: semana más reciente y temporada, jugadas pass/run
    def team_epa(subset):
        off, deff = defaultdict(list), defaultdict(list)
        for r in subset:
            if r["play_type"] in ("pass", "run") and r["epa"] not in ("", "NA"):
                off[r["posteam"]].append(float(r["epa"]))
                deff[r["defteam"]].append(float(r["epa"]))
        out = []
        for t in sorted(set(off) | set(deff)):
            o = sum(off[t]) / len(off[t]) if off[t] else None
            d = sum(deff[t]) / len(deff[t]) if deff[t] else None
            out.append({"team": t, "plays": len(off[t]),
                        "off_epa": round(o, 3) if o is not None else None,
                        "def_epa": round(d, 3) if d is not None else None,
                        "diff": round(o - d, 3) if o is not None and d is not None else None})
        return sorted(out, key=lambda x: -(x["diff"] or -9))
    week_rows = [r for r in rows if int(r["week"]) == latest]
    # QB de la semana: dropbacks con pasador, mínimo 15
    qb = defaultdict(lambda: {"name": "", "team": "", "db": 0, "epa": 0.0})
    for r in week_rows:
        if r["qb_dropback"] == "1" and r["passer_player_id"] and r["epa"] not in ("", "NA"):
            q = qb[r["passer_player_id"]]
            q["name"] = r["passer_player_name"]; q["team"] = r["posteam"]
            q["db"] += 1; q["epa"] += float(r["epa"])
    names = {}
    pf = ROOT / "nfl/cache/players.csv"
    if pf.exists():
        for r in csv.DictReader(open(pf, encoding="utf-8")):
            if r.get("gsis_id") and r.get("display_name"):
                names[r["gsis_id"]] = r["display_name"]
    qbs = [{"name": names.get(pid, q["name"]), "team": q["team"], "dropbacks": q["db"],
            "epa_per_dropback": round(q["epa"] / q["db"], 3)}
           for pid, q in qb.items() if q["db"] >= 15]
    qbs.sort(key=lambda x: -x["epa_per_dropback"])
    season = json.loads((ROOT / "docs/data/nfl_qb_epa.json").read_text())
    return {
        "week": latest, "games_in": len(games),
        "games": [{"date": d, "away": a, "home": h}
                  for d, a, h in sorted(games.values())],
        "last_game_date": max(d for d, _, _ in games.values()),
        "season_games": season["meta"]["games"],
        "week_teams": team_epa(week_rows),
        "season_teams": team_epa(rows)[:8],
        "week_qbs": qbs[:10],
        "source": "nflverse open data (play-by-play de nflfastR), release pbp. "
                  "EPA/CPOE son modelos de nflfastR, no propios.",
    }


def nba_block() -> dict:
    url = "https://www.boxscorelab.com/downloads/2026-27-team-standings.csv"
    txt = urllib.request.urlopen(
        urllib.request.Request(url, headers=UA), timeout=30).read().decode()
    rows = list(csv.DictReader(io.StringIO(txt)))
    teams = [{"team": r["team"], "name": r["team_name"],
              "wins": int(r["wins"]), "losses": int(r["losses"]),
              "win_pct": float(r["win_pct"]), "net": float(r["net_rating"]),
              "adj_net": float(r["adjusted_net_rating"]),
              "off": float(r["off_rating_est"]),
              "def": float(r["def_rating_est"]),
              "pace": float(r["pace"])} for r in rows]
    by_record = sorted(teams, key=lambda t: (-t["win_pct"], -t["net"]))
    by_net = sorted(teams, key=lambda t: -t["net"])
    for i, t in enumerate(by_record, 1):
        t["rank_record"] = i
    for i, t in enumerate(by_net, 1):
        t["rank_net"] = i
    for t in teams:
        t["gap"] = t["rank_record"] - t["rank_net"]  # + = mejor neto que récord
    games = [t["wins"] + t["losses"] for t in teams]
    return {
        "teams_by_net": by_net, "best_record": by_record[0],
        "games_range": [min(games), max(games)],
        "total_team_games": sum(games),
        "source": "BoxScore Lab (boxscorelab.com), CC BY 4.0; estadísticas "
                  "originadas en NBA Stats.",
    }


def f1_block() -> dict:
    raw = (ROOT / "docs/f1/f1-data.js").read_text()
    d = json.loads(raw.removeprefix("window.F1_DATA=").rstrip().rstrip(";"))
    st, cons = d["standings"], d["constructors"]
    total_pts = sum(s["points"] for s in st)
    champ, runner = st[0], st[1]
    return {
        "season": d["season"], "rounds": d["rounds"], "cutoff": d["cutoff"],
        "champion": champ, "runner_up": runner,
        "margin_pts": champ["points"] - runner["points"],
        "champ_win_share_pct": round(champ["wins"] / d["rounds"] * 100, 1),
        "champ_points_share_pct": round(champ["points"] / total_pts * 100, 1),
        "top3_points_share_pct": round(
            sum(s["points"] for s in st[:3]) / total_pts * 100, 1),
        "constructors": cons[:5], "podiums": d["podiums"][:5],
        "poles": d["poles"][:5], "pit_by_team": d["pit_by_team"][:5],
        "n_stops": d["n_stops"],
        "source": d["source"] + ". Atribución: Jolpica-F1.",
    }


def main() -> None:
    payload = {
        "meta": {"refreshed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "note": "Cortes reales de cada fuente, no del calendario. "
                         "Educación, no consejo de apuesta."},
        "nfl": nfl_block(), "nba": nba_block(), "f1": f1_block(),
    }
    out = ROOT / "docs/actualizacion-data.js"
    out.write_text("window.ACTUALIZACION=" +
                   json.dumps(payload, ensure_ascii=False) + ";\n")
    n, b, f = payload["nfl"], payload["nba"], payload["f1"]
    print(f"NFL semana {n['week']}: {n['games_in']} partidos dentro, "
          f"último {n['last_game_date']}, temporada {n['season_games']} partidos")
    print("NFL semana top:", [(t['team'], t['diff']) for t in n['week_teams'][:3]])
    print("QB semana top:", [(q['name'], q['epa_per_dropback']) for q in n['week_qbs'][:3]])
    print("NBA mejor neto:", b['teams_by_net'][0]['name'], b['teams_by_net'][0]['net'],
          "| mejor récord:", b['best_record']['name'],
          f"{b['best_record']['wins']}-{b['best_record']['losses']}",
          "| partidos por equipo", b['games_range'])
    print("F1 campeón:", f['champion']['name'], f['champion']['points'],
          "margen", f['margin_pts'], "rondas", f['rounds'])


if __name__ == "__main__":
    main()
