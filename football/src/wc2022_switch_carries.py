#!/usr/bin/env python3
"""
Cambio de orientación y conducciones con xT añadido — Mundial 2022 (64 partidos).

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido. Reusa la rejilla xT de la pieza 7
(docs/data/wc2022_xt.json, 16x12) — no recalcula el modelo.

Verificación de campos: Pass trae location, pass.end_location, length,
angle, outcome (ausente = completado), type (Kick Off/Corner/Free Kick/
Throw-in/Goal Kick/Recovery...), play_pattern, possession. Carry trae
location y carry.end_location.

Método (propio, declarado)
--------------------------
- Pases de juego abierto (pass.type ausente o 'Recovery'? no: se excluyen
  tipos de reinicio Kick Off/Corner/Free Kick/Throw-in/Goal Kick) con
  destino, periodos 1-4. Cambio de orientación (switch) = |Δy| >= 30
  unidades (cancha 120x80; cruza de un tercio lateral al opuesto o casi).
  Diagonal larga = longitud >= 35 y |Δy| >= 20. Comparación: resto.
- Por categoría: intentos, % completado, xT añadido por intento
  (completado: xT(destino)-xT(origen); no completado: 0, declarado —
  no resta la pérdida, así que es cota optimista para el pase arriesgado)
  y por completado, Δx medio, y % de posesiones que acaban en tiro del
  mismo equipo tras el pase (misma possession, tiro posterior, sin penal).
- Cubetas por |Δy|: 0-9/10-19/20-29/30+ con las mismas métricas.
- Conducciones (Carry): xT añadido positivo y neto por jugador
  (>=60 conducciones), por conducción y progresivas (Δx>=10);
  equipos por partido.
Límites: xT es del torneo (pieza 7); el switch se elige cuando hay
espacio (selección); un torneo, 64 partidos; sin tracking defensivo.
Uso: python3 football/src/wc2022_switch_carries.py
Salida: docs/data/wc2022_switch_carries.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
RESTART = {"Kick Off", "Corner", "Free Kick", "Throw-in", "Goal Kick"}


def main():
    xt = json.loads((REPO / "docs/data/wc2022_xt.json").read_text(encoding="utf-8"))
    grid = xt["grid_xt"]  # [row][col], row 0 = y 0..6.67
    def xt_at(x, y):
        c = min(15, max(0, int(x // 7.5))); r = min(11, max(0, int(y // (80/12))))
        return grid[r][c]
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8").read())
    team_matches = Counter()
    cats = defaultdict(lambda: Counter())
    buckets = defaultdict(lambda: Counter())
    players = defaultdict(lambda: Counter()); pteam = {}
    teams = defaultdict(lambda: Counter())
    n_pass = n_carry = 0
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]] += 1
        team_matches[m["away_team"]["away_team_name"]] += 1
        events = json.loads(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8").read())
        # tiros por posesión (índice del evento, xG) sin penal, periodos 1-4
        poss_shots = defaultdict(list)
        for i, e in enumerate(events):
            if e.get("period", 5) >= 5: continue
            if e.get("type", {}).get("name") == "Shot" and \
               e.get("shot", {}).get("type", {}).get("name") != "Penalty":
                poss_shots[e.get("possession")].append((i, e["shot"].get("statsbomb_xg") or 0))
        for i, e in enumerate(events):
            if e.get("period", 5) >= 5: continue
            loc = e.get("location"); et = e.get("type", {}).get("name")
            if not loc: continue
            team = e.get("team", {}).get("name", "?"); player = e.get("player", {}).get("name", "?")
            if et == "Pass":
                p = e.get("pass", {})
                if p.get("type", {}).get("name") in RESTART: continue
                end = p.get("end_location")
                if not end: continue
                n_pass += 1
                dx, dy = end[0]-loc[0], abs(end[1]-loc[1])
                length = p.get("length") or (dx*dx + (end[1]-loc[1])**2) ** .5
                completed = "outcome" not in p
                delta = xt_at(end[0], end[1]) - xt_at(loc[0], loc[1]) if completed else 0.0
                shot_after = any(j > i for j, _ in poss_shots.get(e.get("possession"), []))
                xg_after = sum(v for j, v in poss_shots.get(e.get("possession"), []) if j > i)
                if dy >= 30: cat = "switch"
                elif length >= 35 and dy >= 20: cat = "diagonal_larga"
                else: cat = "resto"
                b = "0-9" if dy < 10 else "10-19" if dy < 20 else "20-29" if dy < 30 else "30+"
                for store, key in ((cats, cat), (buckets, b)):
                    c = store[key]; c["n"] += 1; c["comp"] += completed
                    c["xt"] += delta; c["dx"] += dx; c["dy"] += dy
                    c["shot_after"] += shot_after; c["xg_after"] += xg_after
                t = teams[team]; t["passes"] += 1
                if cat == "switch":
                    t["switches"] += 1; t["switch_xt"] += delta; t["switch_comp"] += completed
            elif et == "Carry":
                end = e.get("carry", {}).get("end_location")
                if not end: continue
                n_carry += 1
                delta = xt_at(end[0], end[1]) - xt_at(loc[0], loc[1])
                dx = end[0]-loc[0]
                for store, key in ((players, player), (teams, team)):
                    c = store[key]; c["carries"] += 1
                    c["carry_xt_pos"] += max(0.0, delta); c["carry_xt_net"] += delta
                    c["carry_prog"] += dx >= 10; c["carry_dx"] += dx
                pteam[player] = team
    def finish(c):
        n = c["n"]
        return {"n": n, "completion_pct": round(c["comp"]/n, 4),
                "xt_added_per_attempt": round(c["xt"]/n, 4),
                "xt_added_per_completed": round(c["xt"]/c["comp"], 4) if c["comp"] else None,
                "dx_mean": round(c["dx"]/n, 2), "dy_mean": round(c["dy"]/n, 2),
                "shot_after_pct": round(c["shot_after"]/n, 4),
                "xg_after_per_pass": round(c["xg_after"]/n, 4)}
    labels = {"switch": "Cambio de orientación (|Δy|≥30)",
              "diagonal_larga": "Diagonal larga (≥35, |Δy| 20–29)",
              "resto": "Resto de pases abiertos"}
    categories = [{"group": labels[k], "key": k, **finish(cats[k])}
                  for k in ("switch", "diagonal_larga", "resto")]
    dy_buckets = [{"group": f"|Δy| {k}", **finish(buckets[k])}
                  for k in ("0-9", "10-19", "20-29", "30+")]
    plist = [{"player": p, "team": pteam[p], "carries": int(c["carries"]),
              "xt_pos": round(c["carry_xt_pos"], 3), "xt_net": round(c["carry_xt_net"], 3),
              "xt_pos_per_carry": round(c["carry_xt_pos"]/c["carries"], 4),
              "progressive": int(c["carry_prog"]),
              "dx_mean": round(c["carry_dx"]/c["carries"], 2)}
             for p, c in players.items() if c["carries"] >= 60]
    plist.sort(key=lambda r: -r["xt_pos"])
    tlist = [{"team": t, "matches": team_matches[t],
              "switches_per_match": round(c["switches"]/team_matches[t], 2),
              "switch_completion_pct": round(c["switch_comp"]/c["switches"], 4) if c["switches"] else None,
              "switch_xt_per_match": round(c["switch_xt"]/team_matches[t], 3),
              "carry_xt_pos_per_match": round(c["carry_xt_pos"]/team_matches[t], 3),
              "carries_per_match": round(c["carries"]/team_matches[t], 1)}
             for t, c in teams.items()]
    tlist.sort(key=lambda r: -r["switches_per_match"])
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches), "open_play_passes": n_pass, "carries": n_carry,
                    "limit_label": "xT del torneo (pieza 7); pase no completado suma 0 (cota optimista); periodo 5 excluido; selección: el switch se intenta con espacio.",
                    "method": "Switch |Δy|>=30; diagonal larga long>=35 y |Δy| 20-29; xT rejilla 16x12 pieza 7; tiro posterior en la misma posesión."},
           "categories": categories, "dy_buckets": dy_buckets,
           "carry_players": plist, "teams": tlist}
    dest = REPO / "docs/data/wc2022_switch_carries.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(categories, ensure_ascii=False))
    print(json.dumps(dy_buckets, ensure_ascii=False))
    print("carry top:", [(p["player"], p["xt_pos"], p["carries"]) for p in plist[:8]])
    print("teams switch/match:", [(t["team"], t["switches_per_match"]) for t in tlist[:6]])
    print("passes", n_pass, "carries", n_carry, "->", dest)

if __name__ == "__main__":
    main()
