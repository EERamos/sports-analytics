#!/usr/bin/env python3
"""
Auditoría de la definición de barrel (MLB 2026, Statcast BIP).

Verificación de campos: la caché BIP trae launch_speed (EV),
launch_angle, estimated_woba_using_speedangle (xwOBA), events,
batter, player_name. NO trae la etiqueta barrel oficial de Savant:
se reconstruye con la cuña pública de MLB (EV>=98; a 98 mph ángulo
26-30°; 99: 25-31; 100: 24-33; a 116: 8-50) interpolando linealmente
entre esos anclas publicados. Es una RECONSTRUCCIÓN declarada, no la
etiqueta oficial; la auditoría mide si el borde se comporta como la
definición promete (xwOBA/HR dentro vs justo fuera).

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt, EV y ángulo registrados. Superficie EV x
  ángulo: cubetas EV (<90/90-95/95-98/98-100/100-105/105+) x ángulo
  (<0/0-10/10-20/20-30/30-40/40+): n, xwOBA, HR%.
- Barrel reconstruido vs casi-barrel: EV>=98 justo fuera de la cuña
  (<=5° del borde), EV 95-98 dentro del ángulo de la cuña, y resto.
  ¿Hay salto en el borde o es continuo?
- Por bateador (>=150 BIP): barrel% al contacto, xwOBA, HR%.
- Persistencia split-half (BIP alternos, >=200): barrel% vs hard-hit%
  vs xwOBA; predicción cruzada de xwOBA de la otra mitad.
Límites: condicional a contacto (sin ponches: barrel/PA no calculable
con esta caché), solo 2026, cuña interpolada entre anclas públicas,
xwOBA de Savant.
Uso: python3 mlb/src/mlb_barrel_audit.py
Salida: docs/data/mlb_barrel_audit.json · Caché: mlb/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
ANCHORS = [(98, 26, 30), (99, 25, 31), (100, 24, 33), (116, 8, 50)]

def wedge(ev):
    if ev < 98: return None
    if ev >= 116: return (8.0, 50.0)
    for (e0, lo0, hi0), (e1, lo1, hi1) in zip(ANCHORS, ANCHORS[1:]):
        if e0 <= ev <= e1:
            t = (ev - e0) / (e1 - e0)
            return (lo0 + t*(lo1-lo0), hi0 + t*(hi1-hi0))
    return None

def is_barrel(ev, la):
    w = wedge(ev)
    return bool(w and w[0] <= la <= w[1])

def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3: return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x, y in pairs)/den, 3) if den else None

def main():
    rows = []
    for path in sorted(glob.glob(str(CACHE / "statcast_*.csv.gz"))):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["events"] == "sac_bunt": continue
                try:
                    ev = float(r["launch_speed"]); la = float(r["launch_angle"])
                except (TypeError, ValueError):
                    continue
                try: xw = float(r["estimated_woba_using_speedangle"])
                except (TypeError, ValueError): xw = None
                rows.append({"batter": r["batter"], "name": r["player_name"],
                             "ev": ev, "la": la, "xwoba": xw,
                             "hr": r["events"] == "home_run",
                             "date": r["game_date"]})
    rows.sort(key=lambda r: r["date"])
    def agg(sel):
        xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
        return {"n": len(sel), "xwoba": round(statistics.mean(xw), 3) if xw else None,
                "hr_pct": round(statistics.mean(r["hr"] for r in sel), 4) if sel else None,
                "ev_mean": round(statistics.mean(r["ev"] for r in sel), 1) if sel else None}
    barrels = [r for r in rows if is_barrel(r["ev"], r["la"])]
    near_out = []
    soft_in = []
    for r in rows:
        if r["ev"] >= 98 and not is_barrel(r["ev"], r["la"]):
            lo, hi = wedge(r["ev"])
            if min(abs(r["la"]-lo), abs(r["la"]-hi)) <= 5: near_out.append(r)
        if 95 <= r["ev"] < 98:
            lo, hi = wedge(98)
            if lo <= r["la"] <= hi: soft_in.append(r)
    near_ids = {id(x) for x in near_out}
    cats = [{"group": "Barrel (cuña reconstruida)", **agg(barrels),
             "share": round(len(barrels)/len(rows), 4)},
            {"group": "EV≥98, ≤5° fuera de la cuña", **agg(near_out),
             "share": round(len(near_out)/len(rows), 4)},
            {"group": "EV 95–98, ángulo 26–30°", **agg(soft_in),
             "share": round(len(soft_in)/len(rows), 4)},
            {"group": "Resto del contacto", **agg([r for r in rows
             if not is_barrel(r["ev"], r["la"]) and id(r) not in near_ids]),
             "share": round((len(rows)-len(barrels)-len(near_out))/len(rows), 4)}]
    ev_bins = [("<90", -9e9, 90), ("90–95", 90, 95), ("95–98", 95, 98),
               ("98–100", 98, 100), ("100–105", 100, 105), ("105+", 105, 9e9)]
    la_bins = [("<0°", -9e9, 0), ("0–10°", 0, 10), ("10–20°", 10, 20),
               ("20–30°", 20, 30), ("30–40°", 30, 40), ("40°+", 40, 9e9)]
    cells = defaultdict(list)
    for r in rows:
        elab = next(l for l, lo, hi in ev_bins if lo <= r["ev"] < hi)
        llab = next(l for l, lo, hi in la_bins if lo <= r["la"] < hi)
        cells[(elab, llab)].append(r)
    surface = [{"group": f"EV {elab} · {llab}", "ev_bin": elab, "la_bin": llab, **agg(sel)}
               for (elab, llab), sel in cells.items() if len(sel) >= 30]
    surface.sort(key=lambda x: ([b[0] for b in ev_bins].index(x["ev_bin"]),
                                [b[0] for b in la_bins].index(x["la_bin"])))
    by_batter = defaultdict(list); names = {}
    for r in rows:
        by_batter[r["batter"]].append(r); names[r["batter"]] = r["name"]
    def profile(sel):
        xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
        return {"n": len(sel),
                "barrel_rate": round(statistics.mean(is_barrel(r["ev"], r["la"]) for r in sel), 4),
                "hard_hit_rate": round(statistics.mean(r["ev"] >= 95 for r in sel), 4),
                "xwoba": round(statistics.mean(xw), 3) if xw else None,
                "hr_pct": round(statistics.mean(r["hr"] for r in sel), 4)}
    batters = [{"player": names[b], **profile(sel)}
               for b, sel in by_batter.items() if len(sel) >= 150]
    batters.sort(key=lambda r: -r["barrel_rate"])
    halves = []
    for b, sel in by_batter.items():
        if len(sel) < 200: continue
        halves.append((profile(sel[0::2]), profile(sel[1::2])))
    persistence = {k: {"r": corr([(a[k], c[k]) for a, c in halves]), "batters": len(halves)}
                   for k in ("barrel_rate", "hard_hit_rate", "xwoba")}
    predictive = {k: {"r_half_to_other_xwoba": corr(
        [(a[k], c["xwoba"]) for a, c in halves] + [(c[k], a["xwoba"]) for a, c in halves])}
        for k in ("barrel_rate", "hard_hit_rate", "xwoba")}
    out = {"meta": {"source": "Baseball Savant / Statcast, caché BIP 2026",
                    "bip": len(rows), "barrels": len(barrels),
                    "barrel_share": round(len(barrels)/len(rows), 4),
                    "limit_label": "Condicional a contacto, solo 2026; cuña barrel reconstruida de anclas públicas MLB (98:26-30, 99:25-31, 100:24-33, 116:8-50), no etiqueta oficial Savant; barrel/PA no calculable sin ponches.",
                    "method": "Superficie EV x ángulo; borde vs casi-barrel; split-half BIP alternos >=200."},
           "categories": cats, "surface": surface, "batters": batters,
           "persistence": persistence, "predictive": predictive}
    dest = REPO / "docs/data/mlb_barrel_audit.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bip", len(rows), "barrels", len(barrels))
    for c in cats: print(c)
    print(persistence); print(predictive)
    print("top barrel%", [(b["player"], b["barrel_rate"], b["n"]) for b in batters[:8]])
    print("surface 98-100/100-105/105+ x 20-30:", [s for s in surface if s["la_bin"]=="20–30°"])
    print("->", dest)

if __name__ == "__main__":
    main()
