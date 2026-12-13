#!/usr/bin/env python3
"""
Entropía del pase por DIRECTIVIDAD DE LA POSESIÓN (progresión neta/pase) — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: la pieza 68 midió directness por EQUIPO como avance/
segundo (mediana por selección); 240 ordinal/longitud, 244 nacimiento,
248 desenlace, 252 duración, 256 velocidad (pases/s). Aquí directividad =
(x final del último pase − x inicial del primer pase) / pases de la posesión,
heredada por cada pase, y la respuesta es H(origen,destino) por banda.
SELECCIÓN DECLARADA: la progresión total solo se conoce al final (look-ahead,
como 248/252/256) y es mecánica con el destino (avanzar mueve la celda);
no es intención al momento del pase. Sensibilidades: solo primer pase,
posesiones de 3+ pases y cruce con tercio de nacimiento.
Límites: un torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_directness.py
Salida: docs/data/wc2022_pass_entropy_possession_directness.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
BANDS=[("neg","<0 u/pase (retrocede)"),("000_200","0–2 u/pase"),
       ("200_400","2–4 u/pase"),("400_600","4–6 u/pase"),("600p","6+ u/pase")]
def band(v):
    return "neg" if v<0 else "000_200" if v<2 else "200_400" if v<4 else "400_600" if v<6 else "600p"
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
      "directness_median":round(statistics.median(p["directness"] for p in poss),2) if poss else None,
      "net_progression_median":round(statistics.median(p["net"] for p in poss),1) if poss else None,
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
    rows=[]; possessions={}; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        by_poss=defaultdict(list)
        for e in ev: by_poss[(m["match_id"],e["possession"])].append(e)
        origin={}
        for pid,es in by_poss.items():
            passes=[e for e in es if e["type"]["name"]=="Pass"]
            if passes:
                first_x=(passes[0].get("location") or [0,40])[0]
                last_p=passes[-1].get("pass") or {}
                last_x=(last_p.get("end_location") or passes[-1].get("location") or [first_x,40])[0]
                net=last_x-first_x; direct=net/len(passes)
            else:
                net=0.0; direct=None
            possessions[pid]={"shot":0,"xg":0.0,"net":net,"npass":len(passes),
                              "directness":direct,"band":band(direct) if direct is not None else None}
            for e in es:
                if pid not in origin and e.get("location"):
                    loc=e["location"]; origin[pid]=(third(loc[0]),channel(loc[1]))
                if e["type"]["name"]=="Shot":
                    possessions[pid]["shot"]=1
                    possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); counts["passes"]+=1
            ordinal[pid]+=1
            if pid not in origin: counts["sin_origen"]+=1; continue
            ot,oc=origin[pid]; p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p
            rows.append({"team":e["team"]["name"],"pid":pid,
              "band":possessions[pid]["band"],"othird":ot,"ochannel":oc,
              "ordinal":ordinal[pid],"npass":possessions[pid]["npass"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    poss_with_pass={r["pid"] for r in rows}
    def poss_sel(sel): return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with_pass])}
    by_band=[]; first=[]; long_only=[]; cells_origin=[]
    for key,lab in BANDS:
        sel=[r for r in rows if r["band"]==key]
        by_band.append({"group":f"Directividad {lab}","band":key,"band_label":lab,**profile(sel,poss_sel(sel))})
        sel1=[r for r in sel if r["ordinal"]==1]
        first.append({"group":f"Directividad {lab} · solo 1º pase","band":key,"band_label":lab,**profile(sel1,poss_sel(sel1))})
        sel3=[r for r in sel if r["npass"]>=3]
        long_only.append({"group":f"Directividad {lab} · posesión 3+ pases","band":key,"band_label":lab,**profile(sel3,poss_sel(sel3))})
        for t in THIRDS:
            selt=[r for r in sel if r["othird"]==t]
            if selt:
                cells_origin.append({"group":f"Directividad {lab} · nace en {t.lower()}",
                                     "band":key,"band_label":lab,"origin_third":t,**profile(selt,poss_sel(selt))})
    B={x["band"]:x for x in by_band}; F={x["band"]:x for x in first}; L={x["band"]:x for x in long_only}
    CO={(x["band"],x["origin_third"]):x for x in cells_origin}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        contrasts.append({"group":lab,"key":key,
          "directa600p_menos_negativa":round(scale*(B["600p"][key]-B["neg"][key]),3),
          "banda200_400_menos_negativa":round(scale*(B["200_400"][key]-B["neg"][key]),3),
          "primer_pase_directa_menos_negativa":round(scale*(F["600p"][key]-F["neg"][key]),3),
          "solo_3mas_directa_menos_negativa":round(scale*(L["600p"][key]-L["neg"][key]),3) if "600p" in L and "neg" in L else None,
          "nace_defensivo_directa_menos_negativa":round(scale*(CO[("600p","Defensivo")][key]-CO[("neg","Defensivo")][key]),3) if ("600p","Defensivo") in CO and ("neg","Defensivo") in CO else None,
          "nace_ataque_directa_menos_negativa":round(scale*(CO[("600p","Ataque")][key]-CO[("neg","Ataque")][key]),3) if ("600p","Ataque") in CO and ("neg","Ataque") in CO else None})
    corrs=[]
    for lab,pairs in (("Directividad mediana vs entropía (bandas)",[(c["directness_median"],c["joint_entropy_bits"]) for c in by_band]),
                      ("Entropía vs acierto (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_origin]),
                      ("Entropía vs xT/pase (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["xt_per_pass"]) for c in cells_origin])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with_pass),
      "limit_label":"SELECCIÓN DECLARADA: directividad = progresión neta TOTAL de la posesión (x final del último pase − x inicial del primer pase) entre sus pases, conocida solo al final (look-ahead) y mecánica con la celda destino. Distinta de 68 (directness por equipo en u/s), 240 (longitud), 252 (duración) y 256 (pases/s). Bandas <0/0-2/2-4/4-6/6+ u/pase. Periodo 5 excluido.",
      "method":"Directividad por posesión heredada por cada pase; H(origen,destino) 3x3 por banda; sensibilidades solo primer pase, posesión 3+ pases y cruce con tercio de nacimiento; contraste 6+ menos <0 u/pase."},
      "league":league,"by_band":by_band,"first_pass_only":first,
      "long_only":long_only,"cells_origin":cells_origin,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_directness.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass)); print(league)
    print(by_band); print(first); print(long_only); print(cells_origin)
    print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
