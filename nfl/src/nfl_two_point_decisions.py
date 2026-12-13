#!/usr/bin/env python3
"""
Conversión de dos puntos NFL: cuándo se intenta, cuánto entra y qué
vale contra el extra point (2021-2026).

Datos: nflverse/nflfastR play-by-play, caché en nfl/cache/ (2026 en
curso, corte en el JSON). CC-BY 4.0.

Verificación de campos (declarada): two_point_attempt /
two_point_conv_result y extra_point_attempt / extra_point_result
están poblados; score_differential en la fila del intento es el
marcador TRAS el touchdown y ANTES de la conversión (verificado:
posteam_score-defteam_score coincide). play_type separa run/pass.
NO hay un modelo de win probability contrafactual en la caché: el
valor esperado se calcula en PUNTOS, no en probabilidad de ganar,
y se declara (al final del partido los puntos no valen lineal).

Método (propio, declarado)
--------------------------
- Oportunidad = intento de conversión registrado (extra point o de
  dos). Tasa de intento de dos = 2pt/(XP+2pt) por diferencial tras
  el TD, cuarto, tiempo restante y temporada. TDs sin intento
  registrado (fin de partido) quedan fuera del denominador.
- Éxito de dos por play_type (run/pass), diferencial, cuarto y
  equipo (encogido hacia la media de liga con prior de 30 intentos).
- Valor esperado en puntos: EV(XP)=P(XP) con P(XP) observada
  (bloqueado = fallo, como en la pieza 42); EV(2)=2*P(2). Punto de
  equilibrio: P(2) > P(XP)/2. Contraste con el modelo FG de la
  pieza 42 leído de docs/data/nfl_field_goals.json: su predicción
  a 33 yd (distancia del XP) contra la P(XP) observada.
- Zonas de decisión: rejilla diferencial (-16..+8) x tiempo
  (Q1-Q3, Q4 >5 min, Q4 <=5 min) con tasa de intento observada y
  EV en puntos usando P(2) global encogida por celda (prior 100
  intentos hacia la media): donde el EV favorece ir por dos pero
  casi nadie va, y viceversa. Supuesto declarado: P(2) no depende
  del estado salvo por la mezcla run/pass observada en la celda.

Límites: EV en puntos ignora la no linealidad de ganar (ir por dos
abajo por 8 al final vale más que su EV); selección (quien intenta
tiene una jugada que le gusta: el P(2) observado no es el de un
equipo medio obligado); 782 intentos en 6 temporadas, celdas finas
con n pequeño se muestran con su n.

Uso: python3 nfl/src/nfl_two_point_decisions.py
Salida: docs/data/nfl_two_point.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "nfl" / "cache"
YEARS = list(range(2021, 2027))


def rate(rows, key="success"):
    n = len(rows)
    return {"attempts": n, "success": sum(r[key] for r in rows),
            "rate": round(sum(r[key] for r in rows) / n, 4) if n else None}


def main():
    conv, dates = [], []
    for y in YEARS:
        with gzip.open(CACHE / f"play_by_play_{y}.csv.gz", "rt",
                       encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                dates.append(r["game_date"])
                if r["two_point_attempt"] == "1":
                    kind = "two"
                    success = r["two_point_conv_result"] == "success"
                elif r["extra_point_attempt"] == "1":
                    kind = "xp"
                    success = r["extra_point_result"] == "good"
                else:
                    continue
                conv.append({"season": y, "kind": kind, "success": success,
                             "play_type": r["play_type"], "team": r["posteam"],
                             "diff": int(float(r["score_differential"] or 0)),
                             "qtr": int(float(r["qtr"] or 0)),
                             "secs": int(float(r["game_seconds_remaining"] or 0)),
                             "result": r["two_point_conv_result"] or r["extra_point_result"]})
    two = [r for r in conv if r["kind"] == "two"]
    xp = [r for r in conv if r["kind"] == "xp"]
    p2, pxp = rate(two)["rate"], rate(xp)["rate"]
    # modelo FG pieza 42: predicción a 33 yd (distancia del XP)
    fg = json.loads((REPO / "docs/data/nfl_field_goals.json").read_text(encoding="utf-8"))["meta"]
    b0, b1, b2 = fg["beta_intercept_at40"], fg["beta_per_yard"], fg["beta_quad_per100"]
    pred33 = 1 / (1 + math.exp(-(b0 + b1 * -7 + b2 * 49 / 100)))
    by_diff = []
    for lo, hi, lab in [(-99, -15, "Abajo 15+"), (-14, -9, "Abajo 9–14"),
                        (-8, -8, "Abajo 8"), (-7, -3, "Abajo 3–7"),
                        (-2, -2, "Abajo 2"), (-1, -1, "Abajo 1"),
                        (0, 0, "Empate"), (1, 1, "Arriba 1"), (2, 2, "Arriba 2"),
                        (3, 7, "Arriba 3–7"), (8, 8, "Arriba 8"),
                        (9, 14, "Arriba 9–14"), (15, 99, "Arriba 15+")]:
        cell = [r for r in conv if lo <= r["diff"] <= hi]
        t = [r for r in cell if r["kind"] == "two"]
        if cell:
            by_diff.append({"group": lab, "diff_lo": lo, "diff_hi": hi,
                            "opportunities": len(cell), "two_attempts": len(t),
                            "attempt_rate": round(len(t) / len(cell), 4),
                            **{f"two_{k}": v for k, v in rate(t).items() if k != "attempts"}})
    def time_bucket(r):
        if r["qtr"] <= 3:
            return "Q1–Q3"
        return "Q4, >5 min" if r["secs"] > 300 else "Q4, ≤5 min"
    by_time = []
    for lab in ("Q1–Q3", "Q4, >5 min", "Q4, ≤5 min"):
        cell = [r for r in conv if time_bucket(r) == lab]
        t = [r for r in cell if r["kind"] == "two"]
        by_time.append({"group": lab, "opportunities": len(cell),
                        "two_attempts": len(t),
                        "attempt_rate": round(len(t) / len(cell), 4),
                        "two_success_rate": rate(t)["rate"]})
    by_play = [{"group": "Carrera" if pt == "run" else "Pase",
                **rate([r for r in two if r["play_type"] == pt])}
               for pt in ("run", "pass")]
    by_season = []
    for y in YEARS:
        cell = [r for r in conv if r["season"] == y]
        t = [r for r in cell if r["kind"] == "two"]
        by_season.append({"season": y, "opportunities": len(cell),
                          "two_attempts": len(t),
                          "attempt_rate": round(len(t) / len(cell), 4),
                          "two_success_rate": rate(t)["rate"],
                          "xp_rate": rate([r for r in cell if r["kind"] == "xp"])["rate"]})
    # rejilla de decisión: diferencial clave x tiempo, EV puntos con P2 encogida
    zones = []
    for diff in (-16, -14, -11, -10, -8, -7, -5, -2, -1, 0, 1, 2, 5, 7, 8):
        for lab in ("Q1–Q3", "Q4, >5 min", "Q4, ≤5 min"):
            cell = [r for r in conv if r["diff"] == diff and time_bucket(r) == lab]
            t = [r for r in cell if r["kind"] == "two"]
            if len(cell) < 10:
                continue
            p2_cell = (sum(r["success"] for r in t) + 100 * p2) / (len(t) + 100)
            zones.append({"diff": diff, "time": lab, "opportunities": len(cell),
                          "two_attempts": len(t),
                          "attempt_rate": round(len(t) / len(cell), 4),
                          "p2_shrunk": round(p2_cell, 4),
                          "ev_two_points": round(2 * p2_cell, 3),
                          "ev_xp_points": round(pxp, 3),
                          "ev_edge_two": round(2 * p2_cell - pxp, 3)})
    teams = []
    by_team = defaultdict(list)
    for r in two:
        by_team[r["team"]].append(r)
    for team, rs in by_team.items():
        if len(rs) >= 10:
            raw = rate(rs)["rate"]
            teams.append({"team": team, "attempts": len(rs),
                          "success": sum(r["success"] for r in rs), "rate": raw,
                          "rate_shrunk": round((sum(r["success"] for r in rs) + 30 * p2)
                                               / (len(rs) + 30), 4)})
    teams.sort(key=lambda r: -r["rate_shrunk"])
    out = {
        "meta": {"source": "nflverse/nflfastR play-by-play (CC-BY 4.0)",
                 "seasons": YEARS, "cutoff": max(dates),
                 "opportunities": len(conv), "two": rate(two), "xp": rate(xp),
                 "xp_results": dict(Counter(r["result"] for r in xp)),
                 "ev_two_points": round(2 * p2, 3), "ev_xp_points": round(pxp, 3),
                 "breakeven_p2": round(pxp / 2, 4),
                 "fg_model_pred_33yd": round(pred33, 4),
                 "definition": "Oportunidad = intento XP o de dos registrado; diferencial tras el TD antes de convertir; EV en puntos (no win probability); P(2) por celda encogida con prior 100.",
                 "limits": "EV en puntos ignora la no linealidad de ganar al final; selección de jugada; 782 intentos en 6 temporadas."},
        "by_diff": by_diff, "by_time": by_time, "by_play_type": by_play,
        "by_season": by_season, "zones": zones, "teams_min10": teams,
    }
    dest = REPO / "docs" / "data" / "nfl_two_point.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["meta"], ensure_ascii=False))
    print("by_diff", by_diff); print("by_time", by_time); print("by_play", by_play)
    print("by_season", by_season); print("zones", zones)
    print("teams", teams[:5], teams[-5:])


if __name__ == "__main__":
    main()
