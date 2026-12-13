#!/usr/bin/env python3
"""
Pase por bandas de longitud, denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: diagonal larga (172) fue longitud+dirección diagonal;
switch (168) tercio a tercio; ángulo (184) dirección de los adelante. Aquí
TODOS los pases por longitud euclídea (pass.length) en bandas <5/5-10/10-15/
15-20/20-30/30+ m, reinicios incluidos, reconciliando 68,515. Largo 30+ por
contexto/origen; equipos/jugadores por cuota larga. xT rejilla pieza 7.
Límites: selección (el largo nace de presión/territorio); un torneo.
Uso: python3 football/src/wc2022_pass_length_bands_full_denominator.py
Salida: docs/data/wc2022_pass_length.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
RESTART={"Kick Off","Corner","Free Kick","Throw-in","Goal Kick"}; TOTAL=68515
BANDS=[(0,5),(5,10),(10,15),(15,20),(20,30),(30,10**9)]
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    comp=[r for r in sel if r["completed"]]
    return {"n":n,"share":round(n/TOTAL,4),"complete_pct":round(len(comp)/n,4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "dx_mean":round(statistics.mean(r["dx"] for r in sel),1),
      "forward_pct":round(statistics.mean(1 if r["dx"]>0 else 0 for r in sel),4),
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "restart_pct":round(statistics.mean(r["restart"] for r in sel),4),
      "pressure_pct":round(statistics.mean(r["pressure"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        poss_shots=defaultdict(list)
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and (e.get("shot") or {}).get("type",{}).get("name")!="Penalty":
                poss_shots[e.get("possession")].append((i,(e.get("shot") or {}).get("statsbomb_xg") or 0.0))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            dx=end[0]-loc[0]; dy=end[1]-loc[1]
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],"player":(e.get("player") or {}).get("name","?"),
              "x":loc[0],"dx":dx,"length":p.get("length") or (dx*dx+dy*dy)**.5,
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0,
              "pressure":1 if e.get("under_pressure") else 0})
    assert len(rows)==TOTAL, len(rows)
    def bands(specs,src):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_length=bands([(f"{lo}–{hi} m" if hi<100 else "30+ m",
                      lambda r,lo=lo,hi=hi:lo<=r["length"]<hi) for lo,hi in BANDS],rows)
    long=[r for r in rows if r["length"]>=30]; short=[r for r in rows if r["length"]<10]
    by_origin=bands([(f"Largo 30+ · origen x {lo}–{hi}",lambda r,lo=lo,hi=hi:lo<=r["x"]<hi)
                     for lo,hi in ((0,40),(40,70),(70,100),(100,121))],long)
    by_context=bands([("Largo 30+ · juego abierto",lambda r:not r["restart"]),
                      ("Largo 30+ · reinicio",lambda r:bool(r["restart"])),
                      ("Largo 30+ · bajo presión",lambda r:bool(r["pressure"])),
                      ("Largo 30+ · sin presión",lambda r:not r["pressure"]),
                      ("Corto <10 · juego abierto",lambda r:not r["restart"])],
                     long+[])  # last replaced below
    by_context[-1]={"group":"Corto <10 · juego abierto",
                    **agg([r for r in short if not r["restart"]])}
    def entities(key,min_n):
        groups=defaultdict(list); totals=Counter()
        for r in rows: totals[r[key]]+=1
        for r in long: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if totals[name]>=min_n:
                out.append({key:name,**agg(sel),"all_passes":totals[name],
                  "long_share":round(len(sel)/totals[name],4),
                  "short_share":round(sum(1 for r in short if r[key]==name)/totals[name],4),
                  "mean_length":round(statistics.mean(r["length"] for r in rows if r[key]==name),1)})
        out.sort(key=lambda r:-r["long_share"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":len(rows),"long_30":len(long),"short_lt10":len(short),
      "limit_label":"Denominador completo: 68,515 pases (reinicios incluidos; periodo 5 excluido), bandas de longitud <5/5–10/10–15/15–20/20–30/30+ m. Distinto de 172 (diagonal larga), 168 (switch) y 184 (ángulo). xT pieza 7; no completado suma 0. Selección; un torneo.",
      "method":"Bandas de longitud sobre todos los pases; largo 30+ por origen/contexto; equipos y jugadores por cuota larga."},
      "by_length":by_length,"by_origin":by_origin,"by_context":by_context,
      "teams":entities("team",500),"players":entities("player",200)}
    dest=REPO/"docs/data/wc2022_pass_length.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",len(rows),"long",len(long),"short",len(short))
    for k in ("by_length","by_origin","by_context","teams","players"): print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
