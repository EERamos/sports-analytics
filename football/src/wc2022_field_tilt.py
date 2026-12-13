#!/usr/bin/env python3
"""
Field tilt por estado del marcador — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: location en Pass/Carry (x 0-120), tiros con xG/outcome, goles
por tiro + Own Goal For. Counter-press/PPDA ya cubiertos (piezas 9/24/108):
esta pieza mide territorio, no presión.
Método: field tilt propio = acciones con balón (Pass+Carry que nacen en
x>=80, último tercio) de un equipo / total de ambos en ese estado. Ojo:
tilt(-1) = 1 - tilt(+1) por construcción en el agregado pareado, se declara;
lo informativo es el nivel, la tasa por minuto de exposición y el contraste
con la cuota de xG/tiros. Estado = diferencial ANTES de la acción; exposición
por segmentos entre goles (fin de periodo = último evento, proxy declarado).
Cruces: estado, estado x fase (0-60/60+), equipos (tilt total, perdiendo,
ganando) y correlación tilt-xG share por equipo-partido.
Límites: un torneo; quien lidera suele ser mejor (selección); Pass+Carry no
es "toques" de tracking; xG de StatsBomb.
Uso: python3 football/src/wc2022_field_tilt.py
Salida: docs/data/wc2022_field_tilt.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
PSTART={1:0.0,2:45.0,3:90.0,4:105.0}
STATES=[("≤−2",-99,-2),("−1",-1,-1),("0 empatado",0,0),("+1",1,1),("≥+2",2,99)]
def state_of(d):
    for lab,lo,hi in STATES:
        if lo<=d<=hi: return lab
def opp_state(lab):
    return {"≤−2":"≥+2","−1":"+1","0 empatado":"0 empatado","+1":"−1","≥+2":"≤−2"}[lab]
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    # contadores por (estado) y (estado,fase): ft=acciones último tercio, all=todas
    ft=Counter(); allact=Counter(); shots=Counter(); xg=defaultdict(float); goals=Counter()
    ft_ph=Counter(); expo=Counter()  # minutos-equipo por estado
    team_ft=Counter(); team_ft_opp=Counter(); team_state_ft=defaultdict(Counter)
    team_state_opp=defaultdict(Counter); team_matches=Counter()
    tm=[]  # equipo-partido: tilt, xg share
    total_ft=0; total_act=0
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        ev.sort(key=lambda e:(e["period"],e["minute"],e["second"],e["index"]))
        score={home:0,away:0}
        # exposición: segmentos entre goles por periodo
        period_end={}
        for e in ev: period_end[e["period"]]=max(period_end.get(e["period"],0),e["minute"]+e["second"]/60)
        goal_times=[]  # (t_abs, equipo que anota)
        for e in ev:
            t=PSTART[e["period"]]+(e["minute"]-(0 if e["period"]==1 else 45 if e["period"]==2 else 90 if e["period"]==3 else 105))+e["second"]/60
            e["_t"]=t
            if e["type"]["name"]=="Shot" and e["shot"]["outcome"]["name"]=="Goal":
                goal_times.append((t,e["team"]["name"]))
            elif e["type"]["name"]=="Own Goal For":
                goal_times.append((t,e["team"]["name"]))
        ends=sorted(PSTART[p]+(period_end[p]-(0 if p==1 else 45 if p==2 else 90 if p==3 else 105)) for p in period_end)
        # segmentos continuos 0..fin con marcador vigente
        sc={home:0,away:0}; prev=0.0; gi=0; gt=sorted(goal_times)
        bounds=sorted(set([g[0] for g in gt]+[max(ends)]))
        for b in bounds:
            if b>prev:
                for team,opp in ((home,away),(away,home)):
                    expo[state_of(sc[team]-sc[opp])]+=b-prev
            while gi<len(gt) and gt[gi][0]<=b:
                sc[gt[gi][1]]+=1; gi+=1
            prev=b
        score={home:0,away:0}
        m_ft=Counter(); m_xg=defaultdict(float)
        for e in ev:
            team=e["team"]["name"]; opp=away if team==home else home
            diff=score[team]-score[opp]; st=state_of(diff)
            phase="60+" if e["_t"]>=60 else "0–60"
            typ=e["type"]["name"]
            if typ in ("Pass","Carry") and e.get("location"):
                x=e["location"][0]; allact[st]+=1; total_act+=1
                if x>=80:
                    ft[st]+=1; ft_ph[(st,phase)]+=1; total_ft+=1; m_ft[team]+=1
                    team_ft[team]+=1; team_ft_opp[opp]+=1
                    team_state_ft[team][st]+=1; team_state_opp[opp][opp_state(st)]+=1
            elif typ=="Shot":
                shots[st]+=1; xg[st]+=e["shot"]["statsbomb_xg"]; m_xg[team]+=e["shot"]["statsbomb_xg"]
                if e["shot"]["outcome"]["name"]=="Goal":
                    goals[st]+=1; score[team]+=1
            elif typ=="Own Goal For":
                goals[st]+=1; score[team]+=1
        tot_ft_m=m_ft[home]+m_ft[away]; tot_xg_m=m_xg[home]+m_xg[away]
        if tot_ft_m and tot_xg_m:
            for team in (home,away):
                tm.append({"team":team,"tilt":m_ft[team]/tot_ft_m,"xg_share":m_xg[team]/tot_xg_m})
    states=[]
    for lab,lo,hi in STATES:
        denom=ft[lab]+ft[opp_state(lab)]
        xden=xg[lab]+xg[opp_state(lab)]; sden=shots[lab]+shots[opp_state(lab)]
        states.append({"group":lab,"ft_actions":ft[lab],"tilt":round(ft[lab]/denom,4) if denom else None,
          "ft_per_min":round(ft[lab]/expo[lab],3) if expo[lab] else None,
          "exposure_min":round(expo[lab],1),"all_actions":allact[lab],
          "ft_share_of_own":round(ft[lab]/allact[lab],4) if allact[lab] else None,
          "shots":shots[lab],"xg":round(xg[lab],2),
          "xg_share":round(xg[lab]/xden,4) if xden else None,
          "shot_share":round(shots[lab]/sden,4) if sden else None,"goals":goals[lab]})
    phases=[]
    for lab,lo,hi in STATES:
        for phase in ("0–60","60+"):
            denom=ft_ph[(lab,phase)]+ft_ph[(opp_state(lab),phase)]
            phases.append({"group":f"{lab} · {phase}","state":lab,"phase":phase,
              "ft_actions":ft_ph[(lab,phase)],"tilt":round(ft_ph[(lab,phase)]/denom,4) if denom else None})
    teams=[]
    for team in team_matches:
        lead_ft=sum(team_state_ft[team][s] for s in ("+1","≥+2"))
        lead_opp=sum(team_state_opp[team][s] for s in ("+1","≥+2"))
        trail_ft=sum(team_state_ft[team][s] for s in ("−1","≤−2"))
        trail_opp=sum(team_state_opp[team][s] for s in ("−1","≤−2"))
        teams.append({"team":team,"matches":team_matches[team],"ft_actions":team_ft[team],
          "tilt":round(team_ft[team]/(team_ft[team]+team_ft_opp[team]),4),
          "tilt_leading":round(lead_ft/(lead_ft+lead_opp),4) if lead_ft+lead_opp>=100 else None,
          "tilt_trailing":round(trail_ft/(trail_ft+trail_opp),4) if trail_ft+trail_opp>=100 else None,
          "n_leading":lead_ft+lead_opp,"n_trailing":trail_ft+trail_opp})
    teams.sort(key=lambda r:-r["tilt"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"ft_actions":total_ft,"all_actions":total_act,
      "corr_tilt_xg_share_team_match":corr([(r["tilt"],r["xg_share"]) for r in tm]),
      "team_matches_n":len(tm),
      "limit_label":"Field tilt propio con eventos (Pass+Carry que nacen en x>=80), no toques de tracking. tilt(-1)=1-tilt(+1) en el agregado pareado por construcción: lo informativo es nivel, tasa/min y contraste con cuota xG. Quien lidera suele ser mejor equipo (selección). Exposición con fin de periodo=último evento (proxy). Periodo 5 excluido; xG de StatsBomb.",
      "method":"64 partidos, periodos 1-4; estado=diferencial antes de la acción (goles tiro+Own Goal For); tilt por estado/fase/equipo; exposición por segmentos entre goles; correlación tilt-cuota xG por equipo-partido."},
      "states":states,"phases":phases,"teams":teams}
    dest=REPO/"docs/data/wc2022_field_tilt.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total_ft,total_act); print(states); print(phases); print(teams[:6]); print(teams[-4:])
    print(out["meta"]["corr_tilt_xg_share_team_match"],len(tm)); print("->",dest)
if __name__=="__main__": main()
