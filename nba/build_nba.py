"""NBA con BoxScore Lab (CSV CC BY 4.0, sin cuenta ni llave).

Fuente: https://www.boxscorelab.com/downloads/ — 15 CSV, temporadas
2022-23 a 2026-27, CC BY 4.0 con atribución, datos a través del
2026-12-13 (build 20261213T1601), estadísticas originadas en NBA Stats.
BALLDONTLIE exige API key incluso en el tier gratuito ($0, 5 req/min,
equipos/jugadores/partidos; stats desde ALL-STAR $9.99/mes): queda como
ruta opcional si Eduardo crea la cuenta y guarda la llave en Secure Vault.
stats.nba.com sigue bloqueando esta red.
Escribe docs/nba/nba-data.js.
"""
import csv, io, json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "sports-analytics/1.0"}

def fetch(name):
    url = f"https://www.boxscorelab.com/downloads/{name}.csv"
    req = urllib.request.Request(url, headers=UA)
    txt = urllib.request.urlopen(req, timeout=30).read().decode()
    return list(csv.DictReader(io.StringIO(txt)))

def main():
    standings = fetch("2026-27-team-standings")
    teams = [{
        "team": r["team"], "name": r["team_name"], "wins": int(r["wins"]),
        "losses": int(r["losses"]), "win_pct": float(r["win_pct"]),
        "net": float(r["net_rating"]), "off": float(r["off_rating_est"]),
        "def": float(r["def_rating_est"]), "pace": float(r["pace"]),
    } for r in standings]
    teams.sort(key=lambda t: -t["net"])

    players = fetch("2026-27-player-season-totals")
    qualified = [p for p in players if float(p["minutes"]) >= 500]
    ts_leaders = sorted(qualified, key=lambda p: -float(p["ts_pct"]))[:10]
    ts = [{"name": p["player_name"], "team": p["team"], "ts": float(p["ts_pct"]),
           "ppg": float(p["points_pg"]), "usage": float(p["usage_rate"]),
           "minutes": round(float(p["minutes"]))} for p in ts_leaders]
    scorers = sorted(qualified, key=lambda p: -float(p["points_pg"]))[:10]
    scoring = [{"name": p["player_name"], "team": p["team"],
                "ppg": float(p["points_pg"]), "ts": float(p["ts_pct"])} for p in scorers]

    # Tendencia de liga 2022-23 -> 2026-27: ritmo, triples, puntos
    seasons = ["2022-23", "2023-24", "2024-25", "2025-26", "2026-27"]
    trend = []
    home_wins = home_games = 0
    for s in seasons:
        games = fetch(f"{s}-team-game-results")
        n = len(games)
        trend.append({
            "season": s, "team_games": n,
            "ppg": round(sum(float(g["points"]) for g in games) / n, 1),
            "three_rate": round(sum(float(g["three_point_attempts"]) for g in games)
                                / sum(float(g["field_goal_attempts"]) for g in games), 3),
            "three_pct": round(sum(float(g["three_point_makes"]) for g in games)
                               / sum(float(g["three_point_attempts"]) for g in games), 3),
            "efg": round(sum(float(g["effective_fg_pct"]) for g in games) / n, 3),
        })
        if s == "2026-27":
            home = [g for g in games if g["home"] == "True"]
            home_games = len(home)
            home_wins = sum(1 for g in home if g["result"] == "W")

    data = {
        "teams": teams, "ts_leaders": ts, "scorers": scoring, "trend": trend,
        "home_win_pct": round(home_wins / home_games, 3) if home_games else None,
        "home_games": home_games, "n_players": len(players),
        "n_qualified": len(qualified),
        "source": "BoxScore Lab (boxscorelab.com), CC BY 4.0",
        "cutoff": "2026-12-13",
    }
    out = ROOT / "docs/nba/nba-data.js"
    out.write_text("window.NBA_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n")
    print("best net", teams[0], "| worst", teams[-1])
    print("ts leaders", ts[:3])
    print("scorers", scoring[:3])
    print("trend", trend)
    print("home win pct", data["home_win_pct"], "of", home_games)

if __name__ == "__main__":
    main()
