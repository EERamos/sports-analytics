#!/usr/bin/env python3
"""
Cuarto cuarto: tasa de pase y guion de remontada — NFL 2021-2026.
Datos: nflverse open data (CC-BY). EPA/WP/xpass son modelos nflfastR.
Verificación: qtr, score_differential, game_seconds_remaining, play_type,
epa, wp, xpass/pass_oe presentes en pbp 2021-2026.
Método: jugadas REG de pase/carrera (down 1-4, sin kneel/spike). Tasa de
pase en Q4 por diferencial (≤-17, -16..-9, -8..-1, 0, +1..+8, +9..+16,
≥+17) contra línea base Q1-Q3; Q4 por tiempo restante x perdiendo/ganando;
EPA pase vs carrera por estado Q4; pass_oe (pase sobre esperado del modelo)
por estado; equipos-temporada perdiendo en Q4 (100+ jugadas) y persistencia
2021-2025. Guion ≠ causalidad: perder obliga a pasar y la defensa lo sabe.
Límites: 2026 en curso; sin ajuste por rival; WP/EPA de nflfastR.
Uso: python3 nfl/src/nfl_q4_pass_rate.py
Salida: docs/data/nfl_q4_pass.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, math, statistics
from collections import defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
BINS=[("≤−17",-99,-17),("−16 a −9",-16,-9),("−8 a −1",-8,-1),("Empate",0,0),
      ("+1 a +8",1,8),("+9 a +16",9,16),("≥+17",17,99)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    pas=[r for r in sel if r["is_pass"]]; run=[r for r in sel if not r["is_pass"]]
    def mean(rows,key):
        vals=[r[key] for r in rows if r[key] is not None]
        return round(statistics.mean(vals),3) if vals else None
    return {"n":n,"pass_rate":round(len(pas)/n,4),
      "epa":mean(sel,"epa"),"epa_pass":mean(pas,"epa"),"epa_run":mean(run,"epa"),
      "pass_oe":round(mean(sel,"pass_oe"),2) if mean(sel,"pass_oe") is not None else None,
      "wp":round(mean(sel,"wp"),3) if mean(sel,"wp") is not None else None,
      "success_rate":round(statistics.mean(r["epa"]>0 for r in sel),4)}
def main():
    rows=[]; dates=[]
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["season_type"]!="REG" or r["play_type"] not in ("pass","run") \
                   or r["down"] not in ("1","2","3","4") or r["qb_kneel"]=="1" or r["qb_spike"]=="1":
                    continue
                rows.append({"year":year,"team":r["posteam"],"qtr":int(r["qtr"]),
                  "diff":int(fnum(r["score_differential"]) or 0),
                  "gsr":fnum(r["game_seconds_remaining"]) or 0,
                  "is_pass":r["play_type"]=="pass","epa":fnum(r["epa"]) or 0.0,
                  "wp":fnum(r["wp"]),"pass_oe":fnum(r["pass_oe"])})
                dates.append(r["game_date"])
    q4=[r for r in rows if r["qtr"]==4]; early=[r for r in rows if r["qtr"]<=3]
    by_diff=[]
    for lab,lo,hi in BINS:
        sel=[r for r in q4 if lo<=r["diff"]<=hi]
        base=[r for r in early if lo<=r["diff"]<=hi]
        by_diff.append({"group":lab,"q4":agg(sel),"q1_q3":agg(base),
          "pass_rate_delta":round(agg(sel)["pass_rate"]-agg(base)["pass_rate"],4) if sel and base else None})
    by_time=[]
    for lab,lo,hi in (("Q4 >10 min",600,9999),("Q4 5–10 min",300,600),("Q4 2–5 min",120,300),("Q4 <2 min",0,120)):
        for state,cond in (("perdiendo",lambda d:d<0),("empatado",lambda d:d==0),("ganando",lambda d:d>0)):
            sel=[r for r in q4 if lo<=r["gsr"]<hi and cond(r["diff"])]
            if sel: by_time.append({"group":f"{lab} · {state}","time":lab,"state":state,**agg(sel)})
    by_year=[]
    for y in YEARS:
        sel=[r for r in q4 if r["year"]==y and r["diff"]<0]
        lead=[r for r in q4 if r["year"]==y and r["diff"]>0]
        by_year.append({"group":str(y),"year":y,"trailing":agg(sel),"leading":agg(lead)})
    by_team=defaultdict(list)
    for r in q4:
        if r["diff"]<0: by_team[(r["team"],r["year"])].append(r)
    teams=[]
    for (team,year),sel in by_team.items():
        if len(sel)<100: continue
        teams.append({"team":team,"season":year,**agg(sel)})
    teams.sort(key=lambda x:-x["pass_rate"])
    rate_by_team=defaultdict(dict)
    for t in teams:
        if t["season"]<=2025: rate_by_team[t["team"]][t["season"]]=t["pass_rate"]
    pairs=[(d[y],d[y+1]) for d in rate_by_team.values() for y in d if y+1 in d]
    trailing=[r for r in q4 if r["diff"]<0]; leading=[r for r in q4 if r["diff"]>0]
    tied=[r for r in q4 if r["diff"]==0]
    out={"meta":{"source":"nflverse (CC-BY) play_by_play; EPA/WP/xpass nflfastR",
      "seasons":YEARS,"date_min":min(dates),"date_max":max(dates),
      "plays":len(rows),"q4_plays":len(q4),
      "q4_trailing":agg(trailing),"q4_tied":agg(tied),"q4_leading":agg(leading),
      "q1_q3_overall":agg(early),
      "team_trailing_pass_rate_persistence_r":corr(pairs),"persistence_pairs":len(pairs),
      "limit_label":"Guion descriptivo, no causal: perder en Q4 obliga a pasar y la defensa lo espera (EPA pase perdiendo mezcla urgencia y defensa preventiva). pass_oe compara contra el modelo de pase esperado de nflfastR. 2026 en curso; sin ajuste por rival.",
      "method":"Pase/carrera REG down 1-4 sin kneel/spike 2021-2026; Q4 por diferencial vs base Q1-Q3, por tiempo restante x estado, EPA pase/carrera, pass_oe; equipo-temporada perdiendo Q4 100+ y persistencia 2021-2025."},
      "by_diff":by_diff,"by_time":by_time,"by_year":by_year,"teams":teams}
    dest=REPO/"docs/data/nfl_q4_pass.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(rows),len(q4),min(dates),max(dates)); print(agg(trailing),agg(tied),agg(leading),agg(early))
    print(by_diff); print(by_time); print(by_year); print(teams[:6]); print(teams[-4:])
    print(corr(pairs),len(pairs)); print("->",dest)
if __name__=="__main__": main()
