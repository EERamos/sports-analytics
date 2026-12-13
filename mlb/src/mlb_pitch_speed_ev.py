#!/usr/bin/env python3
"""
Exit velocity por velocidad del lanzamiento — MLB 2026 (Statcast BIP).

Verificación de campos: la caché BIP trae release_speed (mph del
lanzamiento que se puso en juego), launch_speed (EV), launch_angle,
estimated_woba_using_speedangle, pitch_name, balls/strikes, batter.
NO trae la secuencia: solo el lanzamiento de contacto (pitch_number
existe, pero no el tipo/ubicación del lanzamiento anterior), así que
tunneling/secuencia es imposible con esta caché y no se afirma nada
de eso. El contacto en 0-0 ya es subconjunto de la pieza 55
(tipo-conteo); aquí se corta por velocidad.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt con bb_type y release_speed/EV (como 67/71).
- Bandas de velocidad: <80/80-85/85-90/90-93/93-95/95-97/97-99/99+
  mph: EV medio y p90, hard-hit (EV>=95), xwOBA, HR%, ángulo medio y
  cuota de rectas (composición: las bandas lentas son rompientes).
- Dentro de familia para controlar composición: recta (4-Seam,
  Sinker, Cutter) por bandas 90+; rompiente (Slider, Sweeper, Curve,
  Knuckle Curve, Slurve); cambio/splitter (Changeup, Split-Finger,
  Forkball). EV/xwOBA por banda dentro de cada familia.
- Bateador (300+ BIP): pendiente OLS EV ~ velocidad del lanzamiento
  (mph de EV por mph de pitch), EV contra 97+ menos EV contra <90,
  correlación intra-bateador; persistencia split-half de la pendiente
  (BIP alternos). ¿Quién usa la velocidad rival y quién la sufre?
- Primer lanzamiento (conteo 0-0, contacto): por banda de velocidad,
  EV/xwOBA/HR y cuota del BIP total. Condicional a contacto: no mide
  la decisión de swing ni el tomado (sin tomados en la caché).
Límites: condicional a contacto (sin whiffs/tomados: contra 99+ solo
llega al BIP quien hizo contacto), solo 2026, sin secuencia/tunneling.
Uso: python3 mlb/src/mlb_pitch_speed_ev.py
Salida: docs/data/mlb_pitch_speed.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
BANDS = [(0, 80, "<80"), (80, 85, "80–85"), (85, 90, "85–90"),
         (90, 93, "90–93"), (93, 95, "93–95"), (95, 97, "95–97"),
         (97, 99, "97–99"), (99, 999, "99+")]
FAMILY = {"4-Seam Fastball": "Recta", "Sinker": "Recta", "Cutter": "Recta",
          "Slider": "Rompiente", "Sweeper": "Rompiente", "Curveball": "Rompiente",
          "Knuckle Curve": "Rompiente", "Slurve": "Rompiente",
          "Changeup": "Cambio/splitter", "Split-Finger": "Cambio/splitter",
          "Forkball": "Cambio/splitter"}


def band(v):
    for lo, hi, label in BANDS:
        if lo <= v < hi:
            return label
    return BANDS[-1][2]


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) if den else None


def slope(pairs):
    if len(pairs) < 30:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in pairs) / den if den else None


def profile(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    evs = sorted(r["ev"] for r in sel)
    xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n": n, "share": None,
            "ev_mean": round(statistics.mean(evs), 1),
            "ev_p90": round(evs[min(n - 1, int(0.9 * n))], 1),
            "hard_hit_pct": round(sum(e >= 95 for e in evs) / n, 4),
            "xwoba": round(statistics.mean(xw), 3) if xw else None,
            "hr_pct": round(sum(r["hr"] for r in sel) / n, 4),
            "hit_pct": round(sum(r["hit"] for r in sel) / n, 4),
            "la_mean": round(statistics.mean(r["la"] for r in sel if r["la"] is not None), 1),
            "speed_mean": round(statistics.mean(r["speed"] for r in sel), 1),
            "fastball_share": round(sum(r["family"] == "Recta" for r in sel) / n, 4)}


def main():
    rows = []
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"] == "sac_bunt" or not r["bb_type"]:
                    continue
                def num(k):
                    try:
                        return float(r[k])
                    except (TypeError, ValueError):
                        return None
                speed, ev = num("release_speed"), num("launch_speed")
                if speed is None or ev is None:
                    continue
                rows.append({"batter": r["batter"], "batter_name": r["player_name"],
                             "speed": speed, "ev": ev, "la": num("launch_angle"),
                             "xwoba": num("estimated_woba_using_speedangle"),
                             "hr": r["events"] == "home_run",
                             "hit": r["events"] in ("single", "double", "triple", "home_run"),
                             "pitch_name": r["pitch_name"] or "?",
                             "family": FAMILY.get(r["pitch_name"], "Otro"),
                             "balls": r["balls"], "strikes": r["strikes"],
                             "date": r["game_date"]})
    rows.sort(key=lambda r: r["date"])
    total = len(rows)

    def band_rows(sel_all):
        out = []
        for _, _, label in BANDS:
            sel = [r for r in sel_all if band(r["speed"]) == label]
            if len(sel) >= 100:
                r = {"group": label, **profile(sel)}
                r["share"] = round(len(sel) / len(sel_all), 4)
                out.append(r)
        return out

    by_band = band_rows(rows)
    by_family = []
    for fam in ("Recta", "Rompiente", "Cambio/splitter"):
        sel = [r for r in rows if r["family"] == fam]
        for row in band_rows(sel):
            by_family.append({"group": f"{fam} · {row['group']}",
                              "family": fam, "band": row["group"], **row})
    first = [r for r in rows if r["balls"] == "0" and r["strikes"] == "0"]
    first_by_band = band_rows(first)
    # bateadores: pendiente EV~velocidad
    def flip(name):
        last, sep, firstn = name.partition(", ")
        return f"{firstn} {last}".strip() if sep else name
    by_b = defaultdict(list)
    for r in rows:
        by_b[r["batter"]].append(r)
    batters = []
    halves = []
    for pid, sel in by_b.items():
        if len(sel) < 300:
            continue
        pairs = [(r["speed"], r["ev"]) for r in sel]
        s = slope(pairs)
        fast = [r["ev"] for r in sel if r["speed"] >= 97]
        slow = [r["ev"] for r in sel if r["speed"] < 90]
        a, b = slope(pairs[0::2]), slope(pairs[1::2])
        if a is not None and b is not None:
            halves.append((a, b))
        batters.append({"player": flip(sel[0]["batter_name"]), "n": len(sel),
                        "slope": round(s, 3) if s is not None else None,
                        "corr_speed_ev": corr(pairs),
                        "ev_mean": round(statistics.mean(r["ev"] for r in sel), 1),
                        "ev_vs_97plus": round(statistics.mean(fast), 1) if len(fast) >= 20 else None,
                        "n_97plus": len(fast),
                        "ev_vs_slow": round(statistics.mean(slow), 1) if len(slow) >= 20 else None,
                        "diff_fast_slow": round(statistics.mean(fast) - statistics.mean(slow), 1)
                        if len(fast) >= 20 and len(slow) >= 20 else None})
    batters.sort(key=lambda r: -(r["slope"] if r["slope"] is not None else -9))
    overall_slope = slope([(r["speed"], r["ev"]) for r in rows])
    out = {"meta": {"source": "Baseball Savant / Statcast, caché BIP 2026",
                    "bip": total, "first_pitch_bip": len(first),
                    "first_pitch_share": round(len(first) / total, 4),
                    "overall_slope_ev_per_mph": round(overall_slope, 3),
                    "overall_corr_speed_ev": corr([(r["speed"], r["ev"]) for r in rows]),
                    "batters_300": len(batters),
                    "slope_split_half": {"r": corr(halves), "batters": len(halves)},
                    "limit_label": "Condicional a contacto, solo 2026: sin whiffs ni tomados, contra 99+ solo llega al BIP quien hizo contacto. La caché trae solo el lanzamiento de contacto: sin secuencia ni tunneling. 0-0 es subconjunto de la pieza 55, aquí por velocidad.",
                    "method": "Bandas release_speed con EV/p90/hard-hit/xwOBA y cuota de rectas; dentro de familia; pendiente OLS EV~velocidad por bateador 300+ BIP y split-half; 0-0 por banda."},
           "by_band": by_band, "by_family_band": by_family,
           "first_pitch_by_band": first_by_band, "batters": batters}
    dest = REPO / "docs/data/mlb_pitch_speed.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bip", total, "first", len(first), out["meta"]["first_pitch_share"],
          "slope", out["meta"]["overall_slope_ev_per_mph"],
          "corr", out["meta"]["overall_corr_speed_ev"],
          "split-half slope", out["meta"]["slope_split_half"])
    print(by_band); print(by_family); print("first", first_by_band)
    print("batters slope top", batters[:8]); print("bottom", batters[-8:])
    print("->", dest)


if __name__ == "__main__":
    main()
