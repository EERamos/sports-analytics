#!/usr/bin/env python3
"""
Compactez defensiva (proxy de freeze frame) — Mundial 2022 (64 partidos).

Datos: StatsBomb open data (no comercial, con atribución).
Data: StatsBomb open data.

Verificación de campos: shot.freeze_frame existe SOLO en tiros (no hay
tracking continuo en open data): posiciones de compañeros/rivales en el
instante del tiro. Por eso esto es un proxy condicionado a que el rival
ya tiró: mide cómo se ve la defensa cuando concede el tiro, no su forma
media sin balón. Rotulado en página/JSON.

Método (propio, declarado)
--------------------------
- Tiros sin penal, periodos 1-4 (tanda periodo 5 excluida), con freeze
  frame. Defensores = rivales en el frame (teammate=false), portero
  aparte por posición.
- Por tiro: nº defensores en frame, x media de defensores de campo
  (altura de bloque proxy; cancha 120x80, ataque hacia x=120, así que
  x alta = bloque hundido cerca de su portería), dispersión (sd de x e y),
  defensor más cercano al tirador, defensores entre tirador y portería
  (x mayor que el tirador), distancia del portero a su línea (120-x).
- xG por terciles de cada métrica; equipos defensores (xG/tiro concedido,
  compactez media); correlaciones descriptivas entre equipos.
Límites: selección (solo tiros concedidos), frame recortado por cámara
(no siempre 11 rivales), 3-7 partidos/equipo, xG de StatsBomb.

Uso: python3 football/src/wc2022_defensive_compactness.py
Salida: docs/data/wc2022_defensive_compactness.json · Caché: football/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def corr(xs, ys):
    if len(xs) < 3: return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(num/den, 3) if den else None


def terciles(rows, key, labels):
    s = sorted(rows, key=lambda r: r[key]); n = len(s); out = []
    for i, lab in enumerate(labels):
        chunk = s[i*n//3:(i+1)*n//3]
        out.append({"group": lab, "n": len(chunk),
                    "metric_mean": round(statistics.mean(r[key] for r in chunk), 2),
                    "xg_per_shot": round(statistics.mean(r["xg"] for r in chunk), 4),
                    "goals": sum(r["goal"] for r in chunk),
                    "goal_rate": round(statistics.mean(r["goal"] for r in chunk), 4)})
    return out


def main():
    ids = sorted(int(p.name.split("_")[1].split(".")[0])
                 for p in CACHE.glob("events_*.json.gz"))
    assert len(ids) == 64, len(ids)
    rows = []
    for mid in ids:
        with gzip.open(CACHE / f"events_{mid}.json.gz", "rt", encoding="utf-8") as f:
            events = json.load(f)
        teams = sorted({e["team"]["name"] for e in events})
        for e in events:
            if e["type"]["name"] != "Shot" or e.get("period", 0) > 4:
                continue
            sh = e["shot"]
            if sh["type"]["name"] == "Penalty" or "freeze_frame" not in sh:
                continue
            sx, sy = e["location"]
            defs = [p for p in sh["freeze_frame"] if not p["teammate"]]
            gk = [p for p in defs if p["position"]["name"] == "Goalkeeper"]
            field = [p for p in defs if p["position"]["name"] != "Goalkeeper"]
            if len(field) < 3:
                continue
            xs = [p["location"][0] for p in field]; ys = [p["location"][1] for p in field]
            rows.append({
                "attack": e["team"]["name"],
                "defense": [t for t in teams if t != e["team"]["name"]][0],
                "xg": sh["statsbomb_xg"],
                "goal": 1 if sh["outcome"]["name"] == "Goal" else 0,
                "shot_x": sx,
                "n_def": len(defs), "n_field": len(field),
                "block_x": statistics.mean(xs),
                "spread_x": statistics.pstdev(xs), "spread_y": statistics.pstdev(ys),
                "nearest": min(math.hypot(x-sx, y-sy) for x, y in zip(xs, ys)),
                "between": sum(1 for x in xs if x > sx),
                "gk_off_line": (120 - gk[0]["location"][0]) if gk else None,
            })
    n = len(rows)
    meta = {"matches": 64, "shots_with_frame": n,
            "goals": sum(r["goal"] for r in rows),
            "xg_per_shot": round(statistics.mean(r["xg"] for r in rows), 4),
            "mean_defenders_in_frame": round(statistics.mean(r["n_def"] for r in rows), 2),
            "full_11_share": round(statistics.mean(r["n_def"] >= 11 for r in rows), 3),
            "source": "StatsBomb open data (no comercial, con atribución)",
            "proxy_label": "Freeze frame solo en tiros: compactez condicionada a conceder el tiro, no forma media sin balón; frame recortado por cámara."}
    by_metric = {
        "block_x": terciles(rows, "block_x", ["Bloque alto (x baja)", "Bloque medio", "Bloque hundido (x alta)"]),
        "spread_y": terciles(rows, "spread_y", ["Estrecho (sd y baja)", "Ancho medio", "Muy ancho"]),
        "spread_x": terciles(rows, "spread_x", ["Corto (sd x baja)", "Largo medio", "Muy largo"]),
        "nearest": terciles(rows, "nearest", ["Defensor pegado", "Distancia media", "Tirador libre"]),
        "between": terciles(rows, "between", ["Pocos entre tiro y portería", "Intermedio", "Muro entre tiro y portería"]),
        "n_def": terciles(rows, "n_def", ["Pocos rivales en frame", "Intermedio", "Frame lleno"]),
    }
    gk_rows = [r for r in rows if r["gk_off_line"] is not None]
    by_metric["gk_off_line"] = terciles(gk_rows, "gk_off_line",
                                        ["Portero en la línea", "Portero medio", "Portero adelantado"])
    teams = []
    by_def = defaultdict(list)
    for r in rows: by_def[r["defense"]].append(r)
    for t, rs in by_def.items():
        teams.append({"team": t, "shots_faced": len(rs),
                      "xg_per_shot": round(statistics.mean(r["xg"] for r in rs), 4),
                      "goals": sum(r["goal"] for r in rs),
                      "block_x": round(statistics.mean(r["block_x"] for r in rs), 1),
                      "spread_y": round(statistics.mean(r["spread_y"] for r in rs), 1),
                      "spread_x": round(statistics.mean(r["spread_x"] for r in rs), 1),
                      "nearest": round(statistics.mean(r["nearest"] for r in rs), 2),
                      "between": round(statistics.mean(r["between"] for r in rs), 2),
                      "n_def": round(statistics.mean(r["n_def"] for r in rs), 2)})
    teams.sort(key=lambda t: t["xg_per_shot"])
    corrs = {k: corr([t[k] for t in teams], [t["xg_per_shot"] for t in teams])
             for k in ("block_x", "spread_y", "spread_x", "nearest", "between", "n_def")}
    shot_level = {k: corr([r[k] for r in rows], [r["xg"] for r in rows])
                  for k in ("block_x", "spread_y", "spread_x", "nearest", "between", "n_def", "shot_x")}
    out = {"meta": meta, "by_metric": by_metric, "teams": teams,
           "team_correlations": corrs, "shot_correlations": shot_level}
    dest = REPO / "docs" / "data" / "wc2022_defensive_compactness.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print(json.dumps(by_metric, ensure_ascii=False))
    print("teams best/worst", teams[:3], teams[-3:])
    print("corr team", corrs, "shot", shot_level)


if __name__ == "__main__":
    main()
