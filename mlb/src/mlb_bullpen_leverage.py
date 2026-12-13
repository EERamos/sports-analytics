#!/usr/bin/env python3
"""
MLB: bullpen y leverage (proxy) sobre bolas en juego — Statcast 2026.

Datos: Baseball Savant / Statcast (MLB), caché local de la pieza 5
(mlb/cache/statcast_2026-*.csv.gz, gitignored) + nombres desde la caché
del leaderboard de la pieza 16 (pitch_arsenal_2026.csv).

Límite central, declarado en la página: la caché solo trae BOLAS EN
JUEGO (bb_type ground/line/fly/popup). No hay ponches, bases ni conteos
completos: todo es "xwOBA permitido CUANDO hay contacto", no el
rendimiento total del relevista. Quien poncha mucho sale peor aquí de
lo que es, porque sus outs sin contacto no existen en la caché.

Método (propio, declarado)
--------------------------
- Rol proxy: "abridor" = primer lanzador con bola en juego de su equipo
  en el partido; "bullpen" = el resto. Un abridor retirado antes de
  permitir contacto (raro) clasificaría mal: declarado.
- Leverage proxy propio (NO es el Leverage Index de FanGraphs, que
  exige tabla de win expectancy no presente en la caché):
  alta = inning 7+ y diferencia <=2; media-alta = 7+ y 3-4;
  media = innings 1-6 y <=2; baja = resto. Estado al inicio del turno
  (bat_score/fld_score de Statcast).
- Métricas por rol x leverage y por relevista/equipo: n de bolas en
  juego, xwOBA permitido (estimated_woba_using_speedangle), wOBA real,
  HR%, hit%, EV media y hard-hit% (>=95 mph). Sac bunts fuera.
- Relevistas cualificados: 150+ bolas en juego; también su corte en
  leverage alta (muestra menor, declarada).

Uso: python3 mlb/src/mlb_bullpen_leverage.py [--season 2026]
Salida: docs/data/mlb_bullpen_leverage.json · Solo biblioteca estándar.
Requiere la caché de la pieza 5 (mlb_exit_velocity.py la descarga).
"""
from __future__ import annotations
import argparse, csv, gzip, json
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
HITS = {"single", "double", "triple", "home_run"}


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def leverage(r):
    inn, diff = int(r["inning"]), abs(int(r["bat_score"]) - int(r["fld_score"]))
    if inn >= 7 and diff <= 2:
        return "alta"
    if inn >= 7 and diff <= 4:
        return "media-alta"
    if inn <= 6 and diff <= 2:
        return "media"
    return "baja"


def finish(c):
    n = c["n"]
    return {"bip": n,
            "xwoba_allowed": round(c["xw"] / c["xw_n"], 3) if c["xw_n"] else None,
            "woba_allowed": round(c["w"] / n, 3) if n else None,
            "hr_pct": round(c["hr"] / n, 4) if n else None,
            "hit_pct": round(c["hit"] / n, 3) if n else None,
            "ev_mean": round(c["ev"] / c["ev_n"], 1) if c["ev_n"] else None,
            "hard_hit_pct": round(c["hard"] / c["ev_n"], 3) if c["ev_n"] else None}


def add(c, r):
    xw, w, ev = (fnum(r["estimated_woba_using_speedangle"]),
                 fnum(r["woba_value"]), fnum(r["launch_speed"]))
    c["n"] += 1; c["w"] += w or 0
    c["hr"] += r["events"] == "home_run"; c["hit"] += r["events"] in HITS
    if xw is not None:
        c["xw"] += xw; c["xw_n"] += 1
    if ev is not None:
        c["ev"] += ev; c["ev_n"] += 1; c["hard"] += ev >= 95


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--season", type=int, default=2026)
    args = ap.parse_args()
    files = sorted(CACHE.glob(f"statcast_{args.season}-*.csv.gz"))
    if not files:
        raise SystemExit("Sin caché Statcast: corre antes mlb/src/mlb_exit_velocity.py")
    rows = []
    for path in files:
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
            rows.extend(csv.DictReader(f))
    rows = [r for r in rows if r["events"] != "sac_bunt"]
    # nombres desde leaderboard pieza 16 (player_id -> nombre, equipo)
    names = {}
    arsenal = CACHE / f"pitch_arsenal_{args.season}.csv"
    if arsenal.exists():
        with open(arsenal, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last, _, first = r["last_name, first_name"].partition(", ")
                names[r["player_id"]] = (f"{first} {last}".strip(), r["team_name_alt"])
    # abridor proxy: primer lanzador con BIP por partido+equipo defensivo
    starter = {}
    for r in sorted(rows, key=lambda r: (r["game_pk"], int(r["at_bat_number"] or 0),
                                         int(r["pitch_number"] or 0))):
        fld = r["home_team"] if r["inning_topbot"] == "Top" else r["away_team"]
        starter.setdefault((r["game_pk"], fld), r["pitcher"])

    agg, reliever, team_pen, inning_role = (defaultdict(Counter), defaultdict(Counter),
                                            defaultdict(Counter), defaultdict(Counter))
    dates = []
    for r in rows:
        dates.append(r["game_date"])
        fld = r["home_team"] if r["inning_topbot"] == "Top" else r["away_team"]
        role = "abridor" if starter[(r["game_pk"], fld)] == r["pitcher"] else "bullpen"
        lev = leverage(r)
        for c in (agg[(role, lev)], agg[(role, "todas")], agg[("todos", lev)]):
            add(c, r)
        inning_role[min(int(r["inning"]), 10)][role] += 1
        if role == "bullpen":
            add(reliever[r["pitcher"]], r); add(team_pen[fld], r)
            if lev == "alta":
                add(reliever[(r["pitcher"], "alta")], r)
                add(team_pen[(fld, "alta")], r)
    relievers = []
    for pid, c in reliever.items():
        if isinstance(pid, tuple) or c["n"] < 150:
            continue
        hi = reliever.get((pid, "alta"), Counter())
        name, team = names.get(pid, (f"id {pid}", "?"))
        relievers.append({"pitcher": name, "pitcher_id": pid, "team": team,
                          **finish(c),
                          "high_lev_bip": hi["n"],
                          "high_lev_share": round(hi["n"] / c["n"], 3),
                          "high_lev_xwoba": round(hi["xw"] / hi["xw_n"], 3) if hi["xw_n"] else None})
    relievers.sort(key=lambda r: r["xwoba_allowed"])
    teams = []
    for t, c in team_pen.items():
        if isinstance(t, tuple):
            continue
        hi = team_pen.get((t, "alta"), Counter())
        teams.append({"team": t, **finish(c), "high_lev_bip": hi["n"],
                      "high_lev_share": round(hi["n"] / c["n"], 3),
                      "high_lev_xwoba": round(hi["xw"] / hi["xw_n"], 3) if hi["xw_n"] else None})
    teams.sort(key=lambda r: r["high_lev_xwoba"])
    out = {
        "meta": {
            "source": "Baseball Savant / Statcast (MLB), caché local pieza 5",
            "season": args.season, "date_range": [min(dates), max(dates)],
            "bip_total": len(rows), "games": len({r["game_pk"] for r in rows}),
            "cache_limit": "SOLO bolas en juego: sin ponches/bases. xwOBA permitido "
                           "condicional a contacto, no rendimiento total.",
            "role_proxy": "Abridor = primer lanzador con bola en juego de su equipo "
                          "en el partido; bullpen = resto.",
            "leverage_proxy": "alta: inning 7+ y dif<=2; media-alta: 7+ y 3-4; "
                              "media: 1-6 y <=2; baja: resto. NO es Leverage Index.",
            "names_from": "caché leaderboard pitch-arsenal (pieza 16)" if names else "sin nombres",
        },
        "role_x_leverage": [{"role": role, "leverage": lev, **finish(agg[(role, lev)])}
                            for role in ("abridor", "bullpen", "todos")
                            for lev in ("alta", "media-alta", "media", "baja", "todas")
                            if (role, lev) in agg],
        "bullpen_share_by_inning": [
            {"inning": i, "bip": sum(inning_role[i].values()),
             "bullpen_share": round(inning_role[i]["bullpen"] / sum(inning_role[i].values()), 3)}
            for i in sorted(inning_role)],
        "relievers_min150_bip": relievers,
        "teams_bullpen_by_high_lev_xwoba": teams,
    }
    dest = REPO / "docs" / "data" / "mlb_bullpen_leverage.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(rows):,} BIP {min(dates)}..{max(dates)}, "
          f"{len(relievers)} relevistas 150+ BIP")
    for row in out["role_x_leverage"]:
        if row["leverage"] in ("alta", "todas"):
            print(f"  {row['role']} {row['leverage']}: n={row['bip']:,} "
                  f"xwOBA {row['xwoba_allowed']} HR% {row['hr_pct']}")
    print("Relevistas xwOBA bajo:", [(r["pitcher"], r["team"], r["bip"],
          r["xwoba_allowed"], r["high_lev_xwoba"]) for r in relievers[:8]])
    print("Equipos bullpen alta:", [(r["team"], r["high_lev_xwoba"],
          r["high_lev_share"]) for r in teams[:8]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
