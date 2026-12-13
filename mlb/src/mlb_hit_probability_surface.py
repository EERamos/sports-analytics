#!/usr/bin/env python3
"""
Superficie de probabilidad de hit EV x ángulo: modelo logístico
propio con calibración honesta — MLB 2026 (Statcast BIP).

Verificación de campos: la caché BIP trae launch_speed (EV),
launch_angle, events, bb_type, batter, game_date. NO trae secuencia
ni tomados/ponches: la probabilidad es condicional a bola en juego.
El ángulo por banda de EV ya es la pieza 10 (angulo); aquí el aporte
es un modelo propio P(hit | EV, LA) con calibración fuera de muestra.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt, con bb_type, EV y LA. Hit = single/double/
  triple/home_run (el HR cuenta como hit; se declara).
- Logística por Newton/IRLS (solo stdlib) con rasgos estandarizados:
  EV, EV^2, EV^3, LA, LA^2, LA^3, EVxLA, EVxLA^2, EV^2xLA y dos crestas gaussianas de ángulo (15° y 26°, con interacción EV). Sin regularización (n grande).
- División temporal: entrena con game_date <= 2026-07-31, prueba
  después. Calibración en prueba por deciles de probabilidad
  predicha (predicho vs observado), Brier, log-loss y AUC.
  Baselines en prueba: tasa global de entrenamiento, logística
  solo-EV y solo-LA (mismo protocolo).
- Superficie: P(hit) en rejilla EV 70-110 (paso 5) x LA -20..50
  (paso 5) del modelo completo; celdas empíricas EV x LA para
  contrastar (n y % hit observado).
- Bateador (300+ BIP): hit observado menos predicho (colocación/
  velocidad de piernas/parque, no solo contacto), split-half.
Límites: condicional a contacto (sin whiffs/tomados); solo 2026;
sin spray ni defensa en el modelo (el residuo del bateador los
mezcla); la superficie extrapola mal fuera del rango observado.
Uso: python3 mlb/src/mlb_hit_probability_surface.py
Salida: docs/data/mlb_hit_surface.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
CUTOFF = "2026-07-31"


def feats(ev, la, kind="full"):
    e = (ev - 90.0) / 10.0
    a = (la - 15.0) / 15.0
    if kind == "ev":
        return [1.0, e, e * e]
    if kind == "la":
        return [1.0, a, a * a]
    bump = math.exp(-((la - 15.0) / 8.0) ** 2)   # cresta de línea 10-20°
    bump25 = math.exp(-((la - 26.0) / 9.0) ** 2)  # cresta de jonrón
    return [1.0, e, e * e, e ** 3, a, a * a, a ** 3, e * a, e * a * a,
            e * e * a, bump, bump * e, bump25, bump25 * e]


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-35, min(35, z))))


def fit(rows, kind="full", iters=25):
    X = [feats(r["ev"], r["la"], kind) for r in rows]
    y = [r["hit"] for r in rows]
    d = len(X[0])
    beta = [0.0] * d
    for _ in range(iters):
        g = [0.0] * d
        H = [[0.0] * d for _ in range(d)]
        for xi, yi in zip(X, y):
            p = sigmoid(sum(b * x for b, x in zip(beta, xi)))
            w = max(p * (1 - p), 1e-9)
            for i in range(d):
                g[i] += xi[i] * (yi - p)
                for j in range(d):
                    H[i][j] += w * xi[i] * xi[j]
        # resolver H delta = g (Gauss)
        A = [row[:] + [g[i]] for i, row in enumerate(H)]
        for c in range(d):
            piv = max(range(c, d), key=lambda r: abs(A[r][c]))
            A[c], A[piv] = A[piv], A[c]
            for r in range(d):
                if r != c and A[c][c]:
                    f = A[r][c] / A[c][c]
                    for k in range(c, d + 1):
                        A[r][k] -= f * A[c][k]
        delta = [A[i][d] / A[i][i] if A[i][i] else 0.0 for i in range(d)]
        beta = [b + db for b, db in zip(beta, delta)]
        if max(abs(db) for db in delta) < 1e-8:
            break
    return beta


def predict(beta, ev, la, kind="full"):
    return sigmoid(sum(b * x for b, x in zip(beta, feats(ev, la, kind))))


def metrics(rows, preds):
    n = len(rows)
    brier = statistics.mean((p - r["hit"]) ** 2
                            for r, p in zip(rows, preds))
    ll = -statistics.mean(
        r["hit"] * math.log(max(p, 1e-12)) +
        (1 - r["hit"]) * math.log(max(1 - p, 1e-12))
        for r, p in zip(rows, preds))
    # AUC por rangos
    order = sorted(range(n), key=lambda i: preds[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and preds[order[j + 1]] == preds[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    pos = sum(r["hit"] for r in rows)
    neg = n - pos
    auc = (sum(ranks[i] for i in range(n) if rows[i]["hit"])
           - pos * (pos + 1) / 2) / (pos * neg)
    return {"brier": round(brier, 4), "logloss": round(ll, 4),
            "auc": round(auc, 4)}


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) *
                    sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) \
        if den else None


def main():
    rows = []
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"] == "sac_bunt" or not r["bb_type"]:
                    continue
                try:
                    ev = float(r["launch_speed"]); la = float(r["launch_angle"])
                except (TypeError, ValueError):
                    continue
                rows.append({"ev": ev, "la": la, "date": r["game_date"],
                             "batter": r["batter"], "name": r["player_name"],
                             "hit": 1 if r["events"] in
                             ("single", "double", "triple", "home_run") else 0,
                             "hr": r["events"] == "home_run"})
    train = [r for r in rows if r["date"] <= CUTOFF]
    test = [r for r in rows if r["date"] > CUTOFF]
    beta = fit(train)
    beta_ev = fit(train, "ev")
    beta_la = fit(train, "la")
    base = statistics.mean(r["hit"] for r in train)
    preds = [predict(beta, r["ev"], r["la"]) for r in test]
    models = [
        {"group": "Completo EV×LA", **metrics(test, preds)},
        {"group": "Solo EV", **metrics(
            test, [predict(beta_ev, r["ev"], r["la"], "ev") for r in test])},
        {"group": "Solo ángulo", **metrics(
            test, [predict(beta_la, r["ev"], r["la"], "la") for r in test])},
        {"group": "Tasa global", **metrics(test, [base] * len(test))},
    ]
    # calibración por deciles en prueba
    order = sorted(range(len(test)), key=lambda i: preds[i])
    calibration = []
    for i in range(10):
        chunk = order[i * len(order) // 10:(i + 1) * len(order) // 10]
        calibration.append({
            "group": f"Decil {i + 1}", "n": len(chunk),
            "predicted": round(statistics.mean(preds[j] for j in chunk), 4),
            "observed": round(statistics.mean(test[j]["hit"]
                                              for j in chunk), 4)})
    # superficie del modelo completo
    surface = []
    for ev in range(70, 111, 5):
        row = {"ev": ev}
        for la in range(-20, 51, 5):
            row[f"la_{la}"] = round(predict(beta, ev, la), 3)
        surface.append(row)
    # celdas empíricas
    ev_bands = [(0, 80, "<80"), (80, 90, "80–90"), (90, 95, "90–95"),
                (95, 100, "95–100"), (100, 105, "100–105"), (105, 999, "105+")]
    la_bands = [(-99, 0, "<0"), (0, 10, "0–10"), (10, 20, "10–20"),
                (20, 30, "20–30"), (30, 40, "30–40"), (40, 999, "40+")]
    cells = []
    for elo, ehi, elab in ev_bands:
        for alo, ahi, alab in la_bands:
            sel = [r for r in rows if elo <= r["ev"] < ehi
                   and alo <= r["la"] < ahi]
            if len(sel) >= 200:
                cells.append({"group": f"EV {elab} · LA {alab}",
                              "n": len(sel),
                              "hit_pct": round(statistics.mean(
                                  r["hit"] for r in sel), 4),
                              "hr_pct": round(statistics.mean(
                                  r["hr"] for r in sel), 4)})
    cells.sort(key=lambda r: -r["hit_pct"])
    # bateadores: residuo obs-pred (modelo completo, toda la muestra)
    for r in rows:
        r["pred"] = predict(beta, r["ev"], r["la"])
    by_batter = defaultdict(list)
    for r in rows:
        by_batter[(r["batter"], r["name"])].append(r)
    batters = []
    half = []
    for (bid, name), sel in by_batter.items():
        if len(sel) < 300:
            continue
        resid = statistics.mean(r["hit"] - r["pred"] for r in sel)
        batters.append({"batter": name, "n": len(sel),
                        "hit_pct": round(statistics.mean(
                            r["hit"] for r in sel), 4),
                        "pred_pct": round(statistics.mean(
                            r["pred"] for r in sel), 4),
                        "resid": round(resid, 4),
                        "ev_mean": round(statistics.mean(
                            r["ev"] for r in sel), 1)})
        a = sel[::2]; b = sel[1::2]
        half.append((statistics.mean(r["hit"] - r["pred"] for r in a),
                     statistics.mean(r["hit"] - r["pred"] for r in b)))
    batters.sort(key=lambda r: -r["resid"])
    names_coef = ["intercepto", "EV", "EV²", "EV³", "LA", "LA²", "LA³", "EV×LA", "EV×LA²", "EV²×LA", "cresta15", "cresta15×EV", "cresta26", "cresta26×EV"]
    out = {"meta": {"source": "Baseball Savant/Statcast BIP 2026 (caché local)",
                    "bip": len(rows), "train_n": len(train),
                    "test_n": len(test), "cutoff": CUTOFF,
                    "hit_rate": round(statistics.mean(r["hit"] for r in rows), 4),
                    "coefficients": {k: round(v, 3) for k, v in
                                     zip(names_coef, beta)},
                    "split_half_resid_r": corr(half),
                    "limit_label": "Condicional a bola en juego (sin whiffs/tomados/ponches en la caché); hit incluye HR; solo 2026; sin spray/defensa/parque en el modelo; superficie no extrapolar fuera de EV 70-110/LA -20..50.",
                    "method": "Logística propia cúbica EV/LA con interacciones (estandarizados); entrena hasta 2026-07-31, calibra después por deciles; baselines solo-EV/solo-LA/tasa global."},
           "models": models, "calibration": calibration,
           "surface": surface, "cells": cells, "batters": batters}
    dest = REPO / "docs/data/mlb_hit_surface.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("bip", len(rows), "train", len(train), "test", len(test),
          "hit_rate", out["meta"]["hit_rate"])
    print("coef", out["meta"]["coefficients"])
    print("models", models)
    print("calibration", calibration)
    print("cells top", cells[:6], "bottom", cells[-4:])
    print("surface EV100", [r for r in surface if r["ev"] == 100])
    print("surface EV90", [r for r in surface if r["ev"] == 90])
    print("batters top", batters[:6], "bottom", batters[-6:])
    print("split_half_r", out["meta"]["split_half_resid_r"])
    print("->", dest)


if __name__ == "__main__":
    main()
