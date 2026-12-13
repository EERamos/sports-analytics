#!/usr/bin/env python3
"""
Centros por altura x zona de destino, denominador completo — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: cabezazos (pieza 112) condicionó a 252 tiros de cabeza
y entradas al área (148) a todo pase con destino en el área. Esta usa TODOS
los pases con pass.cross=true (periodos 1-4), acaben donde acaben: altura
(Ground/Low/High) x zona de destino, origen y patrón de juego. Técnica
inswinging/outswinging casi no existe (technique en 4/1,486): no se afirma.
Método: destino editorial: área chica x>=114, punto penal 102<=x<114 y
|y-40|<=10, resto del área x>=102 18<=y<=62, fuera del área en otro caso;
canal primer palo/central/segundo palo según lado de origen (tercios de y).
Resultado: completado (sin outcome), tiro posterior en la misma posesión
(primer tiro sin penal, xG, gol, de cabeza), shot_assist/goal_assist.
Por altura, destino, altura x destino, canal, origen (x>=102 línea de fondo
contra x<102), play_pattern y equipo (centros/partido, xG/centro).
Límites: un torneo; pass.cross incluye centros desde banda/falta/córner
(play_pattern lo separa); el tiro de la posesión puede venir tras reciclaje;
zonas editoriales; altura es categoría gruesa del codificador.
Uso: python3 football/src/wc2022_cross_height_zone.py
Salida: docs/data/wc2022_cross_height_zone.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    shots=[r for r in sel if r["shot"]]
    return {"n":n,"completed_pct":round(fmean(r["completed"] for r in sel),4),
      "shot_pct":round(len(shots)/n,4),
      "headed_shot_pct":round(fmean(r["headed"] for r in sel),4),
      "xg_per_cross":round(sum(r["xg"] for r in sel)/n,4),
      "xg_per_shot":round(fmean(r["xg"] for r in shots),4) if shots else None,
      "goal_pct":round(fmean(r["goal"] for r in sel),4),
      "shot_assist_pct":round(fmean(r["shot_assist"] for r in sel),4)}
HEIGHT_ES={"Ground Pass":"Raso","Low Pass":"Bajo","High Pass":"Alto"}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; team_matches=Counter(); total_passes=0; technique=0
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]]+=1
        team_matches[m["away_team"]["away_team_name"]]+=1
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        poss_shot={}
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and e["shot"]["type"]["name"]!="Penalty":
                poss_shot.setdefault(e["possession"],[]).append((i,e))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            total_passes+=1
            p=e["pass"]
            if not p.get("cross"): continue
            if p.get("technique"): technique+=1
            sx,sy=e["location"]; ex,ey=p["end_location"]
            if ex>=114 and 18<=ey<=62: dest="Área chica"
            elif ex>=102 and 18<=ey<=62 and abs(ey-40)<=10: dest="Punto penal"
            elif ex>=102 and 18<=ey<=62: dest="Resto del área"
            else: dest="Fuera del área"
            # canal relativo al lado de origen: tercios del ancho del área
            side=1 if sy>=40 else -1
            rel=side*(ey-40)
            canal="Segundo palo" if rel>7.3 else "Primer palo" if rel<-7.3 else "Central"
            later=[s for j,s in poss_shot.get(e["possession"],[]) if j>i]
            shot=later[0] if later else None
            rows.append({"team":e["team"]["name"],
              "height":HEIGHT_ES.get(p.get("height",{}).get("name"),"?"),
              "dest":dest,"canal":canal,
              "origin":"Desde línea de fondo (x≥102)" if sx>=102 else
                       "Desde tres cuartos (90–102)" if sx>=90 else "Desde lejos (x<90)",
              "pattern":e.get("play_pattern",{}).get("name","?"),
              "completed":0 if p.get("outcome") else 1,
              "shot":1 if shot else 0,
              "headed":1 if shot and shot["shot"].get("body_part",{}).get("name")=="Head" else 0,
              "xg":shot["shot"]["statsbomb_xg"] if shot else 0.0,
              "goal":1 if shot and shot["shot"]["outcome"]["name"]=="Goal" else 0,
              "shot_assist":1 if p.get("shot_assist") else 0})
    def groups(key,order,min_n=1):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if len(mp.get(k,[]))>=min_n]
    cross_h_d=[]
    for h in ("Raso","Bajo","Alto"):
        for d in ("Área chica","Punto penal","Resto del área","Fuera del área"):
            sel=[r for r in rows if r["height"]==h and r["dest"]==d]
            if len(sel)>=20: cross_h_d.append({"group":f"{h} · {d}","height":h,"dest":d,**agg(sel)})
    teams=[]
    mp=defaultdict(list)
    for r in rows: mp[r["team"]].append(r)
    for t,sel in mp.items():
        teams.append({"name":t,"matches":team_matches[t],
          "per_match":round(len(sel)/team_matches[t],2),**agg(sel)})
    teams.sort(key=lambda x:-x["xg_per_cross"])
    out={"meta":{"source":"StatsBomb open data (no comercial, con atribución); periodo 5 excluido",
        "matches":len(matches),"total_passes":total_passes,"crosses":len(rows),
        "technique_present":technique,"overall":agg(rows),
        "limit_label":"Denominador completo pass.cross (112 condicionó a cabezazo, 148 a destino en el área); technique en 4/1,486, sin inswinging; zonas editoriales; un torneo."},
      "by_height":groups("height",["Raso","Bajo","Alto"]),
      "by_dest":groups("dest",["Área chica","Punto penal","Resto del área","Fuera del área"]),
      "height_x_dest":cross_h_d,
      "by_canal":groups("canal",["Primer palo","Central","Segundo palo"]),
      "by_origin":groups("origin",["Desde lejos (x<90)","Desde tres cuartos (90–102)","Desde línea de fondo (x≥102)"]),
      "by_pattern":groups("pattern",["Regular Play","From Counter","From Corner","From Free Kick","From Throw In","From Goal Kick","From Keeper","From Kick Off"],min_n=20),
      "teams":teams}
    dest=REPO/"docs/data/wc2022_cross_height_zone.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_height","by_dest","height_x_dest","by_canal","by_origin","by_pattern"):
        print(k,out[k])
    print("teams top",teams[:5]); print("teams bottom",teams[-3:])
if __name__=="__main__": main()
