#!/usr/bin/env python3
"""
Velocidad de pase proxy (longitud/duración) — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: longitud (188) fue distancia; construcción (pieza de
velocidad de posesión) fue duración de la posesión completa. Aquí velocidad
por pase = pass.length / duration del evento Pass (campo duration presente
en los pases; cobertura contada en meta). NO es velocidad medida del balón
con tracking: duration es la duración registrada del evento, así que es un
proxy y se rotula como tal. Bandas de velocidad, control dentro de longitud
10-20 m, altura del pase, presión/reinicio, equipos/jugadores.
Límites: proxy, selección, un torneo, asociación.
Uso: python3 football/src/wc2022_pass_speed_proxy_duration.py
Salida: docs/data/wc2022_pass_speed.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
RESTART={"Kick Off","Corner","Free Kick","Throw-in","Goal Kick"}; TOTAL=68515
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/TOTAL,4),
      "speed_mean":round(statistics.mean(r["speed"] for r in sel),2),
      "speed_med":round(statistics.median(r["speed"] for r in sel),2),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "duration_med":round(statistics.median(r["duration"] for r in sel),2),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "forward_pct":round(statistics.mean(1 if r["dx"]>0 else 0 for r in sel),4),
      "pressure_pct":round(statistics.mean(r["pressure"] for r in sel),4),
      "restart_pct":round(statistics.mean(r["restart"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        poss_shots=defaultdict(list)
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and (e.get("shot") or {}).get("type",{}).get("name")!="Penalty":
                poss_shots[e.get("possession")].append((i,(e.get("shot") or {}).get("statsbomb_xg") or 0.0))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            dx=end[0]-loc[0]; dy=end[1]-loc[1]
            length=p.get("length") or (dx*dx+dy*dy)**.5
            dur=e.get("duration")
            if dur is None or dur<=0:
                counts["sin_duration"]+=1; continue
            counts["con_duration"]+=1
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],"player":(e.get("player") or {}).get("name","?"),
              "x":loc[0],"dx":dx,"length":length,"duration":dur,"speed":length/dur,
              "height":(p.get("height") or {}).get("name","?"),
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0,
              "pressure":1 if e.get("under_pressure") else 0})
    assert counts["passes"]==TOTAL, counts
    def bands(specs,src):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    SPEED=[("<5 m/s",0,5),("5–8 m/s",5,8),("8–11 m/s",8,11),("11–15 m/s",11,15),("15+ m/s",15,10**9)]
    by_speed=bands([(lab,lambda r,lo=lo,hi=hi:lo<=r["speed"]<hi) for lab,lo,hi in SPEED],rows)
    mid=[r for r in rows if 10<=r["length"]<20]
    by_speed_mid=bands([(f"10–20 m · {lab}",lambda r,lo=lo,hi=hi:lo<=r["speed"]<hi) for lab,lo,hi in SPEED],mid)
    by_height=bands([(f"Altura {h}",lambda r,h=h:r["height"]==h)
                     for h in ("Ground Pass","Low Pass","High Pass")],rows)
    by_context=bands([("Juego abierto",lambda r:not r["restart"]),
                      ("Reinicio",lambda r:bool(r["restart"])),
                      ("Bajo presión",lambda r:bool(r["pressure"])),
                      ("Sin presión",lambda r:not r["pressure"]),
                      ("Adelante (dx>0)",lambda r:r["dx"]>0),
                      ("Atrás/lateral",lambda r:r["dx"]<=0)],rows)
    def entities(key,min_n):
        groups=defaultdict(list)
        for r in rows: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)>=min_n:
                out.append({key:name,**agg(sel),"all_passes":len(sel),
                  "fast_share":round(sum(1 for r in sel if r["speed"]>=11)/len(sel),4)})
        out.sort(key=lambda r:-r["speed_mean"]); return out
    speeds=sorted(r["speed"] for r in rows)
    def pct(q): return round(speeds[min(len(speeds)-1,int(q*len(speeds)))],2)
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "with_duration":counts["con_duration"],"without_duration":counts["sin_duration"],
      "mid_length_10_20":len(mid),
      "speed_p10":pct(.10),"speed_median":pct(.50),"speed_p90":pct(.90),
      "limit_label":"Proxy: velocidad = pass.length/duration del evento Pass (no tracking del balón); periodo 5 excluido. Distinto de 188 (longitud) y de la velocidad de construcción (posesión). xT pieza 7; no completado suma 0. Selección; un torneo.",
      "method":"Bandas de velocidad proxy; control dentro de longitud 10–20 m; altura/contexto; equipos y jugadores por velocidad media."},
      "by_speed":by_speed,"by_speed_mid_length":by_speed_mid,
      "by_height":by_height,"by_context":by_context,
      "teams":entities("team",500),"players":entities("player",200)}
    dest=REPO/"docs/data/wc2022_pass_speed.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"mid",len(mid),"p10/med/p90",out["meta"]["speed_p10"],out["meta"]["speed_median"],out["meta"]["speed_p90"])
    for k in ("by_speed","by_speed_mid_length","by_height","by_context","teams","players"): print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
