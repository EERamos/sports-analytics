#!/usr/bin/env python3
"""
Balón parado: córners y tiros libres — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data — competencia 43, temporada 106.
Data: StatsBomb open data.

Método (propio, declarado)
--------------------------
- Córner lanzado = pase con pass.type=Corner (569) en periodos 1-4.
  Los 2 tiros directos de córner (shot.type=Corner, sin pase previo) se
  cuentan aparte y NO entran en el denominador de córners lanzados.
- Ventana de ataque: tiros del mismo equipo en los 15 s siguientes al
  lanzamiento (mismo periodo), atribuidos al córner más reciente si hay
  solape. Captura la segunda jugada tras un despeje (nueva posesión),
  que el play_pattern de StatsBomb ya clasificaría como juego regular;
  por eso también se reporta el corte por play_pattern (From Corner /
  From Free Kick) como contraste. Ventanas de 10/20 s en el JSON como
  sensibilidad. Penales excluidos de todo xG de balón parado.
- Entrega: técnica StatsBomb (Inswinging/Outswinging/Straight), córner
  corto = pase raso (Ground Pass) o longitud < 15 unidades, y zona de
  destino por end_location (x: área chica >=114, punto penal 102-114,
  fuera <102; y: primer palo / centro / segundo palo según el lado).
- Tiro libre directo = shot.type=Free Kick (46). Tiro libre indirecto
  ofensivo = pase pass.type=Free Kick con inicio x>=60 (campo rival);
  misma ventana de 15 s. Los tiros libres defensivos no son ataque.
- Por equipo: xG a favor/en contra en ventana de córner y de tiro libre,
  y cuota del xG sin penales que nace de balón parado (play_pattern).

Límites: 3-7 partidos por equipo (un córner vale ~0.03 xG: el ranking
por equipo es ruido con nombre propio); la ventana de 15 s es una
convención declarada, no una ley; sin datos de marcaje ni de altura de
los jugadores; xG es el de StatsBomb, no propio.

Uso: python3 football/src/wc2022_set_pieces.py [--refresh]
Salida: docs/data/wc2022_set_pieces.json · Caché: football/cache/ (gitignored)
Solo biblioteca estándar.
"""
from __future__ import annotations
import argparse, gzip, json, statistics, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
WINDOWS = (10, 15, 20)


def fetch_json(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch_events(match_id, refresh):
    dest = CACHE / f"events_{match_id}.json.gz"
    if dest.exists() and not refresh:
        with gzip.open(dest, "rt", encoding="utf-8") as f:
            return json.load(f)
    events = fetch_json(f"events/{match_id}.json")
    CACHE.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt", encoding="utf-8") as f:
        json.dump(events, f)
    return events


def match_ids():
    try:
        return sorted(m["match_id"] for m in fetch_json("matches/43/106.json"))
    except Exception:
        ids = sorted(int(p.name.split("_")[1].split(".")[0])
                     for p in CACHE.glob("events_*.json.gz"))
        if len(ids) != 64:
            raise
        print("Sin red para la lista de partidos: uso los 64 de la caché.")
        return ids


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def agg(rows):
    """rows: lista de dicts por lanzamiento con shots/xg/goals."""
    n = len(rows)
    if not n:
        return {"n": 0}
    return {"n": n, "with_shot_pct": round(sum(1 for r in rows if r["shots"]) / n, 3),
            "shots": sum(r["shots"] for r in rows),
            "xg": round(sum(r["xg"] for r in rows), 2),
            "xg_per": round(sum(r["xg"] for r in rows) / n, 4),
            "goals": sum(r["goals"] for r in rows),
            "goal_pct": round(sum(1 for r in rows if r["goals"]) / n, 4)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    ids = match_ids()
    corners, freekicks, direct_fk, direct_corner = [], [], [], []
    team = defaultdict(Counter)      # xg/goals for/against por tipo
    pattern = defaultdict(Counter)   # play_pattern de tiros sin penal
    header = Counter()
    for mid in ids:
        events = [e for e in fetch_events(mid, args.refresh) if e.get("period", 0) <= 4]
        teams = sorted({e["team"]["name"] for e in events})
        shots = []
        for e in events:
            if e["type"]["name"] != "Shot":
                continue
            sh = e.get("shot") or {}
            st = (sh.get("type") or {}).get("name")
            if st == "Penalty":
                continue
            row = {"t": secs(e), "period": e["period"], "team": e["team"]["name"],
                   "xg": sh.get("statsbomb_xg") or 0.0,
                   "goal": (sh.get("outcome") or {}).get("name") == "Goal",
                   "head": (sh.get("body_part") or {}).get("name") == "Head",
                   "pattern": (e.get("play_pattern") or {}).get("name")}
            shots.append(row)
            p = pattern[row["pattern"]]
            p["shots"] += 1; p["xg"] += row["xg"]; p["goals"] += row["goal"]
            if row["pattern"] in ("From Corner", "From Free Kick"):
                header["sp_shots"] += 1; header["sp_head"] += row["head"]
            else:
                header["other_shots"] += 1; header["other_head"] += row["head"]
            if st == "Free Kick":
                direct_fk.append({**row, "player": e["player"]["name"]})
            if st == "Corner":
                direct_corner.append({**row, "player": e["player"]["name"]})
        launches = []
        for e in events:
            if e["type"]["name"] != "Pass":
                continue
            ps = e.get("pass") or {}
            pt = (ps.get("type") or {}).get("name")
            if pt not in ("Corner", "Free Kick"):
                continue
            if pt == "Free Kick" and e["location"][0] < 60:
                continue
            end = ps.get("end_location") or [0, 40]
            side = 0 if e["location"][1] < 40 else 80
            # zona lateral relativa al palo de lanzamiento
            rel = (end[1] - side) if side == 0 else (side - end[1])
            launches.append({
                "kind": "corner" if pt == "Corner" else "freekick",
                "t": secs(e), "period": e["period"], "team": e["team"]["name"],
                "opp": [t for t in teams if t != e["team"]["name"]][0],
                "taker": e["player"]["name"],
                "technique": (ps.get("technique") or {}).get("name") or "Sin técnica (raso/corto)",
                "short": (ps.get("height") or {}).get("name") == "Ground Pass"
                         or (ps.get("length") or 99) < 15,
                "zone_x": "Área chica (x≥114)" if end[0] >= 114 else
                          "Zona penal (102–114)" if end[0] >= 102 else "Fuera del área (x<102)",
                "zone_y": "Primer palo" if rel < 27 else "Centro" if rel <= 53 else "Segundo palo",
                "start_x": e["location"][0],
                "shots_by_window": {w: [] for w in WINDOWS}})
        launches.sort(key=lambda r: (r["period"], r["t"]))
        for s in shots:
            if s["pattern"] == "Other":  # penal ya excluido; resto no atribuible
                pass
            for w in WINDOWS:
                cand = [l for l in launches if l["team"] == s["team"]
                        and l["period"] == s["period"] and 0 <= s["t"] - l["t"] <= w]
                if cand:
                    cand[-1]["shots_by_window"][w].append(s)
        for l in launches:
            for w in WINDOWS:
                ss = l["shots_by_window"][w]
                l[f"w{w}"] = {"shots": len(ss), "xg": sum(s["xg"] for s in ss),
                              "goals": sum(s["goal"] for s in ss),
                              "head_shots": sum(s["head"] for s in ss)}
            del l["shots_by_window"]
            (corners if l["kind"] == "corner" else freekicks).append(l)
            c, o = team[l["team"]], team[l["opp"]]
            c[f"{l['kind']}s"] += 1
            c[f"{l['kind']}_xg_for"] += l["w15"]["xg"]; c[f"{l['kind']}_goals_for"] += l["w15"]["goals"]
            o[f"{l['kind']}_xg_against"] += l["w15"]["xg"]; o[f"{l['kind']}_goals_against"] += l["w15"]["goals"]
        for s in shots:
            team[s["team"]]["xg_total_nonpen"] += s["xg"]
            if s["pattern"] in ("From Corner", "From Free Kick"):
                team[s["team"]]["xg_pattern_sp"] += s["xg"]

    def by(rows, key):
        groups = defaultdict(list)
        for r in rows:
            groups[r[key]].append({**r["w15"]})
        return [{"group": k, **agg(v)} for k, v in
                sorted(groups.items(), key=lambda kv: -len(kv[1]))]

    teams_out = []
    for name, c in team.items():
        teams_out.append({
            "team": name, "corners": c["corners"],
            "corner_xg_for": round(c["corner_xg_for"], 2),
            "corner_xg_per": round(c["corner_xg_for"] / c["corners"], 3) if c["corners"] else None,
            "corner_goals_for": c["corner_goals_for"],
            "corner_xg_against": round(c["corner_xg_against"], 2),
            "corner_goals_against": c["corner_goals_against"],
            "freekicks": c["freekicks"],
            "freekick_xg_for": round(c["freekick_xg_for"], 2),
            "freekick_goals_for": c["freekick_goals_for"],
            "xg_total_nonpen": round(c["xg_total_nonpen"], 2),
            "sp_share_pattern": round(c["xg_pattern_sp"] / c["xg_total_nonpen"], 3)
            if c["xg_total_nonpen"] else None})
    teams_out.sort(key=lambda r: -r["corner_xg_for"])
    takers = defaultdict(list)
    for r in corners:
        takers[(r["taker"], r["team"])].append(r["w15"])
    takers_out = [{"taker": k[0], "team": k[1], **agg(v)} for k, v in takers.items()
                  if len(v) >= 10]
    takers_out.sort(key=lambda r: -r["xg_per"])

    out = {
        "meta": {"source": "StatsBomb open data (uso no comercial, con atribución)",
                 "competition": "FIFA World Cup 2022 (43/106)", "matches": len(ids),
                 "cutoff": "2022-12-18 (final); torneo completo, periodos 1-4",
                 "window_seconds": 15, "penalties_excluded": True,
                 "method": "Ventana 15 s tras el lanzamiento, mismo equipo/periodo, "
                           "atribuido al lanzamiento más reciente; ver docstring."},
        "corners": {"total": agg([r["w15"] for r in corners]),
                    "sensitivity": {f"w{w}": agg([r[f"w{w}"] for r in corners]) for w in WINDOWS},
                    "by_technique": by(corners, "technique"),
                    "by_short": [{"group": "Corto/raso", **agg([r["w15"] for r in corners if r["short"]])},
                                 {"group": "Al área", **agg([r["w15"] for r in corners if not r["short"]])}],
                    "by_zone_x": by(corners, "zone_x"), "by_zone_y": by(corners, "zone_y"),
                    "head_share_window_shots": round(
                        sum(r["w15"]["head_shots"] for r in corners) /
                        max(1, sum(r["w15"]["shots"] for r in corners)), 3)},
        "freekicks_indirect": {"total": agg([r["w15"] for r in freekicks]),
                               "sensitivity": {f"w{w}": agg([r[f"w{w}"] for r in freekicks]) for w in WINDOWS},
                               "by_start": [{"group": "x 60–80", **agg([r["w15"] for r in freekicks if r["start_x"] < 80])},
                                            {"group": "x 80–102", **agg([r["w15"] for r in freekicks if 80 <= r["start_x"] < 102])},
                                            {"group": "x ≥102 (borde del área)", **agg([r["w15"] for r in freekicks if r["start_x"] >= 102])}]},
        "direct_freekick_shots": {"n": len(direct_fk),
                                  "xg": round(sum(r["xg"] for r in direct_fk), 2),
                                  "goals": sum(r["goal"] for r in direct_fk),
                                  "xg_per_shot": round(statistics.mean(r["xg"] for r in direct_fk), 3)},
        "direct_corner_shots": {"n": len(direct_corner),
                                "xg": round(sum(r["xg"] for r in direct_corner), 2),
                                "goals": sum(r["goal"] for r in direct_corner)},
        "by_play_pattern": [{"pattern": k, "shots": v["shots"], "xg": round(v["xg"], 2),
                             "goals": v["goals"],
                             "xg_per_shot": round(v["xg"] / v["shots"], 3)}
                            for k, v in sorted(pattern.items(), key=lambda kv: -kv[1]["xg"])],
        "header_share": {"set_piece_pattern": round(header["sp_head"] / header["sp_shots"], 3),
                         "other": round(header["other_head"] / header["other_shots"], 3)},
        "teams": teams_out, "takers_min10": takers_out,
    }
    dest = REPO / "docs" / "data" / "wc2022_set_pieces.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("corners", "freekicks_indirect",
          "direct_freekick_shots", "direct_corner_shots", "header_share")},
          ensure_ascii=False, indent=1))
    print("Equipos top córner:", [(t["team"], t["corners"], t["corner_xg_for"],
          t["corner_goals_for"], t["sp_share_pattern"]) for t in teams_out[:6]])
    print("Lanzadores:", [(t["taker"], t["n"], t["xg_per"]) for t in takers_out[:6]])
    print(f"OK -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
