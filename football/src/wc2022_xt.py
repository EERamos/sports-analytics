#!/usr/bin/env python3
"""
Expected Threat (xT) — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data
Competencia 43 (FIFA World Cup), temporada 106 (2022). Data: StatsBomb
open data.

Método (xT clásico de rejilla, implementado aquí; no es un modelo de
StatsBomb ni usa su xG)
---------------------------------------------------------------
- Cancha StatsBomb 120x80 dividida en rejilla 16 columnas x 12 filas
  (celdas de 7.5 x 6.67). Todos los equipos atacan hacia x=120 en los
  datos de StatsBomb, así que no hay que voltear coordenadas.
- Acciones: tiros (periodos 1-4, excluidos penales y tanda) y
  "movimientos" = pases completados (sin pass.outcome, con destino) y
  conducciones (Carry con destino), periodos 1-4.
- Para cada celda, sobre TODAS las acciones que empiezan en ella
  (tiros + intentos de pase + conducciones): p_tiro = tiros/acciones,
  p_mov = movimientos exitosos/acciones, y el resto es pérdida de
  balón (valor 0: sin este término toda cadena terminaría en tiro y
  el xT sería plano, ~0.108 en todo el campo propio; verificado).
  p_gol = goles / tiros desde la celda (0 si no hay tiros); matriz de
  transición T = destino de los movimientos exitosos (frecuencias
  empíricas).
- Valor xT de la celda resuelto por iteración de punto fijo:
      xT = p_tiro * p_gol + p_mov * T · xT
  hasta convergencia < 1e-7. Es la probabilidad de que una posesión
  que pasa por esa celda termine en gol en los próximos movimientos,
  bajo el comportamiento medio del torneo.
- xT añadido de un movimiento = xT(destino) - xT(origen). Ranking de
  jugadores/equipos por suma de deltas POSITIVOS (declarado; también
  se exporta el neto). Mínimo 200 movimientos para jugadores.

Límites honestos: un solo torneo (64 partidos) es muestra pequeña para
192 celdas; sin suavizado espacial; el valor es del torneo 2022, no
universal; no distingue rival, marcador ni minuto; los movimientos
hacia atrás "cuestan" en el neto aunque a veces sean correctos.

Uso:
    python3 football/src/wc2022_xt.py [--refresh]

Salida:
    docs/data/wc2022_xt.json
Caché local (gitignored): football/cache/ (eventos por partido)
Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
COLS, ROWS = 16, 12
CELL_W, CELL_H = 120.0 / COLS, 80.0 / ROWS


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


def cell(x: float, y: float) -> tuple[int, int]:
    c = min(COLS - 1, max(0, int(x // CELL_W)))
    r = min(ROWS - 1, max(0, int(y // CELL_H)))
    return r, c


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    matches = fetch_json("matches/43/106.json")
    matches.sort(key=lambda m: (m["match_date"], m["match_id"]))
    print(f"Partidos: {len(matches)}")
    with ThreadPoolExecutor(max_workers=8) as ex:
        all_events = list(ex.map(lambda m: fetch_events(m["match_id"], args.refresh),
                                 matches))

    shots = Counter()          # celda -> tiros
    goals = Counter()          # celda -> goles
    moves_from = Counter()     # celda -> movimientos exitosos que empiezan ahí
    actions_from = Counter()   # celda -> todas las acciones (tiros+pases+conducciones)
    transitions = defaultdict(Counter)  # celda -> Counter(celda destino)
    # movimientos guardados para valorar después: (equipo, jugador, origen, destino, match_id)
    move_records = []
    n_shots = n_goals = n_moves = 0
    team_matches = Counter()

    for match, events in zip(matches, all_events):
        mid = match["match_id"]
        team_matches[match["home_team"]["home_team_name"]] += 1
        team_matches[match["away_team"]["away_team_name"]] += 1
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            loc = e.get("location")
            if not loc:
                continue
            etype = e.get("type", {}).get("name")
            team = e.get("team", {}).get("name", "?")
            player = e.get("player", {}).get("name", "?")
            if etype == "Shot":
                shot = e.get("shot", {})
                if shot.get("type", {}).get("name") == "Penalty":
                    continue
                c = cell(loc[0], loc[1])
                actions_from[c] += 1
                shots[c] += 1
                n_shots += 1
                if shot.get("outcome", {}).get("name") == "Goal":
                    goals[c] += 1
                    n_goals += 1
            elif etype in ("Pass", "Carry"):
                actions_from[cell(loc[0], loc[1])] += 1
                if etype == "Pass":
                    p = e.get("pass", {})
                    if p.get("outcome") is not None:
                        continue  # solo completados
                    end = p.get("end_location")
                else:
                    end = e.get("carry", {}).get("end_location")
                if not end:
                    continue
                c_from, c_to = cell(loc[0], loc[1]), cell(end[0], end[1])
                moves_from[c_from] += 1
                transitions[c_from][c_to] += 1
                move_records.append((team, player, c_from, c_to, mid))
                n_moves += 1

    # --- resolver xT por iteración de punto fijo ---
    p_shot, p_goal, p_move = {}, {}, {}
    for r in range(ROWS):
        for c in range(COLS):
            cell_rc = (r, c)
            denom = actions_from[cell_rc]
            p_shot[cell_rc] = shots[cell_rc] / denom if denom else 0.0
            p_move[cell_rc] = moves_from[cell_rc] / denom if denom else 0.0
            p_goal[cell_rc] = goals[cell_rc] / shots[cell_rc] if shots[cell_rc] else 0.0
    xt = {(r, c): 0.0 for r in range(ROWS) for c in range(COLS)}
    for it in range(2000):
        new = {}
        max_delta = 0.0
        for cell_rc, val in xt.items():
            total_moves = moves_from[cell_rc]
            cont = 0.0
            if total_moves:
                cont = sum(n * xt[dest] for dest, n in transitions[cell_rc].items()) / total_moves
            new[cell_rc] = p_shot[cell_rc] * p_goal[cell_rc] + p_move[cell_rc] * cont
            max_delta = max(max_delta, abs(new[cell_rc] - val))
        xt = new
        if max_delta < 1e-7:
            print(f"xT convergió en {it + 1} iteraciones (delta {max_delta:.2e})")
            break

    # --- valorar movimientos ---
    player_agg = defaultdict(lambda: {"team": Counter(), "moves": 0,
                                      "xt_positive": 0.0, "xt_net": 0.0})
    team_agg = defaultdict(lambda: {"moves": 0, "xt_positive": 0.0, "xt_net": 0.0})
    final_id = max(matches, key=lambda m: m["match_date"])["match_id"]
    final_team = defaultdict(lambda: {"moves": 0, "xt_positive": 0.0, "xt_net": 0.0})
    for team, player, c_from, c_to, mid in move_records:
        delta = xt[c_to] - xt[c_from]
        pa = player_agg[player]
        pa["team"][team] += 1; pa["moves"] += 1
        pa["xt_net"] += delta
        if delta > 0:
            pa["xt_positive"] += delta
        for agg in (team_agg[team], final_team[team] if mid == final_id else None):
            if agg is None:
                continue
            agg["moves"] += 1
            agg["xt_net"] += delta
            if delta > 0:
                agg["xt_positive"] += delta

    players = []
    for name, a in player_agg.items():
        if a["moves"] < 200:
            continue
        players.append({
            "player": name, "team": a["team"].most_common(1)[0][0],
            "moves": a["moves"],
            "xt_positive": round(a["xt_positive"], 3),
            "xt_net": round(a["xt_net"], 3),
            "xt_positive_per100": round(100 * a["xt_positive"] / a["moves"], 3),
        })
    players.sort(key=lambda x: -x["xt_positive"])

    teams = []
    for name, a in team_agg.items():
        mp = team_matches[name]
        teams.append({
            "team": name, "matches": mp, "moves": a["moves"],
            "xt_positive": round(a["xt_positive"], 3),
            "xt_net": round(a["xt_net"], 3),
            "xt_positive_per_match": round(a["xt_positive"] / mp, 3),
            "xt_net_per_match": round(a["xt_net"] / mp, 3),
        })
    teams.sort(key=lambda x: -x["xt_positive_per_match"])

    grid = [[round(xt[(r, c)], 4) for c in range(COLS)] for r in range(ROWS)]
    grid_counts = [[{"shots": shots[(r, c)], "goals": goals[(r, c)],
                     "moves": moves_from[(r, c)],
                     "p_shot": round(p_shot[(r, c)], 4),
                     "p_goal": round(p_goal[(r, c)], 4), "p_move": round(p_move[(r, c)], 4),
                     "actions": actions_from[(r, c)]}
                    for c in range(COLS)] for r in range(ROWS)]
    col_means = [round(sum(xt[(r, c)] for r in range(ROWS)) / ROWS, 4)
                 for c in range(COLS)]

    out = {
        "meta": {
            "source": "StatsBomb open data, FIFA World Cup 2022 (competition 43, season 106)",
            "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
            "matches": len(matches),
            "date_range": [matches[0]["match_date"], matches[-1]["match_date"]],
            "grid": {"cols": COLS, "rows": ROWS, "cell_w": CELL_W, "cell_h": round(CELL_H, 3)},
            "shots_excl_penalties": n_shots, "goals_excl_penalties": n_goals,
            "moves_completed_passes_carries": n_moves,
            "final_match_id": final_id,
            "method": "xT de rejilla: p_tiro*p_gol + p_mov*T*xT (resto = pérdida, valor 0), iteración a 1e-7",
        },
        "grid_xt": grid,
        "grid_counts": grid_counts,
        "column_means": col_means,
        "teams": teams,
        "players": players[:60],
        "final": {t: {"moves": a["moves"],
                      "xt_positive": round(a["xt_positive"], 3),
                      "xt_net": round(a["xt_net"], 3)}
                  for t, a in final_team.items()},
    }
    dest = REPO / "docs" / "data" / "wc2022_xt.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Tiros {n_shots} goles {n_goals} movimientos {n_moves}")
    print("xT medio por columna:", col_means)
    print("xT celda central frente a portería (fila 5-6, col 15):",
          grid[5][15], grid[6][15], "| col 0 centro:", grid[5][0])
    for t in teams[:6]:
        print(f"  {t['team']:<16} xT+/partido {t['xt_positive_per_match']:.3f} "
              f"neto/partido {t['xt_net_per_match']:.3f} ({t['matches']} partidos)")
    for p in players[:8]:
        print(f"  {p['player']:<32} {p['team']:<12} xT+ {p['xt_positive']:.2f} "
              f"({p['moves']} mov, {p['xt_positive_per100']:.2f}/100)")
    print("Final:", out["final"])
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
