#!/usr/bin/env python3
"""
Final del Mundial 2022 (Argentina vs Francia): mapa de tiros y xG.

Datos: StatsBomb open data (licencia no comercial, con atribución).
  https://github.com/statsbomb/open-data
Competencia 43 (FIFA World Cup), temporada 106 (2022). El partido final se
localiza desde matches/43/106.json (stage == "Final"); no se hardcodea el id
salvo como verificación cruzada en los tests.

Uso:
    python3 football/src/wc2022_final_xg.py [--no-chart]

Salidas:
    docs/data/wc2022_final.json   (tiros + resumen, para el sitio)
    football/outputs/wc2022_final_shot_map.png  (solo local, gitignored;
    el sitio dibuja el mapa en SVG del lado del cliente)

Solo biblioteca estándar para la extracción; matplotlib es opcional y solo
se usa para el PNG de verificación local.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
COMPETITION_ID = 43  # FIFA World Cup
SEASON_ID = 106  # 2022
REPO = Path(__file__).resolve().parents[2]
BIG_CHANCE_XG = 0.30  # umbral editorial para "ocasión clara" (documentado)


def fetch(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "sports-analytics/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def find_final() -> dict:
    matches = fetch(f"matches/{COMPETITION_ID}/{SEASON_ID}.json")
    finals = [m for m in matches if m.get("competition_stage", {}).get("name") == "Final"]
    if len(finals) != 1:
        raise SystemExit(f"Se esperaba 1 final, se encontraron {len(finals)}")
    return finals[0]


def extract_shots(events: list[dict]) -> list[dict]:
    shots = []
    for e in events:
        if e.get("type", {}).get("name") != "Shot":
            continue
        s = e["shot"]
        loc = e.get("location") or [None, None]
        shots.append({
            "id": e["id"],
            "team": e["team"]["name"],
            "player": e["player"]["name"],
            "minute": e["minute"],
            "second": e["second"],
            "period": e["period"],
            "x": loc[0],
            "y": loc[1],
            "xg": s.get("statsbomb_xg"),
            "outcome": s.get("outcome", {}).get("name"),
            "body_part": s.get("body_part", {}).get("name"),
            "shot_type": s.get("type", {}).get("name"),
            "technique": s.get("technique", {}).get("name"),
            "first_time": bool(s.get("first_time", False)),
            "under_pressure": bool(e.get("under_pressure", False)),
            "goal": s.get("outcome", {}).get("name") == "Goal",
            "penalty": s.get("type", {}).get("name") == "Penalty",
        })
    shots.sort(key=lambda z: (z["period"], z["minute"], z["second"]))
    return shots


def split_shootout(shots):
    """El periodo 5 es la tanda de penales: no cuenta como tiros del partido."""
    match = [s for s in shots if s["period"] < 5]
    shootout = [s for s in shots if s["period"] == 5]
    return match, shootout


def summarize(shots: list[dict], teams: list[str]) -> dict:
    out = {}
    for team in teams:
        t = [s for s in shots if s["team"] == team]
        open_play = [s for s in t if not s["penalty"]]
        xg = sum(s["xg"] for s in t)
        out[team] = {
            "shots": len(t),
            "xg": round(xg, 3),
            "goals": sum(s["goal"] for s in t),
            "xg_per_shot": round(xg / len(t), 3) if t else 0,
            "penalties": sum(s["penalty"] for s in t),
            "penalty_xg": round(sum(s["xg"] for s in t if s["penalty"]), 3),
            "open_play_shots": len(open_play),
            "open_play_xg": round(sum(s["xg"] for s in open_play), 3),
            "big_chances_xg_ge_0_30": sum(s["xg"] >= BIG_CHANCE_XG for s in t),
            "on_target": sum(s["outcome"] in ("Goal", "Saved", "Saved to Post") for s in t),
            "outcomes": dict(Counter(s["outcome"] for s in t)),
        }
    # Goleadores / tiradores
    by_player: dict[str, dict] = {}
    for s in shots:
        p = by_player.setdefault(s["player"], {"player": s["player"], "team": s["team"],
                                                "shots": 0, "xg": 0.0, "goals": 0})
        p["shots"] += 1
        p["xg"] += s["xg"]
        p["goals"] += s["goal"]
    top = sorted(by_player.values(), key=lambda p: -p["xg"])
    for p in top:
        p["xg"] = round(p["xg"], 3)
    # Carrera de xG acumulado por minuto de partido
    cum = {team: 0.0 for team in teams}
    race = [{"minute": 0, **{t: 0.0 for t in teams}}]
    for s in shots:
        cum[s["team"]] += s["xg"]
        race.append({"minute": s["minute"], "team": s["team"], "player": s["player"],
                     "xg_shot": round(s["xg"], 3), "goal": s["goal"],
                     **{t: round(cum[t], 3) for t in teams}})
    return {"teams": out, "top_shooters": top, "xg_race": race}


def make_chart(shots: list[dict], teams: list[str], path: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Arc, Rectangle
    except ImportError:
        print("matplotlib no disponible: se omite el PNG (el sitio usa SVG).")
        return False
    colors = {teams[0]: "#3d7ea6", teams[1]: "#1d3557"}
    fig, ax = plt.subplots(figsize=(10, 6.5))
    fig.patch.set_facecolor("#f4efe4"); ax.set_facecolor("#f4efe4")
    ax.add_patch(Rectangle((0, 0), 120, 80, fill=False, lw=1.4, ec="#171512"))
    ax.plot([60, 60], [0, 80], color="#171512", lw=0.8)
    ax.add_patch(Arc((60, 40), 20, 20, ec="#171512", lw=0.8))
    for x0 in (0, 102):
        ax.add_patch(Rectangle((x0, 18), 18, 44, fill=False, lw=0.9, ec="#171512"))
        ax.add_patch(Rectangle((x0 if x0 == 0 else 114, 30), 6, 20, fill=False, lw=0.9, ec="#171512"))
    for s in shots:
        # StatsBomb orienta el ataque hacia x=120 para ambos equipos.
        ax.scatter(s["x"], 80 - s["y"], s=60 + 900 * s["xg"],
                   c=colors[s["team"]], alpha=0.85 if s["goal"] else 0.45,
                   edgecolors="#c8102e" if s["goal"] else "#171512",
                   linewidths=1.6 if s["goal"] else 0.5)
    ax.set_xlim(-2, 122); ax.set_ylim(-2, 82); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Argentina vs Francia — tiros (tamaño = xG, borde rojo = gol)\n"
                 "Data: StatsBomb open data", fontsize=11, loc="left")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-chart", action="store_true")
    args = ap.parse_args()

    match = find_final()
    match_id = match["match_id"]
    home, away = match["home_team"]["home_team_name"], match["away_team"]["away_team_name"]
    print(f"Final: {home} vs {away} · match_id={match_id} · {match['match_date']} · "
          f"marcador registrado {match['home_score']}-{match['away_score']}")

    events = fetch(f"events/{match_id}.json")
    shots, shootout = split_shootout(extract_shots(events))
    summary = summarize(shots, [home, away])

    payload = {
        "meta": {
            "match_id": match_id, "date": match["match_date"],
            "competition": "FIFA World Cup 2022 — Final",
            "stadium": match.get("stadium", {}).get("name"),
            "home": home, "away": away,
            "home_score": match["home_score"], "away_score": match["away_score"],
            "note": "Marcador tras prórroga (periodos 1-4). La tanda (periodo 5) va aparte en shootout y no entra en los totales.",
            "source": "Data: StatsBomb open data",
            "source_url": "https://github.com/statsbomb/open-data",
            "license": "StatsBomb open data — uso no comercial con atribución.",
            "pitch": {"length": 120, "width": 80,
                      "orientation": "Ambos equipos atacan hacia x=120 en los datos."},
            "big_chance_threshold_xg": BIG_CHANCE_XG,
        },
        "summary": summary,
        "shots": shots,
        "shootout": shootout,
    }
    out = REPO / "docs" / "data" / "wc2022_final.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Escrito {out.relative_to(REPO)} · {len(shots)} tiros")
    for team, s in summary["teams"].items():
        print(f"  {team}: {s['shots']} tiros · xG {s['xg']:.2f} · {s['goals']} goles · "
              f"xG/tiro {s['xg_per_shot']:.3f} · penales {s['penalties']} (xG {s['penalty_xg']:.2f}) · "
              f"xG sin penales {s['open_play_xg']:.2f}")
    print("Top xG:", [(p["player"], p["xg"], p["shots"], p["goals"]) for p in summary["top_shooters"][:5]])
    top_chances = sorted(shots, key=lambda s: -s["xg"])[:6]
    for s in top_chances:
        print(f"  chance {s['minute']}' {s['player']} ({s['team']}) xG={s['xg']:.3f} "
              f"{s['shot_type']} -> {s['outcome']}")
    if not args.no_chart:
        png = REPO / "football" / "outputs" / "wc2022_final_shot_map.png"
        if make_chart(shots, [home, away], png):
            print(f"PNG local (gitignored): {png.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
