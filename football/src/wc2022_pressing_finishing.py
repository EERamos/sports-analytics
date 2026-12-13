#!/usr/bin/env python3
"""
Presión (PPDA) y definición vs xG — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data
Competencia 43, temporada 106. Data: StatsBomb open data.

Definiciones (propias, declaradas; StatsBomb orienta cada evento con el
equipo del evento atacando hacia x=120, cancha 120x80)
----------------------------------------------------------------
- PPDA (passes allowed per defensive action): pases del rival que
  empiezan en su 60% defensivo (x <= 72 en coordenadas del rival)
  divididos entre acciones defensivas propias en esa misma zona
  (x >= 48 en coordenadas propias). Acción defensiva clásica =
  entrada (Duel tipo Tackle) + intercepción + falta cometida + bloqueo.
  PPDA bajo = presión más intensa. Es la definición tipo Opta adaptada
  a eventos StatsBomb; no es el PPDA oficial de ningún proveedor.
- Presión StatsBomb: evento Pressure (aplicar presión al portador).
  Se reporta aparte: presiones por 100 pases rivales en la zona y
  % de presiones en el último tercio (x >= 80).
- Recuperación alta: Ball Recovery con x >= 80; "con tiro" si la misma
  posesión (possession id) produce un tiro en <= 15 s.
- Definición: tiros sin penales, periodos 1-4 (tanda excluida).
  Goles - xG con desviación Poisson-binomial sqrt(sum p(1-p)) y
  z = (goles - xG)/sd; percentil por simulación Monte Carlo con semilla
  fija (20,000 réplicas por equipo) de tiros independientes con p = xG.
  Independencia es un supuesto declarado, no un hecho.

Límites: 3-7 partidos por equipo (muestra corta, rival y marcador
condicionan la presión); PPDA no ve la altura del bloque sin acción;
la definición en un torneo es mayormente varianza — esa es la tesis.

Uso: python3 football/src/wc2022_pressing_finishing.py [--refresh]
Salida: docs/data/wc2022_pressing.json · Caché: football/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, math, random, statistics, sys, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
ZONE_RIVAL = 72.0      # rival: su 60% defensivo
ZONE_OWN = 48.0        # propio: misma zona física (120-72)
FINAL_THIRD = 80.0
DEF_ACTIONS = {"Interception", "Foul Committed", "Block"}
SIMS = 20000
SEED = 20221218


def fetch_json(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch_events(match_id: int, refresh: bool) -> list[dict]:
    dest = CACHE / f"events_{match_id}.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    events = fetch_json(f"events/{match_id}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(events, f)
    return events


def match_ids(refresh: bool) -> list[int]:
    try:
        matches = fetch_json("matches/43/106.json")
        return sorted(m["match_id"] for m in matches)
    except Exception:
        ids = sorted(int(p.name.split("_")[1].split(".")[0])
                     for p in CACHE.glob("events_*.json.gz"))
        if len(ids) != 64:
            raise
        print("Sin red para la lista de partidos: uso los 64 de la caché.")
        return ids


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 3) if den else None


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = match_ids(args.refresh)
    with ThreadPoolExecutor(max_workers=8) as ex:
        all_events = list(ex.map(lambda m: fetch_events(m, args.refresh), ids))

    team_matches = Counter()
    # presión: por equipo
    P = defaultdict(Counter)
    # definición
    shots_team = defaultdict(list)    # team -> [(xg, goal)]
    shots_player = defaultdict(list)  # (player, team) -> [(xg, goal)]
    xg_for, xg_against = Counter(), Counter()
    n_shots = n_goals = 0

    for mid, events in zip(ids, all_events):
        teams = []
        for e in events:
            if e["type"]["name"] == "Starting XI":
                teams.append(e["team"]["name"])
        if len(teams) != 2:
            teams = sorted({e["team"]["name"] for e in events if e.get("team")})[:2]
        for t in teams:
            team_matches[t] += 1
        rival = {teams[0]: teams[1], teams[1]: teams[0]}

        # tiros por posesión para recuperaciones altas con tiro
        poss_shots = defaultdict(list)
        for e in events:
            if e["type"]["name"] == "Shot" and e.get("period", 5) < 5:
                poss_shots[e.get("possession")].append(e)

        for e in events:
            if e.get("period", 5) >= 5:
                continue
            team = e.get("team", {}).get("name")
            if team not in rival:
                continue
            typ = e["type"]["name"]
            loc = e.get("location") or [None, None]
            x = loc[0]
            if typ == "Pass" and x is not None and x <= ZONE_RIVAL:
                # pase del rival en su zona: cuenta contra el que presiona
                P[rival[team]]["opp_passes_zone"] += 1
                if not (e.get("pass") or {}).get("outcome"):
                    P[rival[team]]["opp_passes_zone_completed"] += 1
            if x is not None and x >= ZONE_OWN:
                is_tackle = typ == "Duel" and (e.get("duel") or {}).get("type", {}).get("name") == "Tackle"
                if typ in DEF_ACTIONS or is_tackle:
                    P[team]["def_actions_zone"] += 1
                    P[team][f"def_{typ}"] += 1
                if typ == "Pressure":
                    P[team]["pressures_zone"] += 1
            if typ == "Pressure" and x is not None:
                P[team]["pressures"] += 1
                if x >= FINAL_THIRD:
                    P[team]["pressures_final_third"] += 1
            if typ == "Ball Recovery" and x is not None and x >= FINAL_THIRD:
                P[team]["high_recoveries"] += 1
                t0 = e.get("minute", 0) * 60 + e.get("second", 0)
                for s in poss_shots.get(e.get("possession"), []):
                    t1 = s.get("minute", 0) * 60 + s.get("second", 0)
                    if s["team"]["name"] == team and 0 <= t1 - t0 <= 15:
                        P[team]["high_recoveries_shot"] += 1
                        if (s.get("shot") or {}).get("outcome", {}).get("name") == "Goal":
                            P[team]["high_recoveries_goal"] += 1
                        break
            if typ == "Shot":
                shot = e.get("shot") or {}
                if (shot.get("type") or {}).get("name") == "Penalty":
                    continue
                xg = shot.get("statsbomb_xg")
                if xg is None:
                    continue
                goal = 1 if (shot.get("outcome") or {}).get("name") == "Goal" else 0
                shots_team[team].append((xg, goal))
                shots_player[(e["player"]["name"], team)].append((xg, goal))
                xg_for[team] += xg; xg_against[rival[team]] += xg
                n_shots += 1; n_goals += goal

    rng = random.Random(SEED)
    teams_out = []
    for team, m in team_matches.items():
        p = P[team]
        sl = shots_team[team]
        xg = sum(v for v, _ in sl); goals = sum(g for _, g in sl)
        var = sum(v * (1 - v) for v, _ in sl); sd = math.sqrt(var)
        # Monte Carlo: P(goles simulados <= goles reales)
        le = 0
        probs = [v for v, _ in sl]
        for _ in range(SIMS):
            if sum(rng.random() < v for v in probs) <= goals:
                le += 1
        teams_out.append({
            "team": team, "matches": m,
            "ppda": round(p["opp_passes_zone"] / p["def_actions_zone"], 2) if p["def_actions_zone"] else None,
            "opp_passes_zone": p["opp_passes_zone"],
            "def_actions_zone": p["def_actions_zone"],
            "opp_pass_completion_zone_pct": round(100 * p["opp_passes_zone_completed"] / p["opp_passes_zone"], 1) if p["opp_passes_zone"] else None,
            "pressures_per_match": round(p["pressures"] / m, 1),
            "pressures_per_100_opp_passes_zone": round(100 * p["pressures_zone"] / p["opp_passes_zone"], 1) if p["opp_passes_zone"] else None,
            "pressure_final_third_pct": round(100 * p["pressures_final_third"] / p["pressures"], 1) if p["pressures"] else None,
            "high_recoveries": p["high_recoveries"],
            "high_recoveries_per_match": round(p["high_recoveries"] / m, 2),
            "high_recoveries_shot": p["high_recoveries_shot"],
            "high_recoveries_goal": p["high_recoveries_goal"],
            "shots_nonpen": len(sl), "goals_nonpen": goals,
            "xg_nonpen": round(xg, 2),
            "xg_per_shot": round(xg / len(sl), 3) if sl else None,
            "big_chances": sum(1 for v, _ in sl if v >= 0.30),
            "goals_minus_xg": round(goals - xg, 2),
            "finishing_sd": round(sd, 2),
            "finishing_z": round((goals - xg) / sd, 2) if sd else None,
            "finishing_percentile_mc": round(100 * le / SIMS, 1),
            "xg_diff_per_match": round((xg_for[team] - xg_against[team]) / m, 2),
        })
    by_ppda = sorted(teams_out, key=lambda r: r["ppda"])
    players = []
    for (name, team), sl in shots_player.items():
        if len(sl) < 10:
            continue
        xg = sum(v for v, _ in sl); goals = sum(g for _, g in sl)
        sd = math.sqrt(sum(v * (1 - v) for v, _ in sl))
        players.append({"player": name, "team": team, "shots": len(sl),
                        "goals": goals, "xg": round(xg, 2),
                        "goals_minus_xg": round(goals - xg, 2),
                        "z": round((goals - xg) / sd, 2) if sd else None,
                        "xg_per_shot": round(xg / len(sl), 3)})
    players.sort(key=lambda r: -r["goals_minus_xg"])

    out = {
        "meta": {
            "source": "StatsBomb open data — https://github.com/statsbomb/open-data",
            "license": "uso no comercial con atribución. Data: StatsBomb open data.",
            "competition": "FIFA World Cup 2022 (43/106), 64 partidos",
            "ppda_definition": "pases rivales iniciados en su 60% defensivo (x<=72) / acciones defensivas propias en esa zona (x>=48): entradas + intercepciones + faltas + bloqueos. PPDA bajo = más presión.",
            "pressure_definition": "evento Pressure de StatsBomb; último tercio x>=80.",
            "high_recovery": "Ball Recovery x>=80; con tiro si la misma posesión tira en <=15 s.",
            "finishing": "tiros sin penales, periodos 1-4; sd Poisson-binomial; percentil Monte Carlo 20,000 réplicas, semilla 20221218, tiros independientes con p=xG.",
            "shots_nonpen_total": n_shots, "goals_nonpen_total": n_goals,
            "corr_ppda_xgdiff": corr([r["ppda"] for r in teams_out],
                                     [r["xg_diff_per_match"] for r in teams_out]),
            "corr_ppda_completion": corr([r["ppda"] for r in teams_out],
                                         [r["opp_pass_completion_zone_pct"] for r in teams_out]),
        },
        "teams_by_ppda": by_ppda,
        "teams_by_finishing": sorted(teams_out, key=lambda r: -r["goals_minus_xg"]),
        "players_finishing": players,
    }
    dest = REPO / "docs" / "data" / "wc2022_pressing.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"64 partidos · tiros sin penal {n_shots} · goles {n_goals} · "
          f"corr PPDA/xGdiff {out['meta']['corr_ppda_xgdiff']}")
    for r in by_ppda[:8]:
        print(f"  PPDA {r['team']:<16} {r['ppda']:.2f} ({r['matches']}p) pres/part {r['pressures_per_match']} "
              f"rec.altas {r['high_recoveries']} compl.rival {r['opp_pass_completion_zone_pct']}%")
    for r in by_ppda[-4:]:
        print(f"  PPDA {r['team']:<16} {r['ppda']:.2f} ({r['matches']}p)")
    for r in out["teams_by_finishing"][:6]:
        print(f"  FIN {r['team']:<16} {r['goals_nonpen']}g vs {r['xg_nonpen']}xG ({r['goals_minus_xg']:+.2f}, z={r['finishing_z']}, pct={r['finishing_percentile_mc']})")
    for r in out["teams_by_finishing"][-4:]:
        print(f"  FIN {r['team']:<16} {r['goals_nonpen']}g vs {r['xg_nonpen']}xG ({r['goals_minus_xg']:+.2f}, z={r['finishing_z']}, pct={r['finishing_percentile_mc']})")
    for r in players[:6]:
        print(f"  JUG {r['player']:<28} {r['goals']}g {r['xg']}xG {r['goals_minus_xg']:+.2f} z={r['z']}")
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
