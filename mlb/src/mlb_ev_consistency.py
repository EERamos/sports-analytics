#!/usr/bin/env python3
"""
Consistencia de exit velocity (MLB 2026, Statcast BIP).

Verificación de campos: la caché BIP trae launch_speed (EV),
launch_angle, estimated_woba_using_speedangle (xwOBA), batter y
player_name por bola en juego. Caché SOLO 2026 y SOLO contacto:
envejecimiento imposible (una temporada) y todo condicional a
contacto — rotulado. Se pivota a forma de la distribución de EV.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt, EV registrada. Distribución de liga:
  percentiles, media, sd, asimetría.
- Por bateador (≥150 BIP): media, sd, IQR, p90, brecha p90−media,
  máx, hard-hit% (≥95), xwOBA. ¿La cola (p90) o el centro (media)
  describe mejor el talento?
- Persistencia split-half dentro de 2026: BIP alternos cronológicos
  por bateador (≥200 BIP, 100/mitad): correlación entre mitades de
  media, p90, sd, brecha p90−media y hard-hit%.
- Valor predictivo cruzado: métrica de la mitad impar contra xwOBA
  de la mitad par (y viceversa, promediado): qué proxy anticipa
  producción futura dentro de la misma temporada.
Límites: condicional a contacto (sin ponches: un bateador que nunca
toca no aparece); una temporada; xwOBA de Savant.

Uso: python3 mlb/src/mlb_ev_consistency.py
Salida: docs/data/mlb_ev_consistency.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x, y in pairs)/den, 3) if den else None


def pctile(sorted_vals, q):
    if not sorted_vals:
        return None
    i = q * (len(sorted_vals) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (i - lo)


def profile(rows):
    evs = sorted(r["ev"] for r in rows)
    xw = [r["xwoba"] for r in rows if r["xwoba"] is not None]
    mean = statistics.mean(evs)
    return {"n": len(rows), "mean_ev": round(mean, 2),
            "sd_ev": round(statistics.pstdev(evs), 2),
            "iqr_ev": round(pctile(evs, 0.75) - pctile(evs, 0.25), 2),
            "p50_ev": round(pctile(evs, 0.50), 1),
            "p90_ev": round(pctile(evs, 0.90), 2),
            "p90_minus_mean": round(pctile(evs, 0.90) - mean, 2),
            "max_ev": round(evs[-1], 1),
            "hard_hit_rate": round(statistics.mean(e >= 95 for e in evs), 4),
            "xwoba": round(statistics.mean(xw), 3) if xw else None}


def main():
    rows = []; dates = []
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"] == "sac_bunt":
                    continue
                try:
                    ev = float(r["launch_speed"])
                except (ValueError, TypeError):
                    continue
                try:
                    xw = float(r["estimated_woba_using_speedangle"])
                except (ValueError, TypeError):
                    xw = None
                rows.append({"batter": r["batter"], "name": r["player_name"],
                             "ev": ev, "xwoba": xw, "date": r["game_date"]})
                dates.append(r["game_date"])
    rows.sort(key=lambda r: r["date"])
    league_evs = sorted(r["ev"] for r in rows)
    mean = statistics.mean(league_evs); sd = statistics.pstdev(league_evs)
    skew = statistics.mean(((e - mean) / sd) ** 3 for e in league_evs)
    league = {"bip": len(rows), "mean_ev": round(mean, 2),
              "sd_ev": round(sd, 2), "skew": round(skew, 3),
              "percentiles": {f"p{int(q*100)}": round(pctile(league_evs, q), 1)
                              for q in (0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99)}}
    by_batter = defaultdict(list)
    names = {}
    for r in rows:
        by_batter[r["batter"]].append(r); names[r["batter"]] = r["name"]
    table = []
    for bid, rs in by_batter.items():
        if len(rs) < 150:
            continue
        table.append({"player": names[bid], **profile(rs)})
    table.sort(key=lambda t: -t["p90_ev"])
    # split-half alterno
    metrics = ("mean_ev", "p90_ev", "sd_ev", "iqr_ev",
               "p90_minus_mean", "hard_hit_rate", "max_ev")
    halves = []
    for bid, rs in by_batter.items():
        if len(rs) < 200:
            continue
        odd = profile(rs[0::2]); even = profile(rs[1::2])
        halves.append((odd, even))
    persistence = {m: {"batters": len(halves),
                       "r": corr([(o[m], e[m]) for o, e in halves])}
                   for m in metrics}
    predictive = {}
    for m in metrics:
        r1 = corr([(o[m], e["xwoba"]) for o, e in halves])
        r2 = corr([(e[m], o["xwoba"]) for o, e in halves])
        predictive[m] = {"r_half_to_other_xwoba": round((r1 + r2) / 2, 3)
                         if r1 is not None and r2 is not None else None}
    # brecha p90-media vs media: ¿consistencia o techo?
    gap_corr = corr([(t["mean_ev"], t["p90_minus_mean"]) for t in table])
    sd_corr = corr([(t["mean_ev"], t["sd_ev"]) for t in table])
    meta = {"bip": len(rows), "date_range": [min(dates), max(dates)],
            "batters_ge150": len(table), "batters_ge200": len(halves),
            "gap_vs_mean_r": gap_corr, "sd_vs_mean_r": sd_corr,
            "source": "Baseball Savant / Statcast (MLB), caché BIP 2026",
            "limit_label": "Condicional a contacto y solo 2026: sin ponches/bases, envejecimiento no calculable con una temporada; split-half dentro de 2026."}
    out = {"meta": meta, "league": league, "persistence": persistence,
           "predictive": predictive, "batters": table}
    dest = REPO / "docs" / "data" / "mlb_ev_consistency.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(league); print("persist", persistence)
    print("predict", predictive); print("top p90", table[:8])
    print("widest gap", sorted(table, key=lambda t: -t["p90_minus_mean"])[:5])
    print("narrowest gap", sorted(table, key=lambda t: t["p90_minus_mean"])[:5])


if __name__ == "__main__":
    main()
