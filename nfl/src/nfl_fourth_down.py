#!/usr/bin/env python3
"""
NFL: modelo de decisión en 4º down (ir por él / gol de campo / despeje).

Datos: nflverse open data (play-by-play de nflfastR), temporadas
2021-2026 (2026 en curso al corte). Releases públicos `pbp` de
https://github.com/nflverse/nflverse-data — descarga directa
equivalente a nflreadpy, sin depender de esa librería.

Modelo (propio, en puntos esperados; EP de nflfastR como función de
valor del estado, no como modelo propio)
--------------------------------------------------------------------
Componentes estimados de los datos 2021-2026, temporada regular:
1. EP1(y): puntos esperados de un 1º y 10 a `y` yardas de la end zone
   rival = media del `ep` de nflfastR en jugadas de 1º y 10 en esa
   yarda, suavizada con ventana móvil de ±3 yardas.
2. P(convertir | yardas por avanzar d): regresión logística propia
   (IRLS) sobre intentos reales de ir por él en 4º down (pase/carrera),
   predictor único d. Se exporta también la tasa empírica por d.
3. P(gol de campo | distancia): logística propia sobre intentos reales,
   distancia = yardline_100 + 17 (snap + end zone).
4. Valor del despeje desde y: media empírica de -(ep de la primera
   jugada de scrimmage rival tras el despeje) por franjas de 5 yardas,
   suavizada. Si el despeje cierra la mitad/partido, valor 0 en esa
   observación (declarado: subestima despejes al final de la mitad).

Valor esperado de cada opción en (y = yardline_100, d = por avanzar):
- Ir:  p_conv * EP1(y-d) + (1-p_conv) * (-EP1(100-y))
       [ganancia exactamente d si convierte: conservador, declarado;
        no se modela touchdown directo, dominio y>=15]
- FG:  p_fg * (3 - EP1(75)) + (1-p_fg) * (-EP1(100-y-7))
       [tras anotar, el rival sale de su 25 aprox.; si falla, el rival
        toma el balón en el punto del intento, ~7 yardas tras la línea]
- Despeje: valor empírico del punto 4.

Contexto "neutral" para comparar con el comportamiento real: cuartos
1-3, o 4º con >10 min, y diferencia de marcador entre -16 y +16.
Fuera de ahí el reloj/marcador manda y el modelo EP no basta (no es un
modelo de probabilidad de victoria; se declara en la página).

Uso:
    python3 nfl/src/nfl_fourth_down.py [--refresh]

Salida:
    docs/data/nfl_fourth_down.json
Caché local (gitignored): nfl/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
RELEASE = "https://github.com/nflverse/nflverse-data/releases/download"
SEASONS = list(range(2021, 2027))


def download(season: int, refresh: bool) -> Path:
    dest = CACHE / f"play_by_play_{season}.csv.gz"
    if dest.exists() and not refresh:
        print(f"Caché: {dest.relative_to(REPO)}")
        return dest
    CACHE.mkdir(parents=True, exist_ok=True)
    url = f"{RELEASE}/pbp/play_by_play_{season}.csv.gz"
    req = urllib.request.Request(url, headers={"User-Agent": "sports-analytics/0.1"})
    print(f"Descargando {url}")
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    print(f"  {dest.stat().st_size / 1e6:.1f} MB")
    return dest


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def logistic_fit(xs: list[float], ys: list[int]) -> tuple[float, float]:
    """Regresión logística 1D por IRLS/Newton. Devuelve (intercepto, pendiente)."""
    a, b = 0.0, 0.0
    for _ in range(100):
        ga = gb = haa = hab = hbb = 0.0
        for x, y in zip(xs, ys):
            p = 1.0 / (1.0 + math.exp(-(a + b * x)))
            w = max(p * (1 - p), 1e-9)
            ga += y - p
            gb += x * (y - p)
            haa += w; hab += w * x; hbb += w * x * x
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da = (hbb * ga - hab * gb) / det
        db = (haa * gb - hab * ga) / det
        a += da; b += db
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    return a, b


def smooth(series: dict[int, float], half_window: int) -> dict[int, float]:
    keys = sorted(series)
    out = {}
    for k in keys:
        vals = [series[j] for j in keys if abs(j - k) <= half_window]
        out[k] = sum(vals) / len(vals)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    rows_by_season = {}
    for season in SEASONS:
        path = download(season, args.refresh)
        with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["season_type"] == "REG"]
        rows_by_season[season] = rows
        print(f"{season}: {len(rows)} jugadas REG")

    all_rows = [r for s in SEASONS for r in rows_by_season[s]]
    dates = [r["game_date"] for r in all_rows if r["game_date"]]
    games_2026 = len({r["game_id"] for r in rows_by_season[2026]})
    weeks_2026 = sorted({int(r["week"]) for r in rows_by_season[2026]})

    # ---- 1. EP1(y): ep medio en 1º y 10 por yardline_100 ----
    ep_sum, ep_n = defaultdict(float), defaultdict(int)
    for r in all_rows:
        if r["down"] == "1" and r["ydstogo"] == "10" and r["play_type"] in ("pass", "run"):
            y, ep = num(r["yardline_100"]), num(r["ep"])
            if y is not None and ep is not None:
                ep_sum[int(y)] += ep; ep_n[int(y)] += 1
    ep1_raw = {y: ep_sum[y] / ep_n[y] for y in ep_sum if ep_n[y] >= 30}
    ep1 = smooth(ep1_raw, 3)

    def EP1(y: float) -> float:
        y = int(round(min(99, max(1, y))))
        if y in ep1:
            return ep1[y]
        nearest = min(ep1, key=lambda k: abs(k - y))
        return ep1[nearest]

    # ---- 2. Conversión en 4º down ----
    conv_x, conv_y = [], []
    conv_emp = defaultdict(lambda: [0, 0])  # d -> [convertidas, intentos]
    for r in all_rows:
        if r["down"] == "4" and r["play_type"] in ("pass", "run"):
            d = num(r["ydstogo"])
            if d is None or d < 1 or d > 20:
                continue
            converted = 1 if (r["fourth_down_converted"] == "1"
                              or r["touchdown"] == "1") else 0
            conv_x.append(d); conv_y.append(converted)
            key = int(min(d, 10))
            conv_emp[key][0] += converted; conv_emp[key][1] += 1
    conv_a, conv_b = logistic_fit(conv_x, conv_y)

    def p_conv(d: float) -> float:
        return 1.0 / (1.0 + math.exp(-(conv_a + conv_b * d)))

    # ---- 3. Gol de campo ----
    fg_x, fg_y = [], []
    fg_emp = defaultdict(lambda: [0, 0])  # franja de distancia -> [buenos, intentos]
    for r in all_rows:
        if r["play_type"] == "field_goal" and r["field_goal_result"] in ("made", "missed", "blocked"):
            dist = num(r["kick_distance"])
            if dist is None:
                y = num(r["yardline_100"])
                dist = y + 17 if y is not None else None
            if dist is None or dist < 18 or dist > 70:
                continue
            made = 1 if r["field_goal_result"] == "made" else 0
            fg_x.append(dist); fg_y.append(made)
            band = int(dist // 5) * 5
            fg_emp[band][0] += made; fg_emp[band][1] += 1
    fg_a, fg_b = logistic_fit(fg_x, fg_y)

    def p_fg(dist: float) -> float:
        return 1.0 / (1.0 + math.exp(-(fg_a + fg_b * dist)))

    # ---- 4. Valor del despeje por yardline (franjas de 5) ----
    punt_sum, punt_n = defaultdict(float), defaultdict(int)
    for season in SEASONS:
        rows = rows_by_season[season]
        by_game = defaultdict(list)
        for r in rows:
            by_game[r["game_id"]].append(r)
        for game_rows in by_game.values():
            game_rows.sort(key=lambda r: int(r["play_id"]))
            for i, r in enumerate(game_rows):
                if r["play_type"] != "punt":
                    continue
                y = num(r["yardline_100"])
                if y is None:
                    continue
                band = int(y // 5) * 5
                value = 0.0  # cierra mitad/partido o sin jugada rival siguiente
                for nxt in game_rows[i + 1:]:
                    if nxt["play_type"] in ("pass", "run") and nxt["posteam"] \
                            and nxt["posteam"] != r["posteam"]:
                        ep = num(nxt["ep"])
                        value = -ep if ep is not None else 0.0
                        break
                    if nxt["play_type"] in ("pass", "run") and nxt["posteam"] == r["posteam"]:
                        break  # muff/recuperación: raro, valor 0 declarado
                punt_sum[band] += value; punt_n[band] += 1
    punt_raw = {b: punt_sum[b] / punt_n[b] for b in punt_sum if punt_n[b] >= 50}
    punt_smooth = smooth(punt_raw, 5)

    def punt_value(y: float) -> float:
        band = int(y // 5) * 5
        if band in punt_smooth:
            return punt_smooth[band]
        nearest = min(punt_smooth, key=lambda k: abs(k - band))
        return punt_smooth[nearest]

    # ---- valores de decisión ----
    def values(y: float, d: float) -> dict:
        go = p_conv(d) * EP1(y - d) + (1 - p_conv(d)) * (-EP1(100 - y))
        fg = p_fg(y + 17) * (3 - EP1(75)) + (1 - p_fg(y + 17)) * (-EP1(100 - y - 7))
        punt = punt_value(y)
        best = max((("go", go), ("fg", fg), ("punt", punt)), key=lambda t: t[1])[0]
        return {"go": round(go, 3), "fg": round(fg, 3), "punt": round(punt, 3),
                "best": best, "p_conv": round(p_conv(d), 3),
                "p_fg": round(p_fg(y + 17), 3)}

    grid = []
    for y in range(15, 86, 5):
        row = {"yardline_100": y, "cells": []}
        for d in range(1, 11):
            v = values(y, d)
            v["ydstogo"] = d
            row["cells"].append(v)
        grid.append(row)

    # ---- comportamiento real en contexto neutral ----
    def neutral(r) -> bool:
        qtr, secs, diff = num(r["qtr"]), num(r["game_seconds_remaining"]), num(r["score_differential"])
        if qtr is None or secs is None or diff is None:
            return False
        return (qtr <= 3 or secs > 600) and -16 <= diff <= 16

    decisions = []
    for season in SEASONS:
        for r in rows_by_season[season]:
            if r["down"] != "4" or r["play_type"] not in ("pass", "run", "punt", "field_goal"):
                continue
            y, d = num(r["yardline_100"]), num(r["ydstogo"])
            if y is None or d is None or not (15 <= y <= 85) or not (1 <= d <= 10):
                continue
            if not neutral(r):
                continue
            choice = "go" if r["play_type"] in ("pass", "run") else \
                     ("fg" if r["play_type"] == "field_goal" else "punt")
            v = values(y, d)
            decisions.append({
                "season": season, "team": r["posteam"], "yardline_100": y,
                "ydstogo": d, "choice": choice, "best": v["best"],
                "edge_go": round(v["go"] - max(v["fg"], v["punt"]), 3),
                "ep_left": round(max(v["go"], v["fg"], v["punt"]) - v[choice], 3),
            })

    def summarize(dec: list[dict]) -> dict:
        n = len(dec)
        go_model = [x for x in dec if x["best"] == "go"]
        kick_model = [x for x in dec if x["best"] != "go"]
        return {
            "n": n,
            "go_rate": round(sum(x["choice"] == "go" for x in dec) / n, 4) if n else None,
            "model_go_rate": round(len(go_model) / n, 4) if n else None,
            "go_rate_when_model_go": (round(sum(x["choice"] == "go" for x in go_model)
                                            / len(go_model), 4) if go_model else None),
            "go_rate_when_model_kick": (round(sum(x["choice"] == "go" for x in kick_model)
                                              / len(kick_model), 4) if kick_model else None),
            "avg_ep_left": round(sum(x["ep_left"] for x in dec) / n, 4) if n else None,
        }

    by_season = {str(s): summarize([x for x in decisions if x["season"] == s])
                 for s in SEASONS}
    # equipos 2024-2026
    team_dec = defaultdict(list)
    for x in decisions:
        if x["season"] >= 2024:
            team_dec[x["team"]].append(x)
    teams = []
    for team, dec in team_dec.items():
        s = summarize(dec)
        s["team"] = team
        teams.append(s)
    teams.sort(key=lambda t: t["avg_ep_left"])

    out = {
        "meta": {
            "source": "nflverse open data (play-by-play nflfastR), temporada regular",
            "seasons": SEASONS,
            "date_range": [min(dates), max(dates)],
            "season_2026": {"games": games_2026,
                            "weeks": [weeks_2026[0], weeks_2026[-1]],
                            "note": "temporada en curso al corte"},
            "neutral_context": "cuartos 1-3 o 4º con >10 min, diferencia -16..+16, "
                               "yardline_100 15-85, por avanzar 1-10",
            "model": "EP: ir = p_conv*EP1(y-d)+(1-p_conv)*(-EP1(100-y)); "
                     "FG = p_fg*(3-EP1(75))+(1-p_fg)*(-EP1(93-y)); "
                     "despeje = valor empírico medio tras el despeje",
        },
        "components": {
            "ep1_curve": [{"yardline_100": y, "ep": round(ep1[y], 3),
                           "n": ep_n[y]} for y in sorted(ep1) if y % 5 == 0],
            "conversion": {
                "logistic": {"intercept": round(conv_a, 4), "slope_per_yard": round(conv_b, 4),
                             "n_attempts": len(conv_x)},
                "empirical": [{"ydstogo": d, "converted": conv_emp[d][0],
                               "attempts": conv_emp[d][1],
                               "rate": round(conv_emp[d][0] / conv_emp[d][1], 4),
                               "model_p": round(p_conv(d), 4)}
                              for d in sorted(conv_emp)],
            },
            "field_goal": {
                "logistic": {"intercept": round(fg_a, 4), "slope_per_yard": round(fg_b, 4),
                             "n_attempts": len(fg_x)},
                "empirical": [{"distance_band": b, "made": fg_emp[b][0],
                               "attempts": fg_emp[b][1],
                               "rate": round(fg_emp[b][0] / fg_emp[b][1], 4)}
                              for b in sorted(fg_emp) if fg_emp[b][1] >= 30],
            },
            "punt_value": [{"yardline_band": b, "value_ep": round(punt_smooth[b], 3),
                            "n": punt_n[b]} for b in sorted(punt_smooth)],
        },
        "grid": grid,
        "behavior": {"all_neutral": summarize(decisions), "by_season": by_season},
        "teams_2024_2026": teams,
    }
    dest = REPO / "docs" / "data" / "nfl_fourth_down.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"EP1(20)={EP1(20):.2f} EP1(50)={EP1(50):.2f} EP1(80)={EP1(80):.2f} EP1(75)={EP1(75):.2f}")
    print(f"Conversión: n={len(conv_x)} p(1)={p_conv(1):.3f} p(2)={p_conv(2):.3f} "
          f"p(5)={p_conv(5):.3f} p(10)={p_conv(10):.3f}")
    print(f"FG: n={len(fg_x)} p(30)={p_fg(30):.3f} p(45)={p_fg(45):.3f} p(55)={p_fg(55):.3f}")
    for y, d in [(50, 1), (50, 2), (50, 4), (40, 2), (35, 5), (60, 1), (30, 3), (70, 1)]:
        print(f"  y={y} d={d}: {values(y, d)}")
    print("Comportamiento neutral:", out["behavior"]["all_neutral"])
    print("Por temporada:", by_season)
    print("Equipos menos EP dejado:", [(t["team"], t["avg_ep_left"], t["n"]) for t in teams[:5]])
    print("Equipos más EP dejado:", [(t["team"], t["avg_ep_left"], t["n"]) for t in teams[-5:]])
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
