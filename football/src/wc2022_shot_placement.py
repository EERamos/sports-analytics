#!/usr/bin/env python3
"""
Colocación del tiro y dificultad de atajada (proxy) — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) y penales excluidos. Enlace: porteros/PSxG (pieza 13).

Verificación de campos: Shot trae end_location en los 1,430 tiros sin
penal, pero solo 966 con tercer elemento (z); 464 traen [x,y]. Por
resultado: Goal 152, Saved 331 y Saved to Post 3 traen z; Blocked y
Wayward no. OJO (como pieza 13): en Saved, end_location es el punto de
la atajada (x<120), NO el cruce de línea; usarlo crudo es fuga. Aquí se
proyecta la recta tiro->end_location hasta x=120 y se usa esa colocación
proyectada (y,z) solo en tiros al arco (486). La proyección supone
trayectoria recta: sin velocidad, efecto ni desvío. Marco editorial:
postes y=36.3/43.7, larguero z=2.44; proyectados fuera del marco se
cuentan, no se recortan en silencio.

Método (propio, declarado)
--------------------------
- Al arco (Goal/Saved/Saved to Post): bandas de distancia lateral al
  centro |y-40| y de altura z proyectadas; rejilla 3x3 (lateral x
  altura) con % gol crudo y encogido n/(n+30) hacia la media: ese %
  encogido es el «índice de dificultad» empírico, no un PSxG nuevo.
- Distancia a la esquina más cercana (proxy geométrico) por bandas.
- Colocación por banda de xG pre-tiro, parte del cuerpo y técnica;
  selecciones (10+ al arco) y jugadores (5+): |y-40| medio y cuota
  «esquina» (|y-40|>=2.5 o z>=1.5).
- Fuera (Off T/Post con z): margen del fallo al marco.
Límites: un torneo, 486 al arco; proyección recta; asociación.
Uso: python3 football/src/wc2022_shot_placement.py
Salida: docs/data/wc2022_placement.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
ON_TARGET={"Goal","Saved","Saved to Post"}
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    goals=sum(s["goal"] for s in sel)
    return {"n":n,"share":round(n/total,4),"goals":goals,
      "goal_pct":round(goals/n,4),"save_pct":round(1-goals/n,4),
      "xg_per_shot":round(statistics.mean(s["xg"] for s in sel),3),
      "abs_y_mean":round(statistics.mean(s["abs_y"] for s in sel),2),
      "z_mean":round(statistics.mean(s["pz"] for s in sel),2),
      "corner_share":round(statistics.mean(s["corner"] for s in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    ont=[]; misses=[]; outcomes=Counter(); end_len=Counter(); total=0
    for m in matches:
        events=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in events:
            if e.get("period",5)>=5 or e["type"]["name"]!="Shot": continue
            sh=e.get("shot") or {}
            if (sh.get("type") or {}).get("name")=="Penalty": continue
            total+=1
            outcome=(sh.get("outcome") or {}).get("name"); outcomes[outcome]+=1
            el=sh.get("end_location") or []
            end_len[len(el)]+=1
            if len(el)<3: continue
            lx,ly=e["location"]; ex,ey,ez=el
            t=(120.0-lx)/(ex-lx) if ex>lx else 1.0
            py=ly+t*(ey-ly); pz=max(0.0,t*ez)
            row={"player":e["player"]["name"],"team":e["team"]["name"],
              "outcome":outcome,"goal":outcome=="Goal",
              "xg":sh.get("statsbomb_xg") or 0.0,"py":py,"pz":pz,
              "abs_y":abs(py-40.0),
              "corner":abs(py-40.0)>=2.5 or pz>=1.5,
              "corner_dist":min(math.hypot(py-36.3,pz-2.44),math.hypot(py-43.7,pz-2.44),
                                 math.hypot(py-36.3,pz),math.hypot(py-43.7,pz)),
              "body":(sh.get("body_part") or {}).get("name") or "Sin dato",
              "technique":(sh.get("technique") or {}).get("name") or "Sin dato",
              "outside_frame":py<36.3 or py>43.7 or pz>2.44}
            if outcome in ON_TARGET: ont.append(row)
            elif outcome in ("Off T","Post"): misses.append(row)
    n=len(ont); league_goal=statistics.mean(s["goal"] for s in ont)
    def bands(key,defs):
        out=[]
        for lo,hi,label in defs:
            sel=[s for s in ont if lo<=s[key]<hi]
            if sel: out.append({"group":label,**summ(sel,n)})
        return out
    lateral=bands("abs_y",[(0,1,"Centro |y−40| <1"),(1,2,"|y−40| 1–2"),
                           (2,3,"|y−40| 2–3"),(3,99,"Pegado al poste |y−40| 3+")])
    height=bands("pz",[(0,.5,"Raso z <0.5"),(.5,1,"z 0.5–1"),(1,1.5,"z 1–1.5"),
                       (1.5,99,"Alto z 1.5+")])
    corner_bands=bands("corner_dist",[(0,1,"A <1 de la esquina"),(1,2,"1–2 de la esquina"),
                                      (2,3,"2–3 de la esquina"),(3,99,"3+ de la esquina")])
    grid=[]
    for llo,lhi,llab in ((0,1.22,"Centro"),(1.22,2.44,"Intermedio"),(2.44,99,"Lateral")):
        for zlo,zhi,zlab in ((0,.81,"bajo"),(.81,1.63,"medio"),(1.63,99,"alto")):
            sel=[s for s in ont if llo<=s["abs_y"]<lhi and zlo<=s["pz"]<zhi]
            if not sel: continue
            raw=statistics.mean(s["goal"] for s in sel); shrink=len(sel)/(len(sel)+30)
            grid.append({"group":f"{llab} · {zlab}","lateral":llab,"height":zlab,
              **summ(sel,n),"difficulty_index":round(league_goal+shrink*(raw-league_goal),4)})
    grid.sort(key=lambda x:-x["difficulty_index"])
    xg_bands=[]
    for lo,hi,label in ((0,.05,"xG <.05"),(.05,.15,"xG .05–.15"),(.15,.35,"xG .15–.35"),(.35,9,"xG .35+")):
        sel=[s for s in ont if lo<=s["xg"]<hi]
        if sel: xg_bands.append({"group":label,**summ(sel,n)})
    def cut(key,min_n):
        by=defaultdict(list)
        for s in ont: by[s[key]].append(s)
        out=[{"group":k,**summ(v,n)} for k,v in by.items() if len(v)>=min_n]
        return sorted(out,key=lambda x:-x["n"])
    def entities(key,min_n):
        by=defaultdict(list)
        for s in ont: by[s[key]].append(s)
        out=[]
        for k,v in by.items():
            if len(v)<min_n: continue
            out.append({key:k,**summ(v,n),
              "abs_y_shrunk":round((sum(s["abs_y"] for s in v)+20*statistics.mean(s["abs_y"] for s in ont))/(len(v)+20),2)})
        return sorted(out,key=lambda x:-x["corner_share"])
    miss_margins=[]
    for label,pred in (("Fuera por el lado",lambda s:abs(s["py"]-40)>3.7 and s["pz"]<=2.44),
                       ("Por encima del larguero",lambda s:s["pz"]>2.44),
                       ("Al poste/larguero (Post)",lambda s:s["outcome"]=="Post")):
        sel=[s for s in misses if pred(s)]
        if sel: miss_margins.append({"group":label,"n":len(sel),
          "abs_y_mean":round(statistics.mean(s["abs_y"] for s in sel),2),
          "z_mean":round(statistics.mean(s["pz"] for s in sel),2),
          "xg_per_shot":round(statistics.mean(s["xg"] for s in sel),3)})
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución), Mundial 2022",
      "shots_non_penalty":total,"on_target":n,"outcomes":dict(outcomes),
      "end_location_lengths":dict(end_len),"league_goal_pct_on_target":round(league_goal,4),
      "projected_outside_frame":sum(s["outside_frame"] for s in ont),
      "misses_with_z":len(misses),
      "limit_label":"Colocación proyectada en línea recta hasta x=120 (en Saved, end_location es el punto de la atajada, no el cruce). Índice de dificultad = % gol empírico de la celda encogido n/(n+30), no un PSxG nuevo (ver pieza 13). Periodo 5 y penales excluidos; un torneo, 486 al arco.",
      "method":"Bandas |y-40|/z proyectadas, rejilla 3x3 encogida, distancia a esquina, xG/cuerpo/técnica, selecciones 10+ y jugadores 5+ al arco."},
      "lateral":lateral,"height":height,"corner_bands":corner_bands,"grid":grid,
      "xg_bands":xg_bands,"by_body":cut("body",20),"by_technique":cut("technique",20),
      "teams":entities("team",10),"players":entities("player",5)[:30],
      "miss_margins":miss_margins}
    dest=REPO/"docs/data/wc2022_placement.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"ont",n,"outcomes",dict(outcomes),"end_len",dict(end_len),
          "outside",out["meta"]["projected_outside_frame"])
    print(lateral);print(height);print(corner_bands);print(grid);print(xg_bands)
    print(out["by_body"]);print(out["teams"][:5]);print(out["players"][:8]);print(miss_margins)
    print("->",dest)
if __name__=="__main__": main()
