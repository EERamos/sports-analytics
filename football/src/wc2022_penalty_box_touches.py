#!/usr/bin/env python3
"""
Toques en el área y su valor (proxy de eventos) — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
excluido.

Verificación de campos: location en escala 120x80; área = x>=102,
18<=y<=62. Eventos con balón en el área (periodos 1-4): Ball
Receipt* 2,688, Pass 1,062, Shot 911, Carry 906, Miscontrol 180,
Dribble 143, Ball Recovery 298, Dispossessed 104 (más Shield/
Interception marginales). Pressure/Duel/Block/Foul son defensivos y
NO cuentan como toque. No hay conteo literal de contactos: recepción
+ conducción + pase pueden ser 3 eventos de un mismo control, así que
el titular es la POSESIÓN que toca el área (una vez por posesión) y
los eventos se rotulan proxy de toques.

Método (propio, declarado)
--------------------------
- Posesión con >=1 evento con balón en el área: tiro/gol/xG de esa
  posesión tras el primer toque (incluido), contra posesiones que
  llegan al último tercio (x>=80) sin tocar el área y el resto.
- Zonas del primer toque (área chica x>=114, punto penal, banda),
  patrón de juego, equipos (toques/posesiones al área por partido,
  xG por posesión al área) y jugadores (eventos en área, xG de tiros
  propios en área). Correlación equipo-partido toques vs xG/goles.
Límites: proxy de eventos, no contactos; un torneo; xG StatsBomb.
Uso: python3 football/src/wc2022_penalty_box_touches.py
Salida: docs/data/wc2022_box_touches.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
TOUCH={"Ball Receipt*","Pass","Shot","Carry","Miscontrol","Dribble",
       "Ball Recovery","Dispossessed","Shield","Interception"}
def in_box(loc): return loc and loc[0]>=102 and 18<=loc[1]<=62
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def secs(e):
    h,m,s=e["timestamp"].split(":"); return int(h)*3600+int(m)*60+float(s)
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/total,4),
      "touch_events":round(statistics.mean(r["touches"] for r in sel),2),
      "shot_pct":round(statistics.mean(r["shots"]>0 for r in sel),4),
      "goal_pct":round(statistics.mean(r["goals"]>0 for r in sel),4),
      "xg_per_poss":round(statistics.mean(r["xg"] for r in sel),3),
      "xg_total":round(sum(r["xg"] for r in sel),2),
      "goals":sum(r["goals"] for r in sel),
      "penalty_pct":round(statistics.mean(r.get("penalty",False) for r in sel),4),
      "sec_to_shot":round(statistics.median([r["sec_shot"] for r in sel
        if r["sec_shot"] is not None]),1) if any(r["sec_shot"] is not None for r in sel) else None}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    poss=[]; touch_types=Counter(); team_matches=Counter()
    player=defaultdict(lambda:{"events":0,"shots":0,"xg":0.0,"goals":0,"team":""})
    team_match=[]
    for m in matches:
        home,away=m["home_team"]["home_team_name"],m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        by_poss=defaultdict(list)
        for e in ev: by_poss[(e.get("possession"),e["possession_team"]["name"])].append(e)
        tm={t:{"team":t,"touches":0,"box_poss":0,"xg":0.0,"goals":0} for t in (home,away)}
        for (pid,team),es in by_poss.items():
            touches=[e for e in es if e["team"]["name"]==team
                     and e["type"]["name"] in TOUCH and in_box(e.get("location"))]
            for e in touches:
                touch_types[e["type"]["name"]]+=1
                p=player[e["player"]["name"]]; p["events"]+=1; p["team"]=team
                if e["type"]["name"]=="Shot":
                    p["shots"]+=1
                    p["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
                    p["goals"]+=((e.get("shot") or {}).get("outcome") or {}).get("name")=="Goal"
            first=es.index(touches[0]) if touches else None
            after=es[first:] if first is not None else es
            shots=[e for e in after if e["type"]["name"]=="Shot" and e["team"]["name"]==team]
            xg=sum((e.get("shot") or {}).get("statsbomb_xg") or 0.0 for e in shots)
            goals=sum(((e.get("shot") or {}).get("outcome") or {}).get("name")=="Goal" for e in shots)
            final_third=any(e["team"]["name"]==team and e["type"]["name"] in TOUCH
                            and e.get("location") and e["location"][0]>=80 for e in es)
            loc=touches[0]["location"] if touches else None
            zone=None
            if loc:
                zone=("Área chica (x>=114)" if loc[0]>=114 else
                      "Central (y 30-50)" if 30<=loc[1]<=50 else "Banda del área")
            row={"team":team,"touches":len(touches),"shots":len(shots),
                 "xg":xg,"goals":goals,"zone":zone,
                 "pattern":es[0]["play_pattern"]["name"],
                 "penalty":any(((e.get("shot") or {}).get("type") or {}).get("name")=="Penalty" for e in shots),
                 "sec_shot":(secs(shots[0])-secs(touches[0])) if touches and shots else None,
                 "group":("Toca el área" if touches else
                          "Último tercio sin área" if final_third else "No llega al tercio")}
            poss.append(row)
            t=tm[team]; t["touches"]+=len(touches); t["box_poss"]+=bool(touches)
            t["xg"]+=sum((e.get("shot") or {}).get("statsbomb_xg") or 0.0
                         for e in es if e["type"]["name"]=="Shot" and e["team"]["name"]==team)
            t["goals"]+=sum(((e.get("shot") or {}).get("outcome") or {}).get("name")=="Goal"
                            for e in es if e["type"]["name"]=="Shot" and e["team"]["name"]==team)
        team_match.extend(tm.values())
    total=len(poss); box=[r for r in poss if r["touches"]]
    groups=[{"group":g,**summ([r for r in poss if r["group"]==g],total)}
            for g in ("Toca el área","Último tercio sin área","No llega al tercio")]
    zones=[{"group":z,**summ([r for r in box if r["zone"]==z],len(box))}
           for z in ("Área chica (x>=114)","Central (y 30-50)","Banda del área")]
    patterns=[]
    for pat in sorted(set(r["pattern"] for r in box)):
        sel=[r for r in box if r["pattern"]==pat]
        if len(sel)>=20: patterns.append({"group":pat,**summ(sel,len(box))})
    patterns.sort(key=lambda x:-x["n"])
    touch_bands=[]
    for lo,hi,label in ((1,2,"1 evento"),(2,3,"2 eventos"),(3,5,"3-4 eventos"),(5,99,"5+ eventos")):
        sel=[r for r in box if lo<=r["touches"]<hi]
        if sel: touch_bands.append({"group":label,**summ(sel,len(box))})
    teams=[]
    for team,nm in team_matches.items():
        sel=[r for r in poss if r["team"]==team]; b=[r for r in sel if r["touches"]]
        teams.append({"team":team,"matches":nm,
          "touch_events_per_match":round(sum(r["touches"] for r in b)/nm,1),
          "box_poss_per_match":round(len(b)/nm,1),
          "box_poss_share":round(len(b)/len(sel),4) if sel else None,
          "xg_per_box_poss":round(statistics.mean(r["xg"] for r in b),3) if b else None,
          "goal_pct_box_poss":round(statistics.mean(r["goals"]>0 for r in b),4) if b else None,
          "shot_pct_box_poss":round(statistics.mean(r["shots"]>0 for r in b),4) if b else None})
    teams.sort(key=lambda x:-x["touch_events_per_match"])
    players=[{"player":k,"team":v["team"],"events":v["events"],"shots":v["shots"],
              "xg":round(v["xg"],2),"goals":v["goals"],
              "xg_per_event":round(v["xg"]/v["events"],3)}
             for k,v in player.items() if v["events"]>=15]
    players.sort(key=lambda x:-x["events"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución), Mundial 2022",
      "possessions":total,"box_possessions":len(box),
      "box_poss_share":round(len(box)/total,4),
      "touch_events":sum(touch_types.values()),"touch_types":dict(touch_types),
      "box_xg":round(sum(r["xg"] for r in box),2),
      "total_xg_after_first_touch_basis":round(sum(r["xg"] for r in poss),2),
      "corr_team_match_touches_xg":corr([(r["touches"],r["xg"]) for r in team_match]),
      "corr_team_match_boxposs_xg":corr([(r["box_poss"],r["xg"]) for r in team_match]),
      "corr_team_match_touches_goals":corr([(r["touches"],r["goals"]) for r in team_match]),
      "limit_label":"Proxy declarado: no hay conteo literal de contactos. «Toque» = evento con balón en el área (x>=102, 18<=y<=62: recepción/pase/tiro/conducción/regates/recuperación); recepción+conducción+pase pueden ser un mismo control. Titular = posesión que toca el área, una vez. xG/goles tras el primer toque en esa posesión. Periodo 5 excluido; un torneo.",
      "method":"Posesiones por grupo (toca área / tercio sin área / no llega), zona del primer toque, patrón, bandas de eventos, equipos, jugadores 15+ eventos y correlación equipo-partido."},
      "groups":groups,"zones":zones,"patterns":patterns,"touch_bands":touch_bands,
      "teams":teams,"players":players[:30]}
    dest=REPO/"docs/data/wc2022_box_touches.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("poss",total,"box",len(box),"events",sum(touch_types.values()),dict(touch_types))
    print(groups);print(zones);print(patterns);print(touch_bands)
    print(teams[:8]);print(teams[-5:]);print(players[:10])
    print("corr",out["meta"]["corr_team_match_touches_xg"],
          out["meta"]["corr_team_match_boxposs_xg"],out["meta"]["corr_team_match_touches_goals"])
    print("->",dest)
if __name__=="__main__": main()
