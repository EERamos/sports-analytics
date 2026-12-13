#!/usr/bin/env python3
"""
Popup / infield fly: perfiles y persistencia — MLB 2026 (Statcast BIP).

Verificación de campos: la caché BIP trae bb_type (popup = elevado
casi vertical, ángulo medio ~66°), launch_angle/speed,
hit_distance_sc, events, pitch_type, batter/pitcher, player_name
(bateador). NO hay etiqueta oficial infield fly ni jugadas sin
contacto: popup de Savant es el proxy, rotulado. Nombres de lanzador
desde pitch_arsenal_2026.csv como en piezas 23/67.

Método (propio, declarado)
--------------------------
- BIP 2026 sin sac_bunt con bb_type (123,929 como pieza 67).
  Popup: cuota, xwOBA, AVG (hits/BIP), EV/ángulo/distancia medios.
- Por bateador (300+ BIP) y lanzador (300+ BIP): popup%, xwOBA,
  HR%, GB%. Correlaciones entre perfiles.
- Persistencia split-half (BIP alternos por fecha): popup% bateador
  y lanzador vs xwOBA/HR% como referencia. ¿Talento o ruido?
- Por tipo de lanzamiento (cuota popup por BIP de ese tipo), conteo
  (bolas/strikes), mano (stand x p_throws) y ángulo (>=50/60/70°).
- Costo: xwOBA del popup vs resto; si un bateador con popup% alto
  lo compensa con HR% (correlación).
Límites: condicional a contacto (sin ponches: el popup% es sobre BIP,
no sobre PA), solo 2026, bb_type de Savant por ángulo/EV, sin
etiqueta infield fly oficial.
Uso: python3 mlb/src/mlb_popup_profiles.py
Salida: docs/data/mlb_popup.json · Caché: mlb/cache/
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


def profile(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    pop = sum(r["bb"] == "popup" for r in sel)
    xw = [r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n": n, "popup_rate": round(pop / n, 4),
            "xwoba": round(statistics.mean(xw), 3) if xw else None,
            "hr_pct": round(sum(r["hr"] for r in sel) / n, 4),
            "gb_rate": round(sum(r["bb"] == "ground_ball" for r in sel) / n, 4),
            "hit_pct": round(sum(r["hit"] for r in sel) / n, 4)}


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
                rows.append({"batter": r["batter"], "batter_name": r["player_name"],
                             "pitcher": r["pitcher"], "bb": r["bb_type"],
                             "xwoba": num("estimated_woba_using_speedangle"),
                             "ev": num("launch_speed"), "la": num("launch_angle"),
                             "dist": num("hit_distance_sc"),
                             "hr": r["events"] == "home_run",
                             "hit": r["events"] in ("single", "double", "triple", "home_run"),
                             "pitch_type": r["pitch_type"] or "?",
                             "pitch_name": r["pitch_name"] or r["pitch_type"] or "?",
                             "balls": r["balls"], "strikes": r["strikes"],
                             "stand": r["stand"], "p_throws": r["p_throws"],
                             "date": r["game_date"]})
    rows.sort(key=lambda r: r["date"])
    pop = [r for r in rows if r["bb"] == "popup"]
    rest = [r for r in rows if r["bb"] != "popup"]
    def detail(sel):
        base = profile(sel)
        for k, key in (("ev", "ev_mean"), ("la", "la_mean"), ("dist", "dist_mean")):
            v = [r[k] for r in sel if r[k] is not None]
            base[key] = round(statistics.mean(v), 1) if v else None
        return base
    by_bb = [{"group": {"ground_ball": "Rodado", "fly_ball": "Elevado (fly)",
                        "line_drive": "Línea", "popup": "Popup"}[bb],
              **detail([r for r in rows if r["bb"] == bb])}
             for bb in ("popup", "ground_ball", "line_drive", "fly_ball")]
    # perfiles
    def profiles(key, name_fn, min_n=300):
        by = defaultdict(list)
        for r in rows:
            by[r[key]].append(r)
        out = []
        for pid, sel in by.items():
            if len(sel) < min_n:
                continue
            name, team = name_fn(pid, sel)
            out.append({"player": name, "team": team, **profile(sel)})
        out.sort(key=lambda r: -r["popup_rate"])
        return out, by
    def flip(name):
        last, sep, first = name.partition(", ")
        return f"{first} {last}".strip() if sep else name
    batters, by_b = profiles("batter", lambda pid, sel: (flip(sel[0]["batter_name"]), ""))
    pitchers, by_p = profiles("pitcher", lambda pid, sel: names.get(pid, (f"id {pid}", "?")))
    # persistencia split-half
    def persistence(by, min_n=300):
        halves = [(profile(sel[0::2]), profile(sel[1::2]))
                  for sel in by.values() if len(sel) >= min_n]
        return {k: {"r": corr([(a[k], b[k]) for a, b in halves]),
                    "players": len(halves)}
                for k in ("popup_rate", "xwoba", "hr_pct", "gb_rate")}
    persist_b = persistence(by_b)
    persist_p = persistence(by_p)
    correlations = {
        "batter_popup_vs_xwoba": corr([(b["popup_rate"], b["xwoba"]) for b in batters]),
        "batter_popup_vs_hr": corr([(b["popup_rate"], b["hr_pct"]) for b in batters]),
        "batter_popup_vs_gb": corr([(b["popup_rate"], b["gb_rate"]) for b in batters]),
        "pitcher_popup_vs_xwoba": corr([(p["popup_rate"], p["xwoba"]) for p in pitchers]),
        "pitcher_popup_vs_hr": corr([(p["popup_rate"], p["hr_pct"]) for p in pitchers]),
        "pitcher_popup_vs_gb": corr([(p["popup_rate"], p["gb_rate"]) for p in pitchers]),
    }
    # tipo de lanzamiento / conteo / mano / ángulo
    pitch_rows = []
    by_pitch = defaultdict(list)
    for r in rows:
        by_pitch[r["pitch_name"]].append(r)
    for name, sel in sorted(by_pitch.items(), key=lambda kv: -len(kv[1])):
        if len(sel) >= 1000:
            pitch_rows.append({"group": name, **profile(sel)})
    pitch_rows.sort(key=lambda r: -r["popup_rate"])
    count_rows = [{"group": f"{b}-{s}", **profile([r for r in rows if r["balls"] == b and r["strikes"] == s])}
                  for b in "0123" for s in "012"]
    hand_rows = [{"group": f"{s} vs {t}", **profile([r for r in rows if r["stand"] == s and r["p_throws"] == t])}
                 for s in "LR" for t in "LR"]
    angle_rows = [{"group": f"Ángulo ≥{a}°",
                   **profile([r for r in rows if r["la"] is not None and r["la"] >= a])}
                  for a in (40, 50, 60, 70)]
    out = {"meta": {"source": "Baseball Savant / Statcast, caché BIP 2026",
                    "bip": len(rows), "popups": len(pop),
                    "batters_300": len(batters), "pitchers_300": len(pitchers),
                    "limit_label": "Condicional a contacto, solo 2026: popup% sobre BIP, no sobre PA (sin ponches). bb_type popup de Savant como proxy de infield fly; sin etiqueta oficial en la caché.",
                    "method": "Popup% por bateador/lanzador 300+ BIP; split-half BIP alternos; correlaciones entre perfiles; tipo de lanzamiento/conteo/mano/ángulo."},
           "by_bb_type": by_bb, "popup_detail": detail(pop), "rest_detail": detail(rest),
           "batters": batters, "pitchers": pitchers,
           "persistence_batter": persist_b, "persistence_pitcher": persist_p,
           "correlations": correlations, "by_pitch_type": pitch_rows,
           "by_count": count_rows, "by_hand": hand_rows, "by_angle": angle_rows}
    dest = REPO / "docs/data/mlb_popup.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bip", len(rows), "popups", len(pop), round(len(pop) / len(rows), 4))
    print(by_bb); print("persist batter", persist_b); print("persist pitcher", persist_p)
    print(correlations)
    print("batters high", [(b["player"], b["popup_rate"], b["xwoba"], b["hr_pct"]) for b in batters[:6]])
    print("batters low", [(b["player"], b["popup_rate"], b["xwoba"]) for b in batters[-6:]])
    print("pitchers high", [(p["player"], p["popup_rate"], p["xwoba"]) for p in pitchers[:6]])
    print("pitchers low", [(p["player"], p["popup_rate"], p["xwoba"]) for p in pitchers[-6:]])
    print(pitch_rows); print(count_rows); print(hand_rows); print(angle_rows)
    print("->", dest)


if __name__ == "__main__":
    main()
