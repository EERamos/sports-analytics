#!/usr/bin/env python3
"""
Entropía del pase por PERÍMETRO PROXY DE LA POSESIÓN — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 264 ancho, 268 profundidad, 272 área (ancho x
profundidad), 276 área/pase; aquí perímetro proxy = 2*(ancho+profundidad)
del rectángulo envolvente de la posesión, heredado por cada pase. No es el
perímetro recorrido ni convex hull: dos posesiones con igual perímetro
pueden tener forma opuesta (ancha-corta vs estrecha-larga); se reporta la
razón ancho/profundidad mediana para declararlo.
SELECCIÓN DECLARADA: el rectángulo total solo se conoce al final
(look-ahead) y es MECÁNICO: abarcar más celdas del mapa 3x3 sube H por
construcción y la posesión larga satura ancho y profundidad. Sensibilidades:
solo primer pase, posesiones de 3+ pases y cruce con tercio de nacimiento.
Límites: un torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_perimeter.py
Salida: docs/data/wc2022_pass_entropy_possession_perimeter.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
BANDS=[("lt120","<120 u (perímetro chico)"),("120_200","120–200 u"),
       ("200_280","200–280 u (medio)"),("280_340","280–340 u"),
       ("340p","340+ u (perímetro grande)")]
def band(v):
    return "lt120" if v<120 else "120_200" if v<200 else "200_280" if v<280 else "280_340" if v<340 else "340p"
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
      "area_median":round(statistics.median(p["area"] for p in poss)) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "depth_median":round(statistics.median(p["depth"] for p in poss),1) if poss else None,
      "aspect_median":round(statistics.median(p["width"]/p["depth"] for p in poss if p["depth"]),2) if poss else None,
      "thirds_touched_median":round(statistics.median(p["thirds"] for p in poss),1) if poss else None,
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
            xs=[]; ys=[]; thirds=set()
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: xs.append(pt[0]); ys.append(pt[1]); thirds.add(third(pt[0]))
            depth=(max(xs)-min(xs)) if xs else None
            width=(max(ys)-min(ys)) if ys else None
            area=(width*depth) if width is not None and depth is not None else None
            perim=(2*(width+depth)) if width is not None and depth is not None else None
            possessions[pid]={"shot":0,"xg":0.0,"depth":depth,"width":width,"area":area,
                              "perim":perim,"thirds":len(thirds),"npass":len(passes),
                              "band":band(perim) if perim is not None else None}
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
        by_band.append({"group":f"Perímetro {lab}","band":key,"band_label":lab,**profile(sel,poss_sel(sel))})
        sel1=[r for r in sel if r["ordinal"]==1]
        first.append({"group":f"Perímetro {lab} · solo 1º pase","band":key,"band_label":lab,**profile(sel1,poss_sel(sel1))})
        sel3=[r for r in sel if r["npass"]>=3]
        long_only.append({"group":f"Perímetro {lab} · posesión 3+ pases","band":key,"band_label":lab,**profile(sel3,poss_sel(sel3))})
        for t in THIRDS:
            selt=[r for r in sel if r["othird"]==t]
            if selt:
                cells_origin.append({"group":f"Perímetro {lab} · nace en {t.lower()}",
                                     "band":key,"band_label":lab,"origin_third":t,**profile(selt,poss_sel(selt))})
    B={x["band"]:x for x in by_band}; F={x["band"]:x for x in first}; L={x["band"]:x for x in long_only}
    CO={(x["band"],x["origin_third"]):x for x in cells_origin}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        contrasts.append({"group":lab,"key":key,
          "grande_menos_chico":round(scale*(B["340p"][key]-B["lt120"][key]),3),
          "medio_menos_chico":round(scale*(B["200_280"][key]-B["lt120"][key]),3),
          "medio_menos_grande":round(scale*(B["200_280"][key]-B["340p"][key]),3),
          "primer_pase_grande_menos_chico":round(scale*(F["340p"][key]-F["lt120"][key]),3),
          "solo_3mas_grande_menos_chico":round(scale*(L["340p"][key]-L["lt120"][key]),3),
          "nace_defensivo_grande_menos_chico":round(scale*(CO[("340p","Defensivo")][key]-CO[("lt120","Defensivo")][key]),3) if ("340p","Defensivo") in CO and ("lt120","Defensivo") in CO else None,
          "nace_ataque_grande_menos_chico":round(scale*(CO[("340p","Ataque")][key]-CO[("lt120","Ataque")][key]),3) if ("340p","Ataque") in CO and ("lt120","Ataque") in CO else None})
    corrs=[]
    for lab,pairs in (("Perímetro mediano vs entropía (bandas)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in by_band]),
                      ("Entropía vs acierto (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_origin]),
                      ("Entropía vs xT/pase (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["xt_per_pass"]) for c in cells_origin])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with_pass),
      "limit_label":"SELECCIÓN DECLARADA: perímetro proxy = 2*(ancho+profundidad) del rectángulo envolvente TOTAL de la posesión, conocido solo al final (look-ahead) y mecánico: abarcar más celdas sube H y la posesión larga satura el rectángulo. No es recorrido ni convex hull; igual perímetro admite forma opuesta (razón ancho/profundidad reportada). Distinta de 264 (ancho), 268 (profundidad), 272 (área) y 276 (área/pase). Bandas <120/120-200/200-280/280-340/340+ u. Periodo 5 excluido.",
      "method":"Perímetro proxy por posesión heredado por cada pase; H(origen,destino) 3x3 por banda; sensibilidades solo primer pase, posesión 3+ pases y cruce con tercio de nacimiento; contraste banda grande menos chica y media menos extremos."},
      "league":league,"by_band":by_band,"first_pass_only":first,
      "long_only":long_only,"cells_origin":cells_origin,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_perimeter.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass)); print(league)
    print(by_band); print(first); print(long_only); print(cells_origin)
    print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
