#!/usr/bin/env python3
"""
Pie débil: ¿definir con la mala cuesta goles? — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) y tiros de penal excluidos.

Verificación de campos: Shot trae body_part (Right Foot 732, Left Foot
433, Head 252, Other 13 en tiros sin penal), technique, first_time,
under_pressure, outcome, statsbomb_xg y location. Pass también trae
body_part (Right 41,403 / Left 19,624 / Head 2,368 / ausente 4,100).
NO hay campo de pie dominante: es un proxy propio (abajo).

Método (propio, declarado)
--------------------------
- Pie dominante proxy: pie mayoritario en los PASES con pie del jugador
  (los tiros no cuentan, para no circularizar), con 30+ pases con pie
  y 60%+ en un pie. Sensibilidad: 20/60% y 50/65%.
- Tiro sin penal: dominante / débil / cabeza-otro / sin dominante claro.
  Por grupo: tiros, xG/tiro, goles, conversión, goles-xG por 100,
  primer toque %, bajo presión %, al arco %, x medio y centralidad.
- La selección manda: el débil solo se usa en buena posición, así que
  la comparación clave es DENTRO de bandas de xG (0-.05/.05-.10/
  .10-.20/.20-.35/.35+): conversión y goles-xG por banda y pie.
- Zurdos vs diestros dominantes; jugadores 8+ tiros con pie (cuota
  débil, goles-xG por pie); selecciones por cuota débil.
Límites: proxy de dominante desde pases (un ambidiestro real puede
quedar «sin claro»); xG StatsBomb ya incluye posición/técnica, no el
pie; un torneo, n débil modesto; asociación, no causalidad.
Uso: python3 football/src/wc2022_weak_foot.py
Salida: docs/data/wc2022_weak_foot.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
FEET = ("Left Foot", "Right Foot")
ORDER = ["Pie dominante", "Pie débil", "Cabeza / otro", "Sin dominante claro"]
BANDS = [(0, .05, "xG 0–.05"), (.05, .10, "xG .05–.10"),
         (.10, .20, "xG .10–.20"), (.20, .35, "xG .20–.35"),
         (.35, 9, "xG .35+")]


def dominant(pass_foot, min_passes, thr):
    dom = {}
    for player, c in pass_foot.items():
        tot = sum(c.values())
        foot, mx = c.most_common(1)[0]
        if tot >= min_passes and mx / tot >= thr:
            dom[player] = (foot, mx / tot, tot)
    return dom


def classify(shot, dom):
    if shot["body"] not in FEET:
        return "Cabeza / otro"
    if shot["player"] not in dom:
        return "Sin dominante claro"
    return "Pie dominante" if shot["body"] == dom[shot["player"]][0] \
        else "Pie débil"


def summarise(sel, total):
    n = len(sel)
    if not n:
        return {"n": 0}
    goals = sum(s["goal"] for s in sel)
    xg = sum(s["xg"] for s in sel)
    return {"n": n, "share": round(n / total, 4),
            "xg_per_shot": round(xg / n, 3), "xg_total": round(xg, 2),
            "goals": goals, "conv_pct": round(goals / n, 4),
            "goals_minus_xg": round(goals - xg, 2),
            "gmxg_per100": round(100 * (goals - xg) / n, 2),
            "first_time_pct": round(sum(s["first_time"] for s in sel) / n, 4),
            "under_pressure_pct": round(
                sum(s["pressure"] for s in sel) / n, 4),
            "on_target_pct": round(sum(s["on_target"] for s in sel) / n, 4),
            "shot_x_mean": round(statistics.mean(s["x"] for s in sel), 1),
            "centrality_mean": round(statistics.mean(
                abs(s["y"] - 40) for s in sel), 1)}


def main():
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz",
                                   "rt", encoding="utf-8").read())
    pass_foot = defaultdict(Counter)
    pass_bp = Counter(); shot_bp = Counter(); outcomes = Counter()
    shots = []
    team_matches = Counter()
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]] += 1
        team_matches[m["away_team"]["away_team_name"]] += 1
        events = json.loads(gzip.open(
            CACHE / f"events_{m['match_id']}.json.gz",
            "rt", encoding="utf-8").read())
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            if e["type"]["name"] == "Pass":
                bp = ((e.get("pass") or {}).get("body_part") or {}).get("name")
                pass_bp[bp] += 1
                if bp in FEET:
                    pass_foot[e["player"]["name"]][bp] += 1
            if e["type"]["name"] != "Shot":
                continue
            sh = e.get("shot") or {}
            if (sh.get("type") or {}).get("name") == "Penalty":
                continue
            body = (sh.get("body_part") or {}).get("name")
            shot_bp[body] += 1
            outcome = (sh.get("outcome") or {}).get("name")
            outcomes[outcome] += 1
            loc = e.get("location") or [0, 40]
            shots.append({
                "player": e["player"]["name"], "team": e["team"]["name"],
                "body": body, "xg": sh.get("statsbomb_xg") or 0.0,
                "goal": outcome == "Goal",
                "on_target": outcome in ("Goal", "Saved", "Saved to Post"),
                "first_time": bool(sh.get("first_time")),
                "pressure": bool(e.get("under_pressure")),
                "technique": (sh.get("technique") or {}).get("name"),
                "x": loc[0], "y": loc[1]})
    total = len(shots)
    dom = dominant(pass_foot, 30, 0.60)
    for s in shots:
        s["group"] = classify(s, dom)
    by_group = [{"group": g, **summarise(
        [s for s in shots if s["group"] == g], total)} for g in ORDER]
    # dentro de bandas de xG: dominante vs débil
    by_band = []
    for lo, hi, label in BANDS:
        for g in ("Pie dominante", "Pie débil"):
            sel = [s for s in shots if s["group"] == g and lo <= s["xg"] < hi]
            if sel:
                by_band.append({"group": f"{label} · {g.replace('Pie ', '')}",
                                **summarise(sel, total)})
    # técnica x pie
    by_technique = []
    for tech in ("Normal", "Half Volley", "Volley"):
        for g in ("Pie dominante", "Pie débil"):
            sel = [s for s in shots if s["group"] == g
                   and s["technique"] == tech]
            if len(sel) >= 10:
                by_technique.append({"group": f"{tech} · {g.replace('Pie ', '')}",
                                     **summarise(sel, total)})
    # zurdos vs diestros dominantes (tiros con pie dominante)
    handed = []
    for foot, label in (("Left Foot", "Dominante zurdo"),
                        ("Right Foot", "Dominante diestro")):
        sel = [s for s in shots if s["group"] in ("Pie dominante", "Pie débil")
               and dom[s["player"]][0] == foot]
        weak = [s for s in sel if s["group"] == "Pie débil"]
        r = summarise(sel, total)
        r.update({"group": label, "players": len(
            {s["player"] for s in sel}),
            "weak_share": round(len(weak) / len(sel), 4) if sel else None,
            "weak_gmxg_per100": summarise(weak, total).get("gmxg_per100")})
        handed.append(r)
    # sensibilidad del proxy
    sensitivity = []
    for minp, thr in ((20, 0.60), (30, 0.60), (50, 0.65)):
        d = dominant(pass_foot, minp, thr)
        groups = defaultdict(list)
        for s in shots:
            groups[classify(s, d)].append(s)
        sensitivity.append({
            "group": f"{minp}+ pases · {int(thr * 100)}%",
            "players_classified": len(d),
            "weak_n": len(groups["Pie débil"]),
            "weak_xg_per_shot": summarise(groups["Pie débil"], total).get("xg_per_shot"),
            "weak_gmxg_per100": summarise(groups["Pie débil"], total).get("gmxg_per100"),
            "dom_gmxg_per100": summarise(groups["Pie dominante"], total).get("gmxg_per100")})
    # jugadores 8+ tiros con pie y dominante claro
    pl = defaultdict(list)
    for s in shots:
        if s["group"] in ("Pie dominante", "Pie débil"):
            pl[s["player"]].append(s)
    players = []
    for name, sel in pl.items():
        if len(sel) < 8:
            continue
        weak = [s for s in sel if s["group"] == "Pie débil"]
        strong = [s for s in sel if s["group"] == "Pie dominante"]
        players.append({
            "player": name, "team": sel[0]["team"],
            "dominant_foot": "Zurdo" if dom[name][0] == "Left Foot" else "Diestro",
            "pass_share": round(dom[name][1], 3),
            "foot_shots": len(sel), "weak_shots": len(weak),
            "weak_share": round(len(weak) / len(sel), 4),
            "weak_goals": sum(s["goal"] for s in weak),
            "weak_xg": round(sum(s["xg"] for s in weak), 2),
            "strong_goals": sum(s["goal"] for s in strong),
            "strong_xg": round(sum(s["xg"] for s in strong), 2),
            "goals_minus_xg": round(sum(s["goal"] for s in sel)
                                    - sum(s["xg"] for s in sel), 2)})
    players.sort(key=lambda r: -r["weak_share"])
    teams = []
    for team in team_matches:
        sel = [s for s in shots if s["team"] == team
               and s["group"] in ("Pie dominante", "Pie débil")]
        if len(sel) < 15:
            continue
        weak = [s for s in sel if s["group"] == "Pie débil"]
        teams.append({"team": team, "matches": team_matches[team],
                      "foot_shots": len(sel),
                      "weak_share": round(len(weak) / len(sel), 4),
                      "weak_xg_per_shot": summarise(weak, total).get("xg_per_shot"),
                      "gmxg_per100": summarise(sel, total).get("gmxg_per100")})
    teams.sort(key=lambda r: -r["weak_share"])
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches), "shots_non_penalty": total,
                    "shot_body_part": dict(shot_bp),
                    "pass_body_part": {str(k): v for k, v in pass_bp.items()},
                    "outcomes": dict(outcomes),
                    "players_classified": len(dom),
                    "limit_label": "Pie dominante = proxy propio desde pases con pie (30+, 60%+; tiros excluidos del proxy); sin dominante claro aparte; xG StatsBomb no incluye el pie; un torneo; asociación, no causalidad.",
                    "method": "Tiro sin penal por pie dominante/débil/cabeza; comparación clave dentro de bandas de xG; sensibilidad del umbral del proxy."},
           "by_group": by_group, "by_band": by_band,
           "by_technique": by_technique, "handedness": handed,
           "sensitivity": sensitivity, "players": players, "teams": teams}
    dest = REPO / "docs/data/wc2022_weak_foot.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                    encoding="utf-8")
    print("shots", total, "classified", len(dom), shot_bp, outcomes)
    print("by_group", by_group)
    print("by_band", by_band)
    print("technique", by_technique)
    print("handed", handed)
    print("sens", sensitivity)
    print("players weak top", players[:8])
    print("teams", teams[:5], teams[-5:])
    print("->", dest)


if __name__ == "__main__":
    main()
