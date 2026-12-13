#!/usr/bin/env python3
"""
Primer gol e importancia — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: Shot outcome Goal + Own Goal For dan la secuencia de goles con
minuto; statsbomb_xg por tiro (penales incluidos/excluidos). Estado del
marcador/prórroga ya cubiertos: esta mide anotar primero vs resultado y xG.
Método: 64 partidos periodos 1-4. Primer gol (incluye penal y autogol a
favor). Resultado en juego (sin tanda): victoria/empate/derrota del que
anota primero; avance en eliminatoria se reporta aparte contando tanda
(periodo 5 solo para clasificar ganador, declarado). Cruces: minuto del
primer gol, fase, xG total (con/sin penales) del primero vs rival, xG
antes del primer gol (¿llegó contra el xG?), partidos 0-0, equipos.
Límites: un torneo, 57 partidos con gol; correlación no causalidad (anotar
primero cambia el guion, estado ya medido); xG de StatsBomb; tanda fuera
del resultado en juego.
Uso: python3 football/src/wc2022_first_goal.py
Salida: docs/data/wc2022_first_goal.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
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
    return {"n":n,"win":sum(r["result"]=="win" for r in sel),
      "draw":sum(r["result"]=="draw" for r in sel),
      "loss":sum(r["result"]=="loss" for r in sel),
      "win_pct":round(statistics.mean(r["result"]=="win" for r in sel),4),
      "unbeaten_pct":round(statistics.mean(r["result"]!="loss" for r in sel),4),
      "points_per_match":round(statistics.mean(r["points"] for r in sel),3),
      "minute_mean":round(statistics.mean(r["minute"] for r in sel),1),
      "xg_share_mean":round(statistics.mean(r["xg_share"] for r in sel),4),
      "xg_nopen_share_mean":round(statistics.mean(r["xg_nopen_share"] for r in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; goalless=0; team_agg=defaultdict(Counter); first_xg_vals=[]
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        stage=m["competition_stage"]["name"]
        ev_all=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev_all if e.get("period",5)<5]; ev.sort(key=lambda e:e["index"])
        shootout=Counter()
        for e in ev_all:
            if e.get("period")==5 and e["type"]["name"]=="Shot" and e["shot"]["outcome"]["name"]=="Goal":
                shootout[e["team"]["name"]]+=1
        goals=[]; xg=Counter(); xg_nopen=Counter(); shots=Counter()
        for e in ev:
            t=e["minute"]+e["second"]/60; team=e["team"]["name"]; typ=e["type"]["name"]
            if typ=="Shot":
                shots[team]+=1; xg[team]+=e["shot"]["statsbomb_xg"]
                if e["shot"]["type"]["name"]!="Penalty": xg_nopen[team]+=e["shot"]["statsbomb_xg"]
                if e["shot"]["outcome"]["name"]=="Goal":
                    goals.append({"team":team,"minute":t,"xg":e["shot"]["statsbomb_xg"],
                                  "penalty":e["shot"]["type"]["name"]=="Penalty","own":False,"index":e["index"]})
            elif typ=="Own Goal For":
                goals.append({"team":team,"minute":t,"xg":0.0,"penalty":False,"own":True,"index":e["index"]})
        hs,as_=m["home_score"],m["away_score"]
        assert len(goals)==hs+as_, (m["match_id"],len(goals),hs,as_)
        if not goals:
            goalless+=1; continue
        g=goals[0]; first=g["team"]; opp=away if first==home else home
        fs,os_=(hs,as_) if first==home else (as_,hs)
        result="win" if fs>os_ else "draw" if fs==os_ else "loss"
        # xG antes del primer gol (tiros con index menor)
        pre=Counter(); pre_nopen=Counter()
        for e in ev:
            if e["index"]>=g["index"]: break
            if e["type"]["name"]=="Shot":
                pre[e["team"]["name"]]+=e["shot"]["statsbomb_xg"]
                if e["shot"]["type"]["name"]!="Penalty": pre_nopen[e["team"]["name"]]+=e["shot"]["statsbomb_xg"]
        tot=xg[first]+xg[opp]; tot_np=xg_nopen[first]+xg_nopen[opp]
        pre_tot=pre[first]+pre[opp]
        advanced=None
        if stage!="Group Stage":
            if fs!=os_: advanced=fs>os_
            elif shootout: advanced=shootout[first]>shootout[opp]
        row={"match_id":m["match_id"],"home":home,"away":away,"stage":stage,
          "first_team":first,"opp":opp,"minute":round(g["minute"],2),
          "first_goal_xg":round(g["xg"],3),"penalty":g["penalty"],"own_goal":g["own"],
          "score_first":fs,"score_opp":os_,"result":result,
          "points":3 if result=="win" else 1 if result=="draw" else 0,
          "advanced":advanced,"shootout":bool(shootout),
          "xg_first":round(xg[first],3),"xg_opp":round(xg[opp],3),
          "xg_share":round(xg[first]/tot,4) if tot else 0.5,
          "xg_nopen_share":round(xg_nopen[first]/tot_np,4) if tot_np else 0.5,
          "pre_xg_first":round(pre[first],3),"pre_xg_opp":round(pre[opp],3),
          "pre_xg_share":round(pre[first]/pre_tot,4) if pre_tot>0 else None,
          "xg_leader_won":(xg[first]>xg[opp] and result=="win") or (xg[first]<xg[opp] and result=="loss"),
          "equalized":any(x["team"]==opp for x in goals[1:])}
        rows.append(row); first_xg_vals.append(g["xg"])
        for team,scored_first,res in ((first,True,result),(opp,False,"win" if result=="loss" else "draw" if result=="draw" else "loss")):
            a=team_agg[team]; a["matches_with_goal"]+=1
            a["scored_first"]+=scored_first
            if scored_first: a[f"first_{res}"]+=1
            else: a[f"conceded_first_{res}"]+=1
    by_minute=[]
    for label,lo,hi in (("0–15'",0,16),("16–30'",16,31),("31–45+'",31,46),("46–60'",46,61),("61–75'",61,76),("76'+",76,999)):
        sel=[r for r in rows if lo<=r["minute"]<hi]
        if sel: by_minute.append({"group":label,**agg(sel)})
    by_stage=[{"group":"Grupos",**agg([r for r in rows if r["stage"]=="Group Stage"])},
              {"group":"Eliminatoria",**agg([r for r in rows if r["stage"]!="Group Stage"])}]
    ko=[r for r in rows if r["advanced"] is not None]
    by_xg=[]
    for label,pred in (("Primero y gana el xG total",lambda r:r["xg_share"]>0.5),
                       ("Primero y pierde el xG total",lambda r:r["xg_share"]<0.5),
                       ("Primero y gana xG sin penales",lambda r:r["xg_nopen_share"]>0.5),
                       ("Primero y pierde xG sin penales",lambda r:r["xg_nopen_share"]<0.5),
                       ("Primer gol de penal",lambda r:r["penalty"]),
                       ("Primer gol en juego/autogol",lambda r:not r["penalty"]),
                       ("Rival empata en algún momento",lambda r:r["equalized"]),
                       ("Rival nunca empata",lambda r:not r["equalized"])):
        sel=[r for r in rows if pred(r)]
        if sel: by_xg.append({"group":label,**agg(sel)})
    pre_rows=[r for r in rows if r["pre_xg_share"] is not None]
    by_pre=[]
    for label,pred in (("Lideraba el xG antes del gol (>50%)",lambda r:r["pre_xg_share"]>0.5),
                       ("Iba detrás en xG antes del gol (<50%)",lambda r:r["pre_xg_share"]<0.5)):
        sel=[r for r in pre_rows if pred(r)]
        if sel: by_pre.append({"group":label,**agg(sel)})
    teams=[]
    for team,a in team_agg.items():
        teams.append({"team":team,"matches_with_goal":int(a["matches_with_goal"]),
          "scored_first":int(a["scored_first"]),
          "first_win":int(a["first_win"]),"first_draw":int(a["first_draw"]),"first_loss":int(a["first_loss"]),
          "conceded_first":int(a["matches_with_goal"]-a["scored_first"]),
          "conceded_first_win":int(a["conceded_first_win"])})
    teams.sort(key=lambda r:(-r["scored_first"],-r["first_win"],r["team"]))
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"matches_with_goal":len(rows),"goalless":goalless,
      "overall":agg(rows),"ko_n":len(ko),
      "ko_advanced_pct":round(statistics.mean(r["advanced"] for r in ko),4) if ko else None,
      "ko_advanced":sum(r["advanced"] for r in ko),
      "minute_median":round(statistics.median(r["minute"] for r in rows),1),
      "first_goal_xg_mean":round(statistics.mean(first_xg_vals),3),
      "penalty_first":sum(r["penalty"] for r in rows),"own_goal_first":sum(r["own_goal"] for r in rows),
      "xg_leader_won_pct":round(statistics.mean(r["xg_leader_won"] for r in rows),4),
      "corr_minute_win":corr([(r["minute"],1 if r["result"]=="win" else 0) for r in rows]),
      "corr_xgshare_points":corr([(r["xg_share"],r["points"]) for r in rows]),
      "corr_prexgshare_win":corr([(r["pre_xg_share"],1 if r["result"]=="win" else 0) for r in pre_rows]),
      "limit_label":"Un torneo, 57 partidos con gol: intervalos anchos. Anotar primero cambia el guion (estado del marcador ya medido), así que es descripción, no efecto causal aislado. Resultado en juego sin tanda; avance en eliminatoria cuenta la tanda aparte. xG de StatsBomb.",
      "method":"64 partidos periodos 1-4 (periodo 5 excluido salvo clasificar avance); primer gol = primer Shot Goal u Own Goal For; victoria/empate/derrota en juego del que anota primero; cruces minuto/fase/xG total y sin penales/xG previo al gol."},
      "by_minute":by_minute,"by_stage":by_stage,"by_xg":by_xg,"by_pre_xg":by_pre,
      "teams":teams,"matches_detail":rows}
    dest=REPO/"docs/data/wc2022_first_goal.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(rows),goalless,agg(rows),"ko",len(ko),out["meta"]["ko_advanced_pct"])
    print(by_minute); print(by_stage); print(by_xg); print(by_pre)
    print({k:out["meta"][k] for k in out["meta"] if k.startswith(("corr","minute","first","penalty","own","xg_leader"))})
    print(teams[:8]); print("->",dest)
if __name__=="__main__": main()
