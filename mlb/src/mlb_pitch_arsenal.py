#!/usr/bin/env python3
"""
MLB: arsenal y whiff por lanzamiento, Statcast 2026.

Datos: Baseball Savant / Statcast (MLB, con atribución).
  https://baseballsavant.mlb.com/leaderboard/pitch-arsenal-stats

Por qué leaderboard y no pitch-by-pitch: Statcast Search corta el CSV en
25,000 filas por petición (verificado: una semana de septiembre 2026
devuelve exactamente 25,000), así que bajar los ~712 mil lanzamientos de
la temporada exigiría ~90 ventanas de 2 días. El leaderboard oficial de
arsenal trae el agregado por lanzador x tipo de lanzamiento de la
temporada regular completa (min=1: 3,738 filas, 711,586 lanzamientos).
Definiciones de Savant: whiff% = swings fallados / swings; put_away% =
ponches / lanzamientos con 2 strikes; run_value_per_100 = valor en
carreras por 100 lanzamientos (positivo = carreras evitadas, bueno para el
lanzador; https://baseballsavant.mlb.com/leaderboard/swing-take).
Se cruza con la caché pitch-by-pitch de bolas en juego de la pieza 5
(mlb/cache/, solo hit_into_play) para EV/xwOBA permitidos por
lanzador x lanzamiento, uniendo por pitcher id (player_name en esa
caché es el BATEADOR; el nombre del lanzador viene del leaderboard).

Método (propio): agregados de liga ponderados por lanzamientos (whiff
ponderado por swings estimados no disponible: se pondera por
lanzamientos y se declara); rankings con mínimos (300 lanzamientos del
tipo para whiff; 1,000 totales para arsenal); diversidad de arsenal =
entropía de Shannon del uso (bits) y nº de lanzamientos con uso >=10%.

Uso: python3 mlb/src/mlb_pitch_arsenal.py [--season 2026] [--refresh]
Salida: docs/data/mlb_pitch_arsenal.json · Caché: mlb/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, csv, gzip, io, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
URL = ("https://baseballsavant.mlb.com/leaderboard/pitch-arsenal-stats"
       "?year={season}&type=&team=&min=1&csv=true")
ES = {"4-Seam Fastball": "Recta de 4 costuras", "Sinker": "Sinker",
      "Slider": "Slider", "Sweeper": "Sweeper", "Curveball": "Curva",
      "Changeup": "Cambio", "Cutter": "Cutter", "Split-Finger": "Splitter",
      "Knuckle Curve": "Curva de nudillos", "Slurve": "Slurve",
      "Knuckleball": "Nudillos", "Forkball": "Forkball"}


def fetch(season: int, refresh: bool) -> list[dict]:
    dest = CACHE / f"pitch_arsenal_{season}.csv"
    if dest.exists() and not refresh:
        text = dest.read_text(encoding="utf-8")
    else:
        req = urllib.request.Request(URL.format(season=season),
                                     headers={"User-Agent": "Mozilla/5.0 sports-analytics/0.1"})
        with urllib.request.urlopen(req, timeout=120) as r:
            text = r.read().decode("utf-8-sig")
        CACHE.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    if len(rows) < 100:
        raise RuntimeError(f"Leaderboard vacío o truncado: {len(rows)} filas")
    return rows


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def wmean(pairs):
    pairs = [(v, w) for v, w in pairs if v is not None and w]
    return round(sum(v * w for v, w in pairs) / sum(w for _, w in pairs), 2) if pairs else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    rows = fetch(args.season, args.refresh)

    pitches = []
    for r in rows:
        n = num(r["pitches"])
        if not n:
            continue
        last, _, first = r["last_name, first_name"].partition(", ")
        pitches.append({
            "pitcher": f"{first} {last}".strip(), "pitcher_id": r["player_id"],
            "team": r["team_name_alt"], "pitch_type": r["pitch_type"],
            "pitch_name": r["pitch_name"], "pitch_name_es": ES.get(r["pitch_name"], r["pitch_name"]),
            "pitches": int(n), "usage_pct": num(r["pitch_usage"]),
            "whiff_pct": num(r["whiff_percent"]), "k_pct": num(r["k_percent"]),
            "put_away_pct": num(r["put_away"]),
            "run_value_per_100": num(r["run_value_per_100"]),
            "woba": num(r["woba"]), "est_woba": num(r["est_woba"]),
            "hard_hit_pct": num(r["hard_hit_percent"]), "pa": int(num(r["pa"]) or 0),
        })
    total_pitches = sum(p["pitches"] for p in pitches)

    # Liga por tipo de lanzamiento (ponderado por lanzamientos)
    by_type = defaultdict(list)
    for p in pitches:
        by_type[p["pitch_name"]].append(p)
    league = []
    for name, ps in by_type.items():
        n = sum(p["pitches"] for p in ps)
        league.append({
            "pitch_name": name, "pitch_name_es": ES.get(name, name),
            "pitchers": len(ps), "pitches": n,
            "share_pct": round(100 * n / total_pitches, 1),
            "whiff_pct_w": wmean([(p["whiff_pct"], p["pitches"]) for p in ps]),
            "k_pct_w": wmean([(p["k_pct"], p["pitches"]) for p in ps]),
            "put_away_pct_w": wmean([(p["put_away_pct"], p["pitches"]) for p in ps]),
            "run_value_per_100_w": wmean([(p["run_value_per_100"], p["pitches"]) for p in ps]),
            "woba_w": wmean([(p["woba"], p["pa"]) for p in ps]),
            "hard_hit_pct_w": wmean([(p["hard_hit_pct"], p["pa"]) for p in ps]),
        })
    league.sort(key=lambda x: -x["pitches"])

    # Arsenal por lanzador
    by_pitcher = defaultdict(list)
    for p in pitches:
        by_pitcher[p["pitcher_id"]].append(p)
    arsenals = []
    for pid, ps in by_pitcher.items():
        tot = sum(p["pitches"] for p in ps)
        shares = [p["pitches"] / tot for p in ps]
        entropy = -sum(s * math.log2(s) for s in shares if s > 0)
        arsenals.append({
            "pitcher": ps[0]["pitcher"], "pitcher_id": pid, "team": ps[0]["team"],
            "total_pitches": tot, "pitch_types": len(ps),
            "types_10pct": sum(1 for s in shares if s >= 0.10),
            "entropy_bits": round(entropy, 2),
            "top_pitch": max(ps, key=lambda p: p["pitches"])["pitch_name_es"],
            "top_usage_pct": round(100 * max(shares), 1),
            "whiff_pct_w": wmean([(p["whiff_pct"], p["pitches"]) for p in ps]),
            "run_value_per_100_w": wmean([(p["run_value_per_100"], p["pitches"]) for p in ps]),
        })
    qualified = [a for a in arsenals if a["total_pitches"] >= 1000]
    # correlación entropía vs run value (run value positivo = mejor)
    def corr(xs, ys):
        mx, my = statistics.mean(xs), statistics.mean(ys)
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None
    corr_entropy_rv = corr([a["entropy_bits"] for a in qualified],
                           [a["run_value_per_100_w"] for a in qualified])

    # Cruce con bolas en juego (caché pieza 5): EV/xwOBA por lanzador x tipo
    bip = defaultdict(Counter)
    bip_files = sorted(CACHE.glob(f"statcast_{args.season}-*.csv.gz"))
    for path in bip_files:
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                ev, xw = num(r.get("launch_speed")), num(r.get("estimated_woba_using_speedangle"))
                if ev is None or not r.get("pitch_name"):
                    continue
                c = bip[(r["pitcher"], r["pitch_name"])]
                c["bbe"] += 1; c["ev"] += ev
                if xw is not None:
                    c["xw"] += xw; c["xw_n"] += 1
    for p in pitches:
        c = bip.get((p["pitcher_id"], p["pitch_name"]))
        p["bbe_allowed"] = c["bbe"] if c else 0
        p["ev_allowed"] = round(c["ev"] / c["bbe"], 1) if c and c["bbe"] else None
        p["xwoba_allowed"] = round(c["xw"] / c["xw_n"], 3) if c and c["xw_n"] else None

    whiff_rank = sorted([p for p in pitches if p["pitches"] >= 300],
                        key=lambda p: -(p["whiff_pct"] or 0))
    rv_rank = sorted([p for p in pitches if p["pitches"] >= 500],
                     key=lambda p: (-(p["run_value_per_100"] if p["run_value_per_100"] is not None else -99), -p["pitches"]))
    out = {
        "meta": {
            "source": "Baseball Savant / Statcast (MLB), leaderboard pitch-arsenal-stats",
            "season": args.season, "rows_pitcher_pitch": len(pitches),
            "total_pitches": total_pitches,
            "note_cap": "Statcast Search corta en 25,000 filas/petición (verificado); "
                        "por eso agregado oficial de Savant, no pitch-by-pitch completo.",
            "definitions": "whiff%=swings fallados/swings; put_away%=K/lanzamientos "
                           "con 2 strikes; run_value_per_100 positivo=bueno p/ lanzador; "
                           "promedios de liga ponderados por lanzamientos (declarado).",
            "bip_cache_files": len(bip_files),
            "corr_entropy_runvalue_min1000": corr_entropy_rv,
            "qualified_pitchers_min1000": len(qualified),
        },
        "league_by_pitch": league,
        "whiff_ranking_min300": whiff_rank[:30],
        "run_value_ranking_min500": rv_rank[:30],
        "arsenals_min1000_by_entropy": sorted(qualified, key=lambda a: -a["entropy_bits"])[:30],
        "arsenals_min1000_all": sorted(qualified, key=lambda a: -a["entropy_bits"]),
        "arsenals_min1000_by_whiff": sorted(qualified, key=lambda a: -(a["whiff_pct_w"] or 0))[:30],
        "pitches_min300": sorted([p for p in pitches if p["pitches"] >= 300],
                                 key=lambda p: -(p["whiff_pct"] or 0)),
    }
    dest = REPO / "docs" / "data" / "mlb_pitch_arsenal.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {len(pitches)} filas lanzador×lanzamiento, "
          f"{total_pitches:,} lanzamientos, {len(qualified)} lanzadores ≥1,000")
    for x in league:
        print(f"  {x['pitch_name_es']}: {x['share_pct']}% uso, whiff {x['whiff_pct_w']}%, "
              f"RV/100 {x['run_value_per_100_w']}, wOBA {x['woba_w']}")
    print("Whiff top:", [(p["pitcher"], p["pitch_name_es"], p["whiff_pct"], p["pitches"])
                         for p in whiff_rank[:8]])
    print("RV top:", [(p["pitcher"], p["pitch_name_es"], p["run_value_per_100"])
                      for p in rv_rank[:8]])
    print("Entropía top:", [(a["pitcher"], a["entropy_bits"], a["types_10pct"])
                            for a in out["arsenals_min1000_by_entropy"][:6]],
          "corr entropía-RV:", corr_entropy_rv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
