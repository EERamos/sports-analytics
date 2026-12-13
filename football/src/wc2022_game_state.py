#!/usr/bin/env python3
"""
Efectos de estado del marcador — Mundial 2022 (64 partidos).

Datos: StatsBomb open data (no comercial, con atribución).
Data: StatsBomb open data.

Verificación de campos: eventos con period/minute/second, tiros con
shot.statsbomb_xg y outcome, goles por tiro + eventos Own Goal For
(3). Periodo 5 = tanda de penales, excluida. Periodos 3-4 = prórroga
(solo eliminatorias empatadas: muestra seleccionada, rotulada).

Método (propio, declarado)
--------------------------
- Línea de tiempo por partido: el marcador cambia en cada gol (tiro
  gol u Own Goal For). Exposición = minutos-equipo en cada diferencial
  (≤−2, −1, 0, +1, ≥+2) integrando segmentos entre goles y fin de
  periodo (último evento del periodo como proxy del pitido, declarado;
  inicios nominales 0/45/90/105).
- Tiros SIN penal (el penal vale 0.78 xG y contamina la calidad media;
  se reporta su conteo aparte), periodos 1-4, estado = marcador ANTES
  del tiro. Tasas por 30 minutos de exposición: tiros y xG; calidad =
  xG/tiro; también x media del tiro (cercanía) y goles.
- Cruce estado × fase (0-30, 30-60, 60-75, 75-90+, prórroga 90+):
  la exposición se reparte por fase cortando los segmentos.
- Prórroga/fatiga: tiros y xG por 30 min en prórroga vs 75-90 empatado
  y vs todo 75-90; selección declarada (solo partidos empatados tras
  90', equipos de eliminatoria).
Límites: 64 partidos, un torneo; estado correlacionado con calidad de
equipo (quien lidera suele ser mejor); xG de StatsBomb.

Uso: python3 football/src/wc2022_game_state.py
Salida: docs/data/wc2022_game_state.json · Caché: football/cache/
Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
PERIOD_START = {1: 0.0, 2: 45.0, 3: 90.0, 4: 105.0}
PHASES = [("0–30", 0, 30), ("30–60", 30, 60), ("60–75", 60, 75),
          ("75–90+", 75, 90.999), ("Prórroga 90+", 90.999, 999)]
STATES = [("≤−2", -99, -2), ("−1", -1, -1), ("0 empatado", 0, 0),
          ("+1", 1, 1), ("≥+2", 2, 99)]


def state_of(diff):
    for lab, lo, hi in STATES:
        if lo <= diff <= hi:
            return lab
    raise AssertionError


def phase_of(t, period):
    if period >= 3:
        return "Prórroga 90+"
    for lab, lo, hi in PHASES[:4]:
        if lo <= t < hi:
            return lab
    return "75–90+"


def main():
    ids = sorted(int(p.name.split("_")[1].split(".")[0])
                 for p in CACHE.glob("events_*.json.gz"))
    assert len(ids) == 64, len(ids)
    exposure = defaultdict(float)          # (state, phase) -> minutos-equipo
    shots = []                             # tiros sin penal
    penalties = 0
    total_goals = 0
    et_matches = 0
    for mid in ids:
        with gzip.open(CACHE / f"events_{mid}.json.gz", "rt", encoding="utf-8") as f:
            events = json.load(f)
        teams = sorted({e["team"]["name"] for e in events})
        assert len(teams) == 2
        periods = sorted({e["period"] for e in events if e["period"] <= 4})
        if max(periods) >= 3:
            et_matches += 1
        period_end = {}
        for p in periods:
            period_end[p] = max(e["minute"] + e["second"] / 60
                                for e in events if e["period"] == p)
        goals = []  # (t, period, team_credited)
        for e in events:
            if e["period"] > 4:
                continue
            t = e["minute"] + e["second"] / 60
            if e["type"]["name"] == "Shot":
                sh = e["shot"]
                if sh["type"]["name"] == "Penalty":
                    penalties += 1
                    if sh["outcome"]["name"] == "Goal":
                        goals.append((t, e["period"], e["team"]["name"]))
                    continue
                shots.append({"t": t, "period": e["period"],
                              "team": e["team"]["name"], "match": mid,
                              "xg": sh["statsbomb_xg"],
                              "goal": 1 if sh["outcome"]["name"] == "Goal" else 0,
                              "x": e["location"][0]})
                if sh["outcome"]["name"] == "Goal":
                    goals.append((t, e["period"], e["team"]["name"]))
            elif e["type"]["name"] == "Own Goal For":
                goals.append((t, e["period"], e["team"]["name"]))
        goals.sort()
        total_goals += len(goals)
        # asignar estado previo a cada tiro
        score = {teams[0]: 0, teams[1]: 0}
        gi = 0
        match_shots = sorted([s for s in shots if s["match"] == mid],
                             key=lambda s: s["t"])
        for s in match_shots:
            while gi < len(goals) and goals[gi][0] < s["t"]:
                score[goals[gi][2]] += 1; gi += 1
            rival = teams[1] if s["team"] == teams[0] else teams[0]
            s["diff"] = score[s["team"]] - score[rival]
            s["state"] = state_of(s["diff"])
            s["phase"] = phase_of(s["t"], s["period"])
        # exposición: segmentos por periodo cortados por goles y fases
        score = {teams[0]: 0, teams[1]: 0}
        gi = 0
        for p in periods:
            start = PERIOD_START[p]
            end = max(period_end[p], start)
            cuts = [start, end]
            for lab, lo, hi in PHASES[:4]:
                if start < lo < end:
                    cuts.append(float(lo))
            if p <= 2 and start < 75 < end:
                cuts.append(75.0)
            for gt, gp, _ in goals:
                if gp == p and start < gt < end:
                    cuts.append(gt)
            cuts = sorted(set(cuts))
            for a, b in zip(cuts, cuts[1:]):
                if b <= a:
                    continue
                while gi < len(goals) and goals[gi][0] <= a + 1e-9:
                    score[goals[gi][2]] += 1; gi += 1
                phase = phase_of((a + b) / 2, p)
                for tm in teams:
                    rival = teams[1] if tm == teams[0] else teams[0]
                    exposure[(state_of(score[tm] - score[rival]), phase)] += b - a
            while gi < len(goals) and goals[gi][1] == p:
                score[goals[gi][2]] += 1; gi += 1

    def agg(state=None, phase=None, diff_pred=None):
        sub = [s for s in shots
               if (state is None or s["state"] == state)
               and (phase is None or s["phase"] == phase)
               and (diff_pred is None or diff_pred(s["diff"]))]
        if state is not None and phase is not None:
            mins = exposure.get((state, phase), 0.0)
        elif state is not None:
            mins = sum(v for (st, ph), v in exposure.items() if st == state)
        elif phase is not None:
            mins = sum(v for (st, ph), v in exposure.items() if ph == phase)
        elif diff_pred is not None:
            mins = sum(v for (st, ph), v in exposure.items()
                       if diff_pred({"≤−2": -2, "−1": -1, "0 empatado": 0,
                                     "+1": 1, "≥+2": 2}[st]))
        else:
            mins = sum(exposure.values())
        n = len(sub)
        return {"group": state or phase or "", "minutes": round(mins, 1),
                "shots": n, "xg": round(sum(s["xg"] for s in sub), 2),
                "goals": sum(s["goal"] for s in sub),
                "shots_per30": round(30 * n / mins, 2) if mins else None,
                "xg_per30": round(30 * sum(s["xg"] for s in sub) / mins, 3) if mins else None,
                "xg_per_shot": round(statistics.mean(s["xg"] for s in sub), 4) if n else None,
                "shot_x": round(statistics.mean(s["x"] for s in sub), 1) if n else None,
                "goal_rate": round(statistics.mean(s["goal"] for s in sub), 4) if n else None}

    by_state = [{**agg(state=lab), "group": lab} for lab, _, _ in STATES]
    by_phase = [{**agg(phase=lab), "group": lab} for lab, _, _ in PHASES]
    matrix = []
    for lab, _, _ in STATES:
        cells = {}
        for ph, _, _ in PHASES:
            cells[ph] = agg(state=lab, phase=ph)
        matrix.append({"group": lab, "cells": cells})
    leading = {**agg(diff_pred=lambda d: d > 0), "group": "Liderando (+)"}
    trailing = {**agg(diff_pred=lambda d: d < 0), "group": "Perdiendo (−)"}
    tied = {**agg(diff_pred=lambda d: d == 0), "group": "Empatado"}
    late = {}
    for name, pred in (("leading", lambda s: s["diff"] > 0),
                       ("trailing", lambda s: s["diff"] < 0),
                       ("tied", lambda s: s["diff"] == 0)):
        sub = [s for s in shots if s["phase"] == "75–90+" and pred(s)]
        mins = sum(v for (st, ph), v in exposure.items()
                   if ph == "75–90+" and pred({"diff": {"≤−2": -2, "−1": -1,
                   "0 empatado": 0, "+1": 1, "≥+2": 2}[st]}))
        late[name] = {"minutes": round(mins, 1), "shots": len(sub),
                      "shots_per30": round(30 * len(sub) / mins, 2) if mins else None,
                      "xg_per30": round(30 * sum(s["xg"] for s in sub) / mins, 3) if mins else None,
                      "xg_per_shot": round(statistics.mean(s["xg"] for s in sub), 4) if sub else None}
    et = agg(phase="Prórroga 90+")
    meta = {"matches": 64, "et_matches": et_matches, "goals": total_goals,
            "shots_non_penalty": len(shots), "penalties": penalties,
            "team_minutes": round(sum(exposure.values()), 1),
            "source": "StatsBomb open data (no comercial, con atribución)",
            "limit_label": "64 partidos, un torneo; liderar correlaciona con ser mejor equipo; prórroga solo en eliminatorias empatadas (selección); exposición con fin de periodo = último evento."}
    out = {"meta": meta, "by_state": by_state, "by_phase": by_phase,
           "matrix": matrix, "leading": leading, "trailing": trailing,
           "tied": tied, "late_75": late, "extra_time": et}
    dest = REPO / "docs" / "data" / "wc2022_game_state.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(meta); print("by_state", by_state); print("by_phase", by_phase)
    print("lead/trail/tied", leading, trailing, tied); print("late", late)
    for m in matrix:
        print(m["group"], {k: (v["shots_per30"], v["xg_per_shot"], v["minutes"])
                           for k, v in m["cells"].items()})


if __name__ == "__main__":
    main()
