#!/usr/bin/env python3
"""
Pase hacia atrás, denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: pases progresivos (104) solo pases COMPLETOS de juego
abierto y el hacia atrás (dx<0) fue una fila de contraste; diagonal (172)
mezcló dirección solo dentro de diagonales. Aquí denominador completo:
los 68,515 pases (reinicios incluidos), hacia atrás = Δx<0 (end x < x),
bandas de retroceso, origen x, reinicio vs abierto, presión (under_pressure).
xT rejilla pieza 7; no completado = 0 (cota optimista declarada); tiro/xG
posterior en la misma posesión.
Límites: selección (se retrocede bajo presión/sin salida); un torneo.
Uso: python3 football/src/wc2022_backward_pass_full_denominator.py
Salida: docs/data/wc2022_backward_pass_full.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
RESTART={"Kick Off","Corner","Free Kick","Throw-in","Goal Kick"}
TOTAL=68515
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    comp=[r for r in sel if r["completed"]]
    return {"n":n,"share":round(n/TOTAL,4),
      "complete_pct":round(len(comp)/n,4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "xt_per_completed":round(sum(r["xt"] for r in sel)/len(comp),4) if comp else None,
      "dx_mean":round(statistics.mean(r["dx"] for r in sel),1),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "restart_pct":round(statistics.mean(r["restart"] for r in sel),4),
      "pressure_pct":round(statistics.mean(r["pressure"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; team_matches=Counter()
    for m in matches:
        team_matches[m["home_team"]["home_team_name"]]+=1
        team_matches[m["away_team"]["away_team_name"]]+=1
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
            dx=end[0]-loc[0]
            length=p.get("length") or (dx*dx+(end[1]-loc[1])**2)**.5
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],"player":(e.get("player") or {}).get("name","?"),
              "x":loc[0],"dx":dx,"length":length,"completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0,
              "pressure":1 if e.get("under_pressure") else 0,
              "back":dx<0})
    assert len(rows)==TOTAL, len(rows)
    back=[r for r in rows if r["back"]]
    def bands(specs,src):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    comparison=bands([("Hacia atrás (Δx<0)",lambda r:r["dx"]<0),
                      ("Lateral (0≤Δx<5)",lambda r:0<=r["dx"]<5),
                      ("Adelante (Δx≥5)",lambda r:r["dx"]>=5)],rows)
    by_depth=bands([("Retroceso leve (−5<Δx<0)",lambda r:-5<r["dx"]<0),
                    ("Retroceso −5 a −10",lambda r:-10<r["dx"]<=-5),
                    ("Retroceso −10 a −20",lambda r:-20<r["dx"]<=-10),
                    ("Retroceso fuerte (Δx≤−20)",lambda r:r["dx"]<=-20)],back)
    by_origin=bands([(f"Origen x {lo}–{hi}",lambda r,lo=lo,hi=hi:lo<=r["x"]<hi)
                     for lo,hi in ((0,40),(40,70),(70,100),(100,121))],back)
    by_context=bands([("Juego abierto",lambda r:not r["restart"]),
                      ("Reinicio",lambda r:bool(r["restart"])),
                      ("Bajo presión",lambda r:bool(r["pressure"])),
                      ("Sin presión",lambda r:not r["pressure"])],back)
    def entities(key,min_n,src=back):
        groups=defaultdict(list); totals=Counter()
        for r in rows: totals[r[key]]+=1
        for r in src: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)>=min_n:
                row={key:name,**agg(sel),"back_share_of_all":round(len(sel)/totals[name],4),
                     "all_passes":totals[name]}
                if key=="team":
                    row["matches"]=team_matches[name]
                    row["back_per_match"]=round(len(sel)/team_matches[name],1)
                out.append(row)
        out.sort(key=lambda r:-r["back_share_of_all"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":len(rows),"backward":len(back),
      "limit_label":"Denominador completo: los 68,515 pases (reinicios incluidos; periodo 5 excluido). Hacia atrás = Δx<0. La pieza 104 solo miró completos de juego abierto. xT rejilla pieza 7; no completado suma 0 (cota optimista). Selección: se retrocede bajo presión o sin salida; un torneo; asociación.",
      "method":"Categorías exhaustivas por Δx; bandas de retroceso, origen x, reinicio/presión, equipos y jugadores por cuota hacia atrás."},
      "comparison":comparison,"by_depth":by_depth,"by_origin":by_origin,
      "by_context":by_context,"teams":entities("team",100),"players":entities("player",150)}
    dest=REPO/"docs/data/wc2022_backward_pass_full.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",len(rows),"backward",len(back))
    for k in ("comparison","by_depth","by_origin","by_context","teams","players"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
