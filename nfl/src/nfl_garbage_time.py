#!/usr/bin/env python3
"""
Garbage time / inflación EPA por estado — NFL 2021-2026 (nflverse CC-BY).

Verificación de campos: pbp trae wp (prob. de victoria del equipo en
posesión, modelo nflfastR), epa, play_type, qtr, passer/rusher,
yards_gained, complete_pass/interception/touchdown. EPA/WP son de
nflfastR, no propios. 2026 en curso (semanas 1-14).

Método (propio, declarado)
--------------------------
- Jugadas de scrimmage REG (play_type pass/run, sin spikes/kneels),
  EPA y WP presentes.
- EPA/jugada, % pase, yardas/jugada, TD%, INT% (pase) por cubeta de WP
  del equipo en posesión: <2, 2-5, 5-10, 10-20, 20-80 (neutral),
  80-90, 90-95, 95-98, >98%.
- Garbage time definido WP ≤5% o ≥95% (y variante solo Q4):
  qué fracción de jugadas/yardas/EPA bruto ocurre ahí, y EPA del que
  pierde feo (WP≤5) vs neutral: inflación de stats del perdedor.
- Padding por QB: dropbacks en WP≤5 (perdiendo feo) vs neutral
  20-80: EPA/db, completos, yardas por intento; tabla QBs ≥300
  dropbacks con su cuota de yardas de pase en garbage (WP≤5 o ≥95).
Límites: WP es modelo (incluye reloj/marcador/spread vía vegas en la
variante, aquí wp estándar); defensas preventivas y suplentes no
observados; selección (quien va perdiendo feo suele ser peor equipo).

Uso: python3 nfl/src/nfl_garbage_time.py
Salida: docs/data/nfl_garbage_time.json · Caché: nfl/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
BUCKETS = [("WP <2%", 0, 0.02), ("2–5%", 0.02, 0.05), ("5–10%", 0.05, 0.10),
           ("10–20%", 0.10, 0.20), ("20–80% neutral", 0.20, 0.80),
           ("80–90%", 0.80, 0.90), ("90–95%", 0.90, 0.95),
           ("95–98%", 0.95, 0.98), ("WP >98%", 0.98, 1.01)]


def agg(rows):
    n = len(rows)
    if not n:
        return {"n": 0}
    passes = [r for r in rows if r["play_type"] == "pass"]
    return {"n": n, "share": None,
            "epa_per": round(statistics.mean(r["epa"] for r in rows), 3),
            "pass_rate": round(len(passes) / n, 4),
            "yards_per": round(statistics.mean(r["yards"] for r in rows), 2),
            "td_rate": round(statistics.mean(r["td"] for r in rows), 4),
            "int_rate_pass": round(statistics.mean(r["interception"] for r in passes), 4) if passes else None,
            "success_rate": round(statistics.mean(r["success"] for r in rows), 4)}


def main():
    rows = []; dates = []
    for year in range(2021, 2027):
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["play_type"] not in ("pass", "run"):
                    continue
                if r["qb_spike"] == "1" or r["qb_kneel"] == "1":
                    continue
                try:
                    epa, wp = float(r["epa"]), float(r["wp"])
                    yards = float(r["yards_gained"] or 0)
                    qtr = int(r["qtr"])
                except (ValueError, TypeError):
                    continue
                rows.append({"season": year, "epa": epa, "wp": wp,
                             "play_type": r["play_type"], "yards": yards,
                             "qtr": qtr, "team": r["posteam"],
                             "td": 1 if r["touchdown"] == "1" else 0,
                             "interception": 1 if r["interception"] == "1" else 0,
                             "success": 1 if r["success"] == "1" else 0,
                             "passer": r["passer_player_name"],
                             "passer_id": r["passer_player_id"],
                             "complete": 1 if r["complete_pass"] == "1" else 0,
                             "dropback": r["qb_dropback"] == "1"})
                dates.append(r["game_date"])
    by_wp = []
    for lab, lo, hi in BUCKETS:
        sub = [r for r in rows if lo <= r["wp"] < hi]
        a = agg(sub); a["group"] = lab
        a["share"] = round(len(sub) / len(rows), 4)
        by_wp.append(a)
    neutral = [r for r in rows if 0.20 <= r["wp"] < 0.80]
    losing = [r for r in rows if r["wp"] <= 0.05]
    winning = [r for r in rows if r["wp"] >= 0.95]
    garbage = losing + winning
    garbage_q4 = [r for r in garbage if r["qtr"] == 4]
    total_yards = sum(r["yards"] for r in rows)
    summary = {
        "neutral": {**agg(neutral), "group": "Neutral 20–80%"},
        "losing_big": {**agg(losing), "group": "Perdiendo feo WP≤5%"},
        "winning_big": {**agg(winning), "group": "Ganando feo WP≥95%"},
        "garbage_share_plays": round(len(garbage) / len(rows), 4),
        "garbage_share_yards": round(sum(r["yards"] for r in garbage) / total_yards, 4),
        "garbage_q4_share_plays": round(len(garbage_q4) / len(rows), 4),
        "losing_q4": {**agg([r for r in losing if r["qtr"] == 4]), "group": "Perdiendo feo, Q4"},
    }
    # QB padding
    def qb_agg(sub):
        att = [r for r in sub if r["play_type"] == "pass"]
        return {"dropbacks": len(sub),
                "epa_per": round(statistics.mean(r["epa"] for r in sub), 3) if sub else None,
                "comp_pct": round(statistics.mean(r["complete"] for r in att), 4) if att else None,
                "yards_per_att": round(statistics.mean(r["yards"] for r in att), 2) if att else None,
                "td_rate": round(statistics.mean(r["td"] for r in sub), 4) if sub else None}
    db = [r for r in rows if r["dropback"] and r["passer_id"]]
    qb_context = {"neutral": qb_agg([r for r in db if 0.20 <= r["wp"] < 0.80]),
                  "losing_big": qb_agg([r for r in db if r["wp"] <= 0.05]),
                  "winning_big": qb_agg([r for r in db if r["wp"] >= 0.95])}
    qbs = defaultdict(list)
    for r in db:
        qbs[(r["passer_id"], r["passer"])].append(r)
    table = []
    for (pid, name), rs in qbs.items():
        if len(rs) < 300:
            continue
        att = [r for r in rs if r["play_type"] == "pass"]
        garb_att = [r for r in att if r["wp"] <= 0.05 or r["wp"] >= 0.95]
        yards = sum(r["yards"] for r in att)
        table.append({"qb": name, "dropbacks": len(rs),
                      "epa_per": round(statistics.mean(r["epa"] for r in rs), 3),
                      "garbage_att_share": round(len(garb_att) / len(att), 4) if att else None,
                      "garbage_yards_share": round(sum(r["yards"] for r in garb_att) / yards, 4) if yards else None,
                      "epa_neutral": qb_agg([r for r in rs if 0.20 <= r["wp"] < 0.80])["epa_per"],
                      "epa_losing_big": qb_agg([r for r in rs if r["wp"] <= 0.05])["epa_per"]
                      if len([r for r in rs if r["wp"] <= 0.05]) >= 30 else None,
                      "losing_big_db": len([r for r in rs if r["wp"] <= 0.05])})
    table.sort(key=lambda t: -(t["garbage_yards_share"] or 0))
    meta = {"plays": len(rows), "seasons": "2021-2026 (2026 en curso, semanas 1-14)",
            "date_range": [min(dates), max(dates)],
            "source": "nflverse pbp (CC-BY 4.0); EPA/WP de nflfastR",
            "limit_label": "WP es modelo de nflfastR; preventivas/suplentes no observados; selección: perder feo correlaciona con ser peor equipo."}
    out = {"meta": meta, "by_wp": by_wp, "summary": summary,
           "qb_context": qb_context, "qbs": table}
    dest = REPO / "docs" / "data" / "nfl_garbage_time.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(by_wp); print(summary); print(qb_context)
    print("qb top garbage yards", table[:8]); print("bottom", table[-5:])


if __name__ == "__main__":
    main()
