#!/usr/bin/env python3
"""
Despejes NFL: valor de campo, resultados por distancia y la decisión
despejar-vs-ir en territorio propio (2021-2026, 2026 en curso).

Datos: nflverse open data (play-by-play de nflfastR), CC-BY 4.0.
EP/EPA son modelos de nflfastR, no propios; la función de valor EP1 y
la logística de conversión son propias, como en la pieza 8.

Verificación de campos: play_type=punt (11,998 REG) con kick_distance,
return_yards, touchback, punt_inside_twenty/in_endzone/out_of_bounds/
downed/fair_catch/blocked, punter_player_name y ep/epa. La posición
inicial rival se lee de la primera jugada de scrimmage posterior del
rival en el mismo partido.

Método (propio, declarado)
--------------------------
- EP1(y): ep medio en 1º y 10 a y yardas de la end zone, suavizado ±3.
- P(convertir|d): logística propia sobre intentos reales de ir en 4º.
- Resultado del despeje por franja de yardline_100: bruto, retorno,
  neto de campo (yardline inicial menos yardas que le quedan al rival
  tras el cambio, con touchback incluido en la posición real),
  touchback %, dentro de la 20 %, fair catch %, bloqueado.
- Valor del despeje desde y: media empírica de -(ep de la primera
  jugada rival tras el despeje), por yarda suavizada; si cierra la
  mitad, 0 (declarado, como pieza 8).
- Decisión en territorio propio (yardline_100>=55), contexto neutral
  (cuartos 1-3 o 4º con >10 min, marcador -16..+16): ir (pase/carrera)
  vs despejar; EV de ir con ganancia exactamente d (conservador).
  Cuota que despeja cuando el modelo dice ir, y EP dejado por decisión.
- Pateadores (mín. 100 despejes): neto residual vs esperado por
  yardline inicial (franjas de 5), dentro-20 y touchback.

Límites: EV en puntos, no probabilidad de victoria; sin clima ni
cobertura individual; el neto mezcla pateador, cobertura y retornador.

Uso: python3 nfl/src/nfl_punt_decisions.py [--refresh]
Salida: docs/data/nfl_punt_decisions.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
RELEASE = "https://github.com/nflverse/nflverse-data/releases/download"
SEASONS = list(range(2021, 2027))


def download(season, refresh):
    dest = CACHE / f"play_by_play_{season}.csv.gz"
    if dest.exists() and not refresh:
        return dest
    CACHE.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(f"{RELEASE}/pbp/play_by_play_{season}.csv.gz",
                                 headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    return dest


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def logistic_fit(xs, ys):
    a = b = 0.0
    for _ in range(100):
        ga = gb = haa = hab = hbb = 0.0
        for x, y in zip(xs, ys):
            p = 1 / (1 + math.exp(-(a + b * x))); w = max(p * (1 - p), 1e-9)
            ga += y - p; gb += x * (y - p); haa += w; hab += w * x; hbb += w * x * x
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        a += da; b += db
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    return a, b


def smooth(series, half=3):
    return {k: sum(v for j, v in series.items() if abs(j - k) <= half) /
            sum(1 for j in series if abs(j - k) <= half) for k in series}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    rows = []
    for season in SEASONS:
        with gzip.open(download(season, args.refresh), "rt", encoding="utf-8") as f:
            rows += [r for r in csv.DictReader(f) if r["season_type"] == "REG"]
    rows.sort(key=lambda r: (r["game_id"], num(r["play_id"]) or 0))
    dates = [r["game_date"] for r in rows if r["game_date"]]

    # EP1(y)
    ep_sum, ep_n = defaultdict(float), defaultdict(int)
    for r in rows:
        if r["down"] == "1" and r["ydstogo"] == "10":
            y, ep = num(r["yardline_100"]), num(r["ep"])
            if y and ep is not None:
                ep_sum[int(y)] += ep; ep_n[int(y)] += 1
    ep1_raw = {y: ep_sum[y] / ep_n[y] for y in ep_sum if ep_n[y] >= 20}
    ep1 = smooth(ep1_raw)
    def EP1(y):
        y = int(max(1, min(99, round(y))))
        return ep1.get(y, ep1[min(ep1, key=lambda k: abs(k - y))])

    # conversión 4º down
    go_rows = [r for r in rows if r["down"] == "4" and r["play_type"] in ("pass", "run")
               and num(r["ydstogo"])]
    a, b = logistic_fit([num(r["ydstogo"]) for r in go_rows],
                        [1 if r["fourth_down_converted"] == "1" else 0 for r in go_rows])
    p_conv = lambda d: 1 / (1 + math.exp(-(a + b * d)))

    # despejes + posición rival siguiente
    punts = []
    for i, r in enumerate(rows):
        if r["play_type"] != "punt":
            continue
        opp_start = opp_ep = None
        for nxt in rows[i + 1:i + 12]:
            if nxt["game_id"] != r["game_id"]:
                break
            if nxt["posteam"] == r["defteam"] and nxt["play_type"] in ("pass", "run", "punt", "field_goal"):
                opp_start, opp_ep = num(nxt["yardline_100"]), num(nxt["ep"])
                break
        y = num(r["yardline_100"])
        punts.append({"y": y, "kick": num(r["kick_distance"]) or 0,
                      "ret": num(r["return_yards"]) or 0,
                      "touchback": r["touchback"] == "1",
                      "inside20": r["punt_inside_twenty"] == "1",
                      "fair": r["punt_fair_catch"] == "1",
                      "oob": r["punt_out_of_bounds"] == "1",
                      "downed": r["punt_downed"] == "1",
                      "blocked": r["punt_blocked"] == "1",
                      "punter": r["punter_player_name"], "team": r["posteam"],
                      "season": int(r["season"]),
                      "opp_start": opp_start,
                      "net_field": (y - (100 - opp_start)) if (y and opp_start) else None,
                      "punt_value": (-opp_ep) if opp_ep is not None else 0.0})
    # valor del despeje por yarda (suavizado)
    val_sum, val_n = defaultdict(float), defaultdict(int)
    for p in punts:
        if p["y"]:
            val_sum[int(p["y"])] += p["punt_value"]; val_n[int(p["y"])] += 1
    punt_val = smooth({y: val_sum[y] / val_n[y] for y in val_sum if val_n[y] >= 15}, 4)
    def PUNT_EV(y):
        y = int(max(1, min(99, round(y))))
        return punt_val.get(y, punt_val[min(punt_val, key=lambda k: abs(k - y))])

    def punt_agg(rs, label):
        nets = [p["net_field"] for p in rs if p["net_field"] is not None]
        return {"group": label, "n": len(rs),
                "gross": round(statistics.mean(p["kick"] for p in rs), 1),
                "return_yards": round(statistics.mean(p["ret"] for p in rs), 1),
                "net_field": round(statistics.mean(nets), 1) if nets else None,
                "opp_start_yardline": round(statistics.mean(
                    [p["opp_start"] for p in rs if p["opp_start"]]), 1),
                "touchback_pct": round(statistics.mean(p["touchback"] for p in rs), 3),
                "inside20_pct": round(statistics.mean(p["inside20"] for p in rs), 3),
                "fair_catch_pct": round(statistics.mean(p["fair"] for p in rs), 3),
                "blocked": sum(p["blocked"] for p in rs)}
    bands = [(90, 99, "Propia 1–10 (y 90–99)"), (80, 89, "Propia 11–20 (y 80–89)"),
             (70, 79, "Propia 21–30 (y 70–79)"), (60, 69, "Propia 31–40 (y 60–69)"),
             (50, 59, "Propia 41–50 (y 50–59)"), (40, 49, "Rival 49–40 (y 40–49)"),
             (1, 39, "Rival 39 o menos (y ≤39)")]
    by_band = [punt_agg([p for p in punts if lo <= (p["y"] or 0) <= hi], label)
               for lo, hi, label in bands]
    by_band = [r for r in by_band if r["n"]]

    # decisiones territorio propio, contexto neutral
    decisions = []
    for r in rows:
        if r["down"] != "4":
            continue
        y, d = num(r["yardline_100"]), num(r["ydstogo"])
        if not y or not d or y < 55:
            continue
        q, secs = int(r["qtr"] or 0), num(r["game_seconds_remaining"]) or 0
        score_diff = num(r["score_differential"]) or 0
        neutral = (q <= 3 or secs > 600) and -16 <= score_diff <= 16
        if not neutral:
            continue
        kind = "go" if r["play_type"] in ("pass", "run") else \
               "punt" if r["play_type"] == "punt" else \
               "fg" if r["play_type"] == "field_goal" else None
        if not kind:
            continue
        go_ev = p_conv(d) * EP1(y - d) + (1 - p_conv(d)) * (-EP1(100 - y))
        punt_ev = PUNT_EV(y)
        decisions.append({"y": y, "d": d, "kind": kind, "go_ev": go_ev,
                          "punt_ev": punt_ev, "model_go": go_ev > punt_ev,
                          "ep_left": max(0.0, go_ev - punt_ev) if kind == "punt" else 0.0})
    def dec_agg(rs, label):
        n = len(rs)
        if not n:
            return {"group": label, "n": 0}
        mg = [r for r in rs if r["model_go"]]
        return {"group": label, "n": n,
                "go_pct": round(statistics.mean(r["kind"] == "go" for r in rs), 3),
                "punt_pct": round(statistics.mean(r["kind"] == "punt" for r in rs), 3),
                "model_go_pct": round(len(mg) / n, 3),
                "punt_when_model_go_pct": round(
                    statistics.mean(r["kind"] == "punt" for r in mg), 3) if mg else None,
                "ep_left_per_decision": round(statistics.mean(r["ep_left"] for r in rs), 3)}
    by_d = [dec_agg([r for r in decisions if r["d"] == d], f"4ª y {d}") for d in (1, 2, 3)]
    by_d.append(dec_agg([r for r in decisions if r["d"] >= 4], "4ª y 4+"))
    by_y = [dec_agg([r for r in decisions if lo <= r["y"] <= hi], label)
            for lo, hi, label in [(55, 64, "Propia 45–36 (y 55–64)"),
                                  (65, 74, "Propia 35–26 (y 65–74)"),
                                  (75, 84, "Propia 25–16 (y 75–84)"),
                                  (85, 99, "Propia 15–1 (y 85–99)")]]
    # pateadores: neto residual vs franja de 5 yardas
    band_net = {}
    for lo in range(0, 100, 5):
        rs = [p["net_field"] for p in punts if p["net_field"] is not None
              and lo <= (p["y"] or 0) < lo + 5]
        if len(rs) >= 30:
            band_net[lo] = statistics.mean(rs)
    by_punter = defaultdict(list)
    for p in punts:
        if p["punter"] and p["net_field"] is not None:
            by_punter[p["punter"]].append(p)
    punters = []
    for name, rs in by_punter.items():
        if len(rs) < 100:
            continue
        resid = [p["net_field"] - band_net.get(int(p["y"] // 5) * 5, p["net_field"])
                 for p in rs]
        punters.append({"punter": name, "punts": len(rs),
                        "gross": round(statistics.mean(p["kick"] for p in rs), 1),
                        "net_field": round(statistics.mean(p["net_field"] for p in rs), 1),
                        "net_residual": round(statistics.mean(resid), 2),
                        "net_residual_shrunk": round(sum(resid) / (len(rs) + 100), 2),
                        "inside20_pct": round(statistics.mean(p["inside20"] for p in rs), 3),
                        "touchback_pct": round(statistics.mean(p["touchback"] for p in rs), 3),
                        "avg_y": round(statistics.mean(p["y"] for p in rs), 1)})
    punters.sort(key=lambda r: -r["net_residual_shrunk"])
    out = {"meta": {"source": "nflverse/nflfastR play-by-play, CC-BY 4.0",
                    "seasons": SEASONS, "season_2026_in_progress": True,
                    "date_range": [min(dates), max(dates)], "punts": len(punts),
                    "decisions_own_territory_neutral": len(decisions),
                    "conversion_logistic": {"intercept": round(a, 3), "slope_per_yard": round(b, 3)},
                    "definition": "EV en puntos (EP de nflfastR); ir gana exactamente d; contexto neutral pieza 8",
                    "overall": punt_agg(punts, "Todos")},
           "punts_by_band": by_band, "decisions_by_distance": by_d,
           "decisions_by_yardline": by_y, "decisions_overall": dec_agg(decisions, "Todas"),
           "punters_min100": punters,
           "ep1_curve": [{"yardline_100": y, "ep": round(EP1(y), 3)} for y in range(5, 100, 5)],
           "punt_value_curve": [{"yardline_100": y, "ev": round(PUNT_EV(y), 3)}
                                for y in range(35, 100, 5)]}
    dest = REPO / "docs/data/nfl_punt_decisions.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("punts", len(punts), out["meta"]["overall"])
    print("bands", by_band)
    print("decisions", len(decisions), out["decisions_overall"])
    print("by_d", by_d); print("by_y", by_y)
    print("punters top", punters[:4]); print("bottom", punters[-4:])
    print("->", dest.relative_to(REPO))


if __name__ == "__main__":
    main()
