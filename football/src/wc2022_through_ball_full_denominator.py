#!/usr/bin/env python3
"""
Pase filtrado con denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido.
Verificación/pivote: pase clave (76) condicionó al tiro asistido y su
denominador fueron solo los pases con bandera; entrada al área (148)
condicionó al destino en el área; progresivos (104) solo contó el
through ball COMPLETO en juego abierto (75). Esta pieza usa el
denominador completo: los 68,515 pases del torneo, de los que 254
llevan la bandera through_ball, y sigue el embudo intento -> resultado
(completo/incompleto/fuera/fuera de juego) -> tiro asistido/xG, por
intento y por completo. Comparación: pases no filtrados originados en
x>=80. Origen, longitud y destino; equipos y jugadores por intentos.
Límites: la bandera es juicio del codificador StatsBomb (no hay frame
defensivo en el pase: no se puede verificar que rompiera una línea);
un torneo; asociación.
Uso: python3 football/src/wc2022_through_ball_full_denominator.py
Salida: docs/data/wc2022_through_ball.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    comp=[r for r in sel if r["outcome"]=="Completo"]
    return {"n":n,
      "complete_pct":round(len(comp)/n,4),
      "incomplete_pct":round(statistics.mean(r["outcome"]=="Incompleto" for r in sel),4),
      "out_pct":round(statistics.mean(r["outcome"]=="Fuera" for r in sel),4),
      "offside_pct":round(statistics.mean(r["outcome"]=="Fuera de juego" for r in sel),4),
      "shot_pct":round(statistics.mean(r["shot"] for r in sel),4),
      "xg_per_100_attempts":round(100*sum(r["xg"] for r in sel)/n,2),
      "xg_per_100_completed":round(100*sum(r["xg"] for r in sel)/len(comp),2) if comp else None,
      "goals":sum(r["goal"] for r in sel),
      "dest_box_pct":round(statistics.mean(r["dest_box"] for r in sel),4),
      "len_mean":round(statistics.mean(r["length"] for r in sel),1),
      "origin_x_mean":round(statistics.mean(r["x"] for r in sel),1)}
OUT={"Incomplete":"Incompleto","Out":"Fuera","Pass Offside":"Fuera de juego",
     "Unknown":"Otro","Injury Clearance":"Otro"}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; other_final=[]; total_passes=0
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        shots={e["id"]:e for e in ev if e["type"]["name"]=="Shot" and e.get("period",5)<5}
        for e in ev:
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            total_passes+=1; p=e.get("pass") or {}
            loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            sid=p.get("assisted_shot_id"); sh=shots.get(sid) if sid else None
            shot=(sh.get("shot") or {}) if sh else {}
            r={"team":e["team"]["name"],"player":(e.get("player") or {}).get("name","?"),
              "x":loc[0],"length":p.get("length") or 0.0,
              "outcome":OUT.get((p.get("outcome") or {}).get("name"),"Completo"),
              "shot":1 if sh else 0,"xg":shot.get("statsbomb_xg") or 0.0,
              "goal":1 if (shot.get("outcome") or {}).get("name")=="Goal" else 0,
              "dest_box":1 if end[0]>=102 and 18<=end[1]<=62 else 0}
            if p.get("through_ball"): rows.append(r)
            elif loc[0]>=80: other_final.append(r)
    def bands(key,specs,src=rows):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in src if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_outcome=[]
    for o in ("Completo","Incompleto","Fuera","Fuera de juego","Otro"):
        sel=[r for r in rows if r["outcome"]==o]
        if sel: by_outcome.append({"group":o,"n":len(sel),
            "share":round(len(sel)/len(rows),4),
            "shot_pct":round(statistics.mean(r["shot"] for r in sel),4),
            "xg":round(sum(r["xg"] for r in sel),2),"goals":sum(r["goal"] for r in sel)})
    comparison=[{"group":"Pase filtrado (through ball)",**agg(rows)},
                {"group":"Otro pase originado en x≥80",**agg(other_final)}]
    def entities(key,min_n):
        groups=defaultdict(list)
        for r in rows: groups[r[key]].append(r)
        out=[{key:name,**agg(sel)} for name,sel in groups.items() if len(sel)>=min_n]
        out.sort(key=lambda r:-r["n"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":total_passes,"through_attempts":len(rows),
      "attempt_share":round(len(rows)/total_passes,4),
      "limit_label":"Denominador completo: todos los pases del torneo (periodo 5 excluido). La bandera through_ball es del codificador StatsBomb; sin frame defensivo en el pase no se verifica que rompiera una línea. xG solo del tiro asistido enlazado (assisted_shot_id). Un torneo; asociación.",
      "method":"Embudo intento→resultado→tiro/xG por intento y por completo; origen, longitud, comparación con pases no filtrados desde x≥80."},
      "comparison":comparison,"by_outcome":by_outcome,
      "by_origin":bands("x",[("Origen x <60",0,60),("Origen 60–80",60,80),
                             ("Origen 80–100",80,100),("Origen 100+",100,121)]),
      "by_length":bands("length",[("Corto (<12)",0,12),("Medio (12–22)",12,22),
                                  ("Largo (22+)",22,999)]),
      "teams":entities("team",8),"players":entities("player",5)}
    dest=REPO/"docs/data/wc2022_through_ball.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",total_passes,"through",len(rows))
    for k in ("comparison","by_outcome","by_origin","by_length","teams","players"):
        print(k,out[k][:10])
    print("->",dest)
if __name__=="__main__": main()
