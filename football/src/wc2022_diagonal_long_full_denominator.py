#!/usr/bin/env python3
"""
Diagonal larga, denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) excluido. Reusa la rejilla xT de la pieza 7 (16x12).
Verificación/pivote: cambio de orientación (60) definió diagonal larga
como longitud>=35 y |Δy| 20-29 SOLO en juego abierto (excluyó
reinicios) y la mezcló con conducciones; switch estricto (168) fue
tercio a tercio. Esta pieza mantiene la definición de la 60 pero con
denominador completo (los 68,515 pases, reinicios incluidos y
contados) y la compara contra switch |Δy|>=30, pase largo no diagonal
(>=35, |Δy|<20) y resto. Desglose de la diagonal por dirección
(adelante/lateral/atrás), origen x y reinicio vs juego abierto.
xT por intento (no completado = 0, cota optimista declarada),
tiro/xG posterior en la misma posesión.
Límites: xT del torneo; la diagonal se elige con espacio (selección);
sin tracking defensivo; un torneo; asociación.
Uso: python3 football/src/wc2022_diagonal_long_full_denominator.py
Salida: docs/data/wc2022_diagonal_long_full.json · Solo biblioteca estándar.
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
      "dy_mean":round(statistics.mean(r["dy"] for r in sel),1),
      "dx_mean":round(statistics.mean(r["dx"] for r in sel),1),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "restart_pct":round(statistics.mean(r["restart"] for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y):
        return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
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
            end=p.get("end_location") or loc
            completed="outcome" not in p
            dy=abs(end[1]-loc[1]); dx=end[0]-loc[0]
            length=p.get("length") or (dx*dx+(end[1]-loc[1])**2)**.5
            cat=("diagonal_larga" if length>=35 and 20<=dy<30 else
                 "switch_dy30" if dy>=30 else
                 "largo_no_diagonal" if length>=35 else "resto")
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],
              "player":(e.get("player") or {}).get("name","?"),
              "cat":cat,"x":loc[0],"dy":dy,"dx":dx,"length":length,
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0})
    assert len(rows)==TOTAL, len(rows)
    labels={"diagonal_larga":"Diagonal larga (≥35, |Δy| 20–29)",
            "switch_dy30":"Switch |Δy|≥30",
            "largo_no_diagonal":"Largo no diagonal (≥35, |Δy|<20)",
            "resto":"Resto de pases"}
    comparison=[{"group":labels[k],"key":k,**agg([r for r in rows if r["cat"]==k])}
                for k in labels]
    diag=[r for r in rows if r["cat"]=="diagonal_larga"]
    def bands(specs,src=diag):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    by_direction=bands([("Adelante (Δx ≥10)",lambda r:r["dx"]>=10),
                        ("Lateral (−10<Δx<10)",lambda r:-10<r["dx"]<10),
                        ("Atrás (Δx ≤−10)",lambda r:r["dx"]<=-10)])
    by_origin=bands([(f"Origen x {lo}–{hi}",lambda r,lo=lo,hi=hi:lo<=r["x"]<hi)
                     for lo,hi in ((0,40),(40,70),(70,100),(100,121))])
    by_restart=bands([("Juego abierto",lambda r:not r["restart"]),
                      ("Reinicio",lambda r:bool(r["restart"]))])
    def entities(key,min_n):
        groups=defaultdict(list)
        for r in diag: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)>=min_n:
                row={key:name,**agg(sel)}
                if key=="team":
                    row["matches"]=team_matches[name]
                    row["diagonals_per_match"]=round(len(sel)/team_matches[name],2)
                out.append(row)
        out.sort(key=lambda r:-r["n"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":len(rows),
      "diagonal_long":len(diag),
      "limit_label":"Denominador completo: los 68,515 pases (reinicios incluidos; periodo 5 excluido). Diagonal larga = longitud ≥35 y |Δy| 20–29, la definición de la pieza 60, que excluyó reinicios. xT de la rejilla de la pieza 7; no completado suma 0 (cota optimista). Selección: se busca la diagonal con espacio. Un torneo; asociación.",
      "method":"Categorías exhaustivas sobre todos los pases; xT/intento y por completado, tiro/xG posterior en la posesión, dirección, origen x y reinicio."},
      "comparison":comparison,"by_direction":by_direction,
      "by_origin":by_origin,"by_restart":by_restart,
      "teams":entities("team",20),"players":entities("player",12)}
    dest=REPO/"docs/data/wc2022_diagonal_long_full.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",len(rows),"diagonal",len(diag))
    for k in ("comparison","by_direction","by_origin","by_restart","teams","players"):
        print(k,out[k][:12])
    print("->",dest)
if __name__=="__main__": main()
