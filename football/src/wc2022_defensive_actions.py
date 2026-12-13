#!/usr/bin/env python3
"""
Acciones defensivas y bloqueos — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data — competencia 43, temporada 106.
Data: StatsBomb open data.

Método (propio, declarado)
--------------------------
- Acción defensiva = Pressure, Interception, Clearance, Block o Duel de
  tipo Tackle, periodos 1-4 (tanda fuera). Ball Recovery y Foul Committed
  se cuentan aparte: recuperar un balón suelto o hacer falta no es, por
  sí solo, una acción defensiva. Dribbled Past = intento fallido (aparte).
- Coordenadas StatsBomb: x=0 portería propia del equipo del evento,
  x=120 la rival. Zonas: tercio propio x<40, medio 40-80, rival x>=80.
  "Altura" = x media de las acciones (más alto = defiende más lejos).
- Bloqueo de tiro: tiro rival (sin penales) con outcome Blocked; el xG
  de esos tiros es el "xG bloqueado" (proxy de peligro evitado: el xG
  StatsBomb ya descuenta en parte la probabilidad de bloqueo, declarado).
  Block events enlazados por related_events se clasifican tiro/pase/otro.
- Presión efectiva (proxy): pases rivales con under_pressure=True vs sin:
  % completado y progresión media (end_x - x). No atribuye la presión a
  un jugador concreto; es el efecto medio de estar presionado.
- Minutos por jugador: titulares (Starting XI) y cambios; fin = último
  evento periodos 1-4; expulsión (Second Yellow/Red) corta minutos.
  Aproximación declarada (sin descuentos exactos de añadido por periodo).

Límites: un torneo; volumen defensivo refleja también cuánto te atacan
(por eso acciones por pase rival); correlaciones entre 32 equipos son
descriptivas, no causales.

Uso: python3 football/src/wc2022_defensive_actions.py [--refresh]
Salida: docs/data/wc2022_defensive.json · Caché: football/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
DEF = {"Pressure", "Interception", "Clearance", "Block"}


def fetch_json(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch_events(match_id, refresh):
    dest = CACHE / f"events_{match_id}.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    events = fetch_json(f"events/{match_id}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(events, f)
    return events


def match_ids():
    try:
        return sorted(m["match_id"] for m in fetch_json("matches/43/106.json"))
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
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    league = Counter(); zones = Counter(); block_link = Counter()
    team = defaultdict(Counter); player = defaultdict(Counter)
    player_team = {}; minutes = defaultdict(float)
    pass_ctx = defaultdict(Counter)   # (under_pressure, zone) -> n/complete/prog
    for mid in match_ids():
        ev = sorted((e for e in fetch_events(mid, args.refresh) if e["period"] <= 4),
                    key=lambda e: e["index"])
        by_id = {e["id"]: e for e in ev}
        teams = list({e["team"]["name"] for e in ev if "team" in e})
        end_t = max(e["minute"] + e["second"] / 60 for e in ev)
        on = {}  # player -> (team, start)
        for t in teams:
            team[t]["matches"] += 1
        for e in ev:
            tname = e.get("team", {}).get("name")
            typ = e["type"]["name"]
            tm = e["minute"] + e["second"] / 60
            if typ == "Starting XI":
                for slot in e["tactics"]["lineup"]:
                    on[slot["player"]["name"]] = (tname, 0.0)
                    player_team[slot["player"]["name"]] = tname
            elif typ == "Substitution":
                off, rep = e["player"]["name"], e["substitution"]["replacement"]["name"]
                if off in on:
                    minutes[off] += tm - on.pop(off)[1]
                on[rep] = (tname, tm); player_team[rep] = tname
            elif typ == "Bad Behaviour" and e.get("bad_behaviour", {}).get("card", {}).get("name") in ("Second Yellow", "Red Card"):
                p = e["player"]["name"]
                if p in on:
                    minutes[p] += tm - on.pop(p)[1]
            if typ == "Pass":
                team[tname]["passes"] += 1
                opp = [x for x in teams if x != tname][0]
                team[opp]["opp_passes"] += 1
                x = e["location"][0]
                zone = "propio" if x < 40 else "medio" if x < 80 else "rival"
                for key in (("todos", zone), ("todos", "todos")):
                    pass_ctx[(bool(e.get("under_pressure")), key[1])]["n"] += 1
                    c = pass_ctx[(bool(e.get("under_pressure")), key[1])]
                    c["complete"] += "outcome" not in e.get("pass", {})
                    end = e.get("pass", {}).get("end_location", e["location"])
                    c["prog"] += end[0] - x
            is_def = typ in DEF or (typ == "Duel" and e.get("duel", {}).get("type", {}).get("name") == "Tackle")
            if is_def:
                label = "Tackle" if typ == "Duel" else typ
                x = e["location"][0] if e.get("location") else None
                league["actions"] += 1; league[label] += 1
                team[tname]["actions"] += 1; team[tname][label] += 1
                if x is not None:
                    zone = "propio" if x < 40 else "medio" if x < 80 else "rival"
                    zones[zone] += 1; team[tname][f"zone_{zone}"] += 1
                    team[tname]["x_sum"] += x; team[tname]["x_n"] += 1
                p = e.get("player", {}).get("name")
                if p:
                    player[p]["actions"] += 1; player[p][label] += 1
                    player_team.setdefault(p, tname)
                if typ == "Block":
                    linked = [by_id[r]["type"]["name"] for r in e.get("related_events", []) if r in by_id]
                    kind = "tiro" if "Shot" in linked else "pase" if "Pass" in linked else "otro"
                    block_link[kind] += 1; team[tname][f"block_{kind}"] += 1
            elif typ in ("Ball Recovery", "Foul Committed", "Dribbled Past"):
                league[typ] += 1; team[tname][typ] += 1
            if typ == "Shot":
                opp = [x for x in teams if x != tname][0]
                pen = e["shot"]["type"]["name"] == "Penalty"
                xg = e["shot"].get("statsbomb_xg", 0.0)
                if not pen:
                    league["shots_nonpen"] += 1; league["xg_nonpen"] += xg
                    team[opp]["shots_faced"] += 1; team[opp]["xg_conceded"] += xg
                    if e["shot"]["outcome"]["name"] == "Blocked":
                        league["shots_blocked"] += 1; league["xg_blocked"] += xg
                        team[opp]["shots_blocked"] += 1; team[opp]["xg_blocked"] += xg
                        p = None
                    if e["shot"]["outcome"]["name"] == "Goal":
                        team[opp]["goals_conceded_nonpen"] += 1
        for p, (tname, start) in on.items():
            minutes[p] += end_t - start

    def team_row(t, c):
        m = c["matches"]
        return {"team": t, "matches": m,
                "actions_per_match": round(c["actions"] / m, 1),
                "actions_per_100_opp_passes": round(100 * c["actions"] / c["opp_passes"], 2),
                "pressures_per_match": round(c["Pressure"] / m, 1),
                "tackles_per_match": round(c["Tackle"] / m, 1),
                "interceptions_per_match": round(c["Interception"] / m, 1),
                "clearances_per_match": round(c["Clearance"] / m, 1),
                "blocks_per_match": round(c["Block"] / m, 1),
                "mean_action_x": round(c["x_sum"] / c["x_n"], 1) if c["x_n"] else None,
                "share_final_third": round(c["zone_rival"] / c["actions"], 3),
                "share_own_third": round(c["zone_propio"] / c["actions"], 3),
                "shots_faced_per_match": round(c["shots_faced"] / m, 1),
                "block_rate_shots_faced": round(c["shots_blocked"] / c["shots_faced"], 3) if c["shots_faced"] else None,
                "xg_blocked_per_match": round(c["xg_blocked"] / m, 3),
                "xg_conceded_per_match": round(c["xg_conceded"] / m, 3),
                "goals_conceded_nonpen_per_match": round(c["goals_conceded_nonpen"] / m, 2)}
    teams = sorted((team_row(t, c) for t, c in team.items()),
                   key=lambda r: -r["actions_per_100_opp_passes"])
    players = []
    for p, c in player.items():
        mins = minutes.get(p, 0)
        if mins >= 180:
            per90 = lambda k: round(90 * c[k] / mins, 2)  # noqa: E731
            players.append({"player": p, "team": player_team.get(p),
                            "minutes": round(mins), "actions": c["actions"],
                            "actions_per90": per90("actions"),
                            "pressures_per90": per90("Pressure"),
                            "tackles_interceptions_per90": round(90 * (c["Tackle"] + c["Interception"]) / mins, 2),
                            "clearances_per90": per90("Clearance"),
                            "blocks": c["Block"], "blocks_per90": per90("Block")})
    players.sort(key=lambda r: -r["actions_per90"])
    pass_out = {}
    for up in (False, True):
        for zone in ("propio", "medio", "rival", "todos"):
            c = pass_ctx[(up, zone)]
            pass_out[f"{'presionado' if up else 'libre'}_{zone}"] = {
                "passes": c["n"],
                "completion_pct": round(c["complete"] / c["n"], 4) if c["n"] else None,
                "mean_progression_x": round(c["prog"] / c["n"], 2) if c["n"] else None}
    out = {
        "meta": {"matches": 64, "teams": len(teams),
                 "defensive_actions": league["actions"],
                 "by_type": {k: league[k] for k in ("Pressure", "Tackle", "Interception", "Clearance", "Block")},
                 "ball_recoveries_separate": league["Ball Recovery"],
                 "fouls_committed_separate": league["Foul Committed"],
                 "dribbled_past_separate": league["Dribbled Past"],
                 "shots_nonpen": league["shots_nonpen"],
                 "shots_blocked": league["shots_blocked"],
                 "block_rate": round(league["shots_blocked"] / league["shots_nonpen"], 4),
                 "xg_nonpen": round(league["xg_nonpen"], 2),
                 "xg_blocked": round(league["xg_blocked"], 2),
                 "xg_blocked_share": round(league["xg_blocked"] / league["xg_nonpen"], 4),
                 "block_events_linked": dict(block_link),
                 "zones": {z: zones[z] for z in ("propio", "medio", "rival")},
                 "source": "StatsBomb open data (uso no comercial, con atribución)",
                 "definition": "Pressure+Interception+Clearance+Block+Tackle (Duel), periodos 1-4; "
                               "Ball Recovery/Foul Committed/Dribbled Past aparte. x=0 portería propia."},
        "pass_under_pressure": pass_out,
        "teams": teams,
        "players_min180": players,
        "correlations_teams32": {
            "actions_per100opp_passes_vs_xg_conceded_pm": corr(
                [t["actions_per_100_opp_passes"] for t in teams],
                [t["xg_conceded_per_match"] for t in teams]),
            "mean_action_x_vs_xg_conceded_pm": corr(
                [t["mean_action_x"] for t in teams], [t["xg_conceded_per_match"] for t in teams]),
            "block_rate_vs_xg_conceded_pm": corr(
                [t["block_rate_shots_faced"] for t in teams],
                [t["xg_conceded_per_match"] for t in teams]),
            "note": "32 equipos, descriptivo: quien defiende más puede ser quien más es atacado."},
    }
    dest = REPO / "docs" / "data" / "wc2022_defensive.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False, indent=1))
    print(pass_out); print(teams[:5]); print(teams[-3:]); print(players[:8])
    print(out["correlations_teams32"]); print("->", dest)


if __name__ == "__main__":
    main()
