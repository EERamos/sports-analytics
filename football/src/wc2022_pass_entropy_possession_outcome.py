#!/usr/bin/env python3
"""
Entropía del pase por DESENLACE DE LA POSESIÓN (tiro / sin tiro) — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 240 ordinal/longitud y 244 zona de nacimiento de la
posesión; aquí cada pase hereda el desenlace FUTURO de su posesión (¿terminó
en tiro?). Selección declarada en el título del método: condicionar en el
desenlace es mirar hacia adelante (look-ahead); describe cómo se veían los
pases de posesiones que llegaron a tiro, no predice nada al momento del pase
ni es efecto causal. Sensibilidades: solo primer pase de cada posesión y
cruce con tercio de nacimiento (244) y ordinal (240).
Límites: posesión con tiro ya seleccionó territorio/rival/estado; tiro
incluye penal en juego (periodos 1-4) y tiros bloqueados; un torneo;
abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_outcome.py
Salida: docs/data/wc2022_pass_entropy_possession_outcome.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
OUTCOMES=[("tiro","Posesión con tiro"),("sin_tiro","Posesión sin tiro")]
ORDINALS=[("1","1º pase"),("2_3","2º–3º pase"),("4_5","4º–5º pase"),
          ("6_9","6º–9º pase"),("10p","10º+ pase")]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def ordinal_band(k):
    return "1" if k==1 else "2_3" if k<=3 else "4_5" if k<=5 else "6_9" if k<=9 else "10p"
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
      "goal_possession_pct":round(statistics.mean(p["goal"] for p in poss),4) if poss else None,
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
    rows=[]; possessions={}; counts=Counter(); outcome_types=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        origin={}
        for e in ev:
            pid=(m["match_id"],e["possession"])
            if pid not in origin and e.get("location"):
                loc=e["location"]; origin[pid]=(third(loc[0]),channel(loc[1]))
            if pid not in possessions:
                possessions[pid]={"shot":0,"goal":0,"xg":0.0,"has_pass":0,"outcome":None}
            if e["type"]["name"]=="Shot":
                possessions[pid]["shot"]=1
                possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
                if ((e.get("shot") or {}).get("outcome") or {}).get("name")=="Goal":
                    possessions[pid]["goal"]=1
            po=e.get("possession_outcome")
            if po: possessions[pid]["outcome"]=po["name"]
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); possessions[pid]["has_pass"]=1
            ordinal[pid]+=1
            if pid not in origin: counts["sin_origen"]+=1; continue
            ot,oc=origin[pid]; p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p; counts["passes"]+=1
            rows.append({"team":e["team"]["name"],"pid":pid,
              "outcome":"tiro" if possessions[pid]["shot"] else "sin_tiro",
              "goal":possessions[pid]["goal"],"othird":ot,"ochannel":oc,
              "ordinal":ordinal[pid],"oband":ordinal_band(ordinal[pid]),
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    for pid,p in possessions.items():
        if p["has_pass"]: outcome_types[p["outcome"]]+=1
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    poss_with_pass={r["pid"] for r in rows}
    def poss_sel(sel):
        return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with_pass])}
    by_outcome=[]
    for key,lab in OUTCOMES:
        sel=[r for r in rows if r["outcome"]==key]
        by_outcome.append({"group":lab,"outcome":key,**profile(sel,poss_sel(sel))})
    # Sensibilidad: gol / tiro sin gol / sin tiro
    fine=[]
    for key,lab,pred in (("gol","Posesión con gol",lambda r:r["goal"]==1),
                         ("tiro_sin_gol","Tiro sin gol",lambda r:r["outcome"]=="tiro" and not r["goal"]),
                         ("sin_tiro","Sin tiro",lambda r:r["outcome"]=="sin_tiro")):
        sel=[r for r in rows if pred(r)]
        fine.append({"group":lab,"outcome":key,**profile(sel,poss_sel(sel))})
    cells_origin=[]
    for key,lab in OUTCOMES:
        for t in THIRDS:
            sel=[r for r in rows if r["outcome"]==key and r["othird"]==t]
            cells_origin.append({"group":f"{lab} · nace en {t.lower()}","outcome":key,
                                 "origin_third":t,**profile(sel,poss_sel(sel))})
    cells_ordinal=[]
    for key,lab in OUTCOMES:
        for ob,olab in ORDINALS:
            sel=[r for r in rows if r["outcome"]==key and r["oband"]==ob]
            cells_ordinal.append({"group":f"{lab} · {olab}","outcome":key,"ordinal_band":ob,
                                  "ordinal_label":olab,**profile(sel,poss_sel(sel))})
    first=[]
    for key,lab in OUTCOMES:
        sel=[r for r in rows if r["outcome"]==key and r["ordinal"]==1]
        first.append({"group":f"{lab} · solo 1º pase","outcome":key,**profile(sel,poss_sel(sel))})
    O={x["outcome"]:x for x in by_outcome}; F={x["outcome"]:x for x in first}
    CO={(x["outcome"],x["origin_third"]):x for x in cells_origin}
    CB={(x["outcome"],x["ordinal_band"]):x for x in cells_ordinal}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("passes_per_possession","Pases por posesión",1)):
        contrasts.append({"group":lab,"key":key,
          "tiro_menos_sin_tiro":round(scale*(O["tiro"][key]-O["sin_tiro"][key]),3),
          "primer_pase_tiro_menos_sin_tiro":round(scale*(F["tiro"][key]-F["sin_tiro"][key]),3),
          "nace_defensivo":round(scale*(CO[("tiro","Defensivo")][key]-CO[("sin_tiro","Defensivo")][key]),3),
          "nace_medio":round(scale*(CO[("tiro","Medio")][key]-CO[("sin_tiro","Medio")][key]),3),
          "nace_ataque":round(scale*(CO[("tiro","Ataque")][key]-CO[("sin_tiro","Ataque")][key]),3),
          "ordinal_1":round(scale*(CB[("tiro","1")][key]-CB[("sin_tiro","1")][key]),3),
          "ordinal_10p":round(scale*(CB[("tiro","10p")][key]-CB[("sin_tiro","10p")][key]),3)})
    corrs=[]
    for lab,pairs in (("Entropía vs acierto (celdas desenlace×nacimiento)",
                       [(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_origin]),
                      ("Entropía vs xT/pase (celdas desenlace×ordinal)",
                       [(c["joint_entropy_bits"],c["xt_per_pass"]) for c in cells_ordinal]),
                      ("Entropía vs acierto (celdas desenlace×ordinal)",
                       [(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_ordinal])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "possessions_with_pass":len(poss_with_pass),
      "possession_outcome_field_present":bool(any(k for k in outcome_types)),
      "possession_outcome_types_with_pass":{str(k):v for k,v in outcome_types.most_common()},
      "limit_label":"SELECCIÓN DECLARADA: cada pase hereda el desenlace futuro de su posesión (tiro/sin tiro). Es descripción ex post con look-ahead, no predicción al momento del pase ni efecto causal; la posesión con tiro ya seleccionó territorio y rival. Distinta de 240 (ordinal) y 244 (nacimiento). Periodo 5 excluido.",
      "method":"H(origen,destino) 3x3 de los pases por desenlace de la posesión; sensibilidad gol/tiro sin gol/sin tiro, solo primer pase, cruce con tercio de nacimiento y banda ordinal; contraste tiro menos sin tiro."},
      "league":league,"by_outcome":by_outcome,"fine_outcomes":fine,
      "cells_origin":cells_origin,"cells_ordinal":cells_ordinal,
      "first_pass_only":first,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_outcome.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass),dict(outcome_types)); print(league)
    print(by_outcome); print(fine); print(cells_origin); print(cells_ordinal)
    print(first); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
