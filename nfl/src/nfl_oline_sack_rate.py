#!/usr/bin/env python3
"""
NFL: proxies de línea ofensiva y sack rate, 2021-2026 (nflverse).

Datos: nflverse open data (play_by_play 2021-2026), caché en nfl/cache/
(gitignored). EPA es el modelo de nflfastR, no propio. 2026 en curso.

Qué NO hay: nflverse abierto no trae bloqueos individuales ni presión
charting (eso es de pago). Sack rate y QB-hit rate son PROXIES de la
línea mezclados con QB (tiempo con el balón, movilidad), esquema y
rival. Se rotula así en cada cifra: nada de "la línea X es la mejor"
sin el proxy delante.

Método (propio, declarado)
--------------------------
- Dropback REG con down 1-4, sin kneels/spikes (qb_dropback=1).
  Sack% = sacks/dropbacks; hit% = qb_hit/dropbacks (nflfastR marca
  golpe al QB; un sack no siempre lleva qb_hit: son proxies distintos).
- Ajuste por contexto propio: tasa de sack de liga por cubeta
  down x yardas por avanzar (<=3, 4-6, 7-9, 10+); sacks esperados de
  cada equipo-temporada/QB-temporada sumando su mezcla de cubetas;
  ratio observado/esperado (<1 = menos sacks de lo que su contexto
  predice). No ajusta por rival ni por QB dentro del equipo.
- Contextos: down, 3º/4º y 7+, shotgun vs bajo centro, aDOT medio.
- Coste: EPA/dropback en sacks vs resto; correlaciones equipo-temporada
  sack% vs EPA/dropback; persistencia año a año de equipo y de QB
  (¿el sack rate viaja con el QB o se queda en el equipo?).

Límites: proxy, no bloqueo; 2026 parcial (semanas en caché); QB con
varios equipos en una temporada se agrupa por equipo.

Uso: python3 nfl/src/nfl_oline_sack_rate.py
Salida: docs/data/nfl_oline_sack_rate.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
PBP_URL = ("https://github.com/nflverse/nflverse-data/releases/download/pbp/"
           "play_by_play_{year}.csv.gz")
YEARS = list(range(2021, 2027))


def ensure_cache():
    CACHE.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        dest = CACHE / f"play_by_play_{year}.csv.gz"
        if not dest.exists():
            print(f"Descargando pbp {year}…")
            urllib.request.urlretrieve(PBP_URL.format(year=year), dest)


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


def bucket(down, ytg):
    band = "<=3" if ytg <= 3 else "4-6" if ytg <= 6 else "7-9" if ytg <= 9 else "10+"
    return f"{down}&{band}"


def finish(c, expected=None):
    n = c["db"]
    out = {"dropbacks": n, "sacks": c["sack"],
           "sack_pct": round(c["sack"] / n, 4) if n else None,
           "qb_hit_pct": round(c["hit"] / n, 4) if n else None,
           "scramble_pct": round(c["scr"] / n, 4) if n else None,
           "epa_per_dropback": round(c["epa"] / n, 3) if n else None,
           "adot": round(c["air"] / c["air_n"], 2) if c["air_n"] else None}
    if expected is not None:
        out["expected_sacks_context"] = round(expected, 1)
        out["sack_observed_over_expected"] = round(c["sack"] / expected, 3) if expected else None
    return out


def main():
    ensure_cache()
    league, sack_epa, nonsack_epa = Counter(), Counter(), Counter()
    by_down, context = defaultdict(Counter), defaultdict(Counter)
    team_season, qb_season = defaultdict(Counter), defaultdict(Counter)
    team_buckets, qb_buckets = defaultdict(Counter), defaultdict(Counter)
    bucket_tot = defaultdict(Counter)
    dates, excluded_no_down = [], 0
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"] != "REG" or r["qb_dropback"] != "1" \
                        or r["qb_kneel"] == "1" or r["qb_spike"] == "1":
                    continue
                if r["down"] not in ("1", "2", "3", "4"):
                    excluded_no_down += 1; continue
                dates.append(r["game_date"])
                sack = r["sack"] == "1"; hit = r["qb_hit"] == "1"
                epa = fnum(r["epa"]) or 0.0
                ytg = fnum(r["ydstogo"]) or 0
                b = bucket(r["down"], ytg)
                qb = r["passer_player_name"] or "?"
                counters = [league, by_down[r["down"]],
                            team_season[(r["posteam"], year)],
                            qb_season[(qb, r["posteam"], year)],
                            context["shotgun" if r["shotgun"] == "1" else "bajo_centro"]]
                if r["down"] in ("3", "4") and ytg >= 7:
                    counters.append(context["3o/4o_y_7+"])
                if r["down"] == "1":
                    counters.append(context["1er_down"])
                for c in counters:
                    c["db"] += 1; c["sack"] += sack; c["hit"] += hit
                    c["scr"] += r["qb_scramble"] == "1"; c["epa"] += epa
                    air = fnum(r["air_yards"])
                    if air is not None:
                        c["air"] += air; c["air_n"] += 1
                bucket_tot[b]["db"] += 1; bucket_tot[b]["sack"] += sack
                team_buckets[(r["posteam"], year)][b] += 1
                qb_buckets[(qb, r["posteam"], year)][b] += 1
                tgt = sack_epa if sack else nonsack_epa
                tgt["n"] += 1; tgt["epa"] += epa
    bucket_rate = {b: c["sack"] / c["db"] for b, c in bucket_tot.items()}

    def expected(buckets):
        return sum(n * bucket_rate[b] for b, n in buckets.items())

    teams = [{"team": t, "season": y, **finish(c, expected(team_buckets[(t, y)]))}
             for (t, y), c in team_season.items() if c["db"] >= 300]
    teams.sort(key=lambda r: r["sack_pct"])
    qbs = [{"qb": q, "team": t, "season": y, **finish(c, expected(qb_buckets[(q, t, y)]))}
           for (q, t, y), c in qb_season.items() if c["db"] >= 300]
    qbs.sort(key=lambda r: r["sack_pct"])

    def persistence(rows, keyfn):
        by = defaultdict(dict)
        for r in rows:
            by[keyfn(r)][r["season"]] = r["sack_pct"]
        pairs = [(ys[y], ys[y + 1]) for ys in by.values() for y in ys if y + 1 in ys]
        return {"pairs": len(pairs),
                "r": corr([a for a, _ in pairs], [b for _, b in pairs])}

    out = {
        "meta": {
            "source": "nflverse/nflfastR open data (EPA de nflfastR)",
            "seasons": "2021-2026 REG (2026 en curso)",
            "date_range": [min(dates), max(dates)],
            "excluded_no_down": excluded_no_down,
            "proxy_warning": "Sack%/hit% son proxies de línea+QB+esquema+rival; "
                             "nflverse abierto no trae bloqueos ni presión charting.",
            "adjustment": "Esperados por cubeta down x yardas (<=3/4-6/7-9/10+) "
                          "con tasas de liga; ratio obs/esp <1 = menos sacks que "
                          "su contexto. Sin ajuste por rival.",
        },
        "league": finish(league),
        "sack_cost": {
            "epa_per_sack_dropback": round(sack_epa["epa"] / sack_epa["n"], 3),
            "epa_per_nonsack_dropback": round(nonsack_epa["epa"] / nonsack_epa["n"], 3),
            "sacks": sack_epa["n"]},
        "by_down": [{"down": int(d), **finish(by_down[d])} for d in sorted(by_down)],
        "contexts": [{"context": k, **finish(c)} for k, c in sorted(context.items())],
        "bucket_rates": [{"bucket": b, "dropbacks": bucket_tot[b]["db"],
                          "sack_pct": round(bucket_rate[b], 4)}
                         for b in sorted(bucket_rate)],
        "team_seasons_min300": teams,
        "qb_seasons_min300": qbs,
        "correlations_team_season": {
            "n": len(teams),
            "sack_pct_vs_epa": corr([r["sack_pct"] for r in teams],
                                    [r["epa_per_dropback"] for r in teams]),
            "hit_pct_vs_epa": corr([r["qb_hit_pct"] for r in teams],
                                   [r["epa_per_dropback"] for r in teams]),
            "sack_pct_vs_hit_pct": corr([r["sack_pct"] for r in teams],
                                        [r["qb_hit_pct"] for r in teams]),
            "oe_vs_epa": corr([r["sack_observed_over_expected"] for r in teams],
                              [r["epa_per_dropback"] for r in teams])},
        "persistence": {
            "team_sack_pct": persistence(teams, lambda r: r["team"]),
            "qb_sack_pct": persistence(qbs, lambda r: r["qb"])},
    }
    dest = REPO / "docs" / "data" / "nfl_oline_sack_rate.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    lg = out["league"]
    print(f"OK {dest.name}: {lg['dropbacks']:,} dropbacks {min(dates)}..{max(dates)}, "
          f"sack% {lg['sack_pct']}, hit% {lg['qb_hit_pct']}, EPA/db {lg['epa_per_dropback']}")
    print("Coste sack:", out["sack_cost"], "Corr:", out["correlations_team_season"],
          "Persistencia:", out["persistence"])
    print("Mejores equipo-temp sack%:", [(r["team"], r["season"], r["sack_pct"],
          r["sack_observed_over_expected"]) for r in teams[:6]])
    print("Peores:", [(r["team"], r["season"], r["sack_pct"],
          r["sack_observed_over_expected"]) for r in teams[-6:]])
    print("QB sack% bajo:", [(r["qb"], r["team"], r["season"], r["sack_pct"]) for r in qbs[:6]])
    print("QB sack% alto:", [(r["qb"], r["team"], r["season"], r["sack_pct"]) for r in qbs[-6:]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
