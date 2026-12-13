#!/usr/bin/env python3
"""
Remontar un set abajo (ATP 2015-2026, Sackmann CC BY-NC-SA 4.0).

Verificación de campos: el espejo NO trae puntos ATP otorgados por ronda
(solo winner/loser_rank_points previos), así que «defensa de puntos /
cliff» no es calculable sin inventar la tabla de puntos: se pivota a
remontada desde set abajo, que el marcador sí sostiene. Solo agregados;
espejo con corte 2026-05-25 (último tourney_date), no ranking actual.

Método (propio, declarado)
--------------------------
- Partidos tour-level con marcador completo (sin RET/W/O), 2015-2026.
- «Set abajo» = perder el primer set; remontada = ganar el partido.
  En best-of-5 también 0-2 abajo. Tasa por brecha de ranking
  (rank del que va abajo menos rank rival; negativo = favorito abajo),
  superficie, best_of, y si el primer set fue tiebreak (7-6).
- Jugadores: remontadas ganadas/perdidas con mín. 40 veces set abajo,
  encogido prior 40 hacia la tasa de liga. Sin ajuste por rival más
  allá de la brecha; el marcador no da secuencia de puntos.
Límites: ranking previo al torneo, no Elo; superficie de hierba con
muestra menor; ventana parcial 2015/2026.

Uso: python3 tennis/src/atp_comeback_set_down.py
Salida: docs/data/atp_comeback.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, re, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
SET_RE = re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")


def parse_sets(score):
    sets = []
    for tok in score.split():
        m = SET_RE.match(tok)
        if not m:
            return None
        sets.append((int(m.group(1)), int(m.group(2))))
    return sets or None


def rate(rows):
    n = len(rows)
    return {"n": n, "comebacks": sum(rows),
            "rate": round(statistics.mean(rows), 4) if n else None}


def main():
    matches = []
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            matches.extend(csv.DictReader(f))
    cutoff = max(m["tourney_date"] for m in matches)
    obs = []          # una fila por jugador que pierde el primer set
    obs02 = []        # 0-2 en best-of-5
    skipped = 0
    for m in matches:
        score = m["score"] or ""
        if "RET" in score or "W/O" in score or "DEF" in score:
            skipped += 1; continue
        sets = parse_sets(score)
        if not sets or len(sets) < 2:
            skipped += 1; continue
        # sets orientados ganador-primero en Sackmann
        first_winner = sets[0][0] > sets[0][1]
        tb_first = sorted(sets[0]) == [6, 7]
        try:
            wr, lr = int(m["winner_rank"]), int(m["loser_rank"])
        except (ValueError, TypeError):
            wr = lr = None
        if first_winner:
            # perdedor del partido iba set abajo y no remontó
            down, rival, gap, came = m["loser_name"], m["winner_name"], \
                (lr - wr if wr and lr else None), 0
        else:
            down, rival, gap, came = m["winner_name"], m["loser_name"], \
                (wr - lr if wr and lr else None), 1
        obs.append({"player": down, "rival": rival, "gap": gap, "came": came,
                    "surface": m["surface"], "best_of": int(m["best_of"] or 3),
                    "tb_first": tb_first, "level": m["tourney_level"]})
        if int(m["best_of"] or 3) == 5 and len(sets) >= 3:
            won_first_two = sets[0][0] > sets[0][1] and sets[1][0] > sets[1][1]
            lost_first_two = sets[0][0] < sets[0][1] and sets[1][0] < sets[1][1]
            if won_first_two:
                obs02.append({"player": m["loser_name"], "came": 0})
            elif lost_first_two:
                obs02.append({"player": m["winner_name"], "came": 1})
    league = rate([o["came"] for o in obs])
    buckets = [("Favorito claro abajo (brecha ≤ −50)", lambda g: g <= -50),
               ("Favorito leve abajo (−49 a −1)", lambda g: -49 <= g <= -1),
               ("Parejo (0 a 49)", lambda g: 0 <= g <= 49),
               ("No favorito leve (50 a 149)", lambda g: 50 <= g <= 149),
               ("No favorito claro (150+)", lambda g: g >= 150)]
    by_gap = [{"group": lab, **rate([o["came"] for o in obs
                                     if o["gap"] is not None and fn(o["gap"])])}
              for lab, fn in buckets]
    by_surface = [{"group": s, **rate([o["came"] for o in obs if o["surface"] == s])}
                  for s in ("Hard", "Clay", "Grass")]
    by_format = [{"group": f"Best-of-{b}", **rate([o["came"] for o in obs if o["best_of"] == b])}
                 for b in (3, 5)]
    by_first = [{"group": "Primer set en tiebreak (7-6)", **rate([o["came"] for o in obs if o["tb_first"]])},
                {"group": "Primer set sin tiebreak", **rate([o["came"] for o in obs if not o["tb_first"]])}]
    slam = rate([o["came"] for o in obs if o["level"] == "G"])
    players = defaultdict(list)
    for o in obs: players[o["player"]].append(o["came"])
    prior = 40; base = league["rate"]
    table = [{"player": p, "down": len(v), "comebacks": sum(v),
              "rate": round(statistics.mean(v), 4),
              "rate_shrunk": round((sum(v) + prior * base) / (len(v) + prior), 4)}
             for p, v in players.items() if len(v) >= 40]
    table.sort(key=lambda r: -r["rate_shrunk"])
    meta = {"matches_total": len(matches), "skipped_incomplete": skipped,
            "set_down_obs": len(obs), "cutoff": cutoff,
            "league_rate": base, "down_0_2": rate([o["came"] for o in obs02]),
            "grand_slam": slam,
            "source": "Jeff Sackmann / Tennis Abstract vía espejo de archivo, CC BY-NC-SA 4.0, agregados",
            "pivot_label": "Sin puntos ATP otorgados por ronda en la fuente: defensa de puntos no calculable; se mide remontada desde set abajo."}
    out = {"meta": meta, "by_gap": by_gap, "by_surface": by_surface,
           "by_format": by_format, "by_first_set": by_first, "players": table}
    dest = REPO / "docs" / "data" / "atp_comeback.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(by_gap); print(by_surface, by_format, by_first)
    print("top", table[:5]); print("bottom", table[-5:])


if __name__ == "__main__":
    main()
