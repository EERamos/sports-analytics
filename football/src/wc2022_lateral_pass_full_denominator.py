#!/usr/bin/env python3
"""
Pase lateral dominante, denominador completo — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: hacia atrás (176) clasificó por signo de Δx y su fila
«lateral» fue solo 0≤Δx<5 sin mirar Δy; switch estricto (168) tercio a
tercio; diagonal larga (172) longitud≥35. Aquí clasificación por ÁNGULO
exhaustiva sobre los 68,515 pases (reinicios incluidos): lateral dominante
= |Δy|>|Δx| (más de lado que adelante/atrás), adelante dominante Δx≥|Δy|,
atrás dominante −Δx≥|Δy| (empates al eje x, declarado). Bandas |Δy|,
hacia el centro vs hacia banda, origen x, reinicio/presión, equipos.
xT rejilla pieza 7; no completado = 0 (cota optimista); tiro/xG posterior.
Límites: selección (se lateraliza sin salida); un torneo; asociación.
Uso: python3 football/src/wc2022_lateral_pass_full_denominator.py
Salida: docs/data/wc2022_lateral_pass_full.json · Solo biblioteca estándar.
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
      "absdy_mean":round(statistics.mean(r["absdy"] for r in sel),1),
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
            dx=end[0]-loc[0]; dy=end[1]-loc[1]
            length=p.get("length") or (dx*dx+dy*dy)**.5
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            cls=("lateral" if abs(dy)>abs(dx) else
                 "adelante" if dx>=0 else "atras")
            rows.append({"team":e["team"]["name"],"player":(e.get("player") or {}).get("name","?"),
              "x":loc[0],"y":loc[1],"dx":dx,"absdy":abs(dy),"length":length,
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "shot_after":1 if shots else 0,"xg_after":sum(shots),
              "restart":1 if (p.get("type") or {}).get("name") in RESTART else 0,
              "pressure":1 if e.get("under_pressure") else 0,
              "cls":cls,"to_center":abs(end[1]-40)<abs(loc[1]-40)})
    assert len(rows)==TOTAL, len(rows)
    lat=[r for r in rows if r["cls"]=="lateral"]
    def bands(specs,src):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**agg(sel)})
        return out
    comparison=bands([("Lateral dominante (|Δy|>|Δx|)",lambda r:r["cls"]=="lateral"),
                      ("Adelante dominante (Δx≥|Δy|)",lambda r:r["cls"]=="adelante"),
                      ("Atrás dominante (−Δx≥|Δy|)",lambda r:r["cls"]=="atras")],rows)
    by_width=bands([("Lateral corto |Δy|<5",lambda r:r["absdy"]<5),
                    ("Lateral |Δy| 5–10",lambda r:5<=r["absdy"]<10),
                    ("Lateral |Δy| 10–20",lambda r:10<=r["absdy"]<20),
                    ("Lateral ancho |Δy|≥20",lambda r:r["absdy"]>=20)],lat)
    by_direction=bands([("Hacia el centro",lambda r:r["to_center"]),
                        ("Hacia la banda",lambda r:not r["to_center"])],lat)
    by_origin=bands([(f"Origen x {lo}–{hi}",lambda r,lo=lo,hi=hi:lo<=r["x"]<hi)
                     for lo,hi in ((0,40),(40,70),(70,100),(100,121))],lat)
    by_context=bands([("Juego abierto",lambda r:not r["restart"]),
                      ("Reinicio",lambda r:bool(r["restart"])),
                      ("Bajo presión",lambda r:bool(r["pressure"])),
                      ("Sin presión",lambda r:not r["pressure"])],lat)
    def entities(key,min_n):
        groups=defaultdict(list); totals=Counter()
        for r in rows: totals[r[key]]+=1
        for r in lat: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)>=min_n:
                row={key:name,**agg(sel),"lateral_share_of_all":round(len(sel)/totals[name],4),
                     "all_passes":totals[name]}
                if key=="team":
                    row["matches"]=team_matches[name]
                    row["lateral_per_match"]=round(len(sel)/team_matches[name],1)
                out.append(row)
        out.sort(key=lambda r:-r["lateral_share_of_all"]); return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":len(rows),"lateral":len(lat),
      "limit_label":"Denominador completo: los 68,515 pases (reinicios incluidos; periodo 5 excluido). Lateral dominante = |Δy|>|Δx|; empates al eje x. Distinto de 176 (signo Δx), 168 (tercio a tercio) y 172 (longitud≥35). xT rejilla pieza 7; no completado suma 0 (cota optimista). Selección; un torneo; asociación.",
      "method":"Clasificación exhaustiva por ángulo; bandas |Δy|, centro/banda, origen x, reinicio/presión, equipos y jugadores por cuota lateral."},
      "comparison":comparison,"by_width":by_width,"by_direction":by_direction,
      "by_origin":by_origin,"by_context":by_context,
      "teams":entities("team",100),"players":entities("player",150)}
    dest=REPO/"docs/data/wc2022_lateral_pass_full.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("passes",len(rows),"lateral",len(lat))
    for k in ("comparison","by_width","by_direction","by_origin","by_context","teams","players"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
