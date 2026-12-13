#!/usr/bin/env python3
"""
Pase hacia adelante por bandas de ángulo, denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: lateral dominante (180) fue |Δy|>|Δx| en ambas direcciones;
atrás (176) signo de Δx; progresivos (104) dx>=10 completos de juego abierto.
Aquí solo pases con Δx>0, ángulo = atan2(|Δy|, Δx) en bandas 0-15/15-30/30-45/
45-60/60-75/75-90 grados, con el resto Δx<=0 para reconciliar los 68,515
(reinicios incluidos). xT rejilla pieza 7; no completado = 0 (cota optimista).
Límites: ángulo con Δx diminuto es ruidoso (banda 75-90); selección; un torneo.
Uso: python3 football/src/wc2022_forward_pass_angle_bands_full_denominator.py
Salida: docs/data/wc2022_forward_pass_angle.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
RESTART={"Kick Off","Corner","Free Kick","Throw-in","Goal Kick"}
TOTAL=68515
BANDS=[(0,15),(15,30),(30,45),(45,60),(60,75),(75,90.0001)]
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    comp=[r for r in sel if r["completed"]]
    return {"n":n,"share":round(n/TOTAL,4),
      "complete_pct":round(len(comp)/n,4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "dx_mean":round(statistics.mean(r["dx"] for r in sel),1),
      "absdy_mean":round(statistics.mean(r["absdy"] for r in sel),1),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "angle_mean":round(statistics.mean(r["angle"] for r in sel),1) if sel[0]["angle"] is not None else None,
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
              "x":loc[0],"dx":dx,"absdy":abs(dy),
              "length":p.get("length") or (dx*dx+dy*dy)**.5,
              "angle":math.degrees(math.atan2(abs(dy),dx)) if dx>0 else None,
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0,
              "pressure":1 if e.get("under_pressure") else 0})
    assert len(rows)==TOTAL, len(rows)
    fwd=[r for r in rows if r["dx"]>0]; rest=[r for r in rows if r["dx"]<=0]
    def bands(specs,src):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_angle=bands([(f"Adelante {lo}–{int(hi) if hi<=90 else 90}°",
                     lambda r,lo=lo,hi=hi:lo<=r["angle"]<hi) for lo,hi in BANDS],fwd)
    reconciliation=[{"group":"Adelante (Δx>0)",**agg(fwd)},
                    {"group":"No adelante (Δx≤0)",**agg(rest)}]
    diag=[r for r in fwd if 30<=r["angle"]<60]
    straight=[r for r in fwd if r["angle"]<15]
    by_origin=bands([(f"Diagonal 30–60° · origen x {lo}–{hi}",
                      lambda r,lo=lo,hi=hi:lo<=r["x"]<hi)
                     for lo,hi in ((0,40),(40,70),(70,100),(100,121))],diag)
    by_context=bands([("Diagonal 30–60° · juego abierto",lambda r:not r["restart"]),
                      ("Diagonal 30–60° · reinicio",lambda r:bool(r["restart"])),
                      ("Diagonal 30–60° · bajo presión",lambda r:bool(r["pressure"])),
                      ("Diagonal 30–60° · sin presión",lambda r:not r["pressure"])],diag)
    by_context.append({"group":"Recto <15° · juego abierto",
                    **agg([r for r in straight if not r["restart"]])})
    def entities(key,min_n):
        groups=defaultdict(list); totals=Counter(); fwds=Counter()
        for r in rows: totals[r[key]]+=1
        for r in fwd: fwds[r[key]]+=1
        for r in diag: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if fwds[name]>=min_n:
                out.append({key:name,**agg(sel),"all_passes":totals[name],
                  "forward":fwds[name],
                  "diagonal_share_of_forward":round(len(sel)/fwds[name],4),
                  "straight_share_of_forward":round(
                    sum(1 for r in straight if r[key]==name)/fwds[name],4)})
        out.sort(key=lambda r:-r["diagonal_share_of_forward"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":len(rows),"forward":len(fwd),
      "non_forward":len(rest),"diagonal_30_60":len(diag),"straight_lt15":len(straight),
      "limit_label":"Denominador completo: 68,515 pases (reinicios incluidos; periodo 5 excluido). Ángulo solo si Δx>0: atan2(|Δy|,Δx); banda 75–90° tiene Δx diminuto y es ruidosa. Distinto de 180 (lateral en ambas direcciones), 176 (signo Δx) y 104 (dx≥10 completos). xT pieza 7; no completado suma 0. Selección; un torneo.",
      "method":"Bandas de ángulo 0–15/15–30/30–45/45–60/60–75/75–90 sobre pases Δx>0; reconciliación Δx≤0; diagonal 30–60 por origen/contexto; equipos y jugadores por cuota diagonal."},
      "reconciliation":reconciliation,"by_angle":by_angle,"by_origin":by_origin,
      "by_context":by_context,"teams":entities("team",500),"players":entities("player",200)}
    dest=REPO/"docs/data/wc2022_forward_pass_angle.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",len(rows),"forward",len(fwd),"diag",len(diag),"straight",len(straight))
    for k in ("reconciliation","by_angle","by_origin","by_context","teams","players"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
