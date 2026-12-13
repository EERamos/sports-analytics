#!/usr/bin/env python3
"""
Tenis ATP: Elo (general y por superficie) + saque/resto.

Datos: Jeff Sackmann / Tennis Abstract, dataset ATP
  original: https://github.com/JeffSackmann/tennis_atp
  licencia: CC BY-NC-SA 4.0 (atribución, no comercial, compartir igual).
Al ejecutar (2026-12-13) el repositorio original respondía 404, así que
el script intenta primero el original y, si falla, usa el espejo de
archivo Aneeshers/tennis-sackmann-archive (snapshot de junio de 2026 del
upstream, misma licencia). La fuente efectivamente usada queda en el JSON.

Método (declarado, propio)
--------------------------
- Partidos tour-level singles 2015-2026 (atp_matches_YYYY.csv), ordenados
  por tourney_date, tourney_id y match_num. Se excluyen walkovers
  (score con "W/O" o "DEF"); los retiros (RET) cuentan como jugados.
- Elo clásico: inicio 1500, K=32 constante,
  E = 1 / (1 + 10^(-(Ra-Rb)/400)), R' = R + K*(resultado - E).
  Elo por superficie: mismo sistema, pero cada superficie (Hard/Clay/
  Grass) lleva su propio rating y solo se actualiza en esa superficie.
- Validación walk-forward: probabilidad previa al partido (Elo general)
  contra resultado en 2025-2026: Brier, log-loss y acierto del favorito.
  También la misma métrica usando el ranking ATP previo como predictor
  simple (gana el de mejor ranking) para comparar.
- Saque/resto: últimos 365 días hasta la fecha de corte (máximo
  tourney_date de los datos). % puntos ganados con el saque propio y
  % puntos ganados restando (puntos de saque del rival no ganados por
  él), solo partidos con estadísticas (svpt > 0). Mínimo 800 puntos de
  saque y 800 de resto para entrar en la tabla.
- "Activo": último partido dentro de los 365 días previos al corte.

Uso:
    python3 tennis/src/atp_elo_serve_return.py [--refresh]

Salida:
    docs/data/atp_elo.json
Caché local (gitignored): tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
ORIGINAL = "https://raw.githubusercontent.com/JeffSackmann/tennis_atp/master"
ARCHIVE = "https://raw.githubusercontent.com/Aneeshers/tennis-sackmann-archive/main/atp"
YEARS = list(range(2015, 2027))
K = 32.0
START = 1500.0
SURFACES = ("Hard", "Clay", "Grass")


def fetch_year(year: int, refresh: bool) -> tuple[str, str]:
    """Devuelve (texto_csv, fuente). Intenta original, luego espejo."""
    dest = CACHE / f"atp_matches_{year}.csv"
    src_file = CACHE / f"atp_matches_{year}.source.txt"
    if dest.exists() and src_file.exists() and not refresh:
        return dest.read_text(encoding="utf-8"), src_file.read_text().strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    errors = []
    for base, label in ((ORIGINAL, "original JeffSackmann/tennis_atp"),
                        (ARCHIVE, "espejo Aneeshers/tennis-sackmann-archive")):
        url = f"{base}/atp_matches_{year}.csv"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sports-analytics/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
            dest.write_text(text, encoding="utf-8")
            src_file.write_text(label, encoding="utf-8")
            print(f"{year}: {label} ({len(text)//1024} KB)")
            return text, label
        except Exception as e:  # noqa: BLE001 - se reporta y se prueba el espejo
            errors.append(f"{label}: {e}")
    raise RuntimeError(f"Sin datos {year}: " + " | ".join(errors))


def parse_date(s: str) -> date:
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def expected(ra: float, rb: float) -> float:
    return 1.0 / (1.0 + 10.0 ** (-(ra - rb) / 400.0))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    matches, sources = [], set()
    for year in YEARS:
        text, label = fetch_year(year, args.refresh)
        sources.add(label)
        for row in csv.DictReader(io.StringIO(text)):
            row["_year_file"] = year
            matches.append(row)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))

    cutoff = max(parse_date(r["tourney_date"]) for r in matches)
    window_start = cutoff - timedelta(days=365)

    elo: dict[str, float] = defaultdict(lambda: START)
    elo_surf: dict[tuple[str, str], float] = defaultdict(lambda: START)
    names: dict[str, str] = {}
    ioc: dict[str, str] = {}
    played: dict[str, int] = defaultdict(int)
    played_surf: dict[tuple[str, str], int] = defaultdict(int)
    wins: dict[str, int] = defaultdict(int)
    last_played: dict[str, date] = {}
    peak: dict[str, tuple[float, str]] = {}
    history: dict[str, list[list]] = defaultdict(list)  # [fecha, elo] tras cada partido
    serve = defaultdict(lambda: [0, 0])   # pid -> [ganados, puntos] con saque
    ret = defaultdict(lambda: [0, 0])     # pid -> [ganados, puntos] restando
    recent_wl = defaultdict(lambda: [0, 0])  # últimos 365 días [W, L]

    n_used = n_walkover = 0
    # validación walk-forward 2025-2026
    val = {"n": 0, "brier": 0.0, "logloss": 0.0, "fav_correct": 0,
           "rank_n": 0, "rank_correct": 0}

    for r in matches:
        score = (r["score"] or "").upper()
        if "W/O" in score or "DEF" in score:
            n_walkover += 1
            continue
        w, l = r["winner_id"], r["loser_id"]
        if not w or not l:
            continue
        d = parse_date(r["tourney_date"])
        surf = r["surface"]
        names[w], names[l] = r["winner_name"], r["loser_name"]
        ioc[w], ioc[l] = r["winner_ioc"], r["loser_ioc"]

        # validación ANTES de actualizar (solo partidos 2025+ con ambos
        # jugadores ya vistos, para no medir el arranque en 1500)
        if d.year >= 2025 and played[w] >= 10 and played[l] >= 10:
            p = expected(elo[w], elo[l])  # prob. de que gane el ganador real
            val["n"] += 1
            val["brier"] += (1 - p) ** 2
            val["logloss"] += -math.log(max(p, 1e-12))
            val["fav_correct"] += p > 0.5
            try:
                wr, lr = int(r["winner_rank"]), int(r["loser_rank"])
                val["rank_n"] += 1
                val["rank_correct"] += wr < lr
            except (TypeError, ValueError):
                pass

        # Elo general
        ew = expected(elo[w], elo[l])
        elo[w] += K * (1 - ew)
        elo[l] += K * (0 - (1 - ew))
        # Elo por superficie
        if surf in SURFACES:
            es = expected(elo_surf[(w, surf)], elo_surf[(l, surf)])
            elo_surf[(w, surf)] += K * (1 - es)
            elo_surf[(l, surf)] += K * (0 - (1 - es))
            played_surf[(w, surf)] += 1; played_surf[(l, surf)] += 1

        played[w] += 1; played[l] += 1
        wins[w] += 1
        last_played[w] = max(last_played.get(w, d), d)
        last_played[l] = max(last_played.get(l, d), d)
        for pid in (w, l):
            if pid not in peak or elo[pid] > peak[pid][0]:
                peak[pid] = (elo[pid], d.isoformat())
            history[pid].append([d.isoformat(), round(elo[pid], 1)])
        if d >= window_start:
            recent_wl[w][0] += 1
            recent_wl[l][1] += 1
            # saque/resto: w_svpt puntos de saque del ganador, de los que
            # ganó w_1stWon + w_2ndWon; el resto del perdedor es el resto.
            def stats(prefix):
                try:
                    svpt = int(r[f"{prefix}_svpt"])
                    won = int(r[f"{prefix}_1stWon"]) + int(r[f"{prefix}_2ndWon"])
                    return svpt, won
                except (TypeError, ValueError):
                    return 0, 0
            w_svpt, w_won = stats("w")
            l_svpt, l_won = stats("l")
            if w_svpt > 0 and l_svpt > 0:
                serve[w][0] += w_won; serve[w][1] += w_svpt
                serve[l][0] += l_won; serve[l][1] += l_svpt
                ret[w][0] += l_svpt - l_won; ret[w][1] += l_svpt
                ret[l][0] += w_svpt - w_won; ret[l][1] += w_svpt
        n_used += 1

    active = [pid for pid in elo
              if last_played.get(pid, date.min) >= window_start and played[pid] >= 30]
    active.sort(key=lambda pid: -elo[pid])

    def player_row(pid):
        sw, sp = serve[pid]; rw, rp = ret[pid]
        return {
            "player_id": pid, "name": names[pid], "ioc": ioc.get(pid, ""),
            "elo": round(elo[pid], 1),
            "elo_hard": round(elo_surf[(pid, "Hard")], 1),
            "elo_clay": round(elo_surf[(pid, "Clay")], 1),
            "elo_grass": round(elo_surf[(pid, "Grass")], 1),
            "matches": played[pid], "wins": wins[pid],
            "matches_hard": played_surf[(pid, "Hard")],
            "matches_clay": played_surf[(pid, "Clay")],
            "matches_grass": played_surf[(pid, "Grass")],
            "recent_w": recent_wl[pid][0], "recent_l": recent_wl[pid][1],
            "last_played": last_played[pid].isoformat(),
            "peak_elo": round(peak[pid][0], 1), "peak_date": peak[pid][1],
            "serve_pct": round(100 * sw / sp, 2) if sp else None,
            "serve_points": sp,
            "return_pct": round(100 * rw / rp, 2) if rp else None,
            "return_points": rp,
        }

    ranking = [player_row(pid) for pid in active[:60]]
    serve_return = [player_row(pid) for pid in active
                    if serve[pid][1] >= 800 and ret[pid][1] >= 800]
    serve_return.sort(key=lambda x: -(x["serve_pct"] + x["return_pct"]))

    # historia mensual (último rating de cada mes) del top 6 activo, 2019+
    hist_out = []
    for pid in active[:6]:
        monthly = {}
        for dstr, rating in history[pid]:
            if dstr >= "2019-01-01":
                monthly[dstr[:7]] = rating
        hist_out.append({"name": names[pid],
                         "points": [[m, monthly[m]] for m in sorted(monthly)]})

    validation = {
        "period": "2025-01-01 a fecha de corte, ambos jugadores con 10+ partidos previos",
        "n": val["n"],
        "brier": round(val["brier"] / val["n"], 4) if val["n"] else None,
        "log_loss": round(val["logloss"] / val["n"], 4) if val["n"] else None,
        "favorite_accuracy": round(val["fav_correct"] / val["n"], 4) if val["n"] else None,
        "ranking_baseline_n": val["rank_n"],
        "ranking_baseline_accuracy": (round(val["rank_correct"] / val["rank_n"], 4)
                                      if val["rank_n"] else None),
    }

    out = {
        "meta": {
            "source": "Jeff Sackmann / Tennis Abstract, dataset ATP (atp_matches_YYYY.csv)",
            "source_used": sorted(sources),
            "license": "CC BY-NC-SA 4.0 (atribución, no comercial, compartir igual)",
            "years": [YEARS[0], YEARS[-1]],
            "matches_used": n_used,
            "walkovers_excluded": n_walkover,
            "cutoff_tourney_date": cutoff.isoformat(),
            "window_start": window_start.isoformat(),
            "elo": {"start": START, "k": K},
            "note": "tourney_date es el lunes (o inicio) del torneo, no la fecha "
                    "exacta del partido; el orden dentro del torneo usa match_num.",
        },
        "validation": validation,
        "ranking": ranking,
        "serve_return": serve_return,
        "history": hist_out,
    }
    dest = REPO / "docs" / "data" / "atp_elo.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Corte {cutoff} · partidos {n_used} · walkovers fuera {n_walkover}")
    print(f"Validación 2025+: n={validation['n']} Brier={validation['brier']} "
          f"acierto favorito={validation['favorite_accuracy']} "
          f"baseline ranking={validation['ranking_baseline_accuracy']}")
    for row in ranking[:10]:
        print(f"  {row['name']:<28} Elo {row['elo']:.0f}  H{row['elo_hard']:.0f} "
              f"C{row['elo_clay']:.0f} G{row['elo_grass']:.0f}  "
              f"saque {row['serve_pct']} resto {row['return_pct']}")
    print(f"Escrito {dest.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
