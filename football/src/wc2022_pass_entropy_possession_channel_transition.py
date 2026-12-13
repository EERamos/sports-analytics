#!/usr/bin/env python3
"""
Entropía del pase por TRANSICIÓN DE CANAL inicio→fin de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 296 transición de tercio (canal solo como sensibilidad),
244 nacimiento, 292 zona final, 288 centroide; aquí la TRANSICIÓN DE CANAL
(canal A / central / canal B, tercios de y 0-80) del primer al último evento
localizado del equipo en posesión, como en 292/296. 3×3 = 9 transiciones;
pools: mismo canal, lateral→central, central→lateral, lateral→lateral
opuesto; sensibilidad transición de tercio, solo primer pase y 3+ pases;
espejo canal A vs B reportado (la orientación izquierda/derecha es
convención de la cancha, no se afirma pie ni banda táctica).
SELECCIÓN DECLARADA: el canal final solo se conoce al final (look-ahead) y
cruzar a central es en parte mecánico; se reportan pases/perímetro medianos.
Límites: un torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_channel_transition.py
Salida: docs/data/wc2022_pass_entropy_possession_channel_transition.json
Solo stdlib.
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
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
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
def pool_of(sc,ec):
    if sc==ec: return "Mismo canal"
    if ec=="Central": return "Lateral → central"
    if sc=="Central": return "Central → lateral"
    return "Lateral → lateral opuesto"
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; possessions={}; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        by_poss=defaultdict(list)
        for e in ev: by_poss[(m["match_id"],e["possession"])].append(e)
        for pid,es in by_poss.items():
            passes=[e for e in es if e["type"]["name"]=="Pass"]
            xs=[]; ys=[]
            for e in passes:
                for pt in (e.get("location"),(e.get("pass") or {}).get("end_location")):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
            pteam=es[0]["possession_team"]["name"] if es else None
            located=[e for e in es if e.get("location") and e["team"]["name"]==pteam]
            first=located[0] if located else None; last=located[-1] if located else None
            possessions[pid]={"shot":0,"xg":0.0,
              "perim":(2*((max(ys)-min(ys))+(max(xs)-min(xs)))) if xs else None,
              "npass":len(passes),
              "sthird":third(first["location"][0]) if first else None,
              "schannel":channel(first["location"][1]) if first else None,
              "ethird":third(last["location"][0]) if last else None,
              "echannel":channel(last["location"][1]) if last else None}
            for e in es:
                if e["type"]["name"]=="Shot":
                    possessions[pid]["shot"]=1
                    possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); counts["passes"]+=1; ordinal[pid]+=1
            p=possessions[pid]
            if p["schannel"] is None or p["echannel"] is None: counts["sin_transicion"]+=1; continue
            pp=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=pp.get("end_location") or loc
            completed="outcome" not in pp
            rows.append({"team":e["team"]["name"],"pid":pid,
              "sthird":p["sthird"],"ethird":p["ethird"],"schannel":p["schannel"],"echannel":p["echannel"],
              "pool":pool_of(p["schannel"],p["echannel"]),"ordinal":ordinal[pid],"npass":p["npass"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    poss_with={r["pid"] for r in rows}
    def psel(sel): return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with])}
    by_transition=[]; first=[]; long_only=[]; by_pool=[]; by_third=[]
    for sc in CHANNELS:
        for ec in CHANNELS:
            sel=[r for r in rows if r["schannel"]==sc and r["echannel"]==ec]
            if not sel: continue
            by_transition.append({"group":f"{sc} → {ec}","schannel":sc,"echannel":ec,**profile(sel,psel(sel))})
            s1=[r for r in sel if r["ordinal"]==1]
            first.append({"group":f"{sc} → {ec} · solo 1º pase","schannel":sc,"echannel":ec,**profile(s1,psel(s1))})
            s3=[r for r in sel if r["npass"]>=3]
            if s3: long_only.append({"group":f"{sc} → {ec} · posesión 3+ pases","schannel":sc,"echannel":ec,**profile(s3,psel(s3))})
    for d in ("Mismo canal","Lateral → central","Central → lateral","Lateral → lateral opuesto"):
        sel=[r for r in rows if r["pool"]==d]
        if sel: by_pool.append({"group":d,"pool":d,**profile(sel,psel(sel))})
    for st in THIRDS:
        for et in THIRDS:
            sel=[r for r in rows if r["sthird"]==st and r["ethird"]==et]
            if sel: by_third.append({"group":f"{st} → {et}","sthird":st,"ethird":et,**profile(sel,psel(sel))})
    T={(x["schannel"],x["echannel"]):x for x in by_transition}
    P={x["pool"]:x for x in by_pool}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        row={"group":lab,"key":key}
        for sc in CHANNELS:
            lat=[T[(sc,"Canal A")][key],T[(sc,"Canal B")][key]]
            row[f"fin_central_menos_lateral_nace_{sc.lower().replace(' ','_')}"]=round(scale*(T[(sc,"Central")][key]-statistics.mean(lat)),3)
        row["lateral_central_menos_mismo"]=round(scale*(P["Lateral → central"][key]-P["Mismo canal"][key]),3)
        row["central_lateral_menos_mismo"]=round(scale*(P["Central → lateral"][key]-P["Mismo canal"][key]),3)
        row["opuesto_menos_mismo"]=round(scale*(P["Lateral → lateral opuesto"][key]-P["Mismo canal"][key]),3)
        row["espejo_a_menos_b_mismo_canal"]=round(scale*(T[("Canal A","Canal A")][key]-T[("Canal B","Canal B")][key]),3)
        row["espejo_a_central_menos_b_central"]=round(scale*(T[("Canal A","Central")][key]-T[("Canal B","Central")][key]),3)
        contrasts.append(row)
    corrs=[]
    for lab,pairs in (("Perímetro mediano vs entropía (transiciones de canal)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in by_transition]),
                      ("Pases/posesión vs entropía (transiciones de canal)",[(c["passes_per_possession"],c["joint_entropy_bits"]) for c in by_transition]),
                      ("Entropía vs acierto (transiciones de canal)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in by_transition]),
                      ("Entropía vs xT/pase (transiciones de canal)",[(c["joint_entropy_bits"],c["xt_per_pass"]) for c in by_transition])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),"transitions_populated":len(by_transition),
      "limit_label":"SELECCIÓN DECLARADA: transición de CANAL = canal (tercios de y) del primer evento localizado del equipo en posesión → canal del último, heredada por cada pase. Distinta de 296 (transición de tercio; canal era solo sensibilidad), 244, 288 y 292. Look-ahead y mecánica declarados; espejo A/B reportado sin afirmar banda táctica. Periodo 5 excluido.",
      "method":"Transición canal→canal por posesión (9); H(origen,destino) 3×3 por transición, pools mismo/lateral→central/central→lateral/opuesto y sensibilidad tercio→tercio, solo primer pase y posesión 3+ pases; contraste fin central menos lateral dentro de cada nacimiento y espejo A menos B."},
      "league":league,"by_transition":by_transition,"by_pool":by_pool,
      "by_third_transition":by_third,"first_pass_only":first,"long_only":long_only,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_channel_transition.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"trans",len(by_transition)); print(league)
    print(by_transition); print(by_pool); print(first); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
