"""F1 2026 con Jolpica-F1 (sucesor de Ergast), sin credenciales.

Fuente: https://api.jolpi.ca/ergast/f1/ — libre para uso no comercial,
datos CC BY-NC-SA 4.0, atribución requerida, User-Agent propio,
límite 4 req/s y 500/hora. OpenF1 (api.openf1.org, histórico desde 2023,
CC BY-NC-SA, uso educativo/no comercial) queda documentado como ruta de
telemetría; esta página usa Jolpica por resultados/standings completos.
FastF1/timing oficial sigue documentado en f1/README.md: la cuenta F1 de
Eduardo existe, pero no hay mecanismo aprobado para inyectar la credencial
de Secure Vault a un proceso sin exponerla.
Escribe docs/f1/f1-data.js.
"""
import json, time, urllib.request, statistics
from collections import defaultdict
from pathlib import Path

BASE = "https://api.jolpi.ca/ergast/f1"
UA = {"User-Agent": "sports-analytics/1.0"}
ROOT = Path(__file__).resolve().parent.parent

def get(path):
    req = urllib.request.Request(f"{BASE}{path}", headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    time.sleep(0.3)
    return d

def paged(path):
    """Ergast pagina por filas internas; junta Races de todas las páginas."""
    races, offset = [], 0
    while True:
        d = get(f"{path}?limit=100&offset={offset}")
        total = int(d["MRData"]["total"])
        races += d["MRData"]["RaceTable"]["Races"]
        offset += 100
        if offset >= total:
            return races

def main():
    final = get("/2026/driverstandings.json?limit=100")
    sl = final["MRData"]["StandingsTable"]["StandingsLists"][0]
    last_round = int(sl["round"])
    standings = [{
        "pos": int(s["position"]),
        "name": f"{s['Driver']['givenName']} {s['Driver']['familyName']}",
        "points": float(s["points"]), "wins": int(s["wins"]),
        "team": s["Constructors"][-1]["name"],
    } for s in sl["DriverStandings"]]
    cons = get("/2026/constructorstandings.json?limit=100")
    constructors = [{
        "pos": int(s["position"]), "name": s["Constructor"]["name"],
        "points": float(s["points"]), "wins": int(s["wins"]),
    } for s in cons["MRData"]["StandingsTable"]["StandingsLists"][0]["ConstructorStandings"]]

    # Evolución de puntos por ronda, top 5 final
    top5 = [s["name"] for s in standings[:5]]
    evolution = {n: [] for n in top5}
    for rnd in range(1, last_round + 1):
        d = get(f"/2026/{rnd}/driverstandings.json?limit=100")
        lst = d["MRData"]["StandingsTable"]["StandingsLists"][0]["DriverStandings"]
        pts = {f"{s['Driver']['givenName']} {s['Driver']['familyName']}": float(s["points"]) for s in lst}
        for n in top5:
            evolution[n].append(pts.get(n, 0))

    # Clasificación: duelo entre compañeros por carrera
    quali_races = {}
    for race in paged("/2026/qualifying.json"):
        r = quali_races.setdefault(int(race["round"]), race)
        if r is not race:
            r["QualifyingResults"] += race["QualifyingResults"]
    h2h = defaultdict(lambda: defaultdict(int))  # team -> driver -> wins
    poles = defaultdict(int)
    for race in quali_races.values():
        by_team = defaultdict(list)
        for q in race["QualifyingResults"]:
            name = f"{q['Driver']['givenName']} {q['Driver']['familyName']}"
            by_team[q["Constructor"]["name"]].append((int(q["position"]), name))
            if q["position"] == "1":
                poles[name] += 1
        for team, ds in by_team.items():
            if len(ds) >= 2:
                ds.sort()
                h2h[team][ds[0][1]] += 1
                for _, name in ds[1:]:
                    h2h[team][name] += 0
    quali_h2h = [{"team": t, "drivers": sorted(d.items(), key=lambda x: -x[1])}
                 for t, d in sorted(h2h.items())]

    # Resultados: mapa piloto->equipo por ronda (para pit stops) y podios
    results_races = {}
    for race in paged("/2026/results.json"):
        r = results_races.setdefault(int(race["round"]), race)
        if r is not race:
            r["Results"] += race["Results"]
    podiums = defaultdict(int)
    for race in results_races.values():
        for r in race["Results"]:
            if int(r["position"]) <= 3:
                podiums[f"{r['Driver']['givenName']} {r['Driver']['familyName']}"] += 1

    # Pit stops por ronda
    stops_by_team = defaultdict(list)
    all_stops = []
    for rnd in range(1, last_round + 1):
        try:
            d = get(f"/2026/{rnd}/pitstops.json?limit=100")
        except Exception:
            continue
        races = d["MRData"]["RaceTable"]["Races"]
        if not races:
            continue
        team_of = {}
        if rnd in results_races:
            for r in results_races[rnd]["Results"]:
                team_of[r["Driver"]["driverId"]] = r["Constructor"]["name"]
        total = int(d["MRData"]["total"]); offset = 100
        stops = list(races[0].get("PitStops", []))
        while offset < total:
            d2 = get(f"/2026/{rnd}/pitstops.json?limit=100&offset={offset}")
            stops += d2["MRData"]["RaceTable"]["Races"][0].get("PitStops", [])
            offset += 100
        for s in stops:
            try:
                dur = float(s["duration"])
            except (KeyError, ValueError):
                continue
            if dur <= 0 or dur > 120:  # excluye penalizaciones/reparaciones largas
                continue
            team = team_of.get(s["driverId"], "?")
            stops_by_team[team].append(dur)
            all_stops.append({"round": rnd, "driver": s["driverId"], "team": team, "duration": dur})
    pit = [{"team": t, "n": len(v), "median": round(statistics.median(v), 2),
            "mean": round(statistics.mean(v), 2)}
           for t, v in stops_by_team.items() if len(v) >= 10]
    pit.sort(key=lambda x: x["median"])
    fastest = sorted(all_stops, key=lambda x: x["duration"])[:5]

    data = {
        "season": 2026, "rounds": last_round, "standings": standings,
        "constructors": constructors, "evolution": evolution,
        "quali_h2h": quali_h2h, "poles": sorted(poles.items(), key=lambda x: -x[1]),
        "podiums": sorted(podiums.items(), key=lambda x: -x[1])[:10],
        "pit_by_team": pit, "fastest_stops": fastest, "n_stops": len(all_stops),
        "source": "Jolpica-F1 (api.jolpi.ca), CC BY-NC-SA 4.0, uso no comercial",
        "cutoff": "2026-12-13",
    }
    out = ROOT / "docs/f1/f1-data.js"
    out.write_text("window.F1_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n")
    print("champion", standings[0], "| rounds", last_round)
    print("constructors top", constructors[:3])
    print("poles", data["poles"][:5])
    print("podiums", data["podiums"][:5])
    print("pit median best/worst", pit[0], pit[-1], "n_stops", len(all_stops))
    print("fastest", fastest)
    print("quali h2h", quali_h2h)

if __name__ == "__main__":
    main()
