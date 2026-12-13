#!/usr/bin/env python3
"""
Árbitros, faltas y tarjetas — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data. Competencia 43, temporada 106. La identidad
del árbitro sale de matches/43/106.json (cacheado en football/cache/);
las faltas/tarjetas, de los eventos cacheados (periodos 1-4, tanda fuera).

Método (propio, declarado)
--------------------------
- Falta = evento Foul Committed. Tarjeta = foul_committed.card más
  bad_behaviour.card (protestas/conducta: no toda tarjeta nace de una
  falta). Penales = foul_committed.penalty; ventaja = advantage;
  mano = foul_committed.type Handball; contrapresión = counterpress.
- Zona por x del equipo que comete la falta (0 su portería, 120 la
  rival): propio <40, medio 40-80, rival >=80. Estado del marcador en
  el instante (goles de tiro + autogoles, en orden de eventos).
- Estrictez del árbitro: faltas/partido y tarjetas/100 faltas, con
  encogimiento (shrinkage) hacia la media del torneo con prior de
  3 partidos (declarado): con 1-4 partidos por árbitro, el ranking
  crudo es casi todo ruido. Un partido sin árbitro en la metadata se
  cuenta en totales y se declara, no se le inventa nombre.
- Ajuste por equipos (descriptivo): faltas esperadas de un partido =
  media de faltas en los demás partidos de ambos equipos; residuo del
  árbitro = faltas observadas - esperadas. No es causal: el árbitro
  también decide qué es falta, así que "faltas" ya es su criterio.

Límites: 64 partidos, 29 árbitros con nombre; asignación no aleatoria
(los mejores árbitros pitan partidos grandes). Sin VAR en los eventos:
no se puede medir correcciones. StatsBomb registra la falta pitada,
no el contacto no pitado.

Uso: python3 football/src/wc2022_referee_fouls.py [--refresh]
Salida: docs/data/wc2022_referee_fouls.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def fetch_json(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def load_matches(refresh):
    dest = CACHE / "matches_43_106.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    matches = fetch_json("matches/43/106.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(matches, f)
    return matches


def load_events(mid, refresh):
    dest = CACHE / f"events_{mid}.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    events = fetch_json(f"events/{mid}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(events, f)
    return events


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    matches = load_matches(args.refresh)
    assert len(matches) == 64, len(matches)
    meta = {m["match_id"]: m for m in matches}

    league = Counter(); zones = Counter(); zone_cards = Counter()
    minute_bins = defaultdict(Counter); state = defaultdict(Counter)
    stage = defaultdict(Counter); team = defaultdict(Counter)
    player = defaultdict(Counter); player_team = {}
    match_rows = []
    for mid in sorted(meta):
        m = meta[mid]
        home = m["home_team"]["home_team_name"]; away = m["away_team"]["away_team_name"]
        ref = (m.get("referee") or {}).get("name")
        ref_country = ((m.get("referee") or {}).get("country") or {}).get("name")
        stg = m["competition_stage"]["name"]
        ev = sorted((e for e in load_events(mid, args.refresh) if e["period"] <= 4),
                    key=lambda e: e["index"])
        score = Counter(); mc = Counter()
        for e in ev:
            typ = e["type"]["name"]; tname = e.get("team", {}).get("name")
            if typ == "Shot" and e.get("shot", {}).get("outcome", {}).get("name") == "Goal":
                score[tname] += 1; continue
            if typ == "Own Goal For":
                score[tname] += 1; continue
            if typ == "Foul Committed":
                fc = e.get("foul_committed", {}) or {}
                card = (fc.get("card") or {}).get("name")
                x = (e.get("location") or [None])[0]
                zone = "propio" if x is not None and x < 40 else ("medio" if x is not None and x < 80 else "rival")
                opp = away if tname == home else home
                diff = score[tname] - score[opp]
                st = "ganando" if diff > 0 else ("perdiendo" if diff < 0 else "empatando")
                b = min(int(e["minute"] // 15 * 15), 105)
                for bag in (league, mc, team[tname], stage[stg], minute_bins[b], state[st]):
                    bag["fouls"] += 1
                    bag["cards_from_fouls"] += bool(card)
                    bag["penalties"] += bool(fc.get("penalty"))
                    bag["advantage"] += bool(fc.get("advantage"))
                    bag["handball"] += (fc.get("type") or {}).get("name") == "Handball"
                    bag["counterpress"] += bool(e.get("counterpress"))
                    bag["offensive"] += bool(fc.get("offensive"))
                zones[zone] += 1; zone_cards[zone] += bool(card)
                p = e.get("player", {}).get("name")
                if p:
                    player[p]["fouls"] += 1; player[p]["cards"] += bool(card)
                    player_team[p] = tname
            elif typ == "Bad Behaviour":
                card = (e.get("bad_behaviour", {}).get("card") or {}).get("name")
                for bag in (league, mc, team[tname], stage[stg]):
                    bag["bad_behaviour_cards"] += bool(card)
                p = e.get("player", {}).get("name")
                if p:
                    player[p]["cards"] += bool(card); player_team[p] = tname
            elif typ == "Foul Won":
                league["fouls_won"] += 1; team[tname]["fouls_won"] += 1
        for t in (home, away):
            team[t]["matches"] += 1
        mc["cards"] = mc["cards_from_fouls"] + mc["bad_behaviour_cards"]
        match_rows.append({
            "match_id": mid, "date": m["match_date"], "stage": stg,
            "home": home, "away": away, "score": f"{m['home_score']}-{m['away_score']}",
            "referee": ref, "referee_country": ref_country,
            "fouls": mc["fouls"], "cards": mc["cards"],
            "cards_from_fouls": mc["cards_from_fouls"],
            "bad_behaviour_cards": mc["bad_behaviour_cards"],
            "penalties": mc["penalties"], "advantage": mc["advantage"],
            "handball": mc["handball"],
        })
    league["cards"] = league["cards_from_fouls"] + league["bad_behaviour_cards"]
    n = len(match_rows)
    mean_fouls = league["fouls"] / n
    mean_cards = league["cards"] / n

    # Esperado por equipos (leave-one-out) y residuo por árbitro
    team_match_fouls = defaultdict(list)
    for r in match_rows:
        team_match_fouls[r["home"]].append(r["fouls"])
        team_match_fouls[r["away"]].append(r["fouls"])
    for r in match_rows:
        exps = []
        for t in (r["home"], r["away"]):
            others = [f for f in team_match_fouls[t]]
            others.remove(r["fouls"])
            if others:
                exps.append(statistics.mean(others))
        r["expected_fouls_teams"] = round(statistics.mean(exps), 2) if exps else None
        r["fouls_residual"] = round(r["fouls"] - r["expected_fouls_teams"], 2) if exps else None

    refs = defaultdict(lambda: {"matches": 0, "fouls": 0, "cards": 0, "penalties": 0,
                                "advantage": 0, "residual": 0.0, "country": None, "stages": Counter()})
    for r in match_rows:
        if not r["referee"]:
            continue
        d = refs[r["referee"]]
        d["matches"] += 1; d["fouls"] += r["fouls"]; d["cards"] += r["cards"]
        d["penalties"] += r["penalties"]; d["advantage"] += r["advantage"]
        d["residual"] += r["fouls_residual"] or 0.0
        d["country"] = r["referee_country"]; d["stages"][r["stage"]] += 1
    prior = 3.0
    referees = []
    for name, d in refs.items():
        k = d["matches"]
        referees.append({
            "referee": name, "country": d["country"], "matches": k,
            "fouls": d["fouls"], "cards": d["cards"], "penalties": d["penalties"],
            "fouls_per_match": round(d["fouls"] / k, 2),
            "cards_per_match": round(d["cards"] / k, 2),
            "cards_per_100_fouls": round(100 * d["cards"] / d["fouls"], 1) if d["fouls"] else None,
            "fouls_per_match_shrunk": round((d["fouls"] + prior * mean_fouls) / (k + prior), 2),
            "cards_per_match_shrunk": round((d["cards"] + prior * mean_cards) / (k + prior), 2),
            "residual_per_match": round(d["residual"] / k, 2),
            "advantage_per_match": round(d["advantage"] / k, 2),
            "stages": dict(d["stages"]),
        })
    referees.sort(key=lambda r: -r["fouls_per_match_shrunk"])

    teams = []
    for t, c in team.items():
        teams.append({
            "team": t, "matches": c["matches"], "fouls": c["fouls"],
            "fouls_per_match": round(c["fouls"] / c["matches"], 2),
            "fouls_won_per_match": round(c["fouls_won"] / c["matches"], 2),
            "cards": c["cards_from_fouls"] + c["bad_behaviour_cards"],
            "cards_per_100_fouls": round(100 * (c["cards_from_fouls"] + c["bad_behaviour_cards"]) / c["fouls"], 1) if c["fouls"] else None,
            "penalties_conceded": c["penalties"], "handball": c["handball"],
            "counterpress_fouls": c["counterpress"],
        })
    teams.sort(key=lambda r: -r["fouls_per_match"])
    players = [{"player": p, "team": player_team.get(p), "fouls": c["fouls"], "cards": c["cards"]}
               for p, c in player.items() if c["fouls"] >= 5]
    players.sort(key=lambda r: (-r["fouls"], -r["cards"]))

    out = {
        "meta": {
            "piece": 32, "sport": "football", "competition": "FIFA World Cup 2022",
            "source": "StatsBomb open data — https://github.com/statsbomb/open-data",
            "source_url": "https://github.com/statsbomb/open-data",
            "license": "uso no comercial, con atribución. Data: StatsBomb open data.",
            "matches": n, "referees_named": len(referees),
            "matches_without_referee_in_metadata": sum(1 for r in match_rows if not r["referee"]),
            "fouls": league["fouls"], "fouls_won": league["fouls_won"],
            "cards": league["cards"], "cards_from_fouls": league["cards_from_fouls"],
            "bad_behaviour_cards": league["bad_behaviour_cards"],
            "penalties_from_fouls": league["penalties"],
            "advantage": league["advantage"], "handball": league["handball"],
            "counterpress_fouls": league["counterpress"], "offensive_fouls": league["offensive"],
            "fouls_per_match": round(mean_fouls, 2), "cards_per_match": round(mean_cards, 2),
            "cards_per_100_fouls": round(100 * league["cards"] / league["fouls"], 1),
            "corr_match_fouls_cards": corr([r["fouls"] for r in match_rows], [r["cards"] for r in match_rows]),
            "shrinkage_prior_matches": prior,
            "method": "Foul Committed periodos 1-4; tarjetas = foul_committed.card + bad_behaviour.card; árbitro de matches/43/106.json; shrinkage prior 3 partidos; residuo vs esperado leave-one-out por equipos.",
            "limits": "64 partidos, 1-4 por árbitro, asignación no aleatoria; sin VAR en eventos; se mide la falta pitada, no el contacto no pitado.",
        },
        "referees": referees,
        "teams": teams,
        "players_min5_fouls": players[:40],
        "zones": [{"zone": z, "fouls": zones[z], "share": round(zones[z] / league["fouls"], 4),
                   "cards_from_fouls": zone_cards[z],
                   "cards_per_100_fouls": round(100 * zone_cards[z] / zones[z], 1)}
                  for z in ("propio", "medio", "rival")],
        "minute_bins": [{"bin_start": b, "fouls": c["fouls"],
                         "cards_per_100_fouls": round(100 * c["cards_from_fouls"] / c["fouls"], 1) if c["fouls"] else None,
                         "penalties": c["penalties"]}
                        for b, c in sorted(minute_bins.items())],
        "score_state": [{"state": s, "fouls": c["fouls"],
                         "share": round(c["fouls"] / league["fouls"], 4),
                         "cards_per_100_fouls": round(100 * c["cards_from_fouls"] / c["fouls"], 1),
                         "counterpress_share": round(c["counterpress"] / c["fouls"], 4)}
                        for s, c in state.items()],
        "stages": [{"stage": s, "matches": sum(1 for r in match_rows if r["stage"] == s),
                    "fouls_per_match": round(c["fouls"] / sum(1 for r in match_rows if r["stage"] == s), 2),
                    "cards_per_match": round((c["cards_from_fouls"] + c["bad_behaviour_cards"]) / sum(1 for r in match_rows if r["stage"] == s), 2)}
                   for s, c in stage.items()],
        "matches_detail": sorted(match_rows, key=lambda r: -r["fouls"]),
    }
    dest = REPO / "docs" / "data" / "wc2022_referee_fouls.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dest}: {n} partidos, {league['fouls']} faltas ({mean_fouls:.2f}/partido), "
          f"{league['cards']} tarjetas, {len(referees)} árbitros")
    for r in referees[:5]:
        print(" ", r["referee"], r["matches"], r["fouls_per_match"], "shrunk", r["fouls_per_match_shrunk"],
              "cards/100", r["cards_per_100_fouls"], "resid", r["residual_per_match"])
    for r in referees[-3:]:
        print(" ", r["referee"], r["matches"], r["fouls_per_match"], "shrunk", r["fouls_per_match_shrunk"])


if __name__ == "__main__":
    main()
