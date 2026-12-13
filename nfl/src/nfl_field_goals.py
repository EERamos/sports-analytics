#!/usr/bin/env python3
"""
Modelo de gol de campo NFL: distancia, era y pateador (2021-2026).

Datos: nflverse/nflfastR play-by-play, caché en nfl/cache/ (2026 en
curso, corte en el JSON). CC-BY 4.0.

Método (propio, declarado)
--------------------------
- Intento = field_goal_attempt=1 con kick_distance. Acierto =
  field_goal_result "made"; no acierto = "missed" + "blocked"
  (sensibilidad sin bloqueados en el JSON: el bloqueo es en parte
  línea/protección, no solo pateador).
- Logística propia (Newton, solo stdlib): P(acierto) ~ distancia
  centrada en 40 yd + término cuadrático (la lineal sobrepredecía
  los 40s y subpredecía los 50s en calibración; ver AUDIT). Predicciones a 30/40/45/50/55/60 yd y
  calibración por cubetas de distancia (observado vs esperado).
- Era: logística con distancia + año (coef. por temporada) y tasa por
  temporada ajustada a la mezcla de distancias de 2021 (esperado con
  el modelo pooled aplicado a cada temporada: obs/esp).
- Pateador: observados - esperados por el modelo de distancia,
  mínimo 50 intentos; exceso encogido con prior de 50 intentos
  (exceso * n/(n+50)). No ajusta por clima ni estadio.
- Clima SOLO donde está poblado (verificado): temp/wind existen en
  una parte de los partidos outdoor y faltan en domo/cerrado; se
  reporta cobertura y cortes outdoor con dato (viento, frío) sin
  imputar. Roof: outdoors/dome/closed/open según nflverse.

Límites: selección (los entrenadores solo intentan lo que creen
posible: el 60+ observado no es el 60+ de un pateador medio);
distancia registrada es la del intento, sin hash/ángulo en el modelo.

Uso: python3 nfl/src/nfl_field_goals.py
Salida: docs/data/nfl_field_goals.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2021, 2027))


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def fit_logistic(X, y, iters=60):
    """Newton-Raphson con ridge mínimo para estabilidad."""
    k = len(X[0]); beta = [0.0] * k
    for _ in range(iters):
        g = [0.0] * k; H = [[0.0] * k for _ in range(k)]
        for xi, yi in zip(X, y):
            p = sigmoid(sum(b * v for b, v in zip(beta, xi)))
            w = max(p * (1 - p), 1e-9)
            for a in range(k):
                g[a] += (yi - p) * xi[a]
                for b in range(k):
                    H[a][b] += w * xi[a] * xi[b]
        for a in range(k):
            H[a][a] += 1e-6
        # resolver H d = g (Gauss)
        A = [row[:] + [g[i]] for i, row in enumerate(H)]
        for c in range(k):
            piv = max(range(c, k), key=lambda r: abs(A[r][c]))
            A[c], A[piv] = A[piv], A[c]
            for r in range(k):
                if r != c and A[c][c]:
                    f = A[r][c] / A[c][c]
                    for j in range(c, k + 1):
                        A[r][j] -= f * A[c][j]
        d = [A[i][k] / A[i][i] for i in range(k)]
        beta = [b + di for b, di in zip(beta, d)]
        if max(abs(di) for di in d) < 1e-10:
            break
    return beta


def main():
    rows = []
    for y in YEARS:
        with gzip.open(CACHE / f"play_by_play_{y}.csv.gz", "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["field_goal_attempt"] != "1" or not r["kick_distance"]:
                    continue
                rows.append({"season": y, "date": r["game_date"],
                             "dist": float(r["kick_distance"]),
                             "made": r["field_goal_result"] == "made",
                             "result": r["field_goal_result"],
                             "kicker": r["kicker_player_name"],
                             "team": r["posteam"], "roof": r["roof"],
                             "temp": float(r["temp"]) if r["temp"] else None,
                             "wind": float(r["wind"]) if r["wind"] else None,
                             "season_type": r["season_type"]})
    X = [[1.0, r["dist"] - 40, (r["dist"] - 40) ** 2 / 100] for r in rows]
    y = [1 if r["made"] else 0 for r in rows]
    beta = fit_logistic(X, y)
    for r in rows:
        r["p"] = sigmoid(beta[0] + beta[1] * (r["dist"] - 40) + beta[2] * (r["dist"] - 40) ** 2 / 100)
    beta_era = fit_logistic([[1.0, r["dist"] - 40, (r["dist"] - 40) ** 2 / 100, r["season"] - 2021] for r in rows], y)
    nb = [r for r in rows if r["result"] != "blocked"]
    beta_nb = fit_logistic([[1.0, r["dist"] - 40, (r["dist"] - 40) ** 2 / 100] for r in nb],
                           [1 if r["made"] else 0 for r in nb])
    def summ(rs):
        n = len(rs)
        return {"n": n, "made": sum(r["made"] for r in rs),
                "rate": round(sum(r["made"] for r in rs) / n, 4) if n else None,
                "exp_rate": round(sum(r["p"] for r in rs) / n, 4) if n else None,
                "obs_minus_exp": round(sum(r["made"] for r in rs) - sum(r["p"] for r in rs), 1)}
    buckets = []
    for lo, hi, lab in [(0, 30, "<30 yd"), (30, 40, "30–39"), (40, 45, "40–44"),
                        (45, 50, "45–49"), (50, 55, "50–54"), (55, 60, "55–59"),
                        (60, 999, "60+")]:
        buckets.append({"group": lab, **summ([r for r in rows if lo <= r["dist"] < hi])})
    seasons = [{"group": str(s), **summ([r for r in rows if r["season"] == s]),
                "mean_dist": round(statistics.mean(r["dist"] for r in rows if r["season"] == s), 1)}
               for s in YEARS]
    roofs = [{"group": k or "(sin dato)", **summ([r for r in rows if r["roof"] == k])}
             for k in sorted({r["roof"] for r in rows})]
    outdoor_w = [r for r in rows if r["roof"] == "outdoors" and r["wind"] is not None]
    wind = [{"group": lab, **summ([r for r in outdoor_w if lo <= r["wind"] < hi])}
            for lo, hi, lab in [(0, 5, "Viento 0–4 mph"), (5, 10, "5–9"), (10, 15, "10–14"),
                                (15, 999, "15+")]]
    outdoor_t = [r for r in rows if r["roof"] == "outdoors" and r["temp"] is not None]
    temp = [{"group": lab, **summ([r for r in outdoor_t if lo <= r["temp"] < hi])}
            for lo, hi, lab in [(-99, 32, "≤32 °F"), (32, 50, "33–50"), (50, 70, "51–70"),
                                (70, 999, "70+")]]
    kickers = []
    by_k = defaultdict(list)
    for r in rows:
        by_k[r["kicker"]].append(r)
    for name, rs in by_k.items():
        if len(rs) < 50:
            continue
        s = summ(rs)
        kickers.append({"kicker": name, **s,
                        "mean_dist": round(statistics.mean(r["dist"] for r in rs), 1),
                        "excess_shrunk": round(s["obs_minus_exp"] * len(rs) / (len(rs) + 50), 1),
                        "teams": sorted({r["team"] for r in rs})})
    kickers.sort(key=lambda r: -r["excess_shrunk"])
    out = {
        "meta": {"source": "nflverse/nflfastR play-by-play (CC-BY 4.0)",
                 "seasons": YEARS, "cutoff": max(r["date"] for r in rows),
                 "attempts": len(rows), "made": sum(r["made"] for r in rows),
                 "rate": round(sum(r["made"] for r in rows) / len(rows), 4),
                 "results": dict(Counter(r["result"] for r in rows)),
                 "mean_dist": round(statistics.mean(r["dist"] for r in rows), 1),
                 "beta_intercept_at40": round(beta[0], 4), "beta_per_yard": round(beta[1], 4),
                 "beta_quad_per100": round(beta[2], 4),
                 "beta_per_season_adj_dist": round(beta_era[3], 4),
                 "pred": {str(d): round(sigmoid(beta[0] + beta[1] * (d - 40) + beta[2] * (d - 40) ** 2 / 100), 4)
                          for d in (30, 40, 45, 50, 55, 60)},
                 "pred_no_blocked_50": round(sigmoid(beta_nb[0] + beta_nb[1] * 10 + beta_nb[2]), 4),
                 "weather_coverage": {"temp": sum(r["temp"] is not None for r in rows),
                                      "wind": sum(r["wind"] is not None for r in rows),
                                      "outdoors": sum(r["roof"] == "outdoors" for r in rows),
                                      "outdoors_with_wind": len(outdoor_w)}},
        "buckets": buckets, "seasons": seasons, "roofs": roofs,
        "wind_outdoor": wind, "temp_outdoor": temp, "kickers_min50": kickers,
    }
    dest = REPO / "docs" / "data" / "nfl_field_goals.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("buckets", buckets); print("seasons", seasons)
    print("roofs", roofs); print("wind", wind); print("temp", temp)
    print("kickers", kickers[:4], kickers[-4:])


if __name__ == "__main__":
    main()
