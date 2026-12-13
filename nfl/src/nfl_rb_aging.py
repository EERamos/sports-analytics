#!/usr/bin/env python3
"""
NFL: eficiencia por tierra y edad del corredor (RB), 2021-2026.

Datos: nflverse open data (play_by_play 2021-2026 + players), descarga
directa de los releases; caché en nfl/cache/ (gitignored). EPA es el
modelo de nflfastR, no propio. 2026 en curso (semanas 1-14 en caché).

Método (propio, declarado)
--------------------------
- Acarreo de RB: rush_attempt=1, temporada regular, sin kneels, y el
  corredor con position_group=RB en players.csv (fuera QB scrambles,
  jet sweeps de WR, etc.: se cuentan aparte en el JSON).
- Métricas por acarreo: EPA, yardas, éxito (EPA>0), explosivo (10+ yd),
  stuff (<=0 yd), TD. Por edad exacta al partido (birth_date de
  players.csv) y por temporada-jugador (mín. 150 acarreos).
- Contexto que el EPA ya ajusta (down, distancia, posición) y el que no:
  línea ofensiva y rival no se ajustan; se declara. También se separa
  por down (1º vs resto) y distancia corta (<=2 por avanzar) porque el
  rol cambia con la edad: al veterano le dan el acarreo de corto yardaje.
- Intra-RB: cambio de EPA/acarreo entre temporadas consecutivas con
  150+ acarreos en ambas, por edad de la segunda temporada (como en la
  pieza del QB: la curva transversal mide supervivencia).
- Carga: acarreos acumulados en la ventana antes de cada temporada
  cualificada vs EPA de esa temporada (correlación declarada, no causal).

Uso: python3 nfl/src/nfl_rb_aging.py
Salida: docs/data/nfl_rb_aging.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics, urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
PBP_URL = ("https://github.com/nflverse/nflverse-data/releases/download/pbp/"
           "play_by_play_{year}.csv.gz")
PLAYERS_URL = ("https://github.com/nflverse/nflverse-data/releases/download/players/"
               "players.csv")
YEARS = list(range(2021, 2027))


def ensure_cache() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    for year in YEARS:
        dest = CACHE / f"play_by_play_{year}.csv.gz"
        if not dest.exists():
            print(f"Descargando pbp {year}…")
            urllib.request.urlretrieve(PBP_URL.format(year=year), dest)
    if not (CACHE / "players.csv").exists():
        urllib.request.urlretrieve(PLAYERS_URL, CACHE / "players.csv")


def corr(xs, ys):
    if len(xs) < 3:
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 3) if den else None


def finish(c: Counter) -> dict:
    n = c["n"]
    return {"carries": n, "epa_per_carry": round(c["epa"] / n, 3),
            "ypc": round(c["yds"] / n, 2), "success_rate": round(c["succ"] / n, 3),
            "explosive_rate": round(c["expl"] / n, 3),
            "stuff_rate": round(c["stuff"] / n, 3),
            "td_rate": round(c["td"] / n, 4)}


def main() -> int:
    ensure_cache()
    players = {}
    with open(CACHE / "players.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            players[r["gsis_id"]] = r

    by_age = defaultdict(Counter)
    by_age_down1 = defaultdict(Counter)
    season_player = defaultdict(Counter)   # (pid, year)
    names, teams = {}, {}
    excluded = Counter()
    total = 0
    dates = []
    for year in YEARS:
        with gzip.open(CACHE / f"play_by_play_{year}.csv.gz", "rt",
                       encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if (r["season_type"] != "REG" or r["rush_attempt"] != "1"
                        or r["qb_kneel"] == "1"):
                    continue
                p = players.get(r["rusher_player_id"])
                if p is None:
                    excluded["sin_jugador"] += 1; continue
                if p["position_group"] != "RB":
                    excluded[p["position_group"] or "sin_posicion"] += 1; continue
                try:
                    epa = float(r["epa"]); yds = float(r["rushing_yards"] or 0)
                    gd = date.fromisoformat(r["game_date"])
                    bd = date.fromisoformat(p["birth_date"])
                except (TypeError, ValueError):
                    excluded["sin_epa_o_fecha"] += 1; continue
                age = int((gd - bd).days / 365.25)
                total += 1; dates.append(r["game_date"])
                names[r["rusher_player_id"]] = p["display_name"]
                teams[(r["rusher_player_id"], year)] = r["posteam"]
                for bucket in (by_age[age], season_player[(r["rusher_player_id"], year)]):
                    bucket["n"] += 1; bucket["epa"] += epa; bucket["yds"] += yds
                    bucket["succ"] += epa > 0; bucket["expl"] += yds >= 10
                    bucket["stuff"] += yds <= 0; bucket["td"] += r["rush_touchdown"] == "1"
                    bucket["age_sum"] += age
                if r["down"] == "1":
                    c = by_age_down1[age]
                    c["n"] += 1; c["epa"] += epa; c["yds"] += yds
                    c["succ"] += epa > 0; c["expl"] += yds >= 10
                    c["stuff"] += yds <= 0; c["td"] += r["rush_touchdown"] == "1"
                sp = season_player[(r["rusher_player_id"], year)]
                sp["short"] += (r["ydstogo"] or "99").isdigit() and int(r["ydstogo"]) <= 2

    age_curve = [{"age": a, **finish(by_age[a]),
                  "epa_down1": round(by_age_down1[a]["epa"] / by_age_down1[a]["n"], 3)
                  if by_age_down1[a]["n"] else None,
                  "carries_down1": by_age_down1[a]["n"]}
                 for a in sorted(by_age) if by_age[a]["n"] >= 100]

    seasons = []
    for (pid, year), c in season_player.items():
        if c["n"] >= 150:
            seasons.append({"player": names[pid], "player_id": pid, "season": year,
                            "team": teams.get((pid, year)),
                            "age": round(c["age_sum"] / c["n"], 1),
                            "short_yardage_share": round(c["short"] / c["n"], 3),
                            **finish(c)})
    seasons.sort(key=lambda s: -s["epa_per_carry"])

    # Intra-RB: temporadas consecutivas cualificadas
    by_player = defaultdict(dict)
    for s in seasons:
        by_player[s["player_id"]][s["season"]] = s
    deltas = defaultdict(list)
    for pid, ys in by_player.items():
        for year in sorted(ys):
            if year + 1 in ys:
                d = ys[year + 1]["epa_per_carry"] - ys[year]["epa_per_carry"]
                deltas[int(ys[year + 1]["age"])].append(d)
    within = [{"age": a, "pairs": len(v), "mean_delta_epa": round(statistics.mean(v), 3)}
              for a, v in sorted(deltas.items()) if len(v) >= 3]

    # Carga acumulada previa (en ventana) vs EPA de la temporada
    cum = Counter(); load_x, load_y = [], []
    for year in YEARS:
        for (pid, y), c in sorted(season_player.items()):
            if y == year and c["n"] >= 150:
                load_x.append(cum[pid]); load_y.append(c["epa"] / c["n"])
        for (pid, y), c in season_player.items():
            if y == year:
                cum[pid] += c["n"]

    best_age = []
    for pid, ys in by_player.items():
        if len(ys) >= 3:
            best = max(ys.values(), key=lambda s: s["epa_per_carry"])
            best_age.append(best["age"])
    out = {
        "meta": {
            "source": "nflverse/nflfastR open data (EPA de nflfastR)",
            "window": f"{min(dates)} a {max(dates)} (2026 en curso)",
            "rb_carries": total, "excluded_non_rb_rushes": dict(excluded),
            "definition": "rush_attempt REG sin kneels, position_group=RB; "
                          "éxito=EPA>0, explosivo=10+ yd, stuff=<=0 yd",
            "qualified_seasons_min150": len(seasons),
            "median_age_best_season_min3": round(statistics.median(best_age), 1)
                                          if best_age else None,
            "n_rb_best_age": len(best_age),
            "corr_prior_carries_vs_epa": corr(load_x, load_y),
            "note": "Sin ajuste por línea ofensiva ni rival; la curva por edad "
                    "mezcla declive y supervivencia (declarado).",
        },
        "age_curve": age_curve,
        "best_seasons": seasons[:25],
        "worst_seasons": seasons[-10:][::-1],
        "within_rb_delta": within,
        "seasons_min150": seasons,
    }
    dest = REPO / "docs" / "data" / "nfl_rb_aging.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest.name}: {total:,} acarreos RB, {out['meta']['window']}, "
          f"excluidos {dict(excluded)}")
    for a in age_curve:
        print(f"  {a['age']} años: {a['carries']:,} acarr. EPA {a['epa_per_carry']:+.3f} "
              f"YPC {a['ypc']} expl {a['explosive_rate']:.1%} stuff {a['stuff_rate']:.1%}")
    print("Mejores temporadas:", [(s["player"], s["season"], s["epa_per_carry"])
                                  for s in seasons[:6]])
    print("Intra-RB:", within)
    print("Edad mediana mejor temporada:", out["meta"]["median_age_best_season_min3"],
          "corr carga previa:", out["meta"]["corr_prior_carries_vs_epa"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
