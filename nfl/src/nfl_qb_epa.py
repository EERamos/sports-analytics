#!/usr/bin/env python3
"""
NFL: EPA por dropback de QB, eficiencia por equipo y cuartos downs.

Datos: nflverse open data (play-by-play de nflfastR).
  https://github.com/nflverse/nflverse-data/releases (tag `pbp`)
  Archivo: play_by_play_<temporada>.csv.gz
Nombres completos: release `players` (players.csv) del mismo proyecto.
Sin datos de pago; descarga directa de los releases públicos (equivalente
a lo que hace nflreadpy, sin depender de esa librería).

Temporada por defecto: la más reciente con datos al ejecutar (se prueba
el año en curso y, si el release no existe, el anterior). La fecha de
corte real sale de los datos (última semana / último partido), no del
calendario: si la temporada está en curso, se dice.

Definiciones
------------
- EPA: expected points added de nflfastR (`epa` por jugada). No es un
  modelo propio.
- Dropback de QB: jugada con `qb_dropback == 1` y pasador identificado,
  MÁS los scrambles (`qb_scramble == 1`, play_type == "run") atribuidos
  al QB que corre (`rusher_player_id`), porque en los datos el scramble
  no trae pasador. Se excluyen spikes (`qb_spike`) y kneels. Incluye
  pases, sacks, intercepciones y scrambles: es el valor total de la
  jugada de pase, no solo del lanzamiento.
- CPOE: completion percentage over expected de nflfastR, promediado
  sobre intentos con CPOE registrado.
- Éxito (success): columna `success` de nflfastR.
- Equipo: EPA/jugada ofensiva y defensiva sobre jugadas de scrimmage
  (play_type pass/run) de temporada regular.
- Cuarto down: decisiones con down == 4 y play_type en
  pass/run/punt/field_goal (fuera kneels y no-plays), por yardas por
  avanzar. "Ir por él" = pass o run.

Uso:
    python3 nfl/src/nfl_qb_epa.py [--season 2026] [--refresh]

Salida:
    docs/data/nfl_qb_epa.json
Caché local (gitignored): nfl/cache/ con el CSV.gz descargado.
Solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
RELEASE = "https://github.com/nflverse/nflverse-data/releases/download"
MIN_DROPBACKS_EXPORT = 50


def download(url: str, dest: Path, refresh: bool) -> Path:
    if dest.exists() and not refresh:
        print(f"Caché: {dest.relative_to(REPO)}")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "sports-analytics/0.1"})
    print(f"Descargando {url}")
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    print(f"  {dest.stat().st_size / 1e6:.1f} MB")
    return dest


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_players(refresh: bool) -> dict[str, str]:
    path = download(f"{RELEASE}/players/players.csv", CACHE / "players.csv", refresh)
    names = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("gsis_id") and row.get("display_name"):
                names[row["gsis_id"]] = row["display_name"]
    return names


def aggregate(rows: list[dict], names: dict[str, str]) -> dict:
    reg = [r for r in rows if r["season_type"] == "REG"]
    weeks = sorted({int(r["week"]) for r in reg})
    games = {r["game_id"] for r in reg}
    dates = [r["game_date"] for r in reg if r["game_date"]]

    # ---- QBs ----
    qb: dict[str, dict] = {}
    for r in reg:
        if r["qb_spike"] == "1" or r["qb_kneel"] == "1":
            continue
        epa = num(r["epa"])
        if epa is None:
            continue
        pid = None
        is_scramble = False
        if r["qb_dropback"] == "1" and r["passer_player_id"]:
            pid = r["passer_player_id"]
        elif r["qb_scramble"] == "1" and r["play_type"] == "run" and r["rusher_player_id"]:
            pid = r["rusher_player_id"]
            is_scramble = True
        if not pid:
            continue
        q = qb.setdefault(pid, {
            "player_id": pid, "short_name": r["passer_player_name"] or r["rusher_player_name"],
            "teams": Counter(), "dropbacks": 0, "epa_total": 0.0, "success": 0,
            "attempts": 0, "completions": 0, "pass_yards": 0, "air_yards": 0.0,
            "air_yards_n": 0, "cpoe_sum": 0.0, "cpoe_n": 0, "td": 0, "interceptions": 0,
            "sacks": 0, "scrambles": 0, "explosive_passes": 0})
        q["teams"][r["posteam"]] += 1
        q["dropbacks"] += 1
        q["epa_total"] += epa
        q["success"] += r["success"] == "1"
        if is_scramble:
            q["scrambles"] += 1
        if r["pass_attempt"] == "1":
            q["attempts"] += 1
            q["completions"] += r["complete_pass"] == "1"
            q["pass_yards"] += int(num(r["yards_gained"]) or 0)
            q["explosive_passes"] += (num(r["yards_gained"]) or 0) >= 20
            ay = num(r["air_yards"])
            if ay is not None:
                q["air_yards"] += ay
                q["air_yards_n"] += 1
            cpoe = num(r["cpoe"])
            if cpoe is not None:
                q["cpoe_sum"] += cpoe
                q["cpoe_n"] += 1
        q["td"] += r["pass_touchdown"] == "1"
        q["interceptions"] += r["interception"] == "1"
        q["sacks"] += r["sack"] == "1"

    qbs = []
    for q in qb.values():
        if q["dropbacks"] < MIN_DROPBACKS_EXPORT:
            continue
        team = q["teams"].most_common(1)[0][0]
        qbs.append({
            "player_id": q["player_id"],
            "name": names.get(q["player_id"], q["short_name"]),
            "short_name": q["short_name"],
            "team": team,
            "teams": sorted(q["teams"]),
            "dropbacks": q["dropbacks"],
            "epa_total": round(q["epa_total"], 2),
            "epa_per_dropback": round(q["epa_total"] / q["dropbacks"], 3),
            "success_rate": round(q["success"] / q["dropbacks"], 3),
            "attempts": q["attempts"],
            "completion_pct": round(100 * q["completions"] / q["attempts"], 1) if q["attempts"] else None,
            "yards_per_attempt": round(q["pass_yards"] / q["attempts"], 2) if q["attempts"] else None,
            "air_yards_per_attempt": round(q["air_yards"] / q["air_yards_n"], 2) if q["air_yards_n"] else None,
            "cpoe": round(q["cpoe_sum"] / q["cpoe_n"], 2) if q["cpoe_n"] else None,
            "cpoe_attempts": q["cpoe_n"],
            "pass_td": q["td"], "interceptions": q["interceptions"],
            "sacks": q["sacks"],
            "sack_rate": round(q["sacks"] / q["dropbacks"], 3),
            "scrambles": q["scrambles"],
            "explosive_pass_rate": round(q["explosive_passes"] / q["attempts"], 3) if q["attempts"] else None,
        })
    qbs.sort(key=lambda x: -x["epa_per_dropback"])

    # ---- Equipos ----
    off: dict[str, list] = defaultdict(lambda: [0, 0.0, 0, 0])
    deff: dict[str, list] = defaultdict(lambda: [0, 0.0])
    for r in reg:
        epa = num(r["epa"])
        if epa is None or r["play_type"] not in ("pass", "run") or not r["posteam"]:
            continue
        o = off[r["posteam"]]
        o[0] += 1; o[1] += epa; o[2] += r["success"] == "1"; o[3] += r["play_type"] == "pass"
        d = deff[r["defteam"]]
        d[0] += 1; d[1] += epa
    teams = [{
        "team": t, "plays": v[0], "off_epa_per_play": round(v[1] / v[0], 3),
        "off_success_rate": round(v[2] / v[0], 3),
        "pass_rate": round(v[3] / v[0], 3),
        "def_plays": deff[t][0],
        "def_epa_per_play_allowed": round(deff[t][1] / deff[t][0], 3),
        "epa_diff_per_play": round(v[1] / v[0] - deff[t][1] / deff[t][0], 3),
    } for t, v in off.items()]
    teams.sort(key=lambda x: -x["epa_diff_per_play"])

    # ---- Cuarto down ----
    buckets = ["1", "2", "3", "4", "5+"]
    fourth = {b: Counter() for b in buckets}
    for r in reg:
        if r["down"] != "4" or r["play_type"] not in ("pass", "run", "punt", "field_goal"):
            continue
        ytg = int(num(r["ydstogo"]) or 0)
        b = str(ytg) if ytg <= 4 else "5+"
        c = fourth[b]
        c["decisions"] += 1
        if r["play_type"] in ("pass", "run"):
            c["go"] += 1
            c["converted"] += r["fourth_down_converted"] == "1"
        elif r["play_type"] == "punt":
            c["punt"] += 1
        else:
            c["field_goal"] += 1
    fourth_rows = []
    for b in buckets:
        c = fourth[b]
        fourth_rows.append({
            "yards_to_go": b, "decisions": c["decisions"], "go": c["go"],
            "punt": c["punt"], "field_goal": c["field_goal"],
            "go_rate": round(c["go"] / c["decisions"], 3) if c["decisions"] else None,
            "conversion_rate": round(c["converted"] / c["go"], 3) if c["go"] else None,
            "converted": c["converted"],
        })

    return {
        "weeks": weeks, "games": len(games),
        "first_game_date": min(dates), "last_game_date": max(dates),
        "plays_reg": len(reg), "qbs": qbs, "teams": teams, "fourth_down": fourth_rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--season", type=int, default=None,
                    help="Temporada (por defecto: año en curso, con fallback al anterior)")
    ap.add_argument("--refresh", action="store_true", help="Ignorar la caché local")
    args = ap.parse_args()

    seasons = [args.season] if args.season else [date.today().year, date.today().year - 1]
    path = season = None
    for s in seasons:
        try:
            path = download(f"{RELEASE}/pbp/play_by_play_{s}.csv.gz",
                            CACHE / f"play_by_play_{s}.csv.gz", args.refresh)
            season = s
            break
        except Exception as exc:
            print(f"Sin datos para {s}: {exc}")
    if path is None:
        raise SystemExit("No se pudo descargar el play-by-play de ninguna temporada.")

    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"Temporada {season}: {len(rows)} jugadas")
    names = load_players(args.refresh)
    agg = aggregate(rows, names)

    payload = {
        "meta": {
            "season": season,
            "season_type": "REG (temporada regular)",
            "weeks_included": agg["weeks"],
            "games": agg["games"],
            "first_game_date": agg["first_game_date"],
            "last_game_date": agg["last_game_date"],
            "retrieved": date.today().isoformat(),
            "source": "Data: nflverse (play-by-play de nflfastR)",
            "source_url": "https://github.com/nflverse/nflverse-data",
            "license": "Datos abiertos de nflverse; EPA/CPOE son modelos de nflfastR, no propios.",
            "definitions": {
                "dropback": "qb_dropback con pasador + scrambles atribuidos al QB; sin spikes ni kneels. Incluye sacks e intercepciones.",
                "epa": "Expected points added por jugada (nflfastR).",
                "cpoe": "Completion % over expected (nflfastR), media sobre intentos con CPOE.",
                "team_epa": "EPA/jugada en jugadas pass/run de temporada regular.",
                "fourth_down": "down==4, play_type pass/run/punt/field_goal; ir por él = pass/run.",
            },
            "min_dropbacks_exported": MIN_DROPBACKS_EXPORT,
        },
        "qbs": agg["qbs"],
        "teams": agg["teams"],
        "fourth_down": agg["fourth_down"],
    }
    out = REPO / "docs" / "data" / "nfl_qb_epa.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out.relative_to(REPO)} · semanas {agg['weeks'][0]}-{agg['weeks'][-1]} · "
          f"{agg['games']} partidos · último {agg['last_game_date']}")
    for q in agg["qbs"][:10]:
        print(f"  {q['name']} ({q['team']}): {q['dropbacks']} db · EPA/db {q['epa_per_dropback']:+.3f} · "
              f"éxito {q['success_rate']:.3f} · CPOE {q['cpoe']}")
    print("Equipos (dif. EPA/jugada):",
          [(t["team"], t["off_epa_per_play"], t["def_epa_per_play_allowed"]) for t in agg["teams"][:5]])
    print("Cuarto down:", agg["fourth_down"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
