#!/usr/bin/env python3
"""
Entradas al área por tipo de pase y zonas de cutback — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: pase clave (pieza 76) condicionó a que hubiera tiro
(1,430 tiros); toques en el área (100) midió recepción. Esta mide TODOS los
pases que terminan en el área (denominador completo): cuántos acaban en tiro
de la misma posesión, con qué xG, y qué tipo/zona convierte entrada en tiro.
Método: pases periodos 1-4 con end_location en el área (x>=102, 18<=y<=62).
Tipo jerárquico declarado: cutback (origen x>=108 y ancho |y-40|>=12, destino
central |y-40|<=12 y x menor: pase atrás desde línea de fondo), centro (pass.cross),
filtrado (through_ball), otro. Origen: fuera/dentro del área. Destino: área
chica (x>=114), punto penal (102-114 y |y-40|<=10), resto del área. Resultado:
tiro posterior en la misma posesión (primer tiro, xG y gol), completado
(sin outcome = completo en StatsBomb), fuera de juego. Por tipo, destino,
origen, altura y equipo (entradas/partido, xG por entrada).
Límites: un torneo; el tiro de la posesión puede venir tras rebotes/reciclaje
(no solo directo); cutback es geometría editorial, no etiqueta StatsBomb.
Uso: python3 football/src/wc2022_box_entries.py
Salida: docs/data/wc2022_box_entries.json · Solo biblioteca estándar.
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
      "xg_per_entry":round(sum(r["xg"] for r in sel)/n,4),
      "xg_per_shot":round(fmean(r["xg"] for r in shots),4) if shots else None,
      "goal_pct":round(fmean(r["goal"] for r in sel),4),
      "direct_shot_pct":round(fmean(r["direct"] for r in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; team_matches=Counter(); total_passes=0
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]]+=1
        team_matches[m["away_team"]["away_team_name"]]+=1
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        # primer tiro por posesión (periodos 1-4) con su índice
        poss_shot={}
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and e["shot"]["type"]["name"]!="Penalty":
                poss_shot.setdefault(e["possession"],[]).append((i,e))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            total_passes+=1
            p=e["pass"]; sx,sy=e["location"]; ex,ey=p["end_location"]
            if not (ex>=102 and 18<=ey<=62): continue
            if sx>=108 and abs(sy-40)>=12 and abs(ey-40)<=12 and ex<sx:
                typ="Cutback"
            elif p.get("cross"): typ="Centro"
            elif p.get("through_ball"): typ="Filtrado"
            else: typ="Otro pase"
            dest=("Área chica" if ex>=114 else
                  "Punto penal" if abs(ey-40)<=10 else "Resto del área")
            origin="Desde dentro" if (sx>=102 and 18<=sy<=62) else "Desde fuera"
            later=[s for j,s in poss_shot.get(e["possession"],[]) if j>i]
            shot=later[0] if later else None
            # directo: el tiro es el siguiente evento del equipo en la posesión
            direct=0
            if shot is not None:
                nxt=[x for x in ev[i+1:] if x["possession"]==e["possession"]
                     and x["type"]["name"] in ("Shot","Pass","Carry","Dribble")]
                direct=1 if nxt and nxt[0]["type"]["name"]=="Shot" else 0
            rows.append({"team":e["team"]["name"],"type":typ,"dest":dest,
              "origin":origin,"height":p.get("height",{}).get("name","?"),
              "completed":0 if p.get("outcome") else 1,
              "shot":1 if shot else 0,"direct":direct,
              "xg":shot["shot"]["statsbomb_xg"] if shot else 0.0,
              "goal":1 if shot and shot["shot"]["outcome"]["name"]=="Goal" else 0})
    def groups(key,order):
        mp=defaultdict(list)
        for r in rows: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k])} for k in order if mp.get(k)]
    teams=[]
    mp=defaultdict(list)
    for r in rows: mp[r["team"]].append(r)
    for t,sel in mp.items():
        teams.append({"name":t,"matches":team_matches[t],
          "per_match":round(len(sel)/team_matches[t],2),**agg(sel)})
    teams.sort(key=lambda x:-x["xg_per_entry"])
    out={"meta":{"source":"StatsBomb open data (no comercial, con atribución); periodo 5 excluido",
        "matches":len(matches),"total_passes":total_passes,"entries":len(rows),
        "overall":agg(rows),
        "limit_label":"Denominador completo de pases al área (pieza 76 condicionó a tiro); cutback = geometría editorial; tiro de la misma posesión, no solo directo; un torneo."},
      "by_type":groups("type",["Cutback","Filtrado","Centro","Otro pase"]),
      "by_dest":groups("dest",["Área chica","Punto penal","Resto del área"]),
      "by_origin":groups("origin",["Desde fuera","Desde dentro"]),
      "by_height":groups("height",["Ground Pass","Low Pass","High Pass"]),
      "teams":teams}
    dest=REPO/"docs/data/wc2022_box_entries.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_type","by_dest","by_origin","by_height"): print(k,out[k])
    print("teams top",teams[:5]); print("teams bottom",teams[-3:])
if __name__=="__main__": main()
