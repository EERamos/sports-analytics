#!/usr/bin/env python3
"""
Entropía del pase por ANCHO DE LA POSESIÓN (dispersión lateral) — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 240 ordinal/longitud, 244 nacimiento, 248 desenlace,
252 duración, 256 velocidad, 260 directividad (progresión neta/pase). Aquí
ancho = max(y) − min(y) sobre orígenes y destinos de los pases de la
posesión (cancha de 80 de ancho), heredado por cada pase, y la respuesta es
H(origen,destino) por banda de ancho.
SELECCIÓN DECLARADA: el ancho total solo se conoce al final (look-ahead,
como 248/252/256/260) y es MECÁNICO con la entropía: tocar más canales
sube H por construcción, y las posesiones largas saturan el ancho. No es
intención al momento del pase. Sensibilidades: solo primer pase,
posesiones de 3+ pases y cruce con tercio de nacimiento.
Límites: un torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_width.py
Salida: docs/data/wc2022_pass_entropy_possession_width.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
BANDS=[("lt20","<20 u (estrecha)"),("20_40","20–40 u"),
       ("40_60","40–60 u"),("60_72","60–72 u"),("72p","72+ u (casi todo el ancho)")]
def band(v):
    return "lt20" if v<20 else "20_40" if v<40 else "40_60" if v<60 else "60_72" if v<72 else "72p"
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
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "channels_touched_median":round(statistics.median(p["channels"] for p in poss),1) if poss else None,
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
            ys=[]; chans=set()
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: ys.append(pt[1]); chans.add(channel(pt[1]))
            width=(max(ys)-min(ys)) if ys else None
            possessions[pid]={"shot":0,"xg":0.0,"width":width,"channels":len(chans),
                              "npass":len(passes),
                              "band":band(width) if width is not None else None}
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
        by_band.append({"group":f"Ancho {lab}","band":key,"band_label":lab,**profile(sel,poss_sel(sel))})
        sel1=[r for r in sel if r["ordinal"]==1]
        first.append({"group":f"Ancho {lab} · solo 1º pase","band":key,"band_label":lab,**profile(sel1,poss_sel(sel1))})
        sel3=[r for r in sel if r["npass"]>=3]
        long_only.append({"group":f"Ancho {lab} · posesión 3+ pases","band":key,"band_label":lab,**profile(sel3,poss_sel(sel3))})
        for t in THIRDS:
            selt=[r for r in sel if r["othird"]==t]
            if selt:
                cells_origin.append({"group":f"Ancho {lab} · nace en {t.lower()}",
                                     "band":key,"band_label":lab,"origin_third":t,**profile(selt,poss_sel(selt))})
    B={x["band"]:x for x in by_band}; F={x["band"]:x for x in first}; L={x["band"]:x for x in long_only}
    CO={(x["band"],x["origin_third"]):x for x in cells_origin}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        contrasts.append({"group":lab,"key":key,
          "ancha72p_menos_estrecha":round(scale*(B["72p"][key]-B["lt20"][key]),3),
          "banda40_60_menos_estrecha":round(scale*(B["40_60"][key]-B["lt20"][key]),3),
          "primer_pase_ancha_menos_estrecha":round(scale*(F["72p"][key]-F["lt20"][key]),3),
          "solo_3mas_ancha_menos_estrecha":round(scale*(L["72p"][key]-L["lt20"][key]),3) if "72p" in L and "lt20" in L else None,
          "nace_defensivo_ancha_menos_estrecha":round(scale*(CO[("72p","Defensivo")][key]-CO[("lt20","Defensivo")][key]),3) if ("72p","Defensivo") in CO and ("lt20","Defensivo") in CO else None,
          "nace_ataque_ancha_menos_estrecha":round(scale*(CO[("72p","Ataque")][key]-CO[("lt20","Ataque")][key]),3) if ("72p","Ataque") in CO and ("lt20","Ataque") in CO else None})
    corrs=[]
    for lab,pairs in (("Ancho mediano vs entropía (bandas)",[(c["width_median"],c["joint_entropy_bits"]) for c in by_band]),
                      ("Entropía vs acierto (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_origin]),
                      ("Entropía vs xT/pase (celdas banda×nacimiento)",[(c["joint_entropy_bits"],c["xt_per_pass"]) for c in cells_origin])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with_pass),
      "limit_label":"SELECCIÓN DECLARADA: ancho = dispersión lateral TOTAL de la posesión (max y − min y de orígenes y destinos de sus pases, cancha de 80), conocida solo al final (look-ahead) y mecánica con la entropía: tocar más canales sube H por construcción y la posesión larga satura el ancho. Distinta de 240 (longitud), 252 (duración), 256 (pases/s) y 260 (progresión neta/pase). Bandas <20/20-40/40-60/60-72/72+ u. Periodo 5 excluido.",
      "method":"Ancho por posesión heredado por cada pase; H(origen,destino) 3x3 por banda; sensibilidades solo primer pase, posesión 3+ pases y cruce con tercio de nacimiento; contraste 72+ menos <20 u."},
      "league":league,"by_band":by_band,"first_pass_only":first,
      "long_only":long_only,"cells_origin":cells_origin,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_width.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass)); print(league)
    print(by_band); print(first); print(long_only); print(cells_origin)
    print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
