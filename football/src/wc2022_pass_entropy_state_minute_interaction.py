#!/usr/bin/env python3
"""
Entropía del pase: INTERACCIÓN diferencial × banda de minuto — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 228 fue marginal por estado (cruce fase gruesa) y 232
marginal por minuto; ninguno estima la interacción. Aquí cada pase lleva el
diferencial previo de su equipo (goles de tiro + Own Goal For, orden de
evento) y banda 0-29/30-59/60-74/75-89/90+ reg./prórroga; contraste
pre-declarado: (tarde-temprano perdiendo) - (tarde-temprano ganando).
Límites: selección (quien lidera suele ser mejor; estados extremos tardíos
son pocos partidos), cambios/fatiga confunden, un torneo; abierto no es bueno.
Uso: python3 football/src/wc2022_pass_entropy_state_minute_interaction.py
Salida: docs/data/wc2022_pass_entropy_state_minute.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
STATES=[("≤−2",-99,-2),("−1",-1,-1),("0 empatado",0,0),("+1",1,1),("≥+2",2,99)]
BANDS=["0–29","30–59","60–74","75–89","90+ reg.","Prórroga"]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def state_of(d):
    for lab,lo,hi in STATES:
        if lo<=d<=hi: return lab
def band_of(e):
    if e["period"]>=3: return "Prórroga"
    m=e["minute"]
    return "90+ reg." if m>=90 else "75–89" if m>=75 else "60–74" if m>=60 else "30–59" if m>=30 else "0–29"
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"joint_entropy_bits":round(hj,3),"effective_cells":round(2**hj,1),
      "origin_entropy_bits":round(ho,3),"dest_entropy_bits":round(hd,3),
      "cond_entropy_bits":round(hj-ho,3),"mutual_info_bits":round(hd-(hj-ho),3),
      "cells_used":len(joint),"top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0,
      "mean_minute":round(statistics.mean(r["minute"] for r in sel),1),
      "teams":len({r["team"] for r in sel})}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        teams=sorted({e["team"]["name"] for e in ev}); assert len(teams)==2
        score={t:0 for t in teams}
        for e in ev:
            tn=e["type"]["name"]; team=e["team"]["name"]
            if (tn=="Shot" and (e.get("shot") or {}).get("outcome",{}).get("name")=="Goal") or tn=="Own Goal For":
                score[team]+=1; counts["goals"]+=1; continue
            if tn!="Pass": continue
            rival=teams[1] if team==teams[0] else teams[0]
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p; counts["passes"]+=1
            rows.append({"team":team,"state":state_of(score[team]-score[rival]),"band":band_of(e),
              "minute":e["minute"]+e["second"]/60,
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    league={"group":"Liga (todos)",**profile(rows)}
    cells=[]
    for slab,_,_ in STATES:
        for band in BANDS:
            sel=[r for r in rows if r["state"]==slab and r["band"]==band]
            if sel: cells.append({"group":f"{slab} · {band}","state":slab,"band":band,**profile(sel)})
    # Colapsado pre-declarado: perdiendo/empatado/ganando x temprano(0-59)/tarde(75+ reg)
    def collapsed(state_lab,phase):
        if state_lab=="Perdiendo": ss=("≤−2","−1")
        elif state_lab=="Ganando": ss=("+1","≥+2")
        else: ss=("0 empatado",)
        bb=("0–29","30–59") if phase=="Temprano 0–59" else ("75–89","90+ reg.")
        sel=[r for r in rows if r["state"] in ss and r["band"] in bb]
        return {"group":f"{state_lab} · {phase}","state":state_lab,"phase":phase,**profile(sel)}
    phases=[collapsed(s,p) for s in ("Perdiendo","Empatado","Ganando") for p in ("Temprano 0–59","Tarde 75+ reg.")]
    P={(x["state"],x["phase"]):x for x in phases}
    def delta(s,key): return round(P[(s,"Tarde 75+ reg.")][key]-P[(s,"Temprano 0–59")][key],3)
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1)):
        d={s:round(scale*(P[(s,"Tarde 75+ reg.")][key]-P[(s,"Temprano 0–59")][key]),3) for s in ("Perdiendo","Empatado","Ganando")}
        contrasts.append({"group":lab,"key":key,"delta_perdiendo":d["Perdiendo"],
          "delta_empatado":d["Empatado"],"delta_ganando":d["Ganando"],
          "interaction_perdiendo_menos_ganando":round(d["Perdiendo"]-d["Ganando"],3)})
    # Extremos: <=-2 y >=+2 tarde vs temprano
    extremes=[]
    for slab in ("≤−2","≥+2"):
        for phase,bb in (("Temprano 0–59",("0–29","30–59")),("Tarde 75+ reg.",("75–89","90+ reg."))):
            sel=[r for r in rows if r["state"]==slab and r["band"] in bb]
            extremes.append({"group":f"{slab} · {phase}","state":slab,"phase":phase,**profile(sel)})
    corrs=[]
    big=[c for c in cells if c["passes"]>=500]
    for lab,pairs in (("Entropía conjunta vs acierto (celdas 500+)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in big]),
                      ("Entropía condicional vs xT/pase (celdas 500+)",[(c["cond_entropy_bits"],c["xt_per_pass"]) for c in big]),
                      ("Minuto medio vs entropía (celdas 500+)",[(c["mean_minute"],c["joint_entropy_bits"]) for c in big])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"goals":counts["goals"],
      "limit_label":"Interacción diferencial previo × banda de minuto, distinta de 228 (marginal por estado) y 232 (marginal por minuto). Selección: estados extremos tardíos concentran pocos equipos/partidos; cambios y fatiga confunden; periodo 5 excluido; abierto no es bueno.",
      "method":"Celdas estado (≤−2/−1/0/+1/≥+2) × banda (0–29/30–59/60–74/75–89/90+ reg./prórroga), H(origen,destino) 3x3; colapsado perdiendo/empatado/ganando × temprano 0–59/tarde 75+ reg. con interacción (tarde−temprano perdiendo)−(tarde−temprano ganando)."},
      "league":league,"cells":cells,"phases":phases,"contrasts":contrasts,
      "extremes":extremes,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_state_minute.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),league); print(cells); print(phases); print(contrasts); print(extremes); print(corrs); print("->",dest)
if __name__=="__main__": main()
