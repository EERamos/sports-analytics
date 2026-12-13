#!/usr/bin/env python3
"""
Persistencia del sweet spot: ¿rasgo del bateador o racha? — MLB 2026.

Datos: Baseball Savant / Statcast, caché BIP 2026 (solo contacto).

Verificación de campos: launch_angle/launch_speed/events/batter/
pitcher/game_date en caché BIP; sweet spot 8-32° ya es la pieza 35
(split-half temporal r=0.265). Aquí la pregunta es la persistencia a
fondo: cuánto de la cuota de un periodo predice el siguiente, contra
EV/xwOBA/barrel, y si el lanzador induce sweet spot de forma estable.
NO hay ponches/tomados: todo condicional a bola en juego, y una sola
temporada: persistencia dentro de 2026, no entre años.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt, con ángulo y EV. Sweet = 8-32°.
- Mitades temporales por fecha mediana: bateadores 100+ BIP por mitad,
  correlación y pendiente (regresión mitad2 ~ mitad1) de cuota sweet,
  EV medio, xwOBA, barrel% y ángulo medio. Quintiles mitad1 -> mitad2
  (regresión a la media).
- Split alterno (BIP pares/impares del bateador en orden de fecha):
  mismo cálculo; la brecha alterno-temporal separa rasgo de forma.
- Mes a mes: pares bateador-mes consecutivos (40+ BIP en cada mes,
  abr-sep): correlación de cuota sweet y xwOBA.
- Lanzadores 150+ BIP por mitad: sweet permitido, persistencia.
  Nombres desde pitch_arsenal_2026.csv (como piezas 23/67/71).
- Bateador 250+ BIP: cuota mitad1/mitad2 y proyección encogida de
  mitad2 desde mitad1 con la pendiente estimada.
Límites: condicional a contacto; una temporada (sin persistencia
entre años); xwOBA Statcast; nombres de lanzador por arsenal.
Uso: python3 mlb/src/mlb_sweet_spot_persistence.py
Salida: docs/data/mlb_sweet_persistence.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
SWEET = (8.0, 32.0)


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def corr_slope(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None, None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in pairs)
    r = sxy / math.sqrt(sxx * syy) if sxx and syy else None
    slope = sxy / sxx if sxx else None
    return (round(r, 3) if r is not None else None,
            round(slope, 3) if slope is not None else None)


def profile(sel):
    n = len(sel)
    xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"bip": n,
            "sweet_share": round(sum(r["sweet"] for r in sel) / n, 4),
            "ev_mean": round(statistics.mean(r["ev"] for r in sel), 2),
            "angle_mean": round(statistics.mean(r["angle"] for r in sel), 2),
            "xwoba": round(statistics.mean(xw), 3) if xw else None,
            "barrel_rate": round(sum(r["lsa"] == "6" for r in sel) / n, 4)}


def persistence(rows_by_key, key_a, key_b, min_n):
    """rows_by_key: dict id -> {key_a: [rows], key_b: [rows]}"""
    profs = []
    for pid, d in rows_by_key.items():
        a, b = d.get(key_a, []), d.get(key_b, [])
        if len(a) >= min_n and len(b) >= min_n:
            profs.append((pid, profile(a), profile(b)))
    metrics = {}
    for metric in ("sweet_share", "ev_mean", "xwoba", "barrel_rate",
                   "angle_mean"):
        r, slope = corr_slope([(a[metric], b[metric]) for _, a, b in profs])
        metrics[metric] = {"r": r, "slope": slope}
    return profs, metrics


def main():
    rows = []
    for path in sorted(glob.glob(str(CACHE / "statcast_2026-*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["events"] == "sac_bunt":
                    continue
                angle, ev = fnum(r["launch_angle"]), fnum(r["launch_speed"])
                if angle is None or ev is None:
                    continue
                rows.append({
                    "date": r["game_date"], "angle": angle, "ev": ev,
                    "sweet": SWEET[0] <= angle <= SWEET[1],
                    "xwoba": fnum(r["estimated_woba_using_speedangle"]),
                    "lsa": r["launch_speed_angle"],
                    "batter": r["player_name"], "batter_id": r["batter"],
                    "pitcher": r["pitcher"]})
    rows.sort(key=lambda r: r["date"])
    total = len(rows)
    median_date = rows[total // 2]["date"]
    for r in rows:
        r["half"] = 1 if r["date"] <= median_date else 2
        r["month"] = r["date"][:7]
    # bateadores: mitades temporales y split alterno
    by_batter = defaultdict(lambda: {1: [], 2: [], "even": [], "odd": []})
    counters = defaultdict(int)
    for r in rows:
        by_batter[r["batter"]][r["half"]].append(r)
        by_batter[r["batter"]]["even" if counters[r["batter"]] % 2 == 0
                                else "odd"].append(r)
        counters[r["batter"]] += 1
    profs_t, metrics_t = persistence(by_batter, 1, 2, 100)
    # alterno sobre los MISMOS bateadores que el temporal (comparable)
    eligible = {name for name, _, _ in profs_t}
    profs_a, metrics_a = persistence(
        {k: v for k, v in by_batter.items() if k in eligible},
        "even", "odd", 100)
    # quintiles mitad1 -> mitad2 (cuota sweet)
    ordered = sorted(profs_t, key=lambda x: x[1]["sweet_share"])
    quintiles = []
    for i in range(5):
        chunk = ordered[i * len(ordered) // 5:(i + 1) * len(ordered) // 5]
        quintiles.append({
            "group": f"Q{i + 1} sweet mitad 1", "n": len(chunk),
            "sweet_h1": round(statistics.mean(a["sweet_share"]
                                              for _, a, _ in chunk), 4),
            "sweet_h2": round(statistics.mean(b["sweet_share"]
                                              for _, _, b in chunk), 4),
            "xwoba_h2": round(statistics.mean(b["xwoba"]
                                              for _, _, b in chunk), 3)})
    # mes a mes bateador
    by_bm = defaultdict(list)
    for r in rows:
        by_bm[(r["batter"], r["month"])].append(r)
    months = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08",
              "2026-09"]
    month_pairs = []
    for (batter, month), sel in by_bm.items():
        i = months.index(month) if month in months else -1
        if i < 0 or i + 1 >= len(months):
            continue
        nxt = by_bm.get((batter, months[i + 1]), [])
        if len(sel) >= 40 and len(nxt) >= 40:
            month_pairs.append((profile(sel), profile(nxt)))
    month_metrics = {}
    for metric in ("sweet_share", "xwoba", "ev_mean"):
        r, slope = corr_slope([(a[metric], b[metric])
                               for a, b in month_pairs])
        month_metrics[metric] = {"r": r, "slope": slope}
    # lanzadores
    names = {}
    arsenal = CACHE / "pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last, _, first = (r.get("last_name, first_name") or "").partition(", ")
                names[r["player_id"]] = (f"{first} {last}".strip(),
                                         r.get("team_name_alt", "?"))
    by_pitcher = defaultdict(lambda: {1: [], 2: []})
    for r in rows:
        by_pitcher[r["pitcher"]][r["half"]].append(r)
    profs_p, metrics_p = persistence(by_pitcher, 1, 2, 150)
    pitchers = []
    for pid, a, b in profs_p:
        name, team = names.get(pid, (f"id {pid}", "?"))
        pitchers.append({"pitcher": name, "team": team,
                         "bip_h1": a["bip"], "bip_h2": b["bip"],
                         "sweet_allowed_h1": a["sweet_share"],
                         "sweet_allowed_h2": b["sweet_share"],
                         "xwoba_allowed_h2": b["xwoba"]})
    pitchers.sort(key=lambda r: r["sweet_allowed_h2"])
    # bateadores tabla con proyección encogida
    slope = metrics_t["sweet_share"]["slope"] or 0
    league_h1 = statistics.mean(a["sweet_share"] for _, a, _ in profs_t)
    league_h2 = statistics.mean(b["sweet_share"] for _, _, b in profs_t)
    batters = []
    for name, a, b in profs_t:
        if a["bip"] + b["bip"] < 250:
            continue
        proj = league_h2 + slope * (a["sweet_share"] - league_h1)
        batters.append({"batter": name, "bip": a["bip"] + b["bip"],
                        "sweet_h1": a["sweet_share"],
                        "sweet_h2": b["sweet_share"],
                        "sweet_proj_h2": round(proj, 4),
                        "ev_h2": b["ev_mean"], "xwoba_h2": b["xwoba"]})
    batters.sort(key=lambda r: -r["sweet_h2"])
    league = profile(rows)
    out = {"meta": {"source": "Baseball Savant / Statcast 2026, caché BIP",
                    "bip": total, "median_date": median_date,
                    "first_date": rows[0]["date"], "last_date": rows[-1]["date"],
                    "sweet_share_league": league["sweet_share"],
                    "piece35_split_half_r": 0.265,
                    "limit_label": "Condicional a contacto (sin ponches/tomados); una temporada: persistencia dentro de 2026, no entre años; sweet spot 8-32° pieza 35; xwOBA Statcast.",
                    "method": "Mitades temporales vs split alterno (100+ BIP/mitad), quintiles regresión a la media, pares mes a mes 40+, lanzadores 150+/mitad."},
           "temporal": {"batters": len(profs_t), "metrics": metrics_t},
           "alternating": {"batters": len(profs_a), "metrics": metrics_a},
           "quintiles": quintiles,
           "monthly": {"pairs": len(month_pairs), "metrics": month_metrics},
           "pitchers_persistence": {"pitchers": len(profs_p),
                                    "metrics": metrics_p},
           "pitchers": pitchers, "batters": batters}
    dest = REPO / "docs/data/mlb_sweet_persistence.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("bip", total, "median", median_date, "league sweet",
          league["sweet_share"])
    print("temporal", len(profs_t), metrics_t)
    print("alternating", len(profs_a), metrics_a)
    print("quintiles", quintiles)
    print("monthly", len(month_pairs), month_metrics)
    print("pitchers", len(profs_p), metrics_p)
    print("pitchers low sweet h2", pitchers[:5], "high", pitchers[-5:])
    print("batters top h2", batters[:6], "bottom", batters[-4:])
    print("->", dest)


if __name__ == "__main__":
    main()
