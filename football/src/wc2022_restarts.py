#!/usr/bin/env python3
"""
Reinicios más allá del córner: saques de banda, tiros libres, saques de
meta y de centro — Mundial 2022 completo (64 partidos).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data.

Verificación de campos: pass.type trae Throw-in (2,617), Free Kick
(1,768), Goal Kick (1,002), Kick Off (307) y Corner (569, pieza 17,
aquí solo referencia). play_pattern del tiro (From Throw In, etc.)
existe pero no da denominador por lanzamiento: por eso ventana temporal.

Método (propio, declarado)
--------------------------
- Lanzamiento = pase con pass.type en {Throw-in, Free Kick, Goal Kick,
  Kick Off, Corner}, periodos 1-4 (tanda periodo 5 excluida).
- Ventana 15 s: tiros sin penal del mismo equipo (a favor) y del rival
  (en contra) en el mismo periodo, atribuidos al lanzamiento más
  reciente para no doble-contar. Valor neto = xG a favor - xG en contra
  por lanzamiento. Sensibilidad 30 s en el JSON.
- Tiro libre por zona de inicio (x<40 defensivo, 40-60 medio, >=60
  ofensivo); saque de banda por tercio (x<40, 40-80, >=80).
- Saque de meta: corto/construcción vs largo por longitud del pase
  (<20, 20-35, 35-50, 50+ unidades) + % completado (outcome ausente =
  completado en StatsBomb) y xG neto en 15/30 s.
- Residuo por equipo: xG neto observado en ventana menos esperado por
  su mezcla de reinicios (tasas de liga por tipo), encogido prior 200
  lanzamientos. 3-7 partidos: ruido declarado.

Límites: la ventana es convención; un saque de banda defensivo vale
sobre todo por no perder el balón, que el xG en contra captura solo en
parte; sin datos de presión/marcaje; xG de StatsBomb, no propio.

Uso: python3 football/src/wc2022_restarts.py
Salida: docs/data/wc2022_restarts.json · Caché: football/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
TYPES = {"Throw-in": "Saque de banda", "Free Kick": "Tiro libre",
         "Goal Kick": "Saque de meta", "Kick Off": "Saque de centro",
         "Corner": "Córner (referencia, pieza 17)"}


def secs(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def agg(rows, w=15):
    n = len(rows)
    if not n:
        return {"n": 0}
    xf = sum(r[f"w{w}_for"] for r in rows); xa = sum(r[f"w{w}_against"] for r in rows)
    return {"n": n, "shots_for": sum(r[f"w{w}_shots"] for r in rows),
            "xg_for": round(xf, 2), "xg_for_per": round(xf / n, 4),
            "goals_for": sum(r[f"w{w}_goals"] for r in rows),
            "xg_against": round(xa, 2), "xg_against_per": round(xa / n, 4),
            "net_xg_per": round((xf - xa) / n, 4),
            "with_shot_pct": round(sum(1 for r in rows if r[f"w{w}_shots"]) / n, 3)}


def main():
    ids = sorted(int(p.name.split("_")[1].split(".")[0])
                 for p in CACHE.glob("events_*.json.gz"))
    assert len(ids) == 64, len(ids)
    launches = []
    for mid in ids:
        with gzip.open(CACHE / f"events_{mid}.json.gz", "rt", encoding="utf-8") as f:
            events = [e for e in json.load(f) if e.get("period", 0) <= 4]
        teams = sorted({e["team"]["name"] for e in events})
        shots = []
        for e in events:
            if e["type"]["name"] != "Shot":
                continue
            sh = e.get("shot") or {}
            if (sh.get("type") or {}).get("name") == "Penalty":
                continue
            shots.append({"t": secs(e), "period": e["period"],
                          "team": e["team"]["name"],
                          "xg": sh.get("statsbomb_xg") or 0.0,
                          "goal": (sh.get("outcome") or {}).get("name") == "Goal"})
        ls = []
        for e in events:
            if e["type"]["name"] != "Pass":
                continue
            ps = e.get("pass") or {}
            pt = (ps.get("type") or {}).get("name")
            if pt not in TYPES:
                continue
            x = e["location"][0]
            zone = ("Defensivo (x<40)" if x < 40 else
                    "Medio (40–60)" if x < 60 else "Ofensivo (x≥60)") \
                if pt == "Free Kick" else \
                ("Tercio defensivo (x<40)" if x < 40 else
                 "Tercio medio (40–80)" if x < 80 else "Tercio ofensivo (x≥80)")
            length = ps.get("length") or 0.0
            ls.append({"kind": pt, "t": secs(e), "period": e["period"],
                       "team": e["team"]["name"],
                       "opp": [t for t in teams if t != e["team"]["name"]][0],
                       "x": x, "zone": zone, "length": length,
                       "complete": ps.get("outcome") is None,
                       "length_bin": ("Corto <20 (construir)" if length < 20 else
                                      "20–35" if length < 35 else
                                      "35–50" if length < 50 else "Largo 50+")})
        ls.sort(key=lambda r: (r["period"], r["t"]))
        for r in ls:
            for w in (15, 30):
                r[f"w{w}_for"] = r[f"w{w}_against"] = 0.0
                r[f"w{w}_shots"] = r[f"w{w}_goals"] = 0
        for s in shots:
            for w in (15, 30):
                cand = [r for r in ls if r["period"] == s["period"]
                        and 0 <= s["t"] - r["t"] <= w]
                if not cand:
                    continue
                r = cand[-1]
                if s["team"] == r["team"]:
                    r[f"w{w}_for"] += s["xg"]; r[f"w{w}_shots"] += 1
                    r[f"w{w}_goals"] += s["goal"]
                else:
                    r[f"w{w}_against"] += s["xg"]
        launches.extend(ls)

    by_type = []
    for pt, label in TYPES.items():
        rows = [r for r in launches if r["kind"] == pt]
        by_type.append({"group": label, "kind": pt, **agg(rows),
                        "w30": agg(rows, 30)})
    def by(rows, key, order=None):
        g = defaultdict(list)
        for r in rows:
            g[r[key]].append(r)
        keys = order or sorted(g, key=lambda k: -len(g[k]))
        return [{"group": k, **agg(g[k]), "w30_net_per": agg(g[k], 30)["net_xg_per"]}
                for k in keys if g[k]]
    throwins = [r for r in launches if r["kind"] == "Throw-in"]
    freekicks = [r for r in launches if r["kind"] == "Free Kick"]
    goalkicks = [r for r in launches if r["kind"] == "Goal Kick"]
    gk_bins = []
    for b in ["Corto <20 (construir)", "20–35", "35–50", "Largo 50+"]:
        rows = [r for r in goalkicks if r["length_bin"] == b]
        gk_bins.append({"group": b, **agg(rows),
                        "complete_pct": round(statistics.mean(r["complete"] for r in rows), 3),
                        "mean_length": round(statistics.mean(r["length"] for r in rows), 1),
                        "w30_net_per": agg(rows, 30)["net_xg_per"],
                        "w30_xg_for_per": agg(rows, 30)["xg_for_per"]})
    # residuo por equipo vs mezcla esperada (tipos sin córner)
    league_net = {pt: agg([r for r in launches if r["kind"] == pt])["net_xg_per"]
                  for pt in TYPES}
    team_rows = defaultdict(list)
    for r in launches:
        if r["kind"] != "Corner":
            team_rows[r["team"]].append(r)
    teams = []
    for name, rows in team_rows.items():
        obs = sum(r["w15_for"] - r["w15_against"] for r in rows)
        exp = sum(league_net[r["kind"]] for r in rows)
        n = len(rows)
        teams.append({"team": name, "restarts": n,
                      "net_xg": round(obs, 2), "expected_net_xg": round(exp, 2),
                      "residual": round(obs - exp, 2),
                      "residual_per_shrunk": round((obs - exp) / (n + 200), 4),
                      "throwins": sum(1 for r in rows if r["kind"] == "Throw-in"),
                      "goalkicks": sum(1 for r in rows if r["kind"] == "Goal Kick")})
    teams.sort(key=lambda r: -r["residual_per_shrunk"])
    out = {"meta": {"source": "StatsBomb open data (uso no comercial, con atribución)",
                    "competition": "FIFA World Cup 2022 (43/106)", "matches": 64,
                    "cutoff": "2022-12-18; torneo completo, periodos 1-4, tanda excluida",
                    "window_seconds": 15,
                    "definition": "xG sin penal a favor/en contra en 15 s, atribuido al reinicio más reciente",
                    "counts": dict(Counter(r["kind"] for r in launches))},
           "by_type": by_type,
           "throwin_by_zone": by(throwins, "zone",
               ["Tercio defensivo (x<40)", "Tercio medio (40–80)", "Tercio ofensivo (x≥80)"]),
           "freekick_by_zone": by(freekicks, "zone",
               ["Defensivo (x<40)", "Medio (40–60)", "Ofensivo (x≥60)"]),
           "goalkick_by_length": gk_bins,
           "teams": teams}
    dest = REPO / "docs/data/wc2022_restarts.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in by_type:
        print(r["group"], r["n"], "xg/reinicio", r["xg_for_per"],
              "contra", r["xg_against_per"], "neto", r["net_xg_per"], "goles", r["goals_for"])
    print("banda zona", [(r["group"], r["n"], r["net_xg_per"]) for r in out["throwin_by_zone"]])
    print("meta longitud", [(r["group"], r["n"], r["complete_pct"], r["net_xg_per"], r["w30_net_per"]) for r in gk_bins])
    print("equipos top", teams[:3]); print("equipos bottom", teams[-3:])
    print("->", dest.relative_to(REPO))


if __name__ == "__main__":
    main()
