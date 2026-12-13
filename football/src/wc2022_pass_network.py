#!/usr/bin/env python3
"""
Red de pases y progresión — Mundial 2022 (Argentina y Francia).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data
Competencia 43 (FIFA World Cup), temporada 106 (2022).

Qué calcula
-----------
1. Final (match_id localizado desde matches/43/106.json, stage == "Final"):
   todos los pases completados de periodos 1-4 (la tanda, periodo 5, no
   tiene pases y queda fuera). El JSON exporta pase a pase para que el
   sitio agregue la red (posición media, volumen, pares) con filtros de
   equipo/periodo sin inventar nada en el cliente.
2. Torneo: los 7 partidos de Argentina y los 7 de Francia (13 únicos):
   progresión por equipo, por partido y por jugador.

Definiciones editoriales (declaradas, no de StatsBomb)
------------------------------------------------------
- Pase completado: evento Pass sin `pass.outcome` (así lo codifica
  StatsBomb) y con receptor identificado.
- Pase progresivo: pase completado de juego abierto (tipo ausente,
  "Recovery" o "Interception"; excluye saque de banda, córner, tiro
  libre, saque de puerta y saque inicial) que avanza el balón al menos
  10 unidades de cancha hacia la portería rival (end_x - x >= 10 en la
  cancha StatsBomb de 120x80).
- Conducción progresiva: evento Carry que avanza al menos 10 unidades
  (end_x - x >= 10).
- Entrada al último tercio por pase: pase completado de juego abierto
  con x < 80 y end_x >= 80.
- Posición media de un jugador en la red: media de los puntos donde
  inicia sus pases completados y donde recibe pases completados.

Uso:
    python3 football/src/wc2022_pass_network.py

Salida:
    docs/data/wc2022_pass_network.json

Solo biblioteca estándar.
"""
from __future__ import annotations

import json
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
COMPETITION_ID = 43  # FIFA World Cup
SEASON_ID = 106  # 2022
REPO = Path(__file__).resolve().parents[2]
TEAMS = ("Argentina", "France")
OPEN_PLAY_TYPES = (None, "Recovery", "Interception")
PROGRESSIVE_MIN = 10.0

# Nombres cortos editoriales para la red de la final (el nombre completo
# de StatsBomb se conserva en el JSON como `player`).
DISPLAY = {
    "Lionel Andrés Messi Cuccittini": "Messi",
    "Ángel Fabián Di María Hernández": "Di María",
    "Julián Álvarez": "Julián Álvarez",
    "Rodrigo Javier De Paul": "De Paul",
    "Enzo Fernandez": "Enzo Fernández",
    "Alexis Mac Allister": "Mac Allister",
    "Nicolás Hernán Otamendi": "Otamendi",
    "Cristian Gabriel Romero": "Romero",
    "Nahuel Molina Lucero": "Molina",
    "Nicolás Alejandro Tagliafico": "Tagliafico",
    "Damián Emiliano Martínez": "E. Martínez",
    "Marcos Javier Acuña": "Acuña",
    "Gonzalo Ariel Montiel": "Montiel",
    "Leandro Daniel Paredes": "Paredes",
    "Lautaro Javier Martínez": "Lautaro",
    "Germán Alejandro Pezzella": "Pezzella",
    "Paulo Bruno Exequiel Dybala": "Dybala",
    "Kylian Mbappé Lottin": "Mbappé",
    "Antoine Griezmann": "Griezmann",
    "Olivier Giroud": "Giroud",
    "Ousmane Dembélé": "Dembélé",
    "Aurélien Djani Tchouaméni": "Tchouaméni",
    "Adrien Rabiot": "Rabiot",
    "Theo Bernard François Hernández": "Theo Hernández",
    "Jules Koundé": "Koundé",
    "Raphaël Varane": "Varane",
    "Dayotchanculle Upamecano": "Upamecano",
    "Hugo Lloris": "Lloris",
    "Randal Kolo Muani": "Kolo Muani",
    "Marcus Thuram": "Thuram",
    "Eduardo Camavinga": "Camavinga",
    "Kingsley Coman": "Coman",
    "Youssouf Fofana": "Fofana",
    "Ibrahima Konaté": "Konaté",
    "Axel Disasi": "Disasi",
}


def fetch(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def display_name(name: str) -> str:
    if name in DISPLAY:
        return DISPLAY[name]
    parts = name.split()
    return f"{parts[0]} {parts[-1]}" if len(parts) > 1 else name


def is_open_play(pass_obj: dict) -> bool:
    return pass_obj.get("type", {}).get("name") in OPEN_PLAY_TYPES


def extract_completed_passes(events: list[dict]) -> list[dict]:
    out = []
    for e in events:
        if e.get("type", {}).get("name") != "Pass" or e.get("period", 5) >= 5:
            continue
        p = e.get("pass", {})
        if "outcome" in p:  # incompleto / fuera / offside / desconocido
            continue
        recipient = p.get("recipient", {}).get("name")
        loc, end = e.get("location"), p.get("end_location")
        if not recipient or not loc or not end:
            continue
        out.append({
            "team": e["team"]["name"],
            "player": e["player"]["name"],
            "display": display_name(e["player"]["name"]),
            "recipient": recipient,
            "recipient_display": display_name(recipient),
            "minute": e["minute"],
            "period": e["period"],
            "x": loc[0], "y": loc[1],
            "end_x": end[0], "end_y": end[1],
            "open_play": is_open_play(p),
            "progressive": bool(is_open_play(p) and end[0] - loc[0] >= PROGRESSIVE_MIN),
            "final_third_entry": bool(is_open_play(p) and loc[0] < 80 <= end[0]),
        })
    return out


def network_summary(passes: list[dict], team: str) -> dict:
    """Nodos/aristas de la red completa (sin filtro de periodo)."""
    tp = [p for p in passes if p["team"] == team]
    points: dict[str, list[tuple[float, float]]] = defaultdict(list)
    made: Counter = Counter()
    received: Counter = Counter()
    pairs: Counter = Counter()
    for p in tp:
        points[p["player"]].append((p["x"], p["y"]))
        points[p["recipient"]].append((p["end_x"], p["end_y"]))
        made[p["player"]] += 1
        received[p["recipient"]] += 1
        pairs[(p["player"], p["recipient"])] += 1
    nodes = []
    for player, pts in points.items():
        nodes.append({
            "player": player,
            "display": display_name(player),
            "avg_x": round(sum(a for a, _ in pts) / len(pts), 2),
            "avg_y": round(sum(b for _, b in pts) / len(pts), 2),
            "passes_made": made[player],
            "passes_received": received[player],
            "involvements": len(pts),
        })
    nodes.sort(key=lambda n: -n["passes_made"])
    edges = [{"from": a, "to": b, "from_display": display_name(a),
              "to_display": display_name(b), "passes": c}
             for (a, b), c in pairs.most_common()]
    return {"completed_passes": len(tp), "nodes": nodes, "edges": edges,
            "top_pair": edges[0] if edges else None}


def progression_for_match(events: list[dict], team: str) -> dict:
    passes = [p for p in extract_completed_passes(events) if p["team"] == team]
    all_passes = [e for e in events if e.get("type", {}).get("name") == "Pass"
                  and e.get("period", 5) < 5 and e["team"]["name"] == team]
    carries = [e for e in events if e.get("type", {}).get("name") == "Carry"
               and e.get("period", 5) < 5 and e["team"]["name"] == team
               and e.get("location") and e.get("carry", {}).get("end_location")]
    prog_carries = [e for e in carries
                    if e["carry"]["end_location"][0] - e["location"][0] >= PROGRESSIVE_MIN]
    return {
        "passes_attempted": len(all_passes),
        "passes_completed": len(passes),
        "completion_pct": round(100 * len(passes) / len(all_passes), 1) if all_passes else None,
        "progressive_passes": sum(p["progressive"] for p in passes),
        "carries": len(carries),
        "progressive_carries": len(prog_carries),
        "final_third_entries_pass": sum(p["final_third_entry"] for p in passes),
    }


def player_progression(match_events: list[tuple[dict, list[dict]]]) -> list[dict]:
    players: dict[str, dict] = {}
    # Aparición = cualquier evento registrado del jugador en el partido.
    appearances: Counter = Counter()
    for _match, events in match_events:
        appearances.update({e["player"]["name"] for e in events
                            if e.get("player") and e.get("team", {}).get("name") in TEAMS})
    for match, events in match_events:
        for p in extract_completed_passes(events):
            if p["team"] not in TEAMS:
                continue
            rec = players.setdefault(p["player"], {
                "player": p["player"], "display": display_name(p["player"]),
                "team": p["team"], "matches": 0, "passes_completed": 0,
                "progressive_passes": 0, "progressive_carries": 0,
                "final_third_entries_pass": 0})
            rec["passes_completed"] += 1
            rec["progressive_passes"] += p["progressive"]
            rec["final_third_entries_pass"] += p["final_third_entry"]
        for e in events:
            if (e.get("type", {}).get("name") != "Carry" or e.get("period", 5) >= 5
                    or e["team"]["name"] not in TEAMS
                    or not e.get("location") or not e.get("carry", {}).get("end_location")):
                continue
            if e["carry"]["end_location"][0] - e["location"][0] < PROGRESSIVE_MIN:
                continue
            name = e["player"]["name"]
            rec = players.setdefault(name, {
                "player": name, "display": display_name(name),
                "team": e["team"]["name"], "matches": 0, "passes_completed": 0,
                "progressive_passes": 0, "progressive_carries": 0,
                "final_third_entries_pass": 0})
            rec["progressive_carries"] += 1
    out = list(players.values())
    for r in out:
        r["matches"] = appearances[r["player"]]
        r["progressive_actions"] = r["progressive_passes"] + r["progressive_carries"]
        r["progressive_actions_per_match"] = (
            round(r["progressive_actions"] / r["matches"], 2) if r["matches"] else None)
    out.sort(key=lambda r: -r["progressive_actions"])
    return out


def main() -> int:
    matches = fetch(f"matches/{COMPETITION_ID}/{SEASON_ID}.json")
    finals = [m for m in matches if m.get("competition_stage", {}).get("name") == "Final"]
    if len(finals) != 1:
        raise SystemExit(f"Se esperaba 1 final, se encontraron {len(finals)}")
    final = finals[0]

    team_matches = [m for m in matches
                    if m["home_team"]["home_team_name"] in TEAMS
                    or m["away_team"]["away_team_name"] in TEAMS]
    team_matches.sort(key=lambda m: (m["match_date"], m["match_id"]))
    print(f"Partidos ARG/FRA: {len(team_matches)} · final match_id={final['match_id']}")

    match_events: list[tuple[dict, list[dict]]] = []
    tournament_rows = []
    team_totals: dict[str, Counter] = {t: Counter() for t in TEAMS}
    final_passes: list[dict] = []

    for m in team_matches:
        events = fetch(f"events/{m['match_id']}.json")
        match_events.append((m, events))
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        for team in TEAMS:
            if team not in (home, away):
                continue
            stats = progression_for_match(events, team)
            opponent = away if team == home else home
            tournament_rows.append({
                "match_id": m["match_id"], "date": m["match_date"],
                "stage": m.get("competition_stage", {}).get("name"),
                "team": team, "opponent": opponent,
                "score_for": m["home_score"] if team == home else m["away_score"],
                "score_against": m["away_score"] if team == home else m["home_score"],
                **stats})
            for k, v in stats.items():
                if isinstance(v, int):
                    team_totals[team][k] += v
        if m["match_id"] == final["match_id"]:
            final_passes = extract_completed_passes(events)
        print(f"  {m['match_date']} {home} vs {away} ({len(events)} eventos)")

    totals = {}
    for team in TEAMS:
        t = dict(team_totals[team])
        t["matches"] = sum(1 for r in tournament_rows if r["team"] == team)
        t["completion_pct"] = round(100 * t["passes_completed"] / t["passes_attempted"], 1)
        t["progressive_actions"] = t["progressive_passes"] + t["progressive_carries"]
        t["progressive_actions_per_match"] = round(t["progressive_actions"] / t["matches"], 1)
        totals[team] = t

    payload = {
        "meta": {
            "competition": "FIFA World Cup 2022",
            "final_match_id": final["match_id"],
            "final_date": final["match_date"],
            "teams": list(TEAMS),
            "matches_covered": len(team_matches),
            "source": "Data: StatsBomb open data",
            "source_url": "https://github.com/statsbomb/open-data",
            "license": "StatsBomb open data — uso no comercial con atribución.",
            "pitch": {"length": 120, "width": 80,
                      "orientation": "Ambos equipos atacan hacia x=120 en los datos."},
            "definitions": {
                "completed_pass": "Evento Pass sin pass.outcome y con receptor, periodos 1-4.",
                "progressive_pass": "Pase completado de juego abierto que avanza >=10 unidades hacia la portería rival.",
                "progressive_carry": "Conducción (Carry) que avanza >=10 unidades hacia la portería rival.",
                "final_third_entry_pass": "Pase completado de juego abierto desde x<80 hasta x>=80.",
                "avg_position": "Media de puntos de inicio de pases completados y de recepción.",
            },
        },
        "final": {
            "passes": final_passes,
            "network": {team: network_summary(final_passes, team) for team in TEAMS},
            "progression": {team: progression_for_match(
                next(ev for m, ev in match_events if m["match_id"] == final["match_id"]), team)
                for team in TEAMS},
        },
        "tournament": {
            "team_totals": totals,
            "by_match": tournament_rows,
            "players": player_progression(match_events),
        },
    }
    out = REPO / "docs" / "data" / "wc2022_pass_network.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out.relative_to(REPO)} · pases completados en la final: {len(final_passes)}")
    for team in TEAMS:
        net = payload["final"]["network"][team]
        print(f"  Final {team}: {net['completed_passes']} pases completados · "
              f"par top {net['top_pair']['from_display']}→{net['top_pair']['to_display']} "
              f"({net['top_pair']['passes']}) · progresión {payload['final']['progression'][team]}")
        print(f"  Torneo {team}: {totals[team]}")
    print("Top progresión torneo:",
          [(p["display"], p["team"], p["progressive_passes"], p["progressive_carries"],
            p["progressive_actions"]) for p in payload["tournament"]["players"][:8]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
