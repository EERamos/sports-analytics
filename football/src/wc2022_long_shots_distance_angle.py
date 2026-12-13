#!/usr/bin/env python3
"""
Tiros lejanos por distancia x ángulo, denominador completo — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: calibración xG (44) agrupó por xG, colocación (92)
condicionó a tiros al arco proyectados, cabezazos (112) a cabeza y pie
débil (80) a pie. Ninguna usó distancia/ángulo con TODOS los tiros sin
penal (penales: pieza 36, fuera). Esta sí: denominador completo.
Método: distancia euclídea al centro del arco (120,40) en yardas
(coordenadas StatsBomb) y ángulo subtendido por los postes (120,36.3) y
(120,43.7) en grados. Bandas de distancia y de ángulo, cruce, fuera del
área (x<102 o y fuera de 18-62), lejos = 18+ yardas; por parte del
cuerpo y patrón dentro de lejos; equipos (cuota lejana, xG/tiro) y
jugadores con 8+ tiros lejanos. Resultado: xG/tiro, gol, al arco
(Goal/Saved/Saved to Post), gol menos xG por 100 tiros.
Límites: un torneo; distancia/ángulo ya están dentro del xG de
StatsBomb (esto descompone, no predice mejor); sin presión del defensor
salvo freeze frame; selección de quién se atreve desde lejos.
Uso: python3 football/src/wc2022_long_shots_distance_angle.py
Salida: docs/data/wc2022_long_shots.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def agg(sel,total=None):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share_pct":round(n/total,4) if total else None,
      "xg_per_shot":round(fmean(r["xg"] for r in sel),4),
      "goal_pct":round(fmean(r["goal"] for r in sel),4),
      "on_target_pct":round(fmean(r["on_target"] for r in sel),4),
      "goals_minus_xg_100":round(100*(sum(r["goal"] for r in sel)-sum(r["xg"] for r in sel))/n,2),
      "mean_dist":round(fmean(r["dist"] for r in sel),1),
      "mean_angle":round(fmean(r["angle"] for r in sel),1)}
def dist_band(d):
    return "Menos de 6 yd" if d<6 else "6–12 yd" if d<12 else "12–18 yd" if d<18 else "18–25 yd" if d<25 else "25+ yd"
def angle_band(a):
    return "Ángulo <10°" if a<10 else "Ángulo 10–20°" if a<20 else "Ángulo 20–35°" if a<35 else "Ángulo 35°+"
DB=["Menos de 6 yd","6–12 yd","12–18 yd","18–25 yd","25+ yd"]
AB=["Ángulo <10°","Ángulo 10–20°","Ángulo 20–35°","Ángulo 35°+"]
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; penalties=0; period5=0
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in ev:
            if e["type"]["name"]!="Shot": continue
            if e.get("period",5)>=5: period5+=1; continue
            s=e["shot"]
            if s["type"]["name"]=="Penalty": penalties+=1; continue
            x,y=e["location"]
            dist=math.hypot(120-x,40-y)
            v1=(120-x,36.3-y); v2=(120-x,43.7-y)
            cosang=(v1[0]*v2[0]+v1[1]*v2[1])/(math.hypot(*v1)*math.hypot(*v2))
            angle=math.degrees(math.acos(max(-1,min(1,cosang))))
            rows.append({"team":e["team"]["name"],"player":e["player"]["name"],
              "dist":dist,"angle":angle,"dband":dist_band(dist),"aband":angle_band(angle),
              "outside_box":1 if (x<102 or y<18 or y>62) else 0,
              "long":1 if dist>=18 else 0,
              "body":s.get("body_part",{}).get("name","?"),
              "pattern":e.get("play_pattern",{}).get("name","?"),
              "xg":s["statsbomb_xg"],
              "goal":1 if s["outcome"]["name"]=="Goal" else 0,
              "on_target":1 if s["outcome"]["name"] in ("Goal","Saved","Saved to Post") else 0})
    total=len(rows); long_rows=[r for r in rows if r["long"]]
    def groups(sel,key,order,min_n=1):
        mp=defaultdict(list)
        for r in sel: mp[r[key]].append(r)
        return [{"group":k,**agg(mp[k],total)} for k in order if len(mp.get(k,[]))>=min_n]
    cross=[]
    for d in DB:
        for a in AB:
            sel=[r for r in rows if r["dband"]==d and r["aband"]==a]
            if len(sel)>=20: cross.append({"group":f"{d} · {a}","dband":d,"aband":a,**agg(sel,total)})
    teams=[]; mp=defaultdict(list)
    for r in rows: mp[r["team"]].append(r)
    for t,sel in mp.items():
        lg=[r for r in sel if r["long"]]
        teams.append({"name":t,"shots":len(sel),"long_share_pct":round(len(lg)/len(sel),4),
          "xg_per_shot":round(fmean(r["xg"] for r in sel),4),
          "long_xg_per_shot":round(fmean(r["xg"] for r in lg),4) if lg else None,
          "long_goal_pct":round(fmean(r["goal"] for r in lg),4) if lg else None,
          "goal_pct":round(fmean(r["goal"] for r in sel),4)})
    teams.sort(key=lambda x:-x["long_share_pct"])
    players=[]; pp=defaultdict(list)
    for r in long_rows: pp[r["player"]].append(r)
    for p,sel in pp.items():
        if len(sel)>=8:
            players.append({"name":p,"team":Counter(r["team"] for r in sel).most_common(1)[0][0],
              "long_shots":len(sel),"xg_per_shot":round(fmean(r["xg"] for r in sel),4),
              "goals":sum(r["goal"] for r in sel),
              "goal_pct":round(fmean(r["goal"] for r in sel),4),
              "mean_dist":round(fmean(r["dist"] for r in sel),1)})
    players.sort(key=lambda x:(-x["goals"],-x["long_shots"]))
    out={"meta":{"source":"StatsBomb open data (no comercial, con atribución); periodo 5 y penales excluidos",
        "matches":len(matches),"shots":total,"penalties_excluded":penalties,
        "period5_shots":period5,"overall":agg(rows,total),
        "long_shots":len(long_rows),"long":agg(long_rows,total),
        "outside_box":agg([r for r in rows if r["outside_box"]],total),
        "limit_label":"Denominador completo sin penal (44 por xG, 92 al arco, 112 cabeza); distancia/ángulo ya dentro del xG; un torneo; selección de quién tira de lejos."},
      "by_distance":groups(rows,"dband",DB),
      "by_angle":groups(rows,"aband",AB),
      "distance_x_angle":cross,
      "long_by_body":groups(long_rows,"body",["Right Foot","Left Foot","Head","Other"],min_n=20),
      "long_by_pattern":groups(long_rows,"pattern",["Regular Play","From Counter","From Corner","From Free Kick","From Throw In","From Goal Kick","From Keeper","From Kick Off"],min_n=20),
      "teams":teams,"players":players}
    dest=REPO/"docs/data/wc2022_long_shots.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_distance","by_angle","distance_x_angle","long_by_body","long_by_pattern"):
        print(k,out[k])
    print("teams long-share top",teams[:5]); print("teams bottom",teams[-3:])
    print("players",players[:8])
if __name__=="__main__": main()
