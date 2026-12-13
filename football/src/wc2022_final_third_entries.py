#!/usr/bin/env python3
"""
Entradas al último tercio: canal, modo y valor — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido.

Verificación de campos: cada evento trae possession/possession_team,
location y, en Pass/Carry, end_location; los tiros traen
shot.statsbomb_xg y shot.type (Penalty separable). Sin tracking: la
entrada se mide con eventos con balón, no con posiciones sin balón.

Método (propio, declarado)
--------------------------
- Posesión StatsBomb; eventos con balón del poseedor con location.
  Puntos recorridos = location de cada evento + end_location de
  Pass/Carry (un pase de x=75 a x=95 entra al último tercio en su
  destino, no en la recepción siguiente).
- Entrada = primer punto con x>=80 tras un punto previo con x<80 en
  la misma posesión (una por posesión). Posesiones que nacen con
  x>=80 se cuentan aparte («nacen en el tercio»: balón parado, robo
  alto) y no son entradas. Sin entrada: nunca cruza.
- Canal por y de la entrada (cancha 80 de ancho): izquierdo
  y<26.67, central 26.67-53.33, derecho y>53.33. Profundidad de la
  entrada: 80-90 / 90-100 / 100+. Modo: tipo del evento que cruza
  (pase/conducción/recepción/otro).
- Valor tras la entrada: tiro sin penal en la misma posesión con
  timestamp >= entrada, xG sin penal tras la entrada, gol, y toque
  en el área (x>=102, 18<=y<=62) tras la entrada.
- Equipos: entradas/partido, xG/entrada, % tiro, cuota central;
  correlaciones entre selecciones (n=32, un torneo).
Límites: una entrada por posesión (reentradas no cuentan); el canal
es el del primer cruce, no el del tiro; xG de StatsBomb; sin ajuste
por marcador/rival; asociación, no causalidad.
Uso: python3 football/src/wc2022_final_third_entries.py
Salida: docs/data/wc2022_final_third.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
ON_BALL = {"Pass", "Carry", "Dribble", "Ball Receipt*", "Miscontrol",
           "Dispossessed", "Shot", "Foul Won", "Ball Recovery",
           "Interception", "Clearance", "50/50", "Duel", "Offside"}
MODE = {"Pass": "Pase", "Carry": "Conducción", "Ball Receipt*": "Recepción"}


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def channel(y):
    return "Izquierdo" if y < 80 / 3 else "Central" if y <= 160 / 3 else "Derecho"


def depth(x):
    return "80–90" if x < 90 else "90–100" if x < 100 else "100+"


def summarise(sel):
    n = len(sel)
    if not n:
        return {"n": 0}
    shots = sum(p["shots"] for p in sel)
    return {"n": n, "share": None,
            "shot_pct": round(sum(p["shots"] > 0 for p in sel) / n, 4),
            "xg_per_entry": round(sum(p["xg"] for p in sel) / n, 4),
            "xg_per_shot": round(sum(p["xg"] for p in sel) / shots, 3) if shots else None,
            "goals_per_100": round(100 * sum(p["goals"] for p in sel) / n, 2),
            "box_pct": round(sum(p["box"] for p in sel) / n, 4),
            "entry_x_mean": round(statistics.mean(p["entry_x"] for p in sel), 1)}


def corr(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(sum((x - mx) * (y - my) for x, y in pairs) / den, 3) if den else None


def main():
    matches = json.loads(gzip.open(CACHE / "matches_43_106.json.gz", "rt", encoding="utf-8").read())
    team_matches = Counter()
    entries, born, no_entry = [], [], []
    poss_total = 0
    for m in matches:
        home, away = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        team_matches[home] += 1; team_matches[away] += 1
        events = json.loads(gzip.open(CACHE / f"events_{m['match_id']}.json.gz", "rt", encoding="utf-8").read())
        groups = defaultdict(list)
        for e in events:
            if e.get("period", 5) >= 5:
                continue
            groups[e["possession"]].append(e)
        for pid, evs in groups.items():
            team = evs[0]["possession_team"]["name"]
            pattern = evs[0]["play_pattern"]["name"]
            on = [e for e in evs if e["type"]["name"] in ON_BALL
                  and e["team"]["name"] == team and e.get("location")]
            if not on:
                continue
            poss_total += 1
            on.sort(key=lambda e: (secs(e), e.get("index", 0)))
            # puntos (x, y, evento, es_destino)
            pts = []
            for e in on:
                pts.append((e["location"][0], e["location"][1], e, False))
                end = (e.get("pass") or e.get("carry") or {}).get("end_location")
                if e["type"]["name"] in ("Pass", "Carry") and end:
                    pts.append((end[0], end[1], e, True))
            shots_all = [e for e in on if e["type"]["name"] == "Shot"
                         and e.get("shot", {}).get("type", {}).get("name") != "Penalty"]

            def value_from(t0):
                sh = [e for e in shots_all if secs(e) >= t0]
                box = any(x >= 102 and 18 <= y <= 62 and secs(e) >= t0
                          for x, y, e, _ in pts)
                return {"shots": len(sh),
                        "xg": sum(e.get("shot", {}).get("statsbomb_xg") or 0.0 for e in sh),
                        "goals": sum(e.get("shot", {}).get("outcome", {}).get("name") == "Goal" for e in sh),
                        "box": box}

            if pts[0][0] >= 80:
                born.append({"team": team, "pattern": pattern,
                             "entry_x": pts[0][0], **value_from(secs(on[0]))})
                continue
            cross = None
            seen_below = False
            for x, y, e, is_end in pts:
                if x < 80:
                    seen_below = True
                elif seen_below:
                    cross = (x, y, e, is_end)
                    break
            if cross is None:
                no_entry.append({"team": team, "pattern": pattern,
                                 "entry_x": max(p[0] for p in pts),
                                 **value_from(secs(on[0]))})
                continue
            x, y, e, is_end = cross
            entries.append({"team": team, "pattern": pattern,
                            "channel": channel(y), "depth": depth(x),
                            "mode": MODE.get(e["type"]["name"], "Otro"),
                            "entry_x": x, "entry_y": y,
                            **value_from(secs(e))})
    total_e = len(entries)

    def grouped(key, order):
        rows = []
        for label in order:
            sel = [p for p in entries if p[key] == label]
            r = {"group": label, **summarise(sel)}
            r["share"] = round(len(sel) / total_e, 4) if total_e else None
            rows.append(r)
        return rows

    by_channel = grouped("channel", ["Izquierdo", "Central", "Derecho"])
    by_depth = grouped("depth", ["80–90", "90–100", "100+"])
    by_mode = grouped("mode", ["Pase", "Conducción", "Recepción", "Otro"])
    by_pattern = []
    for pat in sorted(set(p["pattern"] for p in entries),
                      key=lambda p: -sum(1 for q in entries if q["pattern"] == p)):
        sel = [p for p in entries if p["pattern"] == pat]
        if len(sel) >= 50:
            r = {"group": pat, **summarise(sel)}
            r["share"] = round(len(sel) / total_e, 4)
            by_pattern.append(r)
    comparison = []
    for label, sel in (("Con entrada (cruza x=80)", entries),
                       ("Nace en el tercio (x≥80)", born),
                       ("Sin entrada (nunca cruza)", no_entry)):
        r = {"group": label, **summarise(sel)}
        r["share"] = round(len(sel) / poss_total, 4)
        comparison.append(r)
    teams = []
    for team in team_matches:
        sel = [p for p in entries if p["team"] == team]
        if not sel:
            continue
        base = summarise(sel)
        teams.append({"team": team, "matches": team_matches[team],
                      "entries_per_match": round(len(sel) / team_matches[team], 1),
                      "central_share": round(sum(p["channel"] == "Central" for p in sel) / len(sel), 4),
                      "xg_per_match_entries": round(sum(p["xg"] for p in sel) / team_matches[team], 3),
                      **{k: base[k] for k in ("n", "shot_pct", "xg_per_entry",
                                              "xg_per_shot", "goals_per_100", "box_pct")}})
    teams.sort(key=lambda r: -r["xg_per_entry"])
    out = {"meta": {"source": "StatsBomb open data, FIFA World Cup 2022 (43/106)",
                    "license": "Uso no comercial con atribución. Data: StatsBomb open data.",
                    "matches": len(matches), "possessions_total": poss_total,
                    "entries": total_e, "born_in_third": len(born),
                    "no_entry": len(no_entry),
                    "corr_entries_xg_entry": corr([(t["entries_per_match"], t["xg_per_entry"]) for t in teams]),
                    "corr_central_xg_entry": corr([(t["central_share"], t["xg_per_entry"]) for t in teams]),
                    "corr_entries_xg_match": corr([(t["entries_per_match"], t["xg_per_match_entries"]) for t in teams]),
                    "limit_label": "Una entrada por posesión (primer cruce x>=80 tras punto x<80; reentradas no cuentan); canal del primer cruce, no del tiro; posesiones que nacen en el tercio aparte; xG sin penal tras la entrada; periodo 5 excluido; sin tracking; asociación, no causalidad.",
                    "method": "Puntos con balón + end_location de pase/conducción; canal por tercios de y; valor = tiro/xG sin penal en la posesión desde la entrada; toque en área x>=102."},
           "by_channel": by_channel, "by_depth": by_depth, "by_mode": by_mode,
           "by_pattern": by_pattern, "comparison": comparison, "teams": teams}
    dest = REPO / "docs/data/wc2022_final_third.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("poss", poss_total, "entries", total_e, "born", len(born), "no", len(no_entry))
    for k in ("by_channel", "by_depth", "by_mode", "by_pattern", "comparison"):
        print(k, out[k])
    print("teams xg/entry top", teams[:6]); print("bottom", teams[-6:])
    print("corr", out["meta"]["corr_entries_xg_entry"],
          out["meta"]["corr_central_xg_entry"], out["meta"]["corr_entries_xg_match"])
    print("->", dest)


if __name__ == "__main__":
    main()
