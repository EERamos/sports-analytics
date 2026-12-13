#!/usr/bin/env python3
"""
Ángulo de salida y sweet spot (MLB 2026, caché Statcast pieza 5).

Datos: Baseball Savant / Statcast (MLB), caché BIP en mlb/cache/
(bolas en juego con launch_angle y launch_speed; sac bunts fuera).

Método (propio, declarado)
--------------------------
- Sweet spot clásico = ángulo 8-32 grados (definición pública de
  Statcast). Aquí se valida contra los datos: curva de xwOBA
  (estimated_woba_using_speedangle) por banda de 2 grados y por
  banda de exit velocity, para ver dónde está el óptimo real de
  2026 y si depende de la fuerza del contacto.
- Resultados por banda: AVG/SLG reales (events), HR%, xwOBA medio,
  cuota de barrels según launch_speed_angle==6 (categoría Statcast).
- Óptimo por EV: banda de ángulo con mayor xwOBA dentro de cada
  tramo de EV (mínimo 200 BIP por celda para declarar óptimo).
- Bateadores (mín. 250 BIP): cuota sweet spot, ángulo medio/mediano,
  xwOBA; persistencia split-half (mitades por fecha) de la cuota.
  Nombres: player_name de la caché es el bateador en filas BIP.
- Tipos de bateo (bb_type) y ángulo: ground_ball/line_drive/fly_ball/
  popup con su xwOBA, como chequeo de cordura de las bandas.

Límites: condicional a bola en juego (sin ponches/bases: la caché no
los trae, ver pieza 31); xwOBA es modelo de Statcast, no propio;
una temporada; el óptimo por banda es descriptivo (quien batea a
28 grados con 110 mph no es comparable a quien llega a 28 con 85).

Uso: python3 mlb/src/mlb_launch_angle_sweet_spot.py
Salida: docs/data/mlb_launch_angle.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
HITS = {"single": 1, "double": 2, "triple": 3, "home_run": 4}
SWEET = (8.0, 32.0)


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summarize(rows):
    n = len(rows)
    if not n:
        return {"bip": 0}
    hits = sum(1 for r in rows if r["events"] in HITS)
    bases = sum(HITS.get(r["events"], 0) for r in rows)
    xw = [r["xwoba"] for r in rows if r["xwoba"] is not None]
    return {
        "bip": n, "share": None,
        "avg": round(hits / n, 3), "slg": round(bases / n, 3),
        "hr_rate": round(sum(1 for r in rows if r["events"] == "home_run") / n, 4),
        "xwoba": round(statistics.mean(xw), 3) if xw else None,
        "barrel_rate": round(sum(1 for r in rows if r["lsa"] == "6") / n, 4),
        "mean_ev": round(statistics.mean(r["ev"] for r in rows), 1),
        "mean_angle": round(statistics.mean(r["angle"] for r in rows), 1),
    }


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def main():
    rows = []; dates = []
    for p in sorted(CACHE.glob("statcast_2026-*.csv.gz")):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["events"] == "sac_bunt":
                    continue
                angle, ev = fnum(r["launch_angle"]), fnum(r["launch_speed"])
                if angle is None or ev is None:
                    continue
                rows.append({
                    "date": r["game_date"], "angle": angle, "ev": ev,
                    "events": r["events"], "bb_type": r["bb_type"],
                    "xwoba": fnum(r["estimated_woba_using_speedangle"]),
                    "lsa": r["launch_speed_angle"], "batter": r["player_name"],
                    "pitch": r["pitch_name"], "stand": r["stand"],
                })
                dates.append(r["game_date"])
    n = len(rows)
    for r in rows:
        r["sweet"] = SWEET[0] <= r["angle"] <= SWEET[1]

    # Bandas de 2 grados de -20 a 60 (colas agrupadas)
    bands = []
    edges = [(-999, -20, "<-20")] + [(a, a + 2, f"{a} a {a+2}") for a in range(-20, 60, 2)] + [(60, 999, "60+")]
    for lo, hi, lab in edges:
        sel = [r for r in rows if lo <= r["angle"] < hi] if lo > -999 else [r for r in rows if r["angle"] < hi]
        if hi == 999:
            sel = [r for r in rows if r["angle"] >= lo]
        s = summarize(sel); s["share"] = round(len(sel) / n, 4); s["band"] = lab
        s["lo"] = None if lo == -999 else lo
        bands.append(s)
    # Bandas anchas editoriales
    wide_defs = [(-999, 0, "<0 (rodado)"), (0, 8, "0-8"), (8, 16, "8-16"), (16, 24, "16-24"),
                 (24, 32, "24-32"), (32, 40, "32-40"), (40, 999, "40+ (elevado)")]
    wide = []
    for lo, hi, lab in wide_defs:
        sel = [r for r in rows if (lo <= r["angle"] < hi) or (lo == -999 and r["angle"] < hi)
               or (hi == 999 and r["angle"] >= lo)]
        s = summarize(sel); s["share"] = round(len(sel) / n, 4); s["band"] = lab
        wide.append(s)
    sweet = [r for r in rows if r["sweet"]]
    non_sweet = [r for r in rows if not r["sweet"]]

    # Óptimo de ángulo por tramo de EV (bandas 4 grados, mín 200)
    ev_bands = [(0, 85, "<85"), (85, 90, "85-90"), (90, 95, "90-95"),
                (95, 100, "95-100"), (100, 105, "100-105"), (105, 999, "105+")]
    angle4 = [(a, a + 4, f"{a} a {a+4}") for a in range(-12, 52, 4)]
    grid = []; optima = []
    for elo, ehi, elab in ev_bands:
        cells = []
        for alo, ahi, alab in angle4:
            sel = [r for r in rows if elo <= r["ev"] < ehi and alo <= r["angle"] < ahi]
            s = summarize(sel)
            cells.append({"ev_band": elab, "angle_band": alab, "angle_lo": alo,
                          "bip": s["bip"], "xwoba": s.get("xwoba"), "hr_rate": s.get("hr_rate")})
        grid.extend(cells)
        eligible = [c for c in cells if c["bip"] >= 200 and c["xwoba"] is not None]
        best = max(eligible, key=lambda c: c["xwoba"]) if eligible else None
        ev_rows = [r for r in rows if elo <= r["ev"] < ehi]
        optima.append({"ev_band": elab, "bip": len(ev_rows),
                       "sweet_share": round(sum(r["sweet"] for r in ev_rows) / len(ev_rows), 4) if ev_rows else None,
                       "best_angle_band": best["angle_band"] if best else None,
                       "best_xwoba": best["xwoba"] if best else None,
                       "best_bip": best["bip"] if best else None})

    # Bateadores mín 250 BIP + persistencia split-half por fecha
    median_date = sorted(dates)[len(dates) // 2]
    bat = defaultdict(list); halves = defaultdict(lambda: [0, 0, 0, 0])  # n1,sweet1,n2,sweet2
    for r in rows:
        bat[r["batter"]].append(r)
        h = halves[r["batter"]]
        if r["date"] <= median_date:
            h[0] += 1; h[1] += r["sweet"]
        else:
            h[2] += 1; h[3] += r["sweet"]
    batters = []
    for name, sel in bat.items():
        if len(sel) < 250:
            continue
        s = summarize(sel)
        batters.append({"batter": name, "bip": len(sel),
                        "sweet_share": round(sum(r["sweet"] for r in sel) / len(sel), 4),
                        "mean_angle": s["mean_angle"],
                        "median_angle": round(statistics.median(r["angle"] for r in sel), 1),
                        "mean_ev": s["mean_ev"], "xwoba": s["xwoba"],
                        "hr_rate": s["hr_rate"], "barrel_rate": s["barrel_rate"]})
    batters.sort(key=lambda r: -r["sweet_share"])
    xs, ys = [], []
    for name, (n1, s1, n2, s2) in halves.items():
        if n1 >= 100 and n2 >= 100:
            xs.append(s1 / n1); ys.append(s2 / n2)

    bb = []
    for t in ("ground_ball", "line_drive", "fly_ball", "popup"):
        sel = [r for r in rows if r["bb_type"] == t]
        s = summarize(sel); s["share"] = round(len(sel) / n, 4); s["bb_type"] = t
        bb.append(s)
    # Ángulo medio por tipo de lanzamiento (contacto permitido)
    pitch_agg = defaultdict(list)
    for r in rows:
        if r["pitch"]:
            pitch_agg[r["pitch"]].append(r)
    pitches = [{"pitch": k, **{kk: vv for kk, vv in summarize(v).items() if kk != "share"},
                "sweet_share": round(sum(r["sweet"] for r in v) / len(v), 4)}
               for k, v in pitch_agg.items() if len(v) >= 1000]
    pitches.sort(key=lambda r: -r["bip"])

    out = {
        "meta": {
            "piece": 35, "sport": "mlb",
            "source": "Baseball Savant / Statcast (MLB), caché BIP pieza 5",
            "bip": n, "first_date": min(dates), "last_date": max(dates),
            "sweet_spot_definition": "ángulo 8-32 grados (definición pública Statcast)",
            "sweet_share": round(len(sweet) / n, 4),
            "split_half_median_date": median_date,
            "split_half_batters": len(xs),
            "split_half_corr_sweet_share": corr(xs, ys),
            "method": "BIP con ángulo+EV (sin sac bunts); xwOBA de Statcast; barrel = launch_speed_angle 6; óptimo por EV con mín 200 BIP/celda.",
            "limits": "Condicional a bola en juego (caché sin ponches/bases); xwOBA es modelo Statcast; una temporada; descriptivo.",
        },
        "sweet_spot": {**summarize(sweet), "share": round(len(sweet) / n, 4)},
        "outside_sweet_spot": {**summarize(non_sweet), "share": round(len(non_sweet) / n, 4)},
        "angle_bands_2deg": bands,
        "angle_bands_wide": wide,
        "ev_optima": optima,
        "ev_angle_grid": grid,
        "bb_types": bb,
        "batters_min250": batters,
        "pitches_min1000": pitches,
    }
    dest = REPO / "docs" / "data" / "mlb_launch_angle.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dest}: {n} BIP, sweet {100*len(sweet)/n:.1f}%, xwOBA sweet {out['sweet_spot']['xwoba']} "
          f"vs fuera {out['outside_sweet_spot']['xwoba']}")
    for w in wide:
        print(" ", w["band"], w["bip"], w["xwoba"], w["avg"], w["slg"], w["hr_rate"])
    for o in optima:
        print(" EV", o)
    print(" split-half r", out["meta"]["split_half_corr_sweet_share"], "bateadores", len(batters))
    print(" top sweet", batters[:3])


if __name__ == "__main__":
    main()
