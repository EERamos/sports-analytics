#!/usr/bin/env python3
"""
Cambios (sustituciones) e impacto — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data — competencia 43, temporada 106.
Data: StatsBomb open data.

Método (propio, declarado)
--------------------------
- Cambio = evento Substitution en periodos 1-4 (tanda fuera). Outcome
  StatsBomb: Tactical / Injury. Estado = diferencia de goles del equipo
  que cambia en ese instante (goles de tiro + autogoles; penales cuentan
  como gol porque cambian el marcador).
- Impacto: diferencia de xG sin penales (a favor - en contra) en los
  15 min ANTES vs los 15 min DESPUÉS del cambio (sensibilidad 10 min).
  Ventanas solapadas si hay varios cambios seguidos: cada cambio cuenta
  (declarado; también se reporta solo el primer cambio de cada equipo
  en bloques de 5 min como sensibilidad).
- Línea base por estado: la misma cuenta en una rejilla de minutos
  50/55/.../85 para cada equipo-partido, clasificada por estado. Esa
  rejilla INCLUYE minutos con cambio (contamina a la baja el contraste,
  declarado) y captura el efecto marcador/regresión: quien pierde ya
  ataca más sin necesidad de cambiar. El "exceso" = delta tras cambio
  menos delta de rejilla en el mismo estado. NO es causal: el técnico
  elige cuándo cambiar (selección declarada).
- Producción del que entra: tiros/xG/goles del sustituto tras entrar
  en ese partido (penales marcados aparte en el JSON).

Límites: un torneo, 587 cambios; xG de StatsBomb, no propio; sin datos
de fatiga/lesión más allá del outcome; el exceso no prueba causalidad.

Uso: python3 football/src/wc2022_substitutions.py [--refresh]
Salida: docs/data/wc2022_substitutions.json · Caché: football/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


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


def state_label(s):
    return "perdiendo" if s < 0 else "empatado" if s == 0 else "ganando"


def summarize(rows):
    """rows: lista de (before, after). Devuelve medias redondeadas."""
    if not rows:
        return {"n": 0, "xg_diff_before": None, "xg_diff_after": None, "delta": None}
    return {"n": len(rows),
            "xg_diff_before": round(statistics.mean(r[0] for r in rows), 3),
            "xg_diff_after": round(statistics.mean(r[1] for r in rows), 3),
            "delta": round(statistics.mean(r[1] - r[0] for r in rows), 3)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    subs, grid = [], []          # (minute, state, outcome, team, before15, after15, before10, after10)
    player_in = defaultdict(Counter)
    team_subs = Counter(); outcomes = Counter(); timing = Counter()
    total_goals = sub_goals = 0
    for mid in match_ids():
        ev = sorted((e for e in fetch_events(mid, args.refresh) if e["period"] <= 4),
                    key=lambda e: e["index"])
        teams = list({e["team"]["name"] for e in ev if "team" in e})
        shots = [(e["minute"] + e["second"] / 60, e["team"]["name"],
                  e["shot"].get("statsbomb_xg", 0.0), e["shot"]["outcome"]["name"] == "Goal",
                  e["shot"]["type"]["name"] == "Penalty", e.get("player", {}).get("name"))
                 for e in ev if e["type"]["name"] == "Shot"]
        total_goals += sum(1 for s in shots if s[3])
        # línea de marcador para estado en cualquier minuto
        score, timeline = Counter(), []
        for e in ev:
            t = e["minute"] + e["second"] / 60
            if e["type"]["name"] == "Shot" and e["shot"]["outcome"]["name"] == "Goal":
                score[e["team"]["name"]] += 1
            elif e["type"]["name"] == "Own Goal Against":
                score[[x for x in teams if x != e["team"]["name"]][0]] += 1
            timeline.append((t, dict(score)))

        def state_at(t, team):
            s = {}
            for tt, ss in timeline:
                if tt <= t:
                    s = ss
                else:
                    break
            other = [x for x in teams if x != team][0]
            return s.get(team, 0) - s.get(other, 0)

        def xg_diff(t, team, w):
            other = [x for x in teams if x != team][0]
            b = sum(x for tt, tm, x, g, p, _ in shots if not p and t - w <= tt < t and tm == team) \
              - sum(x for tt, tm, x, g, p, _ in shots if not p and t - w <= tt < t and tm == other)
            a = sum(x for tt, tm, x, g, p, _ in shots if not p and t <= tt < t + w and tm == team) \
              - sum(x for tt, tm, x, g, p, _ in shots if not p and t <= tt < t + w and tm == other)
            return b, a

        score_at_index = {}
        running = Counter()
        for e in ev:
            score_at_index[e["index"]] = dict(running)
            if e["type"]["name"] == "Shot" and e["shot"]["outcome"]["name"] == "Goal":
                running[e["team"]["name"]] += 1
            elif e["type"]["name"] == "Own Goal Against":
                running[[x for x in teams if x != e["team"]["name"]][0]] += 1
        seen_blocks = set()
        for e in ev:
            if e["type"]["name"] != "Substitution":
                continue
            t = e["minute"] + e["second"] / 60
            team = e["team"]["name"]
            outcome = e["substitution"]["outcome"]["name"]
            repl = e["substitution"]["replacement"]["name"]
            b15, a15 = xg_diff(t, team, 15)
            b10, a10 = xg_diff(t, team, 10)
            snap = score_at_index[e["index"]]
            other = [x for x in teams if x != team][0]
            block = (team, int(t // 5))
            first_in_block = block not in seen_blocks
            seen_blocks.add(block)
            subs.append({"minute": round(t, 2), "team": team,
                         "state": snap.get(team, 0) - snap.get(other, 0),
                         "first_in_5min_block": first_in_block,
                         "outcome": outcome, "out": e["player"]["name"], "in": repl,
                         "b15": b15, "a15": a15, "b10": b10, "a10": a10})
            outcomes[outcome] += 1; team_subs[team] += 1
            timing[min(int(t // 15), 7)] += 1
            c = player_in[repl]; c["entries"] += 1; c["team"] = team
            for tt, tm, x, g, p, pl in shots:
                if pl == repl and tt >= t:
                    c["shots"] += 1; c["xg"] += x; c["goals"] += g; c["pens"] += p
                    if g:
                        sub_goals += 1
        for team in teams:
            t = 50.0
            while t <= 85.0:
                b, a = xg_diff(t, team, 15)
                grid.append((state_at(t, team), b, a))
                t += 5.0

    def by_state(rows, bkey, akey):
        out = {}
        for label in ("perdiendo", "empatado", "ganando"):
            out[label] = summarize([(r[bkey], r[akey]) for r in rows
                                    if state_label(r["state"]) == label])
        out["todos"] = summarize([(r[bkey], r[akey]) for r in rows])
        return out

    impact15 = by_state(subs, "b15", "a15")
    impact10 = by_state(subs, "b10", "a10")
    late = [s for s in subs if 50 <= s["minute"] <= 85]
    impact_late = by_state(late, "b15", "a15")
    grid_by = {}
    for label in ("perdiendo", "empatado", "ganando", "todos"):
        rows = [(b, a) for st, b, a in grid if label == "todos" or state_label(st) == label]
        grid_by[label] = summarize(rows)
    excess = {label: round(impact_late[label]["delta"] - grid_by[label]["delta"], 3)
              for label in ("perdiendo", "empatado", "ganando", "todos")}
    firsts = [s for s in subs if s["first_in_5min_block"]]
    players = [{"player": n, "team": c["team"], "entries": c["entries"],
                "shots": c["shots"], "xg": round(c["xg"], 3), "goals": c["goals"],
                "penalties_taken": c["pens"]}
               for n, c in player_in.items()]
    players.sort(key=lambda r: (-r["goals"], -r["xg"]))
    minutes = [s["minute"] for s in subs]
    out = {
        "meta": {
            "source": "StatsBomb open data (no comercial, con atribución)",
            "matches": 64, "substitutions": len(subs),
            "outcomes": dict(outcomes),
            "median_minute": round(statistics.median(minutes), 1),
            "mean_minute": round(statistics.mean(minutes), 1),
            "definition": "Impacto = dif. xG sin penales (favor-contra) 15 min después "
                          "menos 15 min antes del cambio. Línea base: rejilla 50-85' "
                          "cada 5' por equipo-partido y estado (incluye minutos con "
                          "cambio: contraste conservador). Exceso = delta cambio "
                          "(50-85') - delta rejilla, mismo estado. No causal.",
            "goals_total_shots": total_goals, "goals_by_substitutes": sub_goals,
        },
        "timing_buckets_15min": [{"bucket": f"{i*15}-{i*15+14}" if i < 7 else "105+",
                                  "subs": timing.get(i, 0)} for i in range(8)],
        "by_state_counts": dict(Counter(state_label(s["state"]) for s in subs)),
        "impact_15min_all": impact15,
        "impact_10min_all": impact10,
        "impact_15min_50_85": impact_late,
        "baseline_grid_50_85": grid_by,
        "excess_vs_baseline": excess,
        "impact_first_in_block_15min": by_state(firsts, "b15", "a15"),
        "impact_by_outcome": {o: summarize([(s["b15"], s["a15"]) for s in subs
                                            if s["outcome"] == o]) for o in outcomes},
        "team_substitutions": [{"team": t, "subs": n} for t, n in team_subs.most_common()],
        "substitutes_by_goals": players[:25],
        "substitutes_by_xg": sorted(players, key=lambda r: -r["xg"])[:25],
    }
    dest = REPO / "docs" / "data" / "wc2022_substitutions.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(subs)} cambios, mediana {out['meta']['median_minute']}', "
          f"goles de suplentes {sub_goals}/{total_goals}")
    for label in ("perdiendo", "empatado", "ganando", "todos"):
        print(f"  {label}: delta15 {impact15[label]['delta']} (n={impact15[label]['n']}), "
              f"50-85 delta {impact_late[label]['delta']} vs rejilla "
              f"{grid_by[label]['delta']} -> exceso {excess[label]}")
    print("Top suplentes goles:", [(p["player"], p["goals"], p["xg"]) for p in players[:8]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
