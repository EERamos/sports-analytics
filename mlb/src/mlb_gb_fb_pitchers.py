#!/usr/bin/env python3
"""
Perfil rodado vs elevado del lanzador — MLB 2026 (Statcast BIP).

Verificación de campos: la caché BIP trae bb_type (ground_ball /
fly_ball / line_drive / popup), pitcher (id), launch_angle/speed,
estimated_woba_using_speedangle, events. Nombres de lanzador desde
pitch_arsenal_2026.csv (player_id), como en la pieza 23.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt con bb_type. Por lanzador (300+ BIP):
  GB% = rodados/BIP, FB% = (fly+popup)/BIP, LD%, xwOBA permitido,
  HR/BIP, HR por elevado (fly+popup), EV y ángulo medios permitidos.
- Quintiles de GB% entre lanzadores calificados; el quintil se
  aplica a sus BIP (ponderado por contacto, declarado).
- Tradeoff: correlaciones entre lanzadores GB% vs HR/BIP, HR/elevado,
  xwOBA, EV permitido; y FB% vs lo mismo.
- Persistencia split-half (BIP alternos por lanzador, 300+):
  GB%, FB%, xwOBA, HR/BIP. ¿El perfil es talento o ruido?
Límites: condicional a contacto (sin ponches/bases: un lanzador que
evita contacto no se ve), solo 2026, xwOBA de Savant, bb_type es
clasificación de Savant por ángulo/EV.
Uso: python3 mlb/src/mlb_gb_fb_pitchers.py
Salida: docs/data/mlb_gb_fb_pitchers.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) if den else None


def main():
    names = {}
    arsenal = CACHE / "pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last, _, first = r["last_name, first_name"].partition(", ")
                names[r["player_id"]] = (f"{first} {last}".strip(), r["team_name_alt"])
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
                rows.append({"pitcher": r["pitcher"], "bb": r["bb_type"],
                             "xwoba": num("estimated_woba_using_speedangle"),
                             "ev": num("launch_speed"), "la": num("launch_angle"),
                             "hr": r["events"] == "home_run", "date": r["game_date"]})
    rows.sort(key=lambda r: r["date"])

    def profile(sel):
        n = len(sel)
        gb = sum(r["bb"] == "ground_ball" for r in sel)
        fb = sum(r["bb"] in ("fly_ball", "popup") for r in sel)
        ld = sum(r["bb"] == "line_drive" for r in sel)
        xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
        ev = [r["ev"] for r in sel if r["ev"] is not None]
        la = [r["la"] for r in sel if r["la"] is not None]
        hr = sum(r["hr"] for r in sel)
        return {"n": n, "gb_rate": round(gb / n, 4), "fb_rate": round(fb / n, 4),
                "ld_rate": round(ld / n, 4),
                "xwoba": round(statistics.mean(xw), 3) if xw else None,
                "hr_pct": round(hr / n, 4),
                "hr_per_fb": round(hr / fb, 4) if fb else None,
                "ev_mean": round(statistics.mean(ev), 1) if ev else None,
                "la_mean": round(statistics.mean(la), 1) if la else None}

    by_p = defaultdict(list)
    for r in rows:
        by_p[r["pitcher"]].append(r)
    pitchers = []
    for pid, sel in by_p.items():
        if len(sel) < 300:
            continue
        name, team = names.get(pid, (f"id {pid}", "?"))
        pitchers.append({"pitcher": name, "pitcher_id": pid, "team": team, **profile(sel)})
    pitchers.sort(key=lambda r: -r["gb_rate"])
    # quintiles GB% entre calificados, BIP ponderado
    quintiles = []
    k = len(pitchers)
    for qi in range(5):
        chunk = pitchers[qi * k // 5:(qi + 1) * k // 5]
        sel = [r for p in chunk for r in by_p[p["pitcher_id"]]]
        quintiles.append({"group": f"Q{5 - qi} GB% ({chunk[-1]['gb_rate']:.0%}–{chunk[0]['gb_rate']:.0%})"
                          if qi == 0 else f"Q{5 - qi} GB%",
                          "pitchers": len(chunk), **profile(sel)})
    quintiles.reverse()  # Q1 = menos rodados primero para lectura
    correlations = {f"gb_vs_{k2}": corr([(p["gb_rate"], p[k2]) for p in pitchers])
                    for k2 in ("hr_pct", "hr_per_fb", "xwoba", "ev_mean", "ld_rate")}
    correlations.update({f"fb_vs_{k2}": corr([(p["fb_rate"], p[k2]) for p in pitchers])
                         for k2 in ("hr_pct", "xwoba")})
    halves = [(profile(sel[0::2]), profile(sel[1::2]))
              for sel in by_p.values() if len(sel) >= 300]
    persistence = {k2: {"r": corr([(a[k2], b[k2]) for a, b in halves]),
                        "pitchers": len(halves)}
                   for k2 in ("gb_rate", "fb_rate", "xwoba", "hr_pct", "ev_mean")}
    by_bb = [{"group": {"ground_ball": "Rodado", "fly_ball": "Elevado (fly)",
                        "line_drive": "Línea", "popup": "Popup"}[bb],
              **profile([r for r in rows if r["bb"] == bb])}
             for bb in ("ground_ball", "line_drive", "fly_ball", "popup")]
    out = {"meta": {"source": "Baseball Savant / Statcast, caché BIP 2026",
                    "bip": len(rows), "pitchers_300": len(pitchers),
                    "limit_label": "Condicional a contacto, solo 2026 (sin ponches/bases: evitar contacto no se ve); bb_type de Savant; quintiles entre lanzadores 300+ BIP, ponderados por BIP.",
                    "method": "GB%/FB% por lanzador; quintiles GB%; correlaciones entre lanzadores; split-half BIP alternos."},
           "by_bb_type": by_bb, "quintiles_gb": quintiles,
           "correlations": correlations, "persistence": persistence,
           "pitchers": pitchers}
    dest = REPO / "docs/data/mlb_gb_fb_pitchers.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bip", len(rows), "pitchers", len(pitchers))
    print(by_bb); print(quintiles); print(correlations); print(persistence)
    print("top GB", [(p["pitcher"], p["gb_rate"], p["xwoba"], p["hr_pct"]) for p in pitchers[:6]])
    print("bottom GB", [(p["pitcher"], p["gb_rate"], p["fb_rate"], p["xwoba"], p["hr_pct"]) for p in pitchers[-6:]])
    print("->", dest)


if __name__ == "__main__":
    main()
