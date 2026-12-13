#!/usr/bin/env python3
"""
Distancia de jonrón y efecto parque (MLB 2026, caché Statcast BIP).

Datos: Baseball Savant / Statcast (MLB), caché de bolas en juego de
la pieza 5 en mlb/cache/ (temporada regular 2026). Condicional a
contacto: la caché no trae ponches ni bases (rotulado, como piezas
23/27/31/35).

Método (propio, declarado)
--------------------------
- Parque = home_team (proxy: la caché no trae nombre de estadio;
  series neutrales quedarían asignadas al local nominal). Solo
  game_type R, sin sac bunts.
- Esperado por contacto: celdas exit velocity (5 mph) x ángulo (5°)
  de liga; prob. de HR de la celda aplicada al contacto de cada
  parque -> HR observados/esperados (in-sample, declarado) y exceso.
  Encogimiento obs/esp con prior de 20 HR esperados.
- Distancia: hit_distance_sc de los HR; distancia esperada por celda
  EV x ángulo entre HR de liga -> residuo en pies por parque (¿los HR
  de este parque vuelan más o menos de lo que su contacto predice?).
- Dirección: ángulo de spray desde hc_x/hc_y (aprox. Statcast:
  atan((hc_x-125.42)/(198.27-hc_y))); jalado/centro/opuesto según
  mano del bateador. HR cortos (<380 ft) por parque.

Límites: una temporada; viento/clima/roof no están en la caché;
obs/esp in-sample (la celda incluye al propio parque); rosters y
calendario confunden parte del efecto; distancia solo en HR (los
elevados que mueren en la barda no traen distancia comparable).

Uso: python3 mlb/src/mlb_home_run_park_effects.py
Salida: docs/data/mlb_hr_parks.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def corr(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def cell(ev, ang):
    return (min(int(ev // 5) * 5, 115), max(-20, min(int(ang // 5) * 5, 50)))


def main():
    rows = []; dates = []
    for p in sorted(glob.glob(str(CACHE / "statcast_2026-*.csv.gz"))):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["events"] == "sac_bunt" or r["game_type"] != "R":
                    continue
                ev, ang = fnum(r["launch_speed"]), fnum(r["launch_angle"])
                if ev is None or ang is None:
                    continue
                spray = None
                hx, hy = fnum(r["hc_x"]), fnum(r["hc_y"])
                if hx is not None and hy is not None and hy < 198.27:
                    spray = math.degrees(math.atan2(hx - 125.42, 198.27 - hy))
                rows.append({"park": r["home_team"], "ev": ev, "ang": ang,
                             "hr": r["events"] == "home_run",
                             "dist": fnum(r["hit_distance_sc"]),
                             "batter": r["player_name"], "date": r["game_date"],
                             "stand": r["stand"], "spray": spray,
                             "xwoba": fnum(r["estimated_woba_using_speedangle"])})
                dates.append(r["game_date"])
    hrs_all = [r for r in rows if r["hr"] and r["dist"]]
    # HR dentro del parque / distancia anómala (<300 ft: la distancia
    # registrada no es el vuelo): fuera de las medias de distancia,
    # dentro del conteo de HR. Se declara el nº excluido.
    inside_park = [r for r in hrs_all if r["dist"] < 300]
    hrs = [r for r in hrs_all if r["dist"] >= 300]
    # Celdas de liga: prob HR y distancia media de HR
    cell_n, cell_hr, cell_dist = Counter(), Counter(), defaultdict(list)
    for r in rows:
        c = cell(r["ev"], r["ang"]); cell_n[c] += 1; cell_hr[c] += r["hr"]
    for r in hrs:
        cell_dist[cell(r["ev"], r["ang"])].append(r["dist"])
    league_hr_rate = sum(r["hr"] for r in rows) / len(rows)
    def exp_hr(r):
        c = cell(r["ev"], r["ang"])
        return cell_hr[c] / cell_n[c] if cell_n[c] >= 50 else league_hr_rate
    def exp_dist(r):
        v = cell_dist[cell(r["ev"], r["ang"])]
        return statistics.mean(v) if len(v) >= 10 else statistics.mean(h["dist"] for h in hrs)
    parks = []
    by_park = defaultdict(list)
    for r in rows: by_park[r["park"]].append(r)
    for park, v in by_park.items():
        ph = [r for r in v if r["hr"] and r["dist"] and r["dist"] >= 300]
        obs, exp = sum(r["hr"] for r in v), sum(exp_hr(r) for r in v)
        parks.append({
            "park": park, "bip": len(v), "hr": obs, "hr_per_100bip": round(100 * obs / len(v), 2),
            "exp_hr": round(exp, 1), "obs_exp": round(obs / exp, 3),
            "obs_exp_shrunk": round((obs + 20) / (exp + 20), 3),
            "excess_hr": round(obs - exp, 1),
            "mean_dist": round(statistics.mean(h["dist"] for h in ph), 1),
            "median_dist": statistics.median(h["dist"] for h in ph),
            "dist_resid_ft": round(statistics.mean(h["dist"] - exp_dist(h) for h in ph), 1),
            "mean_hr_ev": round(statistics.mean(h["ev"] for h in ph), 1),
            "short_hr_share": round(statistics.mean(h["dist"] < 380 for h in ph), 3),
            "long_hr_share": round(statistics.mean(h["dist"] >= 430 for h in ph), 3)})
    parks.sort(key=lambda r: -r["obs_exp_shrunk"])
    # Dirección
    def direction(r):
        if r["spray"] is None: return None
        pull_side = -1 if r["stand"] == "R" else 1  # spray<0 = left field
        s = r["spray"] * pull_side
        return "jalado" if s > 15 else "opuesto" if s < -15 else "centro"
    dirs = []
    for d in ("jalado", "centro", "opuesto"):
        v = [r for r in rows if direction(r) == d]
        vh = [r for r in v if r["hr"] and r["dist"] and r["dist"] >= 300]
        dirs.append({"group": d, "bip": len(v), "hr": sum(r["hr"] for r in v),
                     "hr_per_100bip": round(100 * sum(r["hr"] for r in v) / len(v), 2),
                     "mean_dist": round(statistics.mean(h["dist"] for h in vh), 1)})
    longest = sorted(hrs, key=lambda r: -r["dist"])[:10]
    shortest = sorted(hrs, key=lambda r: r["dist"])[:10]
    out = {
        "meta": {"source": "Baseball Savant/Statcast 2026, caché BIP (condicional a contacto)",
                 "date_min": min(dates), "date_max": max(dates), "bip": len(rows),
                 "hr": sum(r["hr"] for r in rows), "hr_with_dist": len(hrs), "inside_park_excluded_dist": len(inside_park),
                 "mean_dist": round(statistics.mean(h["dist"] for h in hrs), 1),
                 "median_dist": statistics.median(h["dist"] for h in hrs),
                 "parks": len(parks),
                 "corr_obs_exp_dist_resid": corr([p["obs_exp"] for p in parks],
                                                 [p["dist_resid_ft"] for p in parks]),
                 "park_proxy": "Parque = home_team (la caché no trae estadio ni clima/roof)."},
        "parks": parks, "directions": dirs,
        "longest": [{"batter": r["batter"], "park": r["park"], "dist": r["dist"],
                     "ev": r["ev"], "ang": r["ang"], "date": r["date"]} for r in longest],
        "shortest": [{"batter": r["batter"], "park": r["park"], "dist": r["dist"],
                      "ev": r["ev"], "ang": r["ang"], "date": r["date"]} for r in shortest],
    }
    dest = REPO / "docs" / "data" / "mlb_hr_parks.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    for p in parks[:5] + parks[-5:]: print(p)
    print(dirs); print("longest", out["longest"][:3]); print("shortest", out["shortest"][:3])


if __name__ == "__main__":
    main()
