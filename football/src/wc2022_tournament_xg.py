#!/usr/bin/env python3
"""
Mundial 2022 completo: xG por jugador y por equipo (Argentina y Francia).

Segunda pieza del backlog: ¿la final fue un espejo del torneo? Agrega todos
los tiros de los 7 partidos de Argentina y los 7 de Francia (13 partidos
únicos; la final se comparte) desde StatsBomb open data.

Data: StatsBomb open data (uso no comercial, con atribución).
https://github.com/statsbomb/open-data

Uso: python3 football/src/wc2022_tournament_xg.py
Salida: docs/data/wc2022_tournament.json
"""
from __future__ import annotations

import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
TEAMS = ("Argentina", "France")


def fetch(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main() -> int:
    matches = fetch("matches/43/106.json")
    relevant = [m for m in matches
                if m["home_team"]["home_team_name"] in TEAMS
                or m["away_team"]["away_team_name"] in TEAMS]
    relevant.sort(key=lambda m: m["match_date"])
    print(f"{len(relevant)} partidos únicos con Argentina o Francia")

    players: dict[str, dict] = {}
    team_match: list[dict] = []
    for m in relevant:
        events = fetch(f"events/{m['match_id']}.json")
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        agg = defaultdict(lambda: {"shots": 0, "xg": 0.0, "goals": 0, "pen_xg": 0.0})
        for e in events:
            if e.get("type", {}).get("name") != "Shot" or e["period"] >= 5:
                continue  # fuera tandas de penales
            s, team, player = e["shot"], e["team"]["name"], e["player"]["name"]
            xg = s["statsbomb_xg"]
            goal = s["outcome"]["name"] == "Goal"
            pen = s["type"]["name"] == "Penalty"
            a = agg[team]
            a["shots"] += 1; a["xg"] += xg; a["goals"] += goal
            a["pen_xg"] += xg if pen else 0.0
            if team in TEAMS:
                p = players.setdefault(player, {"player": player, "team": team, "shots": 0,
                                                "xg": 0.0, "goals": 0, "penalties": 0,
                                                "pen_xg": 0.0, "matches": set()})
                p["shots"] += 1; p["xg"] += xg; p["goals"] += goal
                p["penalties"] += pen; p["pen_xg"] += xg if pen else 0.0
                p["matches"].add(m["match_id"])
        for team in (home, away):
            if team in TEAMS:
                opp = away if team == home else home
                team_match.append({
                    "date": m["match_date"], "stage": m["competition_stage"]["name"],
                    "team": team, "opponent": opp,
                    "score_for": m["home_score"] if team == home else m["away_score"],
                    "score_against": m["away_score"] if team == home else m["home_score"],
                    **{k: (round(v, 3) if isinstance(v, float) else v)
                       for k, v in agg[team].items()},
                    "xg_against": round(agg[opp]["xg"], 3),
                })
        print(f"  {m['match_date']} {home} {m['home_score']}-{m['away_score']} {away}")

    top = sorted(players.values(), key=lambda p: -p["xg"])
    for p in top:
        p["matches"] = len(p["matches"])
        p["xg"] = round(p["xg"], 3)
        p["pen_xg"] = round(p["pen_xg"], 3)
        p["open_play_xg"] = round(p["xg"] - p["pen_xg"], 3)
        p["goals_minus_xg"] = round(p["goals"] - p["xg"], 3)

    payload = {
        "meta": {"competition": "FIFA World Cup 2022", "teams": list(TEAMS),
                 "matches_covered": len(relevant),
                 "source": "Data: StatsBomb open data",
                 "source_url": "https://github.com/statsbomb/open-data",
                 "license": "StatsBomb open data — uso no comercial con atribución.",
                 "note": "Tandas de penales (periodo 5) excluidas."},
        "players": top,
        "team_matches": team_match,
    }
    out = REPO / "docs" / "data" / "wc2022_tournament.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out.relative_to(REPO)}")
    for p in top[:8]:
        print(f"  {p['player']} ({p['team']}): {p['shots']} tiros · xG {p['xg']:.2f} "
              f"(sin penales {p['open_play_xg']:.2f}) · {p['goals']} goles")
    for team in TEAMS:
        rows = [r for r in team_match if r["team"] == team]
        print(f"  {team}: xG a favor {sum(r['xg'] for r in rows):.2f} · "
              f"en contra {sum(r['xg_against'] for r in rows):.2f} · "
              f"goles {sum(r['goals'] for r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
