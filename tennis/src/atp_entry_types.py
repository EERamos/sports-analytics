#!/usr/bin/env python3
"""
Tipo de entrada al cuadro vs expectativa Elo — ATP 2016-2026.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados.

Verificación de campos: winner_entry/loser_entry traen Q (clasificado),
WC (wildcard), LL (lucky loser), PR (ranking protegido), SE (special
exempt), Alt/ITF/NG ocasionales y vacío = entrada directa. También
winner_seed/loser_seed y tourney_level/surface/round.

Método (propio, declarado)
--------------------------
- Elo general secuencial pieza 6/57/61 (inicio 1500, K=32; fuera W/O
  y DEF; RET cuenta). 2015 = burn-in.
- Evaluación 2016+: cada partido aporta DOS filas jugador-partido
  (ganador y perdedor) con probabilidad Elo previa y resultado 1/0.
  Residuo = resultado - esperado; por tipo de entrada: n, % victorias,
  esperado medio y residuo por 100 partidos. El residuo total suma ~0
  por construcción (cada partido aporta +r y -r).
- Directos separados en cabezas de serie vs no sembrados (el vacío
  mezcla a Alcaraz con el #90; sin separar, la comparación engaña).
- Cortes: superficie y nivel (G/M/A/D) para Q/WC/LL; ronda R128/R64
  (donde vive la entrada especial) vs resto.
Límites: el Q ya ganó 2-3 partidos de previa que NO están en la
fuente (momentum/selección no observables); el WC es selección del
torneo; el LL perdió la previa; Elo general sin superficie; agregados
CC BY-NC-SA, corte 2026-05-25.
Uso: python3 tennis/src/atp_entry_types.py
Salida: docs/data/atp_entry_types.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0
LABELS = {"Q": "Q · Clasificado (qualifier)", "WC": "WC · Wildcard",
          "LL": "LL · Lucky loser", "PR": "PR · Ranking protegido",
          "SE": "SE · Special exempt", "direct_seed": "Directo · cabeza de serie",
          "direct": "Directo · no sembrado", "other": "Otro (Alt/ITF/NG)"}


def entry_type(entry, seed):
    e = (entry or "").strip().upper()
    if e in ("Q", "WC", "LL", "PR", "SE"):
        return e
    if e:
        return "other"
    return "direct_seed" if (seed or "").strip() else "direct"


def main():
    matches = []
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], int(r["match_num"] or 0)))
    elo = defaultdict(lambda: START)
    agg = defaultdict(Counter)
    by_surf = defaultdict(Counter); by_level = defaultdict(Counter)
    by_round = defaultdict(Counter); by_year = defaultdict(Counter)
    n_eval = 0
    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            n_eval += 1
            rows = [(entry_type(m["winner_entry"], m["winner_seed"]), 1, ew),
                    (entry_type(m["loser_entry"], m["loser_seed"]), 0, 1 - ew)]
            for typ, result, exp in rows:
                for store, key in ((agg, typ), (by_surf, (typ, m["surface"] or "?")),
                                   (by_level, (typ, m["tourney_level"] or "?")),
                                   (by_round, (typ, "R128/R64" if m["round"] in ("R128", "R64") else "R32+")),
                                   (by_year, (typ, m["tourney_date"][:4]))):
                    c = store[key]
                    c["n"] += 1; c["wins"] += result; c["exp"] += exp
        elo[w] += K * (1 - ew); elo[l] += K * (0 - (1 - ew))

    def fin(c):
        return {"n": c["n"], "win_pct": round(c["wins"] / c["n"], 4),
                "expected_pct": round(c["exp"] / c["n"], 4),
                "residual_per_100": round(100 * (c["wins"] - c["exp"]) / c["n"], 2)}

    order = ["Q", "WC", "LL", "PR", "SE", "direct_seed", "direct", "other"]
    groups = [{"group": LABELS[k], "key": k, **fin(agg[k])} for k in order if agg[k]["n"]]
    surf = [{"group": f"{k} · {s}", "key": k, "surface": s, **fin(c)}
            for (k, s), c in sorted(by_surf.items()) if k in ("Q", "WC", "LL") and c["n"] >= 100]
    level_names = {"G": "Grand Slam", "M": "Masters 1000", "A": "ATP 250/500", "D": "Davis Cup", "F": "Finales"}
    levels = [{"group": f"{k} · {level_names.get(lv, lv)}", "key": k, "level": lv, **fin(c)}
              for (k, lv), c in sorted(by_level.items()) if k in ("Q", "WC", "LL") and c["n"] >= 100]
    rounds = [{"group": f"{k} · {r}", "key": k, "round": r, **fin(c)}
              for (k, r), c in sorted(by_round.items()) if k in ("Q", "WC", "LL", "direct")]
    years = [{"group": f"{k} · {y}", "key": k, "year": y, **fin(c)}
             for (k, y), c in sorted(by_year.items()) if k in ("Q", "WC", "LL")]
    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
                    "eval_matches": n_eval,
                    "limit_label": "Q ya ganó la previa (no está en la fuente: momentum/selección); WC es selección del torneo; Elo general K=32 sin superficie; 2015 burn-in; agregados.",
                    "method": "Elo secuencial; filas jugador-partido 2016+; residuo resultado-esperado por tipo de entrada; directos separados por siembra."},
           "groups": groups, "by_surface": surf, "by_level": levels,
           "by_round": rounds, "by_year": years}
    dest = REPO / "docs/data/atp_entry_types.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for g in groups:
        print(g)
    print(surf); print(levels); print(rounds)
    print("eval", n_eval, "->", dest)


if __name__ == "__main__":
    main()
