#!/usr/bin/env python3
"""
Duelos aéreos, 50/50 y segunda jugada — Mundial 2022 (64 partidos).

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido.

Verificación de campos: Duel trae duel.type (Aerial Lost / Tackle) y
outcome solo en Tackle; el ganador aéreo se marca con aerial_won en el
evento siguiente del ganador (Pass/Clearance/Shot/Miscontrol). En el
torneo hay 2,204 Aerial Lost y exactamente 2,204 aerial_won: están
emparejados por construcción, así que el % aéreo global es 50% y lo
informativo es por zona/equipo/jugador. El tipo 50/50 trae outcome
(Won / Success To Team / Lost / Success To Opposition).

Método (propio, declarado)
--------------------------
- Aéreo: ganado = evento con aerial_won; perdido = Duel Aerial Lost.
  Zona por x del actor (propio <40, medio 40-80, rival >=80; cada
  equipo ataca de izquierda a derecha en sus coordenadas).
- Segunda jugada: tiros sin penal de ambos equipos en los 10 s
  siguientes (mismo periodo), xG a favor del equipo del actor y en
  contra; también ventana 5 s como sensibilidad en el JSON.
- 50/50: ganado = Won/Success To Team; perdido = Lost/Success To
  Opposition; misma segunda jugada.
- Tackle (duelo terrestre) como contraste: outcome Won/Success In
  Play = ganado; Lost In Play/Lost Out/Success Out = no ganado.
- Jugadores con 25+ aéreos; equipos por partido.
Límites: un torneo; la ubicación del aerial_won es la del evento del
ganador, no siempre la del salto; la segunda jugada a 10 s incluye
tiros que habrían ocurrido igual (sin contrafactual); sin tracking.
Uso: python3 football/src/wc2022_duels_second_ball.py
Salida: docs/data/wc2022_duels.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def zone(x):
    return "propio" if x < 40 else "medio" if x < 80 else "rival"


def main():
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8").read())
    team_matches = Counter()
    cats = defaultdict(Counter)      # categoría -> segunda jugada
    zones = defaultdict(Counter)     # (tipo, zona) aéreo
    players = defaultdict(Counter); pteam = {}
    teams = defaultdict(Counter)
    n = Counter()
    for m in matches:
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        team_matches[home] += 1; team_matches[away] += 1
        events = json.loads(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8").read())
        shots = []  # (periodo, segundos, equipo, xg)
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            if e.get("type", {}).get("name") == "Shot" and \
               e.get("shot", {}).get("type", {}).get("name") != "Penalty":
                shots.append((e["period"], secs(e), e["team"]["name"],
                              e.get("shot", {}).get("statsbomb_xg") or 0.0))
        for e in events:
            if e.get("period", 5) >= 5 or not e.get("location"):
                continue
            team = e["team"]["name"]; player = e.get("player", {}).get("name", "?")
            x = e["location"][0]; t = secs(e); period = e["period"]
            et = e["type"]["name"]
            kind = None
            if et == "Duel" and e.get("duel", {}).get("type", {}).get("name") == "Aerial Lost":
                kind = "aereo_perdido"
            elif any(isinstance(e.get(k), dict) and e[k].get("aerial_won")
                     for k in ("pass", "shot", "clearance", "miscontrol")):
                kind = "aereo_ganado"
            elif et == "50/50":
                oc = e.get("50_50", {}).get("outcome", {}).get("name", "")
                kind = "5050_ganado" if oc in ("Won", "Success To Team") else "5050_perdido"
            elif et == "Duel":
                oc = e.get("duel", {}).get("outcome", {}).get("name", "")
                kind = "tackle_ganado" if oc in ("Won", "Success In Play") else "tackle_perdido"
            if not kind:
                continue
            n[kind] += 1
            for window, suffix in ((10, ""), (5, "_5s")):
                xg_for = sum(v for p, s, tm, v in shots
                             if p == period and 0 < s - t <= window and tm == team)
                xg_against = sum(v for p, s, tm, v in shots
                                 if p == period and 0 < s - t <= window and tm != team)
                shot_for = any(p == period and 0 < s - t <= window and tm == team
                               for p, s, tm, v in shots)
                for store, key in ((cats, kind), (zones, (kind, zone(x)))):
                    c = store[key]
                    if suffix == "":
                        c["n"] += 1
                    c["xg_for" + suffix] += xg_for
                    c["xg_against" + suffix] += xg_against
                    c["shot_for" + suffix] += shot_for
            if kind.startswith("aereo"):
                won = kind == "aereo_ganado"
                p = players[player]; p["aerials"] += 1; p["won"] += won
                pteam[player] = team
                tm = teams[team]; tm["aerials"] += 1; tm["won"] += won
                # xG neto segunda jugada por jugador/equipo (recalculado abajo no: acumulado directo)
                xg_for = sum(v for pp, s, tmm, v in shots
                             if pp == period and 0 < s - t <= 10 and tmm == team)
                xg_against = sum(v for pp, s, tmm, v in shots
                                 if pp == period and 0 < s - t <= 10 and tmm != team)
                p["xg_net"] += (xg_for - xg_against) if won else (xg_for - xg_against)
                tm["xg_net"] += xg_for - xg_against
                if zone(x) == "rival":
                    tm["aerials_rival"] += 1; tm["won_rival"] += won

    def finish(c):
        nn = c["n"]
        return {"n": nn,
                "shot_for_10s_pct": round(c["shot_for"] / nn, 4),
                "xg_for_10s": round(c["xg_for"] / nn, 4),
                "xg_against_10s": round(c["xg_against"] / nn, 4),
                "xg_net_10s": round((c["xg_for"] - c["xg_against"]) / nn, 4),
                "xg_net_5s": round((c["xg_for_5s"] - c["xg_against_5s"]) / nn, 4)}

    labels = {"aereo_ganado": "Aéreo ganado", "aereo_perdido": "Aéreo perdido",
              "5050_ganado": "50/50 ganado", "5050_perdido": "50/50 perdido",
              "tackle_ganado": "Tackle ganado", "tackle_perdido": "Tackle no ganado"}
    categories = [{"group": labels[k], "key": k, **finish(cats[k])} for k in labels]
    zone_rows = []
    for z in ("propio", "medio", "rival"):
        w, l = zones[("aereo_ganado", z)], zones[("aereo_perdido", z)]
        zone_rows.append({"group": f"Tercio {z}", "zone": z,
                          "won": w["n"], "lost": l["n"],
                          "won_pct": round(w["n"] / (w["n"] + l["n"]), 4),
                          "xg_net_10s_won": round((w["xg_for"] - w["xg_against"]) / w["n"], 4),
                          "xg_net_10s_lost": round((l["xg_for"] - l["xg_against"]) / l["n"], 4)})
    plist = [{"player": p, "team": pteam[p], "aerials": int(c["aerials"]),
              "won_pct": round(c["won"] / c["aerials"], 4),
              "xg_net_10s_per": round(c["xg_net"] / c["aerials"], 4)}
             for p, c in players.items() if c["aerials"] >= 25]
    plist.sort(key=lambda r: -r["won_pct"])
    tlist = [{"team": t, "matches": team_matches[t],
              "aerials_per_match": round(c["aerials"] / team_matches[t], 1),
              "won_pct": round(c["won"] / c["aerials"], 4),
              "won_rival_pct": round(c["won_rival"] / c["aerials_rival"], 4) if c["aerials_rival"] else None,
              "xg_net_10s_per_match": round(c["xg_net"] / team_matches[t], 3)}
             for t, c in teams.items()]
    tlist.sort(key=lambda r: -r["won_pct"])
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches),
                    "aerial_won": n["aereo_ganado"], "aerial_lost": n["aereo_perdido"],
                    "fifty_fifty": n["5050_ganado"] + n["5050_perdido"],
                    "limit_label": "Aéreo ganado/perdido emparejados por construcción (2,204 y 2,204): el global es 50%; segunda jugada = tiros sin penal a 10 s, sin contrafactual; periodo 5 excluido.",
                    "method": "Aerial Lost vs aerial_won; 50/50 por outcome; xG a favor/en contra en 10 s (5 s sensibilidad); zona por x del actor."},
           "categories": categories, "aerial_zones": zone_rows,
           "players": plist, "teams": tlist}
    dest = REPO / "docs/data/wc2022_duels.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in categories:
        print(c)
    print("zones", zone_rows)
    print("players top", plist[:6]); print("players bottom", plist[-4:])
    print("teams", tlist[:5], tlist[-3:])
    print("->", dest)


if __name__ == "__main__":
    main()
