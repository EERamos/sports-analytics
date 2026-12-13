#!/usr/bin/env python3
"""
Presión al QB (proxy qb_hit/sack) — NFL 2021-2026 (nflverse, CC-BY 4.0).

Verificación de campos: pbp trae qb_hit y sack por jugada; NO trae
presión charting (hurries) ni throwaway como campo propio en el pbp
estándar. Proxy declarado: golpeado (qb_hit sin sack), sack, limpio.
EPA/CPOE de nflfastR, no propios. 2026 en curso (semanas 1-14).

Método (propio, declarado)
--------------------------
- Dropbacks REG (qb_dropback, sin spikes/kneels), pasador atribuido;
  scrambles aparte (sin pasador en los datos).
- EPA por estado: limpio / golpeado sin sack / sack; por down y
  distancia; tasa de golpe+sack por QB y residuo de EPA al ser golpeado
  vs esperado por su mezcla down×distancia (encogido prior 100
  dropbacks golpeados). Selección rotulada: que te golpeen depende de
  línea, esquema, rival y de cuánto aguantas el balón — no es solo QB.
- Persistencia split por temporada de la tasa de golpe+sack (QB vs
  equipo), pares consecutivos mín. 200 dropbacks.

Uso: python3 nfl/src/nfl_qb_pressure_proxy.py
Salida: docs/data/nfl_qb_pressure.json · Caché: nfl/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"


def corr(pairs):
    if len(pairs) < 3: return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x, y in pairs)/den, 3) if den else None


def agg(rows):
    n = len(rows)
    if not n: return {"n": 0}
    return {"n": n, "epa_per": round(statistics.mean(r["epa"] for r in rows), 3),
            "comp_pct": round(statistics.mean(r["complete"] for r in rows), 4),
            "int_rate": round(statistics.mean(r["interception"] for r in rows), 4),
            "td_rate": round(statistics.mean(r["td"] for r in rows), 4)}


def main():
    rows = []; dates = []
    for year in range(2021, 2027):
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["qb_dropback"] != "1":
                    continue
                if r["qb_spike"] == "1" or r["qb_kneel"] == "1" or not r["passer_player_id"]:
                    continue
                try:
                    epa = float(r["epa"]); down = int(r["down"]); ydstogo = int(r["ydstogo"])
                except (ValueError, TypeError):
                    continue
                sack = r["sack"] == "1"; hit = r["qb_hit"] == "1"
                state = "sack" if sack else ("hit" if hit else "clean")
                rows.append({"season": year, "qb": r["passer_player_name"],
                             "qb_id": r["passer_player_id"], "team": r["posteam"],
                             "epa": epa, "state": state, "down": down,
                             "ydstogo": ydstogo,
                             "bucket": (down, min(ydstogo, 11)),
                             "complete": 1 if r["complete_pass"] == "1" else 0,
                             "interception": 1 if r["interception"] == "1" else 0,
                             "td": 1 if r["pass_touchdown"] == "1" else 0})
                dates.append(r["game_date"])
    by_state = [{"group": {"clean": "Limpio (sin golpe ni sack)",
                           "hit": "Golpeado, sin sack (qb_hit)",
                           "sack": "Sack"}[s], "state": s,
                 **agg([r for r in rows if r["state"] == s])}
                for s in ("clean", "hit", "sack")]
    for r_ in by_state:
        r_["share"] = round(r_["n"] / len(rows), 4)
    by_down = []
    for d in (1, 2, 3, 4):
        sub = [r for r in rows if r["down"] == d]
        by_down.append({"group": f"{d}º down", "n": len(sub),
                        "hit_sack_rate": round(statistics.mean(r["state"] != "clean" for r in sub), 4),
                        "epa_clean": agg([r for r in sub if r["state"] == "clean"])["epa_per"],
                        "epa_hit": agg([r for r in sub if r["state"] == "hit"])["epa_per"]})
    long3 = [r for r in rows if r["down"] >= 3 and r["ydstogo"] >= 7]
    short1 = [r for r in rows if r["down"] == 1]
    context = {"third_long_hit_sack_rate": round(statistics.mean(r["state"] != "clean" for r in long3), 4),
               "third_long_n": len(long3),
               "first_down_hit_sack_rate": round(statistics.mean(r["state"] != "clean" for r in short1), 4)}
    # esperado EPA golpeado por cubeta down x distancia (liga)
    bucket_hit = defaultdict(list)
    for r in rows:
        if r["state"] == "hit": bucket_hit[r["bucket"]].append(r["epa"])
    bucket_mean = {k: statistics.mean(v) for k, v in bucket_hit.items() if len(v) >= 30}
    league_hit_epa = statistics.mean(r["epa"] for r in rows if r["state"] == "hit")
    qbs = defaultdict(list)
    for r in rows: qbs[(r["qb_id"], r["qb"])].append(r)
    table = []
    for (qid, name), rs in qbs.items():
        if len(rs) < 500: continue
        hits = [r for r in rs if r["state"] == "hit"]
        exp = statistics.mean(bucket_mean.get(r["bucket"], league_hit_epa) for r in hits) if hits else league_hit_epa
        resid = (statistics.mean(r["epa"] for r in hits) - exp) if hits else 0.0
        table.append({"qb": name, "dropbacks": len(rs),
                      "hit_sack_rate": round(statistics.mean(r["state"] != "clean" for r in rs), 4),
                      "sack_rate": round(statistics.mean(r["state"] == "sack" for r in rs), 4),
                      "epa_clean": agg([r for r in rs if r["state"] == "clean"])["epa_per"],
                      "epa_hit": agg(hits)["epa_per"] if hits else None,
                      "hits": len(hits),
                      "hit_residual": round(resid, 3),
                      "hit_residual_shrunk": round(resid * len(hits) / (len(hits) + 100), 3)})
    table.sort(key=lambda t: -t["hit_residual_shrunk"])
    # persistencia tasa golpe+sack: QB y equipo, temporadas consecutivas
    def season_rates(key):
        d = defaultdict(list)
        for r in rows: d[(r[key], r["season"])].append(r["state"] != "clean")
        return {k: (len(v), statistics.mean(v)) for k, v in d.items() if len(v) >= 200}
    def persistence(key):
        sr = season_rates(key); pairs = []
        for (who, yr), (n, rate) in sr.items():
            if (who, yr + 1) in sr: pairs.append((rate, sr[(who, yr + 1)][1]))
        return {"pairs": len(pairs), "r": corr(pairs)}
    meta = {"dropbacks": len(rows), "seasons": "2021-2026 (2026 en curso, semanas 1-14)",
            "date_range": [min(dates), max(dates)],
            "source": "nflverse pbp (CC-BY 4.0); EPA de nflfastR",
            "proxy_label": "qb_hit/sack como proxy de presión: sin hurries ni throwaway charting en pbp abierto; selección (línea/esquema/rival/tiempo con el balón) no separable."}
    out = {"meta": meta, "by_state": by_state, "by_down": by_down,
           "context": context, "qbs": table,
           "persistence": {"qb": persistence("qb_id"), "team": persistence("team")}}
    dest = REPO / "docs" / "data" / "nfl_qb_pressure.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(by_state); print(by_down); print(context)
    print("top", table[:5]); print("bottom", table[-5:]); print(out["persistence"])


if __name__ == "__main__":
    main()
