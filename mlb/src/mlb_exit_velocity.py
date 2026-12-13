#!/usr/bin/env python3
"""
MLB: velocidad de salida (exit velocity) y resultados — Statcast.

Datos: Baseball Savant / Statcast (MLB), CSV público de Statcast Search.
  https://baseballsavant.mlb.com/statcast_search
Es la misma fuente que consulta pybaseball (`statcast()`); aquí se pide
directamente el CSV para no depender de esa librería. Sin datos de pago.

Alcance: temporada regular completa más reciente disponible (por defecto
el año en curso si ya terminó la temporada regular, si no el anterior;
verificable con --season). Solo bolas bateadas en juego (bb_type
ground_ball/line_drive/fly_ball/popup) con velocidad de salida registrada;
se excluyen toques de sacrificio (sac_bunt), que no son un swing.

Descarga: Statcast Search devuelve el CSV completo de cada ventana, así
que se pide en ventanas de medio mes (14 peticiones, 3 en paralelo) y se
cachea comprimido en mlb/cache/ (gitignored). La primera ejecución tarda
unos minutos; con caché, segundos. --refresh vuelve a descargar.

Definiciones
------------
- BBE (batted ball event): bola en juego con launch_speed registrada,
  excluyendo sac_bunt.
- Hard-hit: velocidad de salida >= 95 mph (umbral de Statcast).
- Barrel: launch_speed_angle == 6 (clasificación de Statcast).
- Sweet spot: ángulo de salida entre 8° y 32°.
- AVG/SLG "en bolas en juego": hits y bases totales sobre turnos que
  terminan en bola en juego (BBE menos sac_fly; los errores cuentan como
  turno sin hit). No es el AVG/SLG oficial del bateador: excluye ponches
  y bases por bolas por construcción.
- xwOBA: media de estimated_woba_using_speedangle de Statcast.

Uso:
    python3 mlb/src/mlb_exit_velocity.py [--season 2026] [--refresh]

Salida:
    docs/data/mlb_exit_velocity.json
Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import gzip
import io
import json
import sys
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "mlb" / "cache"
SAVANT = "https://baseballsavant.mlb.com/statcast_search/csv"
MIN_BBE_EXPORT = 150
HITS = {"single": 1, "double": 2, "triple": 3, "home_run": 4}
EV_BINS = [(0, 70), (70, 75), (75, 80), (80, 85), (85, 90), (90, 95),
           (95, 100), (100, 105), (105, 110), (110, 999)]
ANGLE_BINS = [(-999, 0), (0, 10), (10, 25), (25, 35), (35, 999)]


def windows(season: int) -> list[tuple[str, str]]:
    """Ventanas de medio mes, 1 mar – 15 oct (fuera de temporada no hay filas).

    Ojo: las fechas deben existir (un 31 de abril devuelve una fila de
    error, no datos) y game_date_gt/lt son inclusivos en Statcast Search.
    """
    out = []
    for month in range(3, 10):
        last = calendar.monthrange(season, month)[1]
        out.append((f"{season}-{month:02d}-01", f"{season}-{month:02d}-15"))
        out.append((f"{season}-{month:02d}-16", f"{season}-{month:02d}-{last}"))
    out.append((f"{season}-10-01", f"{season}-10-15"))
    return out


def fetch_window(season: int, start: str, end: str, refresh: bool) -> list[dict]:
    cache_file = CACHE / f"statcast_{start}_{end}.csv.gz"
    if cache_file.exists() and not refresh:
        with gzip.open(cache_file, "rt", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    params = {
        "all": "true", "hfGT": "R|", "hfSea": f"{season}|",
        "player_type": "batter", "game_date_gt": start, "game_date_lt": end,
        "hfBBT": "ground_ball|line_drive|fly_ball|popup|",
        "min_pitches": "0", "min_results": "0", "group_by": "name",
        "sort_col": "pitches", "player_event_sort": "h_launch_speed",
        "sort_order": "desc", "min_abs": "0", "type": "details",
    }
    url = SAVANT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=180) as r:
        text = r.read().decode("utf-8-sig")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(cache_file, "wt", encoding="utf-8", newline="") as f:
        f.write(text)
    rows = list(csv.DictReader(io.StringIO(text)))
    print(f"  {start}..{end}: {len(rows)} filas")
    return rows


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def new_bucket() -> dict:
    return {"bbe": 0, "ab_bip": 0, "hits": 0, "total_bases": 0, "hr": 0,
            "ev_sum": 0.0, "xwoba_sum": 0.0, "xwoba_n": 0}


def add(bucket: dict, ev: float, event: str, xwoba) -> None:
    bucket["bbe"] += 1
    bucket["ev_sum"] += ev
    if event != "sac_fly":
        bucket["ab_bip"] += 1
    if event in HITS:
        bucket["hits"] += 1
        bucket["total_bases"] += HITS[event]
    bucket["hr"] += event == "home_run"
    if xwoba is not None:
        bucket["xwoba_sum"] += xwoba
        bucket["xwoba_n"] += 1


def finish(bucket: dict) -> dict:
    b = dict(bucket)
    b["avg_ev"] = round(b.pop("ev_sum") / b["bbe"], 1) if b["bbe"] else None
    b["ba_bip"] = round(b["hits"] / b["ab_bip"], 3) if b["ab_bip"] else None
    b["slg_bip"] = round(b["total_bases"] / b["ab_bip"], 3) if b["ab_bip"] else None
    b["hr_rate"] = round(b["hr"] / b["bbe"], 4) if b["bbe"] else None
    xw_sum, xw_n = b.pop("xwoba_sum"), b.pop("xwoba_n")
    b["xwoba"] = round(xw_sum / xw_n, 3) if xw_n else None
    return b


def aggregate(rows: list[dict]) -> dict:
    ev_bins = [new_bucket() for _ in EV_BINS]
    angle_bins = [new_bucket() for _ in ANGLE_BINS]  # solo EV >= 95
    players: dict[str, dict] = {}
    total = new_bucket()
    dates, games = [], set()
    hard = barrels = 0
    max_ev_row = None

    for r in rows:
        ev = num(r.get("launch_speed"))
        if ev is None or r.get("events") == "sac_bunt" or not r.get("bb_type"):
            continue
        event = r.get("events") or ""
        xwoba = num(r.get("estimated_woba_using_speedangle"))
        dates.append(r["game_date"])
        games.add(r["game_pk"])
        add(total, ev, event, xwoba)
        hard += ev >= 95
        barrels += r.get("launch_speed_angle") == "6"
        if max_ev_row is None or ev > max_ev_row[0]:
            max_ev_row = (ev, r)
        for i, (lo, hi) in enumerate(EV_BINS):
            if lo <= ev < hi:
                add(ev_bins[i], ev, event, xwoba)
                break
        angle = num(r.get("launch_angle"))
        if ev >= 95 and angle is not None:
            for i, (lo, hi) in enumerate(ANGLE_BINS):
                if lo <= angle < hi:
                    add(angle_bins[i], ev, event, xwoba)
                    break
        pid = r.get("batter") or r.get("player_name")
        p = players.setdefault(pid, {
            "player_id": pid, "name_raw": r.get("player_name", ""),
            "teams": Counter(), "bucket": new_bucket(), "ev_max": 0.0,
            "hard_hit": 0, "barrels": 0, "sweet_spot": 0, "angle_n": 0})
        team = r["away_team"] if r.get("inning_topbot") == "Top" else r["home_team"]
        p["teams"][team] += 1
        add(p["bucket"], ev, event, xwoba)
        p["ev_max"] = max(p["ev_max"], ev)
        p["hard_hit"] += ev >= 95
        p["barrels"] += r.get("launch_speed_angle") == "6"
        if angle is not None:
            p["angle_n"] += 1
            p["sweet_spot"] += 8 <= angle <= 32

    player_rows = []
    for p in players.values():
        bbe = p["bucket"]["bbe"]
        if bbe < MIN_BBE_EXPORT:
            continue
        # "Apellido, Nombre" -> "Nombre Apellido"
        raw = p["name_raw"]
        name = f"{raw.split(', ', 1)[1]} {raw.split(', ', 1)[0]}" if ", " in raw else raw
        stats = finish(p["bucket"])
        player_rows.append({
            "player_id": p["player_id"], "name": name,
            "team": p["teams"].most_common(1)[0][0], "teams": sorted(p["teams"]),
            "bbe": bbe, "avg_ev": stats["avg_ev"], "max_ev": round(p["ev_max"], 1),
            "hard_hit_pct": round(100 * p["hard_hit"] / bbe, 1),
            "barrels": p["barrels"], "barrel_pct": round(100 * p["barrels"] / bbe, 1),
            "sweet_spot_pct": round(100 * p["sweet_spot"] / p["angle_n"], 1) if p["angle_n"] else None,
            "ba_bip": stats["ba_bip"], "slg_bip": stats["slg_bip"],
            "hr": stats["hr"], "xwoba": stats["xwoba"],
        })
    player_rows.sort(key=lambda x: -x["avg_ev"])

    ev_labels = ["<70", "70–75", "75–80", "80–85", "85–90", "90–95",
                  "95–100", "100–105", "105–110", "110+"]
    angle_labels = ["<0°", "0–10°", "10–25°", "25–35°", "35°+"]
    return {
        "total": {**finish(total), "hard_hit": hard,
                  "hard_hit_pct": round(100 * hard / total["bbe"], 1),
                  "barrels": barrels,
                  "barrel_pct": round(100 * barrels / total["bbe"], 1)},
        "first_game_date": min(dates), "last_game_date": max(dates),
        "games": len(games),
        "max_ev": {"ev": max_ev_row[0], "player_raw": max_ev_row[1]["player_name"],
                   "date": max_ev_row[1]["game_date"], "event": max_ev_row[1]["events"]},
        "ev_bins": [{"label": lab, **finish(b)} for lab, b in zip(ev_labels, ev_bins)],
        "angle_bins_hard_hit": [{"label": lab, **finish(b)}
                                for lab, b in zip(angle_labels, angle_bins)],
        "players": player_rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--season", type=int, default=None)
    ap.add_argument("--refresh", action="store_true", help="Ignorar la caché local")
    args = ap.parse_args()
    today = date.today()
    # Temporada regular MLB termina a finales de septiembre.
    season = args.season or (today.year if today.month >= 10 else today.year - 1)
    print(f"Temporada {season} (regular). Descargando ventanas de medio mes…")

    wins = windows(season)
    with ThreadPoolExecutor(max_workers=3) as pool:
        chunks = list(pool.map(lambda w: fetch_window(season, w[0], w[1], args.refresh), wins))
    rows = [r for chunk in chunks for r in chunk]
    print(f"Filas descargadas: {len(rows)}")
    agg = aggregate(rows)
    if agg["total"]["bbe"] == 0:
        raise SystemExit("Sin bolas en juego: revisa la temporada pedida.")

    payload = {
        "meta": {
            "season": season, "season_type": "R (temporada regular)",
            "first_game_date": agg["first_game_date"],
            "last_game_date": agg["last_game_date"], "games": agg["games"],
            "retrieved": today.isoformat(),
            "source": "Data: Baseball Savant / Statcast (MLB)",
            "source_url": "https://baseballsavant.mlb.com/statcast_search",
            "license": "Datos públicos de Statcast vía Baseball Savant; uso editorial con atribución.",
            "definitions": {
                "bbe": "Bola en juego con velocidad de salida registrada; excluye sac_bunt.",
                "hard_hit": "Velocidad de salida >= 95 mph.",
                "barrel": "launch_speed_angle == 6 (Statcast).",
                "ba_slg_bip": "Hits/bases sobre turnos terminados en bola en juego (excluye ponches y BB por construcción).",
                "xwoba": "Media de estimated_woba_using_speedangle (Statcast).",
            },
            "min_bbe_exported": MIN_BBE_EXPORT,
        },
        "total": agg["total"], "max_ev": agg["max_ev"],
        "ev_bins": agg["ev_bins"],
        "angle_bins_hard_hit": agg["angle_bins_hard_hit"],
        "players": agg["players"],
    }
    out = REPO / "docs" / "data" / "mlb_exit_velocity.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    t = agg["total"]
    print(f"Escrito {out.relative_to(REPO)} · {t['bbe']} BBE · {agg['first_game_date']} a "
          f"{agg['last_game_date']} · {agg['games']} partidos")
    print(f"  EV media {t['avg_ev']} mph · hard-hit {t['hard_hit_pct']}% · barrels {t['barrel_pct']}% · "
          f"AVG en juego {t['ba_bip']} · SLG en juego {t['slg_bip']}")
    print(f"  EV máxima: {agg['max_ev']}")
    for b in agg["ev_bins"]:
        print(f"  bin {b['label']}: {b['bbe']} BBE · AVG {b['ba_bip']} · SLG {b['slg_bip']} · HR% {b['hr_rate']}")
    for p in agg["players"][:8]:
        print(f"  {p['name']} ({p['team']}): {p['bbe']} BBE · EV media {p['avg_ev']} · "
              f"máx {p['max_ev']} · hard-hit {p['hard_hit_pct']}% · barrel {p['barrel_pct']}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
