#!/usr/bin/env python3
"""
Remontadas y puntos desde posiciones perdedoras — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: Shot Goal + Own Goal For dan secuencia/minuto; statsbomb_xg
por tiro con estado del marcador previo al tiro. Primer gol (124) y estado
del marcador ya cubiertos: esta mide al equipo que va perdiendo.
Método: 64 partidos periodos 1-4; unidad equipo-partido que en algún
momento va perdiendo (déficit máximo >=1). Resultado en juego sin tanda:
puntos 3/1/0, remontada (gana), rescate (empata), sin rescatar. Cruces:
déficit máximo (1 vs 2+), minuto en que empieza a perder, fase, xG total
y xG generado mientras pierde (cuota vs rival en ese estado), tiempo
perdiendo aproximado por reloj de eventos (tope 120'). Espejo: puntos
perdidos desde posición ganadora. Equipos por puntos rescatados.
Límites: un torneo; equipo-partidos pareados (si uno remonta, el otro
pierde puntos); xG de StatsBomb; descripción, no causalidad.
Uso: python3 football/src/wc2022_comeback_points.py
Salida: docs/data/wc2022_comeback.json · Solo biblioteca estándar.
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
      "rescue_pct":round(statistics.mean(r["result"]!="loss" for r in sel),4),
      "points":sum(r["points"] for r in sel),
      "points_per":round(statistics.mean(r["points"] for r in sel),3),
      "equalized_pct":round(statistics.mean(r["equalized"] for r in sel),4),
      "xg_share_mean":round(statistics.mean(r["xg_share"] for r in sel),4),
      "trailing_xg_share_mean":round(statistics.mean(r["trailing_xg_share"] for r in sel
          if r["trailing_xg_share"] is not None),4) if any(r["trailing_xg_share"] is not None for r in sel) else None,
      "minutes_trailing_mean":round(statistics.mean(r["minutes_trailing"] for r in sel),1)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; lead_rows=[]; match_rows=[]
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        stage=m["competition_stage"]["name"]
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]; ev.sort(key=lambda e:e["index"])
        score=Counter(); goals=[]; xg=Counter(); xg_trail=defaultdict(Counter)
        shots_trail=defaultdict(Counter); first_trail={}; max_def=Counter(); max_lead=Counter()
        minutes_trail=Counter(); last_t=0.0; end_t=0.0
        for e in ev:
            t=min(e["minute"]+e["second"]/60,130); end_t=max(end_t,t)
            # tiempo perdiendo entre evento anterior y este, con marcador previo
            dt=max(0.0,t-last_t)
            for team,opp in ((home,away),(away,home)):
                if score[team]<score[opp]: minutes_trail[team]+=dt
            last_t=t
            team=e["team"]["name"]; typ=e["type"]["name"]
            if typ=="Shot":
                x=e["shot"]["statsbomb_xg"]; xg[team]+=x
                opp=away if team==home else home
                state="trailing" if score[team]<score[opp] else "leading" if score[team]>score[opp] else "level"
                xg_trail[team][state]+=x; shots_trail[team][state]+=1
                if e["shot"]["outcome"]["name"]=="Goal":
                    goals.append((team,t)); score[team]+=1
            elif typ=="Own Goal For":
                goals.append((team,t)); score[team]+=1
            for tm,op in ((home,away),(away,home)):
                d=score[op]-score[tm]
                if d>0:
                    max_def[tm]=max(max_def[tm],d)
                    if tm not in first_trail: first_trail[tm]=t
                if -d>0: max_lead[tm]=max(max_lead[tm],-d)
        hs,as_=m["home_score"],m["away_score"]
        assert (score[home],score[away])==(hs,as_),(m["match_id"],dict(score),hs,as_)
        winner=home if hs>as_ else away if as_>hs else None
        match_rows.append({"match_id":m["match_id"],"home":home,"away":away,"stage":stage,
          "score":f"{hs}-{as_}","winner_trailed":bool(winner and max_def[winner]>=1),
          "both_trailed":bool(max_def[home]>=1 and max_def[away]>=1),
          "lead_changes_goals":len(goals)})
        for team,opp,fs,os_ in ((home,away,hs,as_),(away,home,as_,hs)):
            result="win" if fs>os_ else "draw" if fs==os_ else "loss"
            pts=3 if result=="win" else 1 if result=="draw" else 0
            tot=xg[team]+xg[opp]
            trail_xg=xg_trail[team]["trailing"]; trail_opp=xg_trail[opp]["leading"]
            # igualó tras ir perdiendo: gol suyo que deja el marcador empatado
            s=Counter(); equalized=False; eq_minute=None
            for gteam,gt in goals:
                before=s[team]-s[opp]; s[gteam]+=1
                if gteam==team and before<0 and s[team]==s[opp]:
                    equalized=True; eq_minute=gt; break
            base={"match_id":m["match_id"],"team":team,"opp":opp,"stage":stage,
              "score_for":fs,"score_against":os_,"result":result,"points":pts,
              "xg_for":round(xg[team],3),"xg_against":round(xg[opp],3),
              "xg_share":round(xg[team]/tot,4) if tot else 0.5,"equalized":equalized,
              "equalizer_minute":round(eq_minute,1) if eq_minute is not None else None}
            if max_def[team]>=1:
                rows.append({**base,"max_deficit":int(max_def[team]),
                  "first_trailing_minute":round(first_trail[team],1),
                  "minutes_trailing":round(minutes_trail[team],1),
                  "trailing_xg":round(trail_xg,3),"leading_opp_xg":round(trail_opp,3),
                  "trailing_xg_share":round(trail_xg/(trail_xg+trail_opp),4) if trail_xg+trail_opp>0 else None,
                  "trailing_shots":int(shots_trail[team]["trailing"])})
            if max_lead[team]>=1:
                lead_rows.append({**base,"max_lead":int(max_lead[team]),
                  "points_dropped":3-pts})
    by_deficit=[{"group":"Perdió por 1 (máx.)",**agg([r for r in rows if r["max_deficit"]==1])},
                {"group":"Perdió por 2+ (máx.)",**agg([r for r in rows if r["max_deficit"]>=2])}]
    by_minute=[]
    for label,lo,hi in (("Empieza a perder 0–30'",0,31),("31–60'",31,61),("61–75'",61,76),("76'+",76,999)):
        sel=[r for r in rows if lo<=r["first_trailing_minute"]<hi]
        if sel: by_minute.append({"group":label,**agg(sel)})
    by_stage=[{"group":"Grupos",**agg([r for r in rows if r["stage"]=="Group Stage"])},
              {"group":"Eliminatoria",**agg([r for r in rows if r["stage"]!="Group Stage"])}]
    by_xg=[]
    for label,pred in (("Perdiendo y gana el xG total",lambda r:r["xg_share"]>0.5),
                       ("Perdiendo y pierde el xG total",lambda r:r["xg_share"]<0.5),
                       ("Cuota xG perdiendo >50%",lambda r:(r["trailing_xg_share"] or 0)>0.5),
                       ("Cuota xG perdiendo <50%",lambda r:r["trailing_xg_share"] is not None and r["trailing_xg_share"]<0.5),
                       ("Igualó en algún momento",lambda r:r["equalized"]),
                       ("Nunca igualó",lambda r:not r["equalized"])):
        sel=[r for r in rows if pred(r)]
        if sel: by_xg.append({"group":label,**agg(sel)})
    teams_map=defaultdict(list); lead_map=defaultdict(list)
    for r in rows: teams_map[r["team"]].append(r)
    for r in lead_rows: lead_map[r["team"]].append(r)
    all_teams=sorted(set(teams_map)|set(lead_map))
    teams=[]
    for team in all_teams:
        sel=teams_map.get(team,[]); led=lead_map.get(team,[])
        teams.append({"team":team,"trailed_matches":len(sel),
          "comeback_wins":sum(r["result"]=="win" for r in sel),
          "rescue_draws":sum(r["result"]=="draw" for r in sel),
          "points_from_losing":sum(r["points"] for r in sel),
          "led_matches":len(led),
          "points_dropped_from_winning":sum(r["points_dropped"] for r in led)})
    teams.sort(key=lambda r:(-r["points_from_losing"],-r["comeback_wins"],r["team"]))
    overall=agg(rows)
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"team_matches_trailed":len(rows),"overall":overall,
      "matches_winner_trailed":sum(r["winner_trailed"] for r in match_rows),
      "matches_both_trailed":sum(r["both_trailed"] for r in match_rows),
      "comeback_wins":overall["win"],"rescue_draws":overall["draw"],
      "points_from_losing":overall["points"],
      "lead_team_matches":len(lead_rows),
      "points_dropped_from_winning":sum(r["points_dropped"] for r in lead_rows),
      "corr_trailing_xgshare_points":corr([(r["trailing_xg_share"],r["points"]) for r in rows]),
      "corr_minutes_trailing_points":corr([(r["minutes_trailing"],r["points"]) for r in rows]),
      "corr_xgshare_points":corr([(r["xg_share"],r["points"]) for r in rows]),
      "limit_label":"Un torneo: equipo-partidos pareados (la remontada de uno es el colapso del otro). Resultado en juego sin tanda. xG de StatsBomb; tiempo perdiendo por reloj de eventos. Descripción, no causalidad.",
      "method":"64 partidos periodos 1-4; equipo-partido que va perdiendo en algún momento (déficit máximo, minuto inicial, minutos perdiendo); puntos 3/1/0 en juego; xG total y xG mientras pierde vs rival liderando; espejo de puntos perdidos liderando."},
      "by_deficit":by_deficit,"by_minute":by_minute,"by_stage":by_stage,"by_xg":by_xg,
      "teams":teams,"team_matches":rows,"matches_detail":match_rows}
    dest=REPO/"docs/data/wc2022_comeback.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(rows),overall)
    print(by_deficit); print(by_minute); print(by_stage); print(by_xg)
    print("winner_trailed",out["meta"]["matches_winner_trailed"],"both",out["meta"]["matches_both_trailed"],
          "dropped",out["meta"]["points_dropped_from_winning"],
          {k:out["meta"][k] for k in out["meta"] if k.startswith("corr")})
    print(teams[:10]); print("->",dest)
if __name__=="__main__": main()
