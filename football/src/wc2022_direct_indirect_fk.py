#!/usr/bin/env python3
"""
Tiro libre directo contra indirecto a nivel tiro — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: shot.type Free Kick (46 directos), play_pattern From Free Kick
con shot.type Open Play (239 indirectos) y freeze_frame en 1,431/1,453 tiros
verificados. Balón parado por ventana de 15 s ya en pieza de córners/tiros
libres: esta mide el tiro mismo (distancia, ángulo, barrera proxy, fase).
Método: directo = shot.type Free Kick; indirecto = Open Play con
play_pattern From Free Kick; contraste córner (From Corner). Distancia al
centro de portería (120,40) y ángulo de tiro en unidades StatsBomb.
Barrera proxy: rivales (sin portero) en freeze_frame dentro de un corredor
de 2 unidades del segmento tiro-centro de portería y entre ambos; también
rival más cercano. Segunda fase proxy: tiro que no es el primero de su
posesión (possession) o sigue a otro tiro de la misma posesión.
Cortes: tipo, distancia, barrera (solo directo), cuerpo, fase, equipo.
Límites: 46 directos es muestra chica (un gol mueve 2.2 pp); la barrera es
proxy geométrico, no la barrera oficial (freeze frame puede incluir
jugadores en el área); play_pattern es origen de la posesión, no garantiza
que el centro fuera el último pase; descripción, no causalidad.
Uso: python3 football/src/wc2022_direct_indirect_fk.py
Salida: docs/data/wc2022_direct_indirect_fk.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
GOAL=(120.0,40.0)
def seg_dist(p,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]; wx,wy=p[0]-a[0],p[1]-a[1]
    t=max(0.0,min(1.0,(wx*vx+wy*vy)/(vx*vx+vy*vy))) if vx or vy else 0.0
    return math.hypot(p[0]-(a[0]+t*vx),p[1]-(a[1]+t*vy)),t
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"goals":sum(r["goal"] for r in sel),
      "conv":round(statistics.mean(r["goal"] for r in sel),4),
      "xg":round(sum(r["xg"] for r in sel),2),
      "xg_per":round(statistics.mean(r["xg"] for r in sel),4),
      "goals_minus_xg":round(sum(r["goal"]-r["xg"] for r in sel),2),
      "on_target_pct":round(statistics.mean(r["on_target"] for r in sel),4),
      "blocked_pct":round(statistics.mean(r["blocked"] for r in sel),4),
      "head_pct":round(statistics.mean(r["head"] for r in sel),4),
      "dist_mean":round(statistics.mean(r["dist"] for r in sel),1),
      "dist_median":round(statistics.median(r["dist"] for r in sel),1),
      "angle_mean":round(statistics.mean(r["angle"] for r in sel),3),
      "wall_mean":round(statistics.mean(r["wall"] for r in sel
                        if r["wall"] is not None),2)
        if any(r["wall"] is not None for r in sel) else None,
      "nearest_opp_mean":round(statistics.mean(r["nearest_opp"] for r in sel
                        if r["nearest_opp"] is not None),1)
        if any(r["nearest_opp"] is not None for r in sel) else None,
      "second_phase_pct":round(statistics.mean(r["second_phase"] for r in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; fk_passes=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]; ev.sort(key=lambda e:e["index"])
        poss_shots=Counter()
        for e in ev:
            if e["type"]["name"]=="Pass" and e.get("pass",{}).get("type",{}).get("name")=="Free Kick":
                fk_passes["total"]+=1
                if e["location"][0]>=60: fk_passes["x60"]+=1
                if e["location"][0]>=80: fk_passes["x80"]+=1
            if e["type"]["name"]!="Shot": continue
            st=e["shot"]["type"]["name"]; pp=e.get("play_pattern",{}).get("name")
            kind=("Directo" if st=="Free Kick" else
                  "Indirecto" if st=="Open Play" and pp=="From Free Kick" else
                  "Córner (contraste)" if st=="Open Play" and pp=="From Corner" else None)
            poss=e.get("possession"); order=poss_shots[poss]; poss_shots[poss]+=1
            if kind is None: continue
            x,y=e["location"]; dist=math.hypot(GOAL[0]-x,GOAL[1]-y)
            a1=math.atan2(36.34-y,120-x); a2=math.atan2(43.66-y,120-x)
            wall=None; nearest=None
            ff=e["shot"].get("freeze_frame")
            if ff:
                opps=[p for p in ff if not p["teammate"]
                      and p["position"]["name"]!="Goalkeeper"]
                wall=sum(1 for p in opps
                         if seg_dist(p["location"],(x,y),GOAL)[0]<=2.0
                         and 0.05<seg_dist(p["location"],(x,y),GOAL)[1]<0.98)
                if opps: nearest=min(math.hypot(p["location"][0]-x,
                                                p["location"][1]-y) for p in opps)
            out=e["shot"]["outcome"]["name"]
            rows.append({"match_id":m["match_id"],"team":e["team"]["name"],
              "player":e["player"]["name"],"kind":kind,"minute":e["minute"],
              "xg":e["shot"]["statsbomb_xg"],"goal":1 if out=="Goal" else 0,
              "outcome":out,"on_target":1 if out in ("Goal","Saved","Saved to Post") else 0,
              "blocked":1 if out=="Blocked" else 0,
              "head":1 if e["shot"].get("body_part",{}).get("name")=="Head" else 0,
              "body_part":e["shot"].get("body_part",{}).get("name"),
              "dist":round(dist,1),"angle":round(abs(a2-a1),3),
              "wall":wall,"nearest_opp":round(nearest,1) if nearest is not None else None,
              "shot_order_possession":order+1,"second_phase":1 if order>=1 else 0,
              "location":[x,y]})
    by_kind=[{"group":k,**agg([r for r in rows if r["kind"]==k])}
             for k in ("Directo","Indirecto","Córner (contraste)")]
    fk=[r for r in rows if r["kind"] in ("Directo","Indirecto")]
    by_dist=[]
    for kind in ("Directo","Indirecto"):
        for label,lo,hi in (("<20",0,20),("20–25",20,25),("25–30",25,30),("30+",30,999)):
            sel=[r for r in rows if r["kind"]==kind and lo<=r["dist"]<hi]
            if sel: by_dist.append({"group":f"{kind} · dist. {label}",**agg(sel)})
    by_wall=[]
    for label,lo,hi in (("Barrera proxy 0–2",0,3),("Barrera proxy 3",3,4),
                        ("Barrera proxy 4",4,5),("Barrera proxy 5+",5,99)):
        sel=[r for r in rows if r["kind"]=="Directo" and r["wall"] is not None
             and lo<=r["wall"]<hi]
        if sel: by_wall.append({"group":label,**agg(sel)})
    by_phase=[]
    for kind in ("Directo","Indirecto","Córner (contraste)"):
        for label,sp in (("1er tiro de la posesión",0),("2ª fase (2º+ tiro)",1)):
            sel=[r for r in rows if r["kind"]==kind and r["second_phase"]==sp]
            if sel: by_phase.append({"group":f"{kind} · {label}",**agg(sel)})
    by_body=[]
    for kind in ("Directo","Indirecto"):
        for label,head in (("Pie",0),("Cabeza",1)):
            sel=[r for r in rows if r["kind"]==kind and r["head"]==head]
            if sel: by_body.append({"group":f"{kind} · {label}",**agg(sel)})
    team_map=defaultdict(list)
    for r in fk: team_map[r["team"]].append(r)
    teams=[{"team":t,**agg(sel),
            "direct_n":sum(r["kind"]=="Directo" for r in sel),
            "indirect_n":sum(r["kind"]=="Indirecto" for r in sel)}
           for t,sel in team_map.items()]
    teams.sort(key=lambda r:-r["xg"])
    direct=sorted((r for r in rows if r["kind"]=="Directo"),
                  key=lambda r:-r["xg"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"fk_shots":len(fk),"overall_fk":agg(fk),
      "fk_passes":dict(fk_passes),
      "direct_goals":[r for r in direct if r["goal"]],
      "limit_label":"46 tiros directos: un gol mueve la conversión 2.2 pp. Barrera proxy geométrica desde freeze_frame (corredor de 2 unidades al centro de portería, sin portero), no la barrera oficial. Indirecto = play_pattern From Free Kick (origen de la posesión). Segunda fase proxy = 2º+ tiro de la misma posesión. Un torneo; descripción, no causalidad.",
      "method":"Tiros periodos 1-4: directo shot.type Free Kick, indirecto Open Play From Free Kick, contraste From Corner. xG/conversión, distancia/ángulo a portería, barrera proxy y rival cercano desde freeze_frame, cuerpo, fase por orden de tiro en la posesión, equipo."},
      "by_kind":by_kind,"by_dist":by_dist,"by_wall":by_wall,
      "by_phase":by_phase,"by_body":by_body,"teams":teams,
      "direct_shots":direct}
    dest=REPO/"docs/data/wc2022_direct_indirect_fk.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(fk),dict(fk_passes),agg(fk))
    print(by_kind); print(by_dist); print(by_wall); print(by_phase); print(by_body)
    print(teams[:6]); print(out["meta"]["direct_goals"]); print("->",dest)
if __name__=="__main__": main()
