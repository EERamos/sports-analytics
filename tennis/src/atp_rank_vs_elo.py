#!/usr/bin/env python3
"""
Ranking ATP vs Elo: desacuerdos y chequeo predictivo (ATP 2015-2026).

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados. Verificación de campos:
winner_rank/loser_rank y rank_points previos al torneo en cada fila.

Método (propio, declarado)
--------------------------
- Elo general secuencial pieza 6/57 (inicio 1500, K=32, orden
  tourney_date/tourney_id/match_num; fuera W/O y DEF; RET cuenta).
  2015 = burn-in (actualiza, no se evalúa).
- Evaluación 2016+: favorito por ranking (menor número) vs favorito
  por Elo previo. Precisión de cada uno; subconjunto de DESACUERDO:
  ¿quién gana, el pick del Elo o el del ranking? Por tamaño del
  desacuerdo (brecha Elo) y por superficie. Log-loss del Elo
  (probabilidad) como referencia de calibración.
- Foto al corte: jugadores con partido en los últimos 365 días de
  datos; último ranking observado vs Elo final; rango Elo dentro de
  ese pool activo vs ranking ATP: mayores brechas en ambos sentidos
  (infravalorado por ranking = rango Elo mucho mejor que ATP).
Límites: el ranking es de 52 semanas con puntos por ronda (premia
volumen y resultados viejos); el Elo aquí es general (sin superficie)
y K=32 fijo; el último ranking observado puede ser de semanas antes
del corte; agregados CC BY-NC-SA.
Uso: python3 tennis/src/atp_rank_vs_elo.py
Salida: docs/data/atp_rank_vs_elo.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, math, statistics
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0

def main():
    matches = []
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], int(r["match_num"] or 0)))
    cutoff = max(m["tourney_date"] for m in matches)
    elo = defaultdict(lambda: START); names = {}
    last_rank = {}; last_seen = {}; played = Counter()
    agg = Counter(); ll = 0.0; ll_n = 0
    disagree_by_gap = defaultdict(Counter); disagree_by_surf = defaultdict(Counter)
    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        names[w], names[l] = m["winner_name"], m["loser_name"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        try: rw, rl = int(m["winner_rank"]), int(m["loser_rank"])
        except (TypeError, ValueError): rw = rl = None
        if int(m["tourney_date"][:4]) >= 2016 and rw and rl and rw != rl:
            agg["n"] += 1
            elo_pick_wins = ew > 0.5
            rank_pick_wins = rw < rl
            agg["elo_correct"] += elo_pick_wins
            agg["rank_correct"] += rank_pick_wins
            ll += -math.log(max(1e-9, ew)); ll_n += 1
            if elo_pick_wins != rank_pick_wins:
                agg["disagree"] += 1
                agg["disagree_elo_wins"] += elo_pick_wins
                gap = abs(elo[w] - elo[l])
                b = "0-25" if gap < 25 else "25-75" if gap < 75 else "75-150" if gap < 150 else "150+"
                disagree_by_gap[b]["n"] += 1
                disagree_by_gap[b]["elo_wins"] += elo_pick_wins
                s = m["surface"] or "?"
                disagree_by_surf[s]["n"] += 1
                disagree_by_surf[s]["elo_wins"] += elo_pick_wins
        elo[w] += K * (1 - ew); elo[l] += K * (0 - (1 - ew))
        played[w] += 1; played[l] += 1
        if rw: last_rank[w] = rw
        if rl: last_rank[l] = rl
        last_seen[w] = last_seen[l] = m["tourney_date"]
    cut = date(int(cutoff[:4]), int(cutoff[4:6]), int(cutoff[6:8]))
    recent = (cut - timedelta(days=365)).strftime("%Y%m%d")
    recent_n = Counter()
    for m in matches:
        if m["tourney_date"] >= recent:
            recent_n[m["winner_id"]] += 1; recent_n[m["loser_id"]] += 1
    pool = [pid for pid in names if last_seen.get(pid, "") >= recent
            and pid in last_rank and played[pid] >= 20 and recent_n[pid] >= 8]
    pool.sort(key=lambda pid: -elo[pid])
    elo_rank = {pid: i + 1 for i, pid in enumerate(pool)}
    rows = [{"player": names[pid], "atp_rank_last": last_rank[pid],
             "elo": round(elo[pid]), "elo_rank_active": elo_rank[pid],
             "gap": last_rank[pid] - elo_rank[pid],  # + = Elo lo ve mejor que el ranking
             "matches": played[pid], "recent_matches": recent_n[pid], "last_seen": last_seen[pid]} for pid in pool]
    rows_sorted = sorted(rows, key=lambda r: -abs(r["gap"]))
    def fin(c):
        return {"n": c["n"], "elo_pick_win_pct": round(c["elo_wins"]/c["n"], 4) if c["n"] else None}
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
                    "cutoff": cutoff, "eval_matches": agg["n"],
                    "limit_label": "Elo general K=32 sin superficie; ranking = último observado previo al torneo; foto final solo activos 365 días con 8+ partidos recientes y 20+ totales; agregados.",
                    "method": "Elo secuencial 2015 burn-in; evaluación 2016+ favorito Elo vs favorito ranking; desacuerdo por brecha Elo y superficie."},
           "headline": {"elo_accuracy": round(agg["elo_correct"]/agg["n"], 4),
                        "rank_accuracy": round(agg["rank_correct"]/agg["n"], 4),
                        "disagree_n": agg["disagree"],
                        "disagree_share": round(agg["disagree"]/agg["n"], 4),
                        "disagree_elo_win_pct": round(agg["disagree_elo_wins"]/agg["disagree"], 4),
                        "elo_log_loss": round(ll/ll_n, 4)},
           "disagree_by_gap": [{"group": f"Brecha Elo {k}", **fin(disagree_by_gap[k])}
                               for k in ("0-25", "25-75", "75-150", "150+")],
           "disagree_by_surface": [{"group": k, **fin(v)} for k, v in
                                   sorted(disagree_by_surf.items(), key=lambda kv: -kv[1]["n"])],
           "active_pool": len(pool), "players": rows_sorted[:60],
           "undervalued": sorted(rows, key=lambda r: -r["gap"])[:15],
           "overvalued": sorted(rows, key=lambda r: r["gap"])[:15]}
    dest = REPO / "docs/data/atp_rank_vs_elo.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out["headline"]); print(out["disagree_by_gap"]); print(out["disagree_by_surface"])
    print("pool", len(pool), "under:", [(r["player"], r["atp_rank_last"], r["elo_rank_active"], r["elo"]) for r in out["undervalued"][:8]])
    print("over:", [(r["player"], r["atp_rank_last"], r["elo_rank_active"], r["elo"]) for r in out["overvalued"][:8]])
    print("->", dest)

if __name__ == "__main__":
    main()
