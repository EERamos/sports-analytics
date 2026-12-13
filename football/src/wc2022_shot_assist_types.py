#!/usr/bin/env python3
"""
Tipos de pase clave: cutback, centro, pase filtrado — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido; tiros de penal excluidos.

Verificación de campos: Pass trae height (Ground/Low/High), type
(Corner/Free Kick/...), y banderas cross, through_ball, cut_back,
shot_assist, goal_assist, assisted_shot_id; Shot trae key_pass_id,
statsbomb_xg, first_time, body_part. Es decir, el tipo de asistencia
SÍ está en la fuente; no hay que inferirlo de la geometría.

Método (propio, declarado)
--------------------------
- Tiro sin penal enlazado a su pase clave por shot.key_pass_id.
  Clasificación jerárquica y excluyente del pase clave:
  cut_back > through_ball > cross > otro pase clave. Sin key_pass_id
  = tiro sin pase clave (rebote, conducción, balón suelto...).
- Por tipo: tiros, cuota, xG/tiro, goles, conversión vs xG,
  primer toque %, x medio del tiro, longitud media del pase,
  altura del pase (raso/bajo/alto).
- Denominador: TODOS los pases con cada bandera (centro/filtrado/
  cutback), no solo los que acabaron en tiro: pases, % que generan
  tiro (shot_assist o goal_assist), xG enlazado por 100 pases, % completado
  (sin outcome = completado en StatsBomb).
- Cruce tipo x altura; jugadores con 5+ pases clave (xG asistido);
  selecciones: xG asistido por partido y mezcla de tipos.
Límites: las banderas son del charting StatsBomb (un centro raso
hacia atrás puede ser cutback y centro a la vez: la jerarquía lo
cuenta como cutback y se declara el solape); un torneo; xG
StatsBomb; asociación, no causalidad.
Uso: python3 football/src/wc2022_shot_assist_types.py
Salida: docs/data/wc2022_shot_assists.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
ORDER = ["Cutback", "Pase filtrado", "Centro", "Otro pase clave",
         "Sin pase clave"]


def classify(p):
    if p.get("cut_back"):
        return "Cutback"
    if p.get("through_ball"):
        return "Pase filtrado"
    if p.get("cross"):
        return "Centro"
    return "Otro pase clave"


def main():
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz",
                                   "rt", encoding="utf-8").read())
    team_matches = Counter()
    shots = []          # tiro + tipo de pase clave
    passes = []         # todos los pases con bandera de interés
    overlap = Counter()
    for m in matches:
        home = m["home_team"]["home_team_name"]
        away = m["away_team"]["away_team_name"]
        team_matches[home] += 1; team_matches[away] += 1
        events = json.loads(gzip.open(
            CACHE / f"events_{m['match_id']}.json.gz",
            "rt", encoding="utf-8").read())
        by_id = {e["id"]: e for e in events}
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            if e["type"]["name"] == "Pass":
                p = e.get("pass") or {}
                flags = tuple(k for k in ("cut_back", "through_ball",
                                          "cross") if p.get(k))
                if len(flags) > 1:
                    overlap["+".join(flags)] += 1
                if flags:
                    passes.append({
                        "type": classify(p), "team": e["team"]["name"],
                        "player": e["player"]["name"],
                        "shot_assist": bool(p.get("shot_assist") or p.get("goal_assist")),
                        "completed": "outcome" not in p,
                        "height": (p.get("height") or {}).get("name"),
                    })
            if e["type"]["name"] != "Shot":
                continue
            sh = e.get("shot") or {}
            if (sh.get("type") or {}).get("name") == "Penalty":
                continue
            kp = by_id.get(sh.get("key_pass_id") or "")
            if kp and kp["type"]["name"] == "Pass":
                p = kp.get("pass") or {}
                typ = classify(p)
                height = (p.get("height") or {}).get("name")
                plen = p.get("length")
                passer = kp["player"]["name"]
            else:
                typ, height, plen, passer = "Sin pase clave", None, None, None
            shots.append({
                "type": typ, "team": e["team"]["name"],
                "player": e["player"]["name"], "passer": passer,
                "xg": sh.get("statsbomb_xg") or 0.0,
                "goal": (sh.get("outcome") or {}).get("name") == "Goal",
                "first_time": bool(sh.get("first_time")),
                "x": e["location"][0] if e.get("location") else None,
                "height": height, "pass_len": plen,
            })
    total = len(shots)

    def summarise(sel):
        n = len(sel)
        if not n:
            return {"n": 0}
        lens = [s["pass_len"] for s in sel if s["pass_len"] is not None]
        xs = [s["x"] for s in sel if s["x"] is not None]
        return {"n": n, "share": round(n / total, 4),
                "xg_per_shot": round(statistics.mean(s["xg"] for s in sel), 3),
                "xg_total": round(sum(s["xg"] for s in sel), 2),
                "goals": sum(s["goal"] for s in sel),
                "conv_pct": round(sum(s["goal"] for s in sel) / n, 4),
                "first_time_pct": round(
                    sum(s["first_time"] for s in sel) / n, 4),
                "shot_x_mean": round(statistics.mean(xs), 1) if xs else None,
                "pass_len_mean": round(statistics.mean(lens), 1) if lens else None}

    by_type = [{"group": t, **summarise([s for s in shots if s["type"] == t])}
               for t in ORDER]
    # denominador: todos los pases con bandera
    denom = []
    for t in ("Cutback", "Pase filtrado", "Centro"):
        sel = [p for p in passes if p["type"] == t]
        linked_xg = sum(s["xg"] for s in shots if s["type"] == t)
        denom.append({"group": t, "passes": len(sel),
                      "shot_pct": round(sum(p["shot_assist"] for p in sel)
                                        / len(sel), 4) if sel else None,
                      "completed_pct": round(
                          sum(p["completed"] for p in sel) / len(sel), 4)
                      if sel else None,
                      "xg_per_100_passes": round(100 * linked_xg / len(sel), 2)
                      if sel else None})
    # tipo x altura (solo con pase clave)
    by_height = []
    for t in ORDER[:4]:
        for h in ("Ground Pass", "Low Pass", "High Pass"):
            sel = [s for s in shots if s["type"] == t and s["height"] == h]
            if len(sel) >= 10:
                r = summarise(sel)
                by_height.append({"group": f"{t} · {h}", **r})
    # jugadores: pases clave
    pl = defaultdict(list)
    for s in shots:
        if s["passer"]:
            pl[s["passer"]].append(s)
    players = []
    for name, sel in pl.items():
        if len(sel) < 5:
            continue
        mix = Counter(s["type"] for s in sel)
        players.append({"player": name, "team": sel[0]["team"],
                        "key_passes": len(sel),
                        "xg_assisted": round(sum(s["xg"] for s in sel), 2),
                        "xg_per_key": round(statistics.mean(
                            s["xg"] for s in sel), 3),
                        "assists": sum(s["goal"] for s in sel),
                        "cutbacks": mix["Cutback"],
                        "through": mix["Pase filtrado"],
                        "crosses": mix["Centro"]})
    players.sort(key=lambda r: -r["xg_assisted"])
    # selecciones
    teams = []
    for team in team_matches:
        sel = [s for s in shots if s["team"] == team and s["passer"]]
        if not sel:
            continue
        mix = Counter(s["type"] for s in sel)
        teams.append({"team": team, "matches": team_matches[team],
                      "key_passes": len(sel),
                      "xg_assisted_per_match": round(
                          sum(s["xg"] for s in sel) / team_matches[team], 3),
                      "xg_per_key": round(statistics.mean(
                          s["xg"] for s in sel), 3),
                      "cutback_share": round(mix["Cutback"] / len(sel), 4),
                      "cross_share": round(mix["Centro"] / len(sel), 4),
                      "through_share": round(mix["Pase filtrado"] / len(sel), 4)})
    teams.sort(key=lambda r: -r["xg_assisted_per_match"])
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches), "shots_non_penalty": total,
                    "shots_with_key_pass": sum(1 for s in shots if s["passer"]),
                    "overlap": dict(overlap),
                    "limit_label": "Clasificación jerárquica cut_back > through_ball > cross (banderas StatsBomb; solapes declarados en overlap); tiros de penal y periodo 5 excluidos; denominador = todos los pases con bandera; un torneo; asociación, no causalidad.",
                    "method": "Tiro sin penal enlazado por key_pass_id a su pase clave; xG StatsBomb por tipo; xG por 100 pases con bandera."},
           "by_type": by_type, "denominator": denom,
           "by_height": by_height, "players": players, "teams": teams}
    dest = REPO / "docs/data/wc2022_shot_assists.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("shots", total, "with key", out["meta"]["shots_with_key_pass"],
          "overlap", dict(overlap))
    print("by_type", by_type)
    print("denom", denom)
    print("height", by_height)
    print("players top", players[:8])
    print("teams top", teams[:5], "bottom", teams[-5:])
    print("->", dest)


if __name__ == "__main__":
    main()
