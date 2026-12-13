#!/usr/bin/env python3
"""
Formaciones — Mundial 2022 completo (64 partidos, StatsBomb open data).

Datos: StatsBomb open data (licencia no comercial, con atribución).
Data: StatsBomb open data. Caché: football/cache/ (64 partidos).

Método (propio, declarado)
--------------------------
- Formación inicial = evento Starting XI (tactics.formation). Cada
  Tactical Shift abre un segmento nuevo para ese equipo; el segmento
  dura hasta el siguiente shift del equipo o el último evento del
  partido (periodos 1-4; tanda fuera). Minutos = reloj de partido
  StatsBomb (minute/second), que pausa en el descanso: aproximación
  declarada, sin descuento exacto de añadido por periodo.
- xG a favor/en contra (sin penales, para no mezclar el 0.78 fijo) se
  atribuye a la formación activa del equipo que tira y a la del rival
  en ese instante. Goles de tiro (sin tanda) igual. Autogoles cuentan
  en el marcador para el estado, no como xG.
- Línea defensiva = primer dígito (3/4/5). Estado del marcador al
  inicio del segmento (ganando/empatando/perdiendo) para ver si el
  cambio de dibujo es reacción o plan.
- Duelo de líneas: minutos y diferencia de xG/90 cuando un equipo con
  línea de 3 se enfrenta a uno de 4 (y viceversa), contando cada
  minuto una vez por perspectiva.

Límites: la formación StatsBomb es el dibujo nominal registrado, no
posiciones medias reales; un 4-3-3 que defiende 4-5-1 sigue contando
como 4-3-3. Un torneo, 32 equipos: descriptivo, no causal. Los
segmentos cortos tras cambios tardíos sesgan xG/90 de formaciones
raras (mínimo de minutos declarado en cada tabla).

Uso: python3 football/src/wc2022_formations.py
Salida: docs/data/wc2022_formations.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"


def label(f):
    return "-".join(str(f))


def tsec(e):
    return e["minute"] * 60 + e["second"]


def main():
    files = sorted(CACHE.glob("events_*.json.gz"))
    assert len(files) == 64, f"esperados 64 partidos en caché, hay {len(files)}"
    starts = Counter(); shifts_total = 0; shifts_change = 0; shifts_same = 0
    first_change_min = []
    form = defaultdict(Counter)      # formation -> minutes/xg_for/xg_against/shots/goals/segments
    back = defaultdict(Counter)
    matchup = defaultdict(Counter)   # (back_for, back_against) -> minutes, xg_diff
    state_min = defaultdict(Counter)  # score state -> minutes, xg_diff
    teams = defaultdict(lambda: {"starts": Counter(), "minutes": Counter(),
                                 "shifts": 0, "matches": 0, "xg_for": 0.0, "xg_against": 0.0})
    final_timeline = []
    total_minutes = 0.0; total_xg_np = 0.0; total_goals = 0
    for path in files:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            events = [e for e in json.load(f) if e["period"] <= 4]
        events.sort(key=lambda e: e["index"])
        end_t = max(tsec(e) for e in events)
        team_names = []
        # segmentos por equipo: (start_t, formation)
        segs = {}
        score = Counter()
        goal_events = []  # (t, team_credited)
        for e in events:
            tn = e["type"]["name"]
            if tn == "Starting XI":
                team = e["team"]["name"]; team_names.append(team)
                f0 = e["tactics"]["formation"]
                starts[f0] += 1; segs[team] = [(0, f0)]
                teams[team]["starts"][f0] += 1; teams[team]["matches"] += 1
            elif tn == "Tactical Shift":
                team = e["team"]["name"]; nf = e["tactics"]["formation"]
                shifts_total += 1; teams[team]["shifts"] += 1
                if segs[team] and segs[team][-1][1] != nf:
                    shifts_change += 1
                else:
                    shifts_same += 1
                segs[team].append((tsec(e), nf))
            elif tn == "Shot" and e.get("shot", {}).get("outcome", {}).get("name") == "Goal":
                goal_events.append((tsec(e), e["team"]["name"]))
            elif tn == "Own Goal For":
                goal_events.append((tsec(e), e["team"]["name"]))
        assert len(team_names) == 2, path
        # primer cambio de dibujo del partido
        ch = [t for team in team_names for (t, nf), (_, pf) in
              zip(segs[team][1:], segs[team][:-1]) if nf != pf]
        if ch:
            first_change_min.append(min(ch) / 60)
        def formation_at(team, t):
            cur = segs[team][0][1]
            for st, nf in segs[team]:
                if st <= t:
                    cur = nf
                else:
                    break
            return cur
        def score_at(t):
            s = Counter()
            for gt, gteam in goal_events:
                if gt < t:
                    s[gteam] += 1
            return s
        # minutos por segmento + estado + duelo de líneas (rejilla de 10 s
        # para el duelo/estado: aproximación declarada, error < 10 s/borde)
        for team in team_names:
            opp = team_names[1] if team == team_names[0] else team_names[0]
            for i, (st, nf) in enumerate(segs[team]):
                en = segs[team][i + 1][0] if i + 1 < len(segs[team]) else end_t
                mins = max(0.0, (en - st) / 60)
                form[nf]["minutes"] += mins; form[nf]["segments"] += 1
                back[str(nf)[0]]["minutes"] += mins
                teams[team]["minutes"][nf] += mins
                total_minutes += mins
            t = 0
            while t < end_t:
                step = min(10, end_t - t)
                bf, ba = str(formation_at(team, t))[0], str(formation_at(opp, t))[0]
                matchup[(bf, ba)]["minutes"] += step / 60
                s = score_at(t)
                stt = "ganando" if s[team] > s[opp] else "perdiendo" if s[team] < s[opp] else "empatando"
                state_min[stt]["minutes"] += step / 60
                # formación activa según estado (para % minutos perdiendo etc.)
                form[formation_at(team, t)][f"min_{stt}"] += step / 60
                t += step
        for e in events:
            if e["type"]["name"] != "Shot":
                continue
            team = e["team"]["name"]
            opp = team_names[1] if team == team_names[0] else team_names[0]
            t = tsec(e); shot = e.get("shot", {})
            is_pen = shot.get("type", {}).get("name") == "Penalty"
            xg = 0.0 if is_pen else float(shot.get("statsbomb_xg") or 0)
            goal = shot.get("outcome", {}).get("name") == "Goal"
            ff, fa = formation_at(team, t), formation_at(opp, t)
            form[ff]["xg_for"] += xg; form[ff]["shots_for"] += 1
            form[fa]["xg_against"] += xg; form[fa]["shots_against"] += 1
            back[str(ff)[0]]["xg_for"] += xg; back[str(fa)[0]]["xg_against"] += xg
            matchup[(str(ff)[0], str(fa)[0])]["xg_for"] += xg
            matchup[(str(fa)[0], str(ff)[0])]["xg_against"] += xg
            s = score_at(t)
            stt = "ganando" if s[team] > s[opp] else "perdiendo" if s[team] < s[opp] else "empatando"
            state_min[stt]["xg_for"] += xg
            teams[team]["xg_for"] += xg; teams[opp]["xg_against"] += xg
            total_xg_np += xg
            if goal:
                form[ff]["goals_for"] += 1; form[fa]["goals_against"] += 1
                total_goals += 1
        if set(team_names) == {"Argentina", "France"} and end_t > 110 * 60:
            for team in team_names:
                for st, nf in segs[team]:
                    final_timeline.append({"team": team, "minute": round(st / 60, 1),
                                           "formation": label(nf)})
            final_timeline.sort(key=lambda r: (r["minute"], r["team"]))
    def finish(c, mins_key="minutes"):
        m = c[mins_key]
        return {"minutes": round(m, 1), "share": round(m / total_minutes, 4),
                "xg_for_per90": round(90 * c["xg_for"] / m, 3) if m else None,
                "xg_against_per90": round(90 * c["xg_against"] / m, 3) if m else None,
                "xg_diff_per90": round(90 * (c["xg_for"] - c["xg_against"]) / m, 3) if m else None,
                "shots_for": int(c["shots_for"]), "shots_against": int(c["shots_against"]),
                "goals_for": int(c["goals_for"]), "goals_against": int(c["goals_against"])}
    formations = []
    for f0, c in form.items():
        row = {"formation": label(f0), "starts": starts[f0], "segments": int(c["segments"]),
               **finish(c),
               "min_losing_share": round(c["min_perdiendo"] / c["minutes"], 4) if c["minutes"] else None,
               "min_winning_share": round(c["min_ganando"] / c["minutes"], 4) if c["minutes"] else None}
        formations.append(row)
    formations.sort(key=lambda r: -r["minutes"])
    back_rows = [{"back_line": int(b), **finish(c)} for b, c in sorted(back.items())]
    matchup_rows = []
    for (bf, ba), c in sorted(matchup.items()):
        if c["minutes"] < 200:
            continue
        matchup_rows.append({"back_for": int(bf), "back_against": int(ba),
                             "minutes": round(c["minutes"], 1),
                             "xg_diff_per90": round(90 * (c["xg_for"] - c["xg_against"]) / c["minutes"], 3)})
    state_rows = [{"state": s, "minutes": round(c["minutes"], 1),
                   "share": round(c["minutes"] / total_minutes, 4),
                   "xg_for_per90": round(90 * c["xg_for"] / c["minutes"], 3)}
                  for s, c in sorted(state_min.items())]
    team_rows = []
    for team, d in teams.items():
        modal, modal_min = d["minutes"].most_common(1)[0]
        tot = sum(d["minutes"].values())
        team_rows.append({"team": team, "matches": d["matches"],
                          "modal_formation": label(modal),
                          "modal_share": round(modal_min / tot, 4),
                          "distinct_formations": len(d["minutes"]),
                          "distinct_starts": len(d["starts"]),
                          "shifts": d["shifts"],
                          "starts": {label(k): v for k, v in d["starts"].most_common()},
                          "xg_diff_per90": round(90 * (d["xg_for"] - d["xg_against"]) / tot, 3)})
    team_rows.sort(key=lambda r: -r["modal_share"])
    out = {
        "meta": {"source": "StatsBomb open data (no comercial, con atribución)",
                 "matches": 64, "teams": len(teams), "team_matches": sum(starts.values()),
                 "starting_formations": {label(k): v for k, v in starts.most_common()},
                 "tactical_shifts": shifts_total, "shifts_changing_formation": shifts_change,
                 "shifts_same_formation": shifts_same,
                 "median_first_change_minute": round(statistics.median(first_change_min), 1),
                 "matches_with_formation_change": len(first_change_min),
                 "total_team_minutes": round(total_minutes, 1),
                 "xg_non_penalty_total": round(total_xg_np, 2), "shot_goals": total_goals,
                 "method": "segmentos Starting XI/Tactical Shift; xG sin penales atribuido a la formación activa; duelo/estado en rejilla de 10 s",
                 "limits": "formación nominal StatsBomb, no posiciones medias; un torneo; descriptivo, no causal"},
        "formations": formations, "back_lines": back_rows, "matchups": matchup_rows,
        "by_score_state": state_rows, "teams": team_rows,
        "final_timeline": final_timeline,
    }
    dest = REPO / "docs" / "data" / "wc2022_formations.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK {dest} starts={dict(starts.most_common())} shifts={shifts_total} "
          f"change={shifts_change} same={shifts_same} minutes={total_minutes:.0f}")
    for r in formations:
        print(r["formation"], r["starts"], r["minutes"], r["xg_for_per90"], r["xg_against_per90"], r["xg_diff_per90"])
    print("back", back_rows); print("matchup", matchup_rows); print("state", state_rows)
    print("teams top modal", team_rows[:3], "bottom", team_rows[-3:])


if __name__ == "__main__":
    main()
