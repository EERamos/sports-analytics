#!/usr/bin/env python3
"""
MLB: proxies de framing del catcher — Statcast 2026 (caché BIP).

Datos: Baseball Savant / Statcast (MLB), caché local de la pieza 5
(mlb/cache/statcast_2026-*.csv.gz, gitignored).

Límite central, declarado en la página: la caché solo trae BOLAS EN
JUEGO (description=hit_into_play en el 100% de filas verificadas). No hay
lanzamientos tomados (called strike/ball), así que NO se puede medir
framing de verdad (strikes robados en el borde) ni runs de framing.
Esto es un PROXY de localización/contacto, rotulado como tal:
dónde caen los lanzamientos puestos en juego con cada catcher detrás
(borde vs corazón vs fuera) y qué contacto permiten. Un catcher que
"enmarca" bien podría además inducir swings distintos: no observable
aquí. Quien afirme framing con esta caché estaría inventando.

Método (propio, declarado)
--------------------------
- Catcher = fielder_2 de Statcast; equipo defensivo inferido de
  inning_topbot (Top=local defiende, Bot=visitante). La caché NO trae
  nombres de catcher: se reporta ID de Statcast + equipo principal.
  No se inventan nombres.
- Localización con plate_x/plate_z y sz_top/sz_bot del bateador:
  corazón = |plate_x|<=0.50 ft y z normalizada 0.25-0.75;
  borde (shadow) = a <=0.25 ft de un límite de la zona
  (|plate_x| en [0.46,0.96] o z_norm en [-0.15,0.15] u [0.85,1.15])
  sin ser corazón; fuera = más allá (chase puesto en juego);
  resto_dentro = dentro sin ser corazón ni borde.
- Por catcher (1,000+ BIP, sac bunts fuera): cuota borde/fuera/corazón,
  xwOBA permitido total y en el borde, HR%.
- Ajuste por pitcher (proxy dentro de pitcher): para pitchers con 300+
  BIP y 2+ catchers de 100+ BIP, desviación del catcher vs la media de
  ese pitcher en cuota de borde y xwOBA; promedio ponderado por BIP.
  Reduce el confusor "catcher de un as", no lo elimina (rivales/parques).
- Persistencia split-half por game_pk par/impar: cuota de borde y xwOBA.

Uso: python3 mlb/src/mlb_catcher_framing_proxy.py [--season 2026]
Salida: docs/data/mlb_catcher_framing_proxy.json · Solo biblioteca estándar.
Requiere la caché de la pieza 5 (mlb_exit_velocity.py la descarga).
"""
from __future__ import annotations
import argparse, csv, glob, gzip, json, math, statistics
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
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def location(r):
    px, pz, top, bot = (fnum(r["plate_x"]), fnum(r["plate_z"]),
                        fnum(r["sz_top"]), fnum(r["sz_bot"]))
    if None in (px, pz, top, bot) or top <= bot:
        return None
    zn = (pz - bot) / (top - bot)
    ax = abs(px)
    if ax <= 0.50 and 0.25 <= zn <= 0.75:
        return "corazon"
    if ax > 0.96 or zn < -0.15 or zn > 1.15:
        return "fuera"
    if ax >= 0.46 or zn <= 0.15 or zn >= 0.85:
        return "borde"
    return "resto_dentro"


def finish(c):
    n = c["n"]
    return {"bip": n,
            "edge_share": round(c["borde"] / n, 4) if n else None,
            "outside_share": round(c["fuera"] / n, 4) if n else None,
            "heart_share": round(c["corazon"] / n, 4) if n else None,
            "xwoba_allowed": round(c["xw"] / c["xw_n"], 3) if c["xw_n"] else None,
            "xwoba_edge": round(c["xw_borde"] / c["xw_borde_n"], 3) if c["xw_borde_n"] else None,
            "hr_pct": round(c["hr"] / n, 4) if n else None}


def add(c, r, loc):
    xw = fnum(r["estimated_woba_using_speedangle"])
    c["n"] += 1; c[loc] += 1; c["hr"] += r["events"] == "home_run"
    if xw is not None:
        c["xw"] += xw; c["xw_n"] += 1
        if loc == "borde":
            c["xw_borde"] += xw; c["xw_borde_n"] += 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--season", type=int, default=2026)
    args = ap.parse_args()
    files = sorted(glob.glob(str(CACHE / f"statcast_{args.season}-*.csv.gz")))
    if not files:
        raise SystemExit("Sin caché Statcast: corre antes mlb/src/mlb_exit_velocity.py")
    league, by_loc = Counter(), defaultdict(Counter)
    catcher, catcher_team = defaultdict(Counter), defaultdict(Counter)
    pitcher, pitcher_catcher = defaultdict(Counter), defaultdict(Counter)
    halves = defaultdict(lambda: defaultdict(Counter))
    total_rows = taken = no_loc = sac_bunts = 0
    dates = []
    for fn in files:
        with gzip.open(fn, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total_rows += 1
                if r["description"] != "hit_into_play":
                    taken += 1
                if r["events"] == "sac_bunt":
                    sac_bunts += 1; continue
                loc = location(r)
                if loc is None:
                    no_loc += 1; continue
                dates.append(r["game_date"])
                cid = r["fielder_2"] or "?"
                team = r["home_team"] if r["inning_topbot"] == "Top" else r["away_team"]
                for c in (league, by_loc[loc], catcher[cid],
                          pitcher[r["pitcher"]], pitcher_catcher[(r["pitcher"], cid)],
                          halves[cid][int(r["game_pk"] or 0) % 2]):
                    add(c, r, loc)
                catcher_team[cid][team] += 1
    # Ajuste dentro de pitcher
    adj = defaultdict(Counter)
    pitchers_used = 0
    for pid, pc in pitcher.items():
        pairs = [(cid, c) for (p, cid), c in pitcher_catcher.items()
                 if p == pid and c["n"] >= 100]
        if pc["n"] >= 300 and len(pairs) >= 2:
            pitchers_used += 1
            base_edge = pc["borde"] / pc["n"]
            base_xw = pc["xw"] / pc["xw_n"] if pc["xw_n"] else None
            for cid, c in pairs:
                a = adj[cid]
                a["n"] += c["n"]
                a["edge_dev"] += c["n"] * (c["borde"] / c["n"] - base_edge)
                if base_xw is not None and c["xw_n"]:
                    a["xw_dev"] += c["n"] * (c["xw"] / c["xw_n"] - base_xw)
    catchers = []
    for cid, c in catcher.items():
        if c["n"] >= 1000:
            a = adj[cid]
            catchers.append({"catcher_id": cid,
                             "main_team": catcher_team[cid].most_common(1)[0][0],
                             **finish(c),
                             "edge_share_dev_vs_pitcher_pp": round(100 * a["edge_dev"] / a["n"], 2) if a["n"] else None,
                             "xwoba_dev_vs_pitcher": round(a["xw_dev"] / a["n"], 3) if a["n"] else None,
                             "adjusted_bip": a["n"]})
    catchers.sort(key=lambda r: -(r["edge_share"] or 0))
    split = {"edge": [], "xw": []}
    for cid, hh in halves.items():
        if hh[0]["n"] >= 500 and hh[1]["n"] >= 500:
            split["edge"].append((hh[0]["borde"] / hh[0]["n"], hh[1]["borde"] / hh[1]["n"]))
            if hh[0]["xw_n"] and hh[1]["xw_n"]:
                split["xw"].append((hh[0]["xw"] / hh[0]["xw_n"], hh[1]["xw"] / hh[1]["xw_n"]))
    out = {
        "meta": {"season": args.season, "cache_rows": total_rows,
                 "taken_pitches_in_cache": taken,
                 "sac_bunts_excluded": sac_bunts, "no_location_excluded": no_loc,
                 "bip_analyzed": league["n"], "date_min": min(dates), "date_max": max(dates),
                 "catchers_total": len(catcher), "catchers_min1000": len(catchers),
                 "pitchers_in_within_adjustment": pitchers_used,
                 "source": "Baseball Savant / Statcast (MLB), caché BIP pieza 5",
                 "blocker": "La caché solo trae bolas en juego: cero lanzamientos tomados, "
                            "sin called strikes/balls. NO mide framing ni runs de framing; "
                            "proxy de localización/contacto por catcher (fielder_2, sin nombres en caché).",
                 "definition": "Corazón |plate_x|<=0.50 y z_norm 0.25-0.75; borde a <=0.25ft de un "
                               "límite sin ser corazón; fuera más allá; resto_dentro el resto."},
        "league": finish(league),
        "by_location": {k: finish(by_loc[k]) for k in ("corazon", "borde", "resto_dentro", "fuera")},
        "catchers_min1000": catchers,
        "correlations_catchers": {
            "edge_share_vs_xwoba": corr([c["edge_share"] for c in catchers],
                                        [c["xwoba_allowed"] for c in catchers]),
            "outside_share_vs_xwoba": corr([c["outside_share"] for c in catchers],
                                           [c["xwoba_allowed"] for c in catchers]),
            "note": "Entre catchers 1,000+ BIP; confusor pitcher/parque/rival presente."},
        "split_half_persistence": {
            "catchers_both_halves_500": len(split["edge"]),
            "edge_share_corr": corr([x for x, _ in split["edge"]], [y for _, y in split["edge"]]),
            "xwoba_corr": corr([x for x, _ in split["xw"]], [y for _, y in split["xw"]])},
    }
    dest = REPO / "docs" / "data" / "mlb_catcher_framing_proxy.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False, indent=1))
    print(out["league"]); print(out["by_location"])
    print(catchers[:6]); print(catchers[-4:])
    print(out["correlations_catchers"], out["split_half_persistence"]); print("->", dest)


if __name__ == "__main__":
    main()
