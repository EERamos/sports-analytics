#!/usr/bin/env python3
"""
Pases progresivos y distancia progresiva (proxy rompelíneas) — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
excluido.

Verificación de campos: Pass trae location y pass.end_location en
escala 120x80, pass.outcome (ausente = completo), pass.type (ausente
= juego abierto; Corner/Free Kick/Throw-in/Goal Kick/Kick Off/
Recovery/Interception aparte), pass.technique (Through Ball) y
recipient. NO hay posiciones de rivales en cada pase (freeze frame
solo en tiros), así que «romper una línea» no se observa: se usa un
proxy geométrico declarado.

Método (propio, declarado)
--------------------------
- Universo: pases completos de juego abierto (outcome ausente,
  type ausente), periodos 1-4.
- Progresivo: avanza dx = end_x - x >= 10 hacia la portería rival
  (umbral tipo FBref, sin su regla de «punto más lejano en 6 pases»).
- Distancia progresiva: suma de dx de los pases progresivos.
- Proxy rompelíneas: progresivo que además cruza una línea vertical
  x=40/60/80 (tercios/mitad) o entra al área (end x>=102, 18<=y<=62).
- Valor: tiro/gol/xG de la posesión tras el pase (incluido el resto
  de la posesión) según tipo de pase; bandas de dx y zona de inicio.
- Equipos y jugadores: volumen/distancia por partido (sin minutos:
  no se publica por 90), eficiencia xG tras pase progresivo.
Límites: proxy geométrico, no líneas rivales reales; dx ignora el
ángulo (un pase diagonal largo puede progresar poco); un torneo.
Uso: python3 football/src/wc2022_progressive_passes.py
Salida: docs/data/wc2022_progressive_passes.json · Solo biblioteca estándar.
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
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/total,4),
      "dx_mean":round(statistics.mean(r["dx"] for r in sel),2),
      "shot_pct":round(statistics.mean(r["shots"]>0 for r in sel),4),
      "goal_pct":round(statistics.mean(r["goals"]>0 for r in sel),4),
      "xg_after":round(statistics.mean(r["xg"] for r in sel),3)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; excluded=Counter(); team_matches=Counter()
    player=defaultdict(lambda:{"team":"","matches":set(),"passes":0,"prog":0,
        "prog_dist":0.0,"line_break":0,"box_entry":0,"through":0,"xg_after_prog":0.0})
    team_match=[]
    for m in matches:
        home,away=m["home_team"]["home_team_name"],m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        by_poss=defaultdict(list)
        for e in ev: by_poss[(e.get("possession"),e["possession_team"]["name"])].append(e)
        # xG/tiros/goles restantes de la posesión desde cada índice
        tm={t:{"team":t,"prog":0,"prog_dist":0.0,"xg":0.0,"goals":0} for t in (home,away)}
        for (pid,team),es in by_poss.items():
            for i,e in enumerate(es):
                if e["type"]["name"]=="Shot" and e["team"]["name"]==team:
                    tm[team]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
                    tm[team]["goals"]+=((e.get("shot") or {}).get("outcome") or {}).get("name")=="Goal"
                if e["type"]["name"]!="Pass" or e["team"]["name"]!=team: continue
                p=e.get("pass") or {}
                if p.get("outcome"): excluded["incompleto"]+=1; continue
                if p.get("type"): excluded["tipo_"+p["type"]["name"]]+=1; continue
                loc,end=e.get("location"),p.get("end_location")
                if not loc or not end: excluded["sin_ubicacion"]+=1; continue
                after=[s for s in es[i:] if s["type"]["name"]=="Shot" and s["team"]["name"]==team]
                dx=end[0]-loc[0]
                crosses=any(loc[0]<line<=end[0] for line in (40,60,80))
                box=end[0]>=102 and 18<=end[1]<=62
                prog=dx>=10
                row={"team":team,"player":e["player"]["name"],"dx":dx,
                     "start_x":loc[0],"prog":prog,"crosses":crosses,"box":box,
                     "line_break":prog and (crosses or box),
                     "through":((p.get("technique") or {}).get("name")=="Through Ball"),
                     "shots":len(after),
                     "xg":sum((s.get("shot") or {}).get("statsbomb_xg") or 0.0 for s in after),
                     "goals":sum(((s.get("shot") or {}).get("outcome") or {}).get("name")=="Goal" for s in after)}
                rows.append(row)
                pl=player[row["player"]]; pl["team"]=team
                pl["matches"].add(m["match_id"]); pl["passes"]+=1
                pl["through"]+=row["through"]
                if prog:
                    pl["prog"]+=1; pl["prog_dist"]+=dx; pl["xg_after_prog"]+=row["xg"]
                    pl["line_break"]+=row["line_break"]; pl["box_entry"]+=box
                    tm[team]["prog"]+=1; tm[team]["prog_dist"]+=dx
        team_match.extend(tm.values())
    total=len(rows); prog=[r for r in rows if r["prog"]]
    groups=[]
    for label,sel in (("Progresivo (dx>=10)",prog),
                      ("Rompe línea proxy (cruza 40/60/80 o entra al área)",
                       [r for r in prog if r["line_break"]]),
                      ("Progresivo sin cruzar línea",
                       [r for r in prog if not r["line_break"]]),
                      ("Entra al área (progresivo)",[r for r in prog if r["box"]]),
                      ("Through ball completo",[r for r in rows if r["through"]]),
                      ("Avance corto (0<=dx<10)",[r for r in rows if 0<=r["dx"]<10]),
                      ("Hacia atrás (dx<0)",[r for r in rows if r["dx"]<0])):
        groups.append({"group":label,**summ(sel,total)})
    bands=[]
    for lo,hi,label in ((10,15,"dx 10-15"),(15,20,"dx 15-20"),(20,30,"dx 20-30"),(30,999,"dx 30+")):
        sel=[r for r in prog if lo<=r["dx"]<hi]
        if sel: bands.append({"group":label,**summ(sel,len(prog))})
    zones=[]
    for lo,hi,label in ((0,40,"Inicio tercio propio (x<40)"),(40,60,"Inicio x 40-60"),
                        (60,80,"Inicio x 60-80"),(80,121,"Inicio último tercio (x>=80)")):
        sel=[r for r in prog if lo<=r["start_x"]<hi]
        if sel: zones.append({"group":label,**summ(sel,len(prog))})
    teams=[]
    for team,nm in team_matches.items():
        sel=[r for r in rows if r["team"]==team]; pr=[r for r in sel if r["prog"]]
        teams.append({"team":team,"matches":nm,"passes_per_match":round(len(sel)/nm,1),
          "prog_per_match":round(len(pr)/nm,1),
          "prog_share":round(len(pr)/len(sel),4) if sel else None,
          "prog_dist_per_match":round(sum(r["dx"] for r in pr)/nm,1),
          "line_break_per_match":round(sum(r["line_break"] for r in pr)/nm,1),
          "xg_after_prog":round(statistics.mean(r["xg"] for r in pr),3) if pr else None,
          "goal_pct_after_prog":round(statistics.mean(r["goals"]>0 for r in pr),4) if pr else None})
    teams.sort(key=lambda x:-x["prog_dist_per_match"])
    players=[]
    for name,v in player.items():
        if v["prog"]<15: continue
        nm=len(v["matches"])
        players.append({"player":name,"team":v["team"],"matches":nm,
          "passes":v["passes"],"prog":v["prog"],
          "prog_share":round(v["prog"]/v["passes"],4),
          "prog_dist":round(v["prog_dist"],1),
          "prog_dist_per_match":round(v["prog_dist"]/nm,1),
          "prog_per_match":round(v["prog"]/nm,2),
          "line_break":v["line_break"],"box_entry":v["box_entry"],
          "through":v["through"],
          "xg_after_prog":round(v["xg_after_prog"]/v["prog"],3)})
    players.sort(key=lambda x:-x["prog_dist"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución), Mundial 2022",
      "passes":total,"progressive":len(prog),
      "progressive_share":round(len(prog)/total,4),
      "prog_distance_total":round(sum(r["dx"] for r in prog),1),
      "line_break_proxy":sum(r["line_break"] for r in prog),
      "box_entries_prog":sum(r["box"] for r in prog),
      "through_balls":sum(r["through"] for r in rows),
      "excluded":dict(excluded),
      "corr_team_match_progdist_xg":corr([(r["prog_dist"],r["xg"]) for r in team_match]),
      "corr_team_match_prog_xg":corr([(r["prog"],r["xg"]) for r in team_match]),
      "corr_team_match_progdist_goals":corr([(r["prog_dist"],r["goals"]) for r in team_match]),
      "limit_label":"Proxy geométrico declarado: no hay posiciones rivales por pase, así que «rompe línea» = progresivo (dx>=10) que cruza x=40/60/80 o entra al área, no una línea defensiva observada. Solo pases completos de juego abierto; dx ignora el ángulo y las conducciones no cuentan. xG tras el pase es de la posesión completa (asociación, no valor causal del pase). Sin minutos: por partido, no por 90. Periodo 5 excluido; un torneo.",
      "method":"Pases completos de juego abierto; progresivo dx>=10; distancia progresiva suma de dx; proxy rompelíneas por cruce de verticales/área; valor por xG/tiro/gol posterior en la posesión; equipos y jugadores 15+ progresivos."},
      "groups":groups,"bands":bands,"zones":zones,"teams":teams,
      "players":players[:30]}
    dest=REPO/"docs/data/wc2022_progressive_passes.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",total,"prog",len(prog),dict(excluded))
    print(groups);print(bands);print(zones)
    print(teams[:8]);print(teams[-5:]);print(players[:12])
    print("corr",out["meta"]["corr_team_match_progdist_xg"],
          out["meta"]["corr_team_match_prog_xg"],out["meta"]["corr_team_match_progdist_goals"])
    print("->",dest)
if __name__=="__main__": main()
