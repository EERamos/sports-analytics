#!/usr/bin/env python3
"""
Entropía del pase por ZONA DE ORIGEN DE LA POSESIÓN — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: zona-origen anterior era el origen de CADA pase y 240 el
ordinal dentro de la posesión; aquí cada pase hereda la zona (tercio x canal
3x3) del primer evento con ubicación de su posesión StatsBomb: dónde nació
la posesión, no dónde salió el pase. Contraste pre-declarado: origen ataque
vs defensivo y central vs canal.
Límites: el origen mezcla reinicio/recuperación/segunda jugada; nacer arriba
ya es selección (presión, error rival, balón parado); un torneo; abierto no
es bueno; asociación.
Uso: python3 football/src/wc2022_pass_entropy_possession_origin.py
Salida: docs/data/wc2022_pass_entropy_possession_origin.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "shot_possession_pct":round(statistics.mean(p["shot"] for p in poss),4) if poss else None,
      "xg_per_100_possessions":round(100*statistics.mean(p["xg"] for p in poss),2) if poss else None,
      "joint_entropy_bits":round(hj,3),"effective_cells":round(2**hj,1),
      "origin_entropy_bits":round(ho,3),"dest_entropy_bits":round(hd,3),
      "cond_entropy_bits":round(hj-ho,3),"mutual_info_bits":round(hd-(hj-ho),3),
      "cells_used":len(joint),"top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0,
      "teams":len({r["team"] for r in sel})}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; possessions={}; first_types=Counter(); counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        origin={}
        for e in ev:
            pid=(m["match_id"],e["possession"])
            if pid not in origin and e.get("location"):
                loc=e["location"]; origin[pid]=(third(loc[0]),channel(loc[1]))
                first_types[e["type"]["name"]]+=1
            if pid not in possessions:
                possessions[pid]={"shot":0,"xg":0.0,"has_pass":0}
            if e["type"]["name"]=="Shot":
                possessions[pid]["shot"]=1
                possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); possessions[pid]["has_pass"]=1
            if pid not in origin: counts["sin_origen"]+=1; continue
            ot,oc=origin[pid]; p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p; counts["passes"]+=1
            rows.append({"team":e["team"]["name"],"pid":pid,"othird":ot,"ochannel":oc,
              "ozone":f"{ot} · {oc}","oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    poss_with_pass={r["pid"] for r in rows}
    def poss_sel(pred_rows):
        ids={r["pid"] for r in pred_rows}; return [possessions[i] for i in ids]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with_pass])}
    by_third=[]
    for t in THIRDS:
        sel=[r for r in rows if r["othird"]==t]
        by_third.append({"group":f"Nace en {t.lower()}","origin_third":t,**profile(sel,poss_sel(sel))})
    by_channel=[]
    for ch in CHANNELS:
        sel=[r for r in rows if r["ochannel"]==ch]
        by_channel.append({"group":f"Nace {ch.lower()}","origin_channel":ch,**profile(sel,poss_sel(sel))})
    cells=[]
    for t in THIRDS:
        for ch in CHANNELS:
            sel=[r for r in rows if r["othird"]==t and r["ochannel"]==ch]
            cells.append({"group":f"{t} · {ch}","origin_third":t,"origin_channel":ch,**profile(sel,poss_sel(sel))})
    T={x["origin_third"]:x for x in by_third}; C={x["origin_channel"]:x for x in by_channel}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100),
                          ("xg_per_100_possessions","xG por 100 posesiones",1)):
        canal=statistics.mean([C["Canal A"][key],C["Canal B"][key]])
        contrasts.append({"group":lab,"key":key,
          "ataque_menos_defensivo":round(scale*(T["Ataque"][key]-T["Defensivo"][key]),3),
          "medio_menos_defensivo":round(scale*(T["Medio"][key]-T["Defensivo"][key]),3),
          "central_menos_canal":round(scale*(C["Central"][key]-canal),3)})
    corrs=[]
    for lab,pairs in (("xG/100 posesiones vs entropía (celdas 3x3)",[(c["xg_per_100_possessions"],c["joint_entropy_bits"]) for c in cells]),
                      ("Tiro% vs entropía (celdas 3x3)",[(c["shot_possession_pct"],c["joint_entropy_bits"]) for c in cells]),
                      ("Entropía vs acierto (celdas 3x3)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "possessions_with_pass":len(poss_with_pass),
      "first_located_event_types":dict(first_types.most_common()),
      "limit_label":"Entropía por zona de nacimiento de la posesión (primer evento con ubicación, 3x3), distinta de zona-origen de cada pase y de 240 (ordinal). Nacer arriba es selección: mezcla reinicio, recuperación y error rival. Periodo 5 excluido; abierto no es bueno.",
      "method":"Cada pase hereda tercio×canal del primer evento con ubicación de su posesión; H(origen,destino) 3x3 de los pases; tiro/xG por posesión; contraste ataque vs defensivo y central vs canal."},
      "league":league,"by_origin_third":by_third,"by_origin_channel":by_channel,
      "cells":cells,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass),first_types.most_common(8)); print(league)
    print(by_third); print(by_channel); print(cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
