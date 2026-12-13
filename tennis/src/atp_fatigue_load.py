#!/usr/bin/env python3
"""
Carga/fatiga vs expectativa Elo — ATP 2016-2026.

Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo con
corte 2026-05-25. Solo agregados.

Verificación de fechas (clave): la fuente NO trae fecha exacta de
partido. tourney_date es el inicio del torneo (en 2024, 33 de 55
fechas únicas caen lunes; todos los partidos de un torneo comparten
fecha) y match_num ordena rondas dentro del torneo. Por tanto "7/14
días" exactos son imposibles: se mide carga por diferencia de
tourney_date (semanas de torneo) y, exacto, carga dentro del torneo.
minutes falta en ~8-14% de partidos según año: los minutos acumulados
son cota inferior y se declara la cobertura.

Método (propio, declarado)
--------------------------
- Elo general secuencial pieza 6/57/61/65 (inicio 1500, K=32; fuera
  W/O y DEF; RET cuenta como partido jugado). 2015 = burn-in.
  Orden: tourney_date, tourney_id, match_num.
- Evaluación 2016+: dos filas jugador-partido, residuo resultado -
  esperado Elo, por 100 partidos.
- Carga previa (proxy por semana de torneo): partidos del jugador en
  torneos con tourney_date 1-7 días antes del torneo actual (sin
  contar el actual) y 1-14 días antes. Tramos 0/1/2/3/4+ y
  0/1-2/3-4/5+.
- Carga en el torneo (exacta): partidos ya jugados en el mismo
  tourney_id antes de este (0/1/2/3/4+) y minutos acumulados en el
  torneo (0/1-120/121-300/301-500/500+; solo partidos con minutes).
- Diferencial de carga vs rival (carga en torneo y previa 14):
  <=-2/-1/0/+1/>=+2. Es el corte más limpio: ambos llegan al mismo
  partido con distinta carga.
- Corte Grand Slam (best-of-5) vs resto para carga en torneo.
Límites: sin fecha exacta (proxy semanal declarado, no días reales);
quien gana juega más: la carga en torneo selecciona ganadores y el
Elo ya captura parte de su nivel (residuo, no efecto causal); previa
de clasificación fuera de la fuente; minutos incompletos; agregados
CC BY-NC-SA, corte 2026-05-25.
Uso: python3 tennis/src/atp_fatigue_load.py
Salida: docs/data/atp_fatigue.json · Caché: tennis/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, datetime, json
from collections import Counter, defaultdict, deque
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "tennis" / "cache"
K, START = 32.0, 1500.0


def dparse(s):
    return datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def main():
    matches = []
    minutes_missing = minutes_total = 0
    for year in range(2015, 2027):
        with open(CACHE / f"atp_matches_{year}.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if "W/O" in (r["score"] or "") or "DEF" in (r["score"] or ""):
                    continue
                minutes_total += 1
                if not r["minutes"]:
                    minutes_missing += 1
                matches.append(r)
    matches.sort(key=lambda r: (r["tourney_date"], r["tourney_id"],
                                int(r["match_num"] or 0)))
    elo = defaultdict(lambda: START)
    # historial por jugador: (fecha inicio torneo, tourney_id)
    history = defaultdict(list)
    in_tourney = defaultdict(Counter)      # (player, tourney_id) -> partidos
    in_tourney_min = defaultdict(float)
    agg = defaultdict(Counter)
    n_eval = 0

    def load_prior(player, date, tourney_id, days):
        return sum(1 for d, tid in history[player]
                   if tid != tourney_id and 1 <= (date - d).days <= days)

    def add(store_key, result, exp):
        c = agg[store_key]
        c["n"] += 1; c["wins"] += result; c["exp"] += exp

    def bin_prior7(v):
        return str(v) if v < 4 else "4+"

    def bin_prior14(v):
        return "0" if v == 0 else "1–2" if v <= 2 else "3–4" if v <= 4 else "5+"

    def bin_diff(v):
        return "≤−2" if v <= -2 else "−1" if v == -1 else "0" if v == 0 else "+1" if v == 1 else "≥+2"

    def bin_minutes(v):
        return ("0" if v == 0 else "1–120" if v <= 120 else "121–300"
                if v <= 300 else "301–500" if v <= 500 else "500+")

    for m in matches:
        w, l = m["winner_id"], m["loser_id"]
        date = dparse(m["tourney_date"]); tid = m["tourney_id"]
        ew = 1 / (1 + 10 ** (-(elo[w] - elo[l]) / 400))
        if int(m["tourney_date"][:4]) >= 2016:
            n_eval += 1
            feats = {}
            for pid in (w, l):
                feats[pid] = {
                    "prior7": load_prior(pid, date, tid, 7),
                    "prior14": load_prior(pid, date, tid, 14),
                    "in_t": in_tourney[(pid, tid)]["n"],
                    "in_min": in_tourney_min[(pid, tid)],
                }
            for pid, opp, result, exp in ((w, l, 1, ew), (l, w, 0, 1 - ew)):
                f, fo = feats[pid], feats[opp]
                add(("prior7", bin_prior7(f["prior7"])), result, exp)
                add(("prior14", bin_prior14(f["prior14"])), result, exp)
                add(("in_tourney", bin_prior7(f["in_t"])), result, exp)
                add(("in_minutes", bin_minutes(f["in_min"])), result, exp)
                add(("diff_in", bin_diff(f["in_t"] - fo["in_t"])), result, exp)
                add(("diff_prior14", bin_diff(f["prior14"] - fo["prior14"])), result, exp)
                add(("slam_in", f"{'Grand Slam' if m['tourney_level'] == 'G' else 'Resto'} · {bin_prior7(f['in_t'])}"),
                    result, exp)
                add(("surface_prior14", f"{m['surface'] or '?'} · {bin_prior14(f['prior14'])}"),
                    result, exp)
        # actualizar estado tras el partido
        elo[w] += K * (1 - ew); elo[l] += K * (0 - (1 - ew))
        try:
            mins = float(m["minutes"]) if m["minutes"] else 0.0
        except ValueError:
            mins = 0.0
        for pid in (w, l):
            history[pid].append((date, tid))
            in_tourney[(pid, tid)]["n"] += 1
            in_tourney_min[(pid, tid)] += mins

    def fin(c):
        return {"n": c["n"], "win_pct": round(c["wins"] / c["n"], 4),
                "expected_pct": round(c["exp"] / c["n"], 4),
                "residual_per_100": round(100 * (c["wins"] - c["exp"]) / c["n"], 2)}

    def rows(kind, order):
        return [{"group": f"{label}", "key": label, **fin(agg[(kind, label)])}
                for label in order if agg[(kind, label)]["n"]]

    out = {"meta": {"source": "Jeff Sackmann / Tennis Abstract (CC BY-NC-SA 4.0), espejo corte 2026-05-25",
                    "eval_matches": n_eval,
                    "minutes_missing_pct": round(100 * minutes_missing / minutes_total, 1),
                    "limit_label": "Sin fecha exacta de partido en la fuente: tourney_date = inicio del torneo; carga previa 7/14 es por diferencia de semanas de torneo (proxy), la carga en el torneo sí es exacta. Quien gana juega más (selección); residuo vs Elo, no causalidad; minutos incompletos; agregados.",
                    "method": "Elo secuencial K=32, 2015 burn-in; filas jugador-partido 2016+; residuo por carga previa (proxy semanal), carga/minutos en torneo y diferencial vs rival."},
           "prior7": rows("prior7", ["0", "1", "2", "3", "4+"]),
           "prior14": rows("prior14", ["0", "1–2", "3–4", "5+"]),
           "in_tourney": rows("in_tourney", ["0", "1", "2", "3", "4+"]),
           "in_minutes": rows("in_minutes", ["0", "1–120", "121–300", "301–500", "500+"]),
           "diff_in_tourney": rows("diff_in", ["≤−2", "−1", "0", "+1", "≥+2"]),
           "diff_prior14": rows("diff_prior14", ["≤−2", "−1", "0", "+1", "≥+2"]),
           "slam_in_tourney": [{"group": k[1], **fin(c)} for k, c in sorted(agg.items())
                               if k[0] == "slam_in" and c["n"] >= 200],
           "surface_prior14": [{"group": k[1], **fin(c)} for k, c in sorted(agg.items())
                               if k[0] == "surface_prior14" and c["n"] >= 200]}
    dest = REPO / "docs/data/atp_fatigue.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for key in ("prior7", "prior14", "in_tourney", "in_minutes",
                "diff_in_tourney", "diff_prior14", "slam_in_tourney"):
        print(key, out[key])
    print("eval", n_eval, "minutes missing %", out["meta"]["minutes_missing_pct"], "->", dest)


if __name__ == "__main__":
    main()
