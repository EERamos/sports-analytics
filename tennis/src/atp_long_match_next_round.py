#!/usr/bin/env python3
"""
Ritmo en minutos por superficie/nivel y efecto proxy del partido largo en la
ronda siguiente — ATP 2015-2026.
Datos: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, espejo corte
2026-05-25, solo agregados.
Verificación: minutes, surface, tourney_level, score, round, match_num y
tourney_id existen; tourney_date es SOLO el inicio del torneo (todos los
partidos comparten fecha): los días de descanso entre rondas NO son
observables y no se afirman. Minutos por punto ya es la pieza 97, duración
total la 141 y carga/fatiga acumulada la 61: esta aísla el partido
inmediatamente anterior dentro del mismo torneo (ganador que avanza) y su
ronda siguiente, con residuo contra Elo pre-partido.
Método: Elo secuencial K=32 (2015 burn-in, orden tourney_date/tourney_id/
match_num; W/O y DEF fuera). Ritmo: completados con minutes y score
parseable: minutos/juego, minutos/set, segundos/punto por superficie, nivel
y superficie x nivel. Siguiente ronda: ganador de ronda eliminatoria
(R128-SF) cuyo siguiente partido en el mismo tourney_id se juega (sin
W/O/DEF/RET en el siguiente); residuo = ganó - prob. Elo, por minutos del
partido previo (bandas), juegos/sets previos, diferencial de minutos previos
contra el rival (sin previo = bye, aparte), formato y nivel.
Límites: sin días de descanso (tourney_date = inicio, declarado); quien gana
un partido largo selecciona calidad/forma que el Elo solo captura en parte;
minutes falta en parte de partidos; RR excluido del corte siguiente ronda.
Uso: python3 tennis/src/atp_long_match_next_round.py
Salida: docs/data/atp_long_match_next_round.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"tennis"/"cache"
SET_RE=re.compile(r"^(\d+)-(\d+)(?:\((\d+)\))?$")
KO={"R128","R64","R32","R16","QF","SF"}
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def parse_score(score):
    sets=[]
    for tok in score.split():
        mm=SET_RE.match(tok)
        if not mm: return None
        sets.append((int(mm.group(1)),int(mm.group(2))))
    return sets or None
def pace_agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    mins=sum(r["minutes"] for r in sel); games=sum(r["games"] for r in sel)
    pts=sum(r["points"] for r in sel)
    return {"n":n,"minutes_median":round(statistics.median(r["minutes"] for r in sel),1),
      "minutes_mean":round(mins/n,1),"games_mean":round(games/n,1),
      "min_per_game":round(mins/games,2),
      "min_per_set":round(mins/sum(r["sets"] for r in sel),1),
      "sec_per_point":round(60*mins/pts,1) if pts else None,
      "over150_pct":round(fmean(r["minutes"]>150 for r in sel),4)}
def next_agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"win_pct":round(fmean(r["won_next"] for r in sel),4),
      "expected_pct":round(fmean(r["expected"] for r in sel),4),
      "residual_pp":round(100*fmean(r["won_next"]-r["expected"] for r in sel),2),
      "prev_minutes_mean":round(fmean(r["prev_minutes"] for r in sel),1),
      "prev_games_mean":round(fmean(r["prev_games"] for r in sel),1)}
def main():
    matches=[]; seen=0
    for year in range(2015,2027):
        for r in csv.DictReader(open(CACHE/f"atp_matches_{year}.csv",encoding="utf-8")):
            seen+=1; r["_year"]=year; matches.append(r)
    matches.sort(key=lambda r:(r["tourney_date"],r["tourney_id"],
                               int(r["match_num"] or 0)))
    elo=defaultdict(lambda:1500.0)
    for r in matches:
        w,l=r["winner_id"],r["loser_id"]
        ew=1/(1+10**((elo[l]-elo[w])/400))
        r["_elo_w_pre"],r["_elo_l_pre"],r["_exp_w"]=elo[w],elo[l],ew
        score=(r["score"] or "").strip()
        if "W/O" in score or "DEF" in score: continue
        elo[w]+=32*(1-ew); elo[l]+=32*(0-(1-ew))
    # ritmo
    pace_rows=[]; excluded=Counter()
    for r in matches:
        score=(r["score"] or "").strip()
        if any(x in score for x in ("W/O","DEF","RET")):
            excluded["no_completado"]+=1; continue
        sets=parse_score(score)
        try: minutes=float(r["minutes"])
        except (TypeError,ValueError): minutes=None
        if not sets or len(sets)<2: excluded["score"]+=1; continue
        if not minutes or minutes<20 or minutes>600:
            excluded["sin_minutes"]+=1; continue
        pts=0
        try: pts=int(r["w_svpt"] or 0)+int(r["l_svpt"] or 0)
        except ValueError: pts=0
        pace_rows.append({"minutes":minutes,"games":sum(a+b for a,b in sets),
          "sets":len(sets),"points":pts,"surface":r["surface"] or "sin dato",
          "level":r["tourney_level"] or "?",
          "best_of":int(r["best_of"]) if r["best_of"] in ("3","5") else None})
    def groups(rows,key,order,min_n=100,agg=pace_agg):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        return [{"group":str(k),**agg(mp[k])} for k in order
                if k in mp and len(mp[k])>=min_n]
    by_surface=groups(pace_rows,"surface",["Hard","Clay","Grass"])
    by_level=groups(pace_rows,"level",["G","M","A","F","D"])
    surf_level=[]
    for s in ("Hard","Clay","Grass"):
        for lv in ("G","M","A"):
            sel=[r for r in pace_rows if r["surface"]==s and r["level"]==lv]
            if len(sel)>=100:
                surf_level.append({"group":f"{s} · {lv}",**pace_agg(sel)})
    # siguiente ronda dentro del torneo
    by_tourney=defaultdict(list)
    for r in matches: by_tourney[r["tourney_id"]].append(r)
    def prev_info(r,pid):
        # último partido jugado por pid antes de r en el mismo torneo
        cand=None
        for q in by_tourney[r["tourney_id"]]:
            if int(q["match_num"] or 0)>=int(r["match_num"] or 0): continue
            if pid in (q["winner_id"],q["loser_id"]): cand=q
        return cand
    next_rows=[]
    for r in matches:
        if r["_year"]<2016: continue
        score=(r["score"] or "").strip()
        if any(x in score for x in ("W/O","DEF","RET")): continue
        # r es el partido "siguiente"; cada jugador trae su previo del torneo
        for pid,opp,won,exp in ((r["winner_id"],r["loser_id"],1,r["_exp_w"]),
                                (r["loser_id"],r["winner_id"],0,1-r["_exp_w"])):
            prev=prev_info(r,pid)
            if prev is None or prev["winner_id"]!=pid: continue
            if prev["round"] not in KO: continue
            pscore=(prev["score"] or "").strip()
            if any(x in pscore for x in ("W/O","DEF","RET")): continue
            psets=parse_score(pscore)
            try: pmin=float(prev["minutes"])
            except (TypeError,ValueError): pmin=None
            if not psets or not pmin or pmin<20 or pmin>600: continue
            opp_prev=prev_info(r,opp)
            opp_min=None
            if opp_prev is not None and opp_prev["winner_id"]==opp:
                try: opp_min=float(opp_prev["minutes"])
                except (TypeError,ValueError): opp_min=None
            next_rows.append({"won_next":won,"expected":exp,
              "prev_minutes":pmin,"prev_games":sum(a+b for a,b in psets),
              "prev_sets":len(psets),"opp_prev_minutes":opp_min,
              "surface":r["surface"] or "sin dato","level":r["tourney_level"] or "?",
              "best_of":int(r["best_of"]) if r["best_of"] in ("3","5") else None,
              "player":r["winner_name"] if won else r["loser_name"]})
    by_prev=[]
    for label,lo,hi in (("Previo <90 min",0,90),("90–120",90,120),
                        ("120–150",120,150),("150–180",150,180),
                        ("Previo 180+ min",180,999)):
        sel=[r for r in next_rows if lo<=r["prev_minutes"]<hi]
        if sel: by_prev.append({"group":label,**next_agg(sel)})
    by_diff=[]
    for label,lo,hi in (("60+ min menos que rival",-999,-60),
                        ("20–60 menos",-60,-20),("Parejo ±20",-20,20),
                        ("20–60 más",20,60),("60+ min más que rival",60,999)):
        sel=[r for r in next_rows if r["opp_prev_minutes"] is not None
             and lo<=r["prev_minutes"]-r["opp_prev_minutes"]<hi]
        if sel: by_diff.append({"group":label,**next_agg(sel)})
    bye=[r for r in next_rows if r["opp_prev_minutes"] is None]
    if bye: by_diff.append({"group":"Rival sin previo (bye)",**next_agg(bye)})
    by_prev_sets=[{"group":f"Previo {s} sets",
                   **next_agg([r for r in next_rows if r["prev_sets"]==s])}
                  for s in (2,3,4,5)
                  if len([r for r in next_rows if r["prev_sets"]==s])>=50]
    by_format_next=[]
    for b in (3,5):
        sel=[r for r in next_rows if r["best_of"]==b]
        for label,lo,hi in (("<150",0,150),("150+",150,999)):
            s2=[r for r in sel if lo<=r["prev_minutes"]<hi]
            if s2: by_format_next.append(
                {"group":f"Bo{b} · previo {label} min",**next_agg(s2)})
    long_next=[r for r in next_rows if r["prev_minutes"]>=180]
    short_next=[r for r in next_rows if r["prev_minutes"]<120]
    out={"meta":{"source":"Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0, corte 2026-05-25, agregados",
      "matches_seen":seen,"pace_matches":len(pace_rows),
      "next_round_rows":len(next_rows),"excluded":dict(excluded),
      "pace_overall":pace_agg(pace_rows),"next_overall":next_agg(next_rows),
      "long_prev":next_agg(long_next),"short_prev":next_agg(short_next),
      "limit_label":"tourney_date es solo el inicio del torneo: días de descanso entre rondas NO observables, no se afirman; el orden es por match_num dentro del torneo. Ganar un partido largo selecciona calidad/forma que el Elo captura solo en parte (residuo, no causal). Minutos por punto ya es la pieza 97, duración la 141, carga acumulada la 61. CC BY-NC-SA, corte 2026-05-25.",
      "method":"Ritmo: minutos/juego, minutos/set y segundos/punto por superficie/nivel en completados con minutes. Siguiente ronda: ganador KO cuyo siguiente partido del mismo torneo se juega; residuo ganó menos prob. Elo (K=32, 2015 burn-in) por minutos/juegos/sets previos y diferencial contra el rival."},
      "by_surface":by_surface,"by_level":by_level,"by_surface_level":surf_level,
      "by_prev_minutes":by_prev,"by_prev_diff":by_diff,
      "by_prev_sets":by_prev_sets,"by_format_next":by_format_next}
    dest=REPO/"docs/data/atp_long_match_next_round.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(seen,len(pace_rows),len(next_rows),dict(excluded))
    print(pace_agg(pace_rows)); print(by_surface); print(by_level); print(surf_level)
    print(next_agg(next_rows)); print(by_prev); print(by_diff)
    print(by_prev_sets); print(by_format_next); print("->",dest)
if __name__=="__main__": main()
