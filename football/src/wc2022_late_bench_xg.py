#!/usr/bin/env python3
"""
Banquillo tardío y cuota de xG — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: Starting XI trae lineup con ids; Substitution trae replacement;
Shot trae player id, statsbomb_xg, outcome y type (Penalty). La pieza 20 ya
midió impacto de cambios (antes/después): esta mide otra cosa, la cuota de
xG tardía (75'+) según el banquillo ya desplegado.
Método: tardío = minuto>=75 (incluye prórroga), xG sin penales. Proxy de
fuerza/uso del banquillo (declarado, no calidad observada): suplentes ya en
el campo al 75' (entrados antes del 75 y no sustituidos a su vez antes del
75; aproximación por eventos Substitution). Cuota tardía por equipo-partido
= xG tardío propio/(propio+rival). Cruces: proxy (0-1/2/3/4-5), estado al
75', xG de suplentes vs titulares por tramo, equipos.
Límites: proxy de despliegue, no de calidad del banquillo; quien va perdiendo
cambia más y ataca más (selección por marcador, cruce por estado incluido);
un torneo; xG de StatsBomb.
Uso: python3 football/src/wc2022_late_bench_xg.py
Salida: docs/data/wc2022_late_bench.json · Solo biblioteca estándar.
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
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    team_matches=[]; timing=defaultdict(Counter); team_agg=defaultdict(Counter)
    total_shots=total_late=0; late_xg=late_bench_xg=0.0; late_goals=late_bench_goals=0
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        ev.sort(key=lambda e:e["index"])
        starters={home:set(),away:set()}; entered={home:{},away:{}}; exited={home:{},away:{}}
        subs_used=Counter(); score75={home:0,away:0}
        for e in ev:
            t=e["minute"]+e["second"]/60; team=e["team"]["name"]; typ=e["type"]["name"]
            if typ=="Starting XI":
                starters[team]={p["player"]["id"] for p in e["tactics"]["lineup"]}
            elif typ=="Substitution":
                subs_used[team]+=1
                entered[team][e["substitution"]["replacement"]["id"]]=t
                exited[team][e["player"]["id"]]=t
            if t<75:
                if typ=="Shot" and e["shot"]["outcome"]["name"]=="Goal": score75[team]+=1
                elif typ=="Own Goal For": score75[team]+=1
        # suplentes en campo al 75: entrados antes de 75 y no salidos antes de 75
        on75={}
        for team in (home,away):
            on75[team]=sum(1 for pid,t in entered[team].items()
                           if t<75 and exited[team].get(pid,999)>=75)
        late={home:Counter(),away:Counter()}
        for e in ev:
            if e["type"]["name"]!="Shot" or e["shot"]["type"]["name"]=="Penalty": continue
            t=e["minute"]+e["second"]/60; team=e["team"]["name"]; pid=e["player"]["id"]
            xg=e["shot"]["statsbomb_xg"]; goal=e["shot"]["outcome"]["name"]=="Goal"
            is_sub=pid in entered[team] and entered[team][pid]<=t
            bucket="0–59" if t<60 else "60–74" if t<75 else "75–89" if t<90 else "90+"
            c=timing[bucket]; c["shots"]+=1; c["xg"]+=xg; c["goals"]+=goal
            c["sub_shots"]+=is_sub; c["sub_xg"]+=xg if is_sub else 0; c["sub_goals"]+=goal and is_sub
            total_shots+=1
            if t>=75:
                total_late+=1; late_xg+=xg; late_goals+=goal
                if is_sub: late_bench_xg+=xg; late_bench_goals+=goal
                lc=late[team]; lc["shots"]+=1; lc["xg"]+=xg; lc["goals"]+=goal
                lc["sub_shots"]+=is_sub; lc["sub_xg"]+=xg if is_sub else 0
                lc["sub_goals"]+=goal and is_sub
        for team,opp in ((home,away),(away,home)):
            tot=late[team]["xg"]+late[opp]["xg"]
            diff=score75[team]-score75[opp]
            row={"team":team,"opp":opp,"subs_on_75":on75[team],"subs_used":subs_used[team],
              "state75":"perdiendo" if diff<0 else "empatado" if diff==0 else "ganando",
              "late_xg":round(late[team]["xg"],3),"late_xg_against":round(late[opp]["xg"],3),
              "late_xg_share":round(late[team]["xg"]/tot,4) if tot>0 else None,
              "late_shots":late[team]["shots"],"late_goals":late[team]["goals"],
              "bench_xg":round(late[team]["sub_xg"],3),"bench_shots":late[team]["sub_shots"],
              "bench_goals":late[team]["sub_goals"],
              "bench_share_own":round(late[team]["sub_xg"]/late[team]["xg"],4) if late[team]["xg"]>0 else None}
            team_matches.append(row)
            a=team_agg[team]; a["matches"]+=1; a["late_xg"]+=late[team]["xg"]
            a["late_xg_against"]+=late[opp]["xg"]; a["bench_xg"]+=late[team]["sub_xg"]
            a["late_shots"]+=late[team]["shots"]; a["bench_shots"]+=late[team]["sub_shots"]
            a["late_goals"]+=late[team]["goals"]; a["bench_goals"]+=late[team]["sub_goals"]
            a["subs_on_75"]+=on75[team]; a["subs_used"]+=subs_used[team]
    def agg_rows(sel):
        shares=[r["late_xg_share"] for r in sel if r["late_xg_share"] is not None]
        own=sum(r["late_xg"] for r in sel); bench=sum(r["bench_xg"] for r in sel)
        return {"team_matches":len(sel),"with_late_xg":len(shares),
          "late_xg_share_mean":round(statistics.mean(shares),4) if shares else None,
          "late_xg_share_pooled":round(own/sum(r["late_xg"]+r["late_xg_against"] for r in sel),4) if sel else None,
          "late_xg_per_match":round(own/len(sel),3) if sel else None,
          "bench_share_own":round(bench/own,4) if own else None,
          "late_goals":sum(r["late_goals"] for r in sel),
          "bench_goals":sum(r["bench_goals"] for r in sel)}
    proxy=[]
    for label,lo,hi in (("0–1 suplentes al 75'",0,1),("2 suplentes al 75'",2,2),
                        ("3 suplentes al 75'",3,3),("4–5 suplentes al 75'",4,5)):
        proxy.append({"group":label,**agg_rows([r for r in team_matches if lo<=r["subs_on_75"]<=hi])})
    states=[{"group":s,**agg_rows([r for r in team_matches if r["state75"]==s])}
            for s in ("perdiendo","empatado","ganando")]
    proxy_state=[]
    for label,lo,hi in (("0–2 al 75'",0,2),("3+ al 75'",3,5)):
        for s in ("perdiendo","empatado","ganando"):
            sel=[r for r in team_matches if lo<=r["subs_on_75"]<=hi and r["state75"]==s]
            if sel: proxy_state.append({"group":f"{label} · {s}",**agg_rows(sel)})
    timing_rows=[]
    for b in ("0–59","60–74","75–89","90+"):
        c=timing[b]
        timing_rows.append({"group":b,"shots":c["shots"],"xg":round(c["xg"],2),"goals":c["goals"],
          "sub_shots":c["sub_shots"],"sub_xg":round(c["sub_xg"],2),"sub_goals":int(c["sub_goals"]),
          "sub_xg_share":round(c["sub_xg"]/c["xg"],4) if c["xg"] else None,
          "xg_per_shot":round(c["xg"]/c["shots"],3) if c["shots"] else None})
    teams=[]
    for team,a in team_agg.items():
        tot=a["late_xg"]+a["late_xg_against"]
        teams.append({"team":team,"matches":int(a["matches"]),
          "late_xg":round(a["late_xg"],2),"late_xg_against":round(a["late_xg_against"],2),
          "late_xg_share":round(a["late_xg"]/tot,4) if tot else None,
          "bench_xg":round(a["bench_xg"],2),
          "bench_share_own":round(a["bench_xg"]/a["late_xg"],4) if a["late_xg"] else None,
          "late_goals":int(a["late_goals"]),"bench_goals":int(a["bench_goals"]),
          "subs_on_75_per_match":round(a["subs_on_75"]/a["matches"],2),
          "subs_per_match":round(a["subs_used"]/a["matches"],2)})
    teams.sort(key=lambda r:-(r["late_xg_share"] or 0))
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"shots_no_pen":total_shots,"late_shots_no_pen":total_late,
      "late_xg":round(late_xg,2),"late_bench_xg":round(late_bench_xg,2),
      "late_bench_xg_share":round(late_bench_xg/late_xg,4) if late_xg else None,
      "late_goals_no_pen":late_goals,"late_bench_goals":late_bench_goals,
      "corr_subs_on75_late_share":corr([(r["subs_on_75"],r["late_xg_share"]) for r in team_matches]),
      "corr_subs_on75_bench_share":corr([(r["subs_on_75"],r["bench_share_own"]) for r in team_matches]),
      "limit_label":"Proxy de despliegue del banquillo (suplentes en campo al 75'), no calidad observada del banquillo. Selección por marcador: quien pierde cambia y ataca más; cruce por estado al 75' incluido. xG sin penales, incluye prórroga, periodo 5 excluido.",
      "method":"64 partidos, periodos 1-4; tardío 75'+ sin penales; titular/suplente por Starting XI y Substitution; cuota tardía por equipo-partido; proxy = suplentes en campo al 75'; estado al 75' con goles tiro+Own Goal For."},
      "proxy":proxy,"states":states,"proxy_state":proxy_state,"timing":timing_rows,"teams":teams}
    dest=REPO/"docs/data/wc2022_late_bench.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total_shots,total_late,round(late_xg,2),round(late_bench_xg,2),late_goals,late_bench_goals)
    print(proxy); print(states); print(proxy_state); print(timing_rows)
    print(teams[:6]); print(teams[-4:]); print(out["meta"]["corr_subs_on75_late_share"],out["meta"]["corr_subs_on75_bench_share"])
    print("->",dest)
if __name__=="__main__": main()
