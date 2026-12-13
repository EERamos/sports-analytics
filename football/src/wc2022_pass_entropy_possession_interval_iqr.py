#!/usr/bin/env python3
"""
Entropía del pase por IQR DEL INTERVALO de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 388 cubrió la MEDIA del intervalo entre pases, 392
su mediana, 384 su varianza, 396 su máximo, 400 su mínimo y 404 su
rango; el IQR (Q3 menos Q1 de los intervalos, s, cuantil lineal),
bandas <0.5 / [0.5,1.5) / [1.5,3) / ≥3, no existía. Distinto también
del IQR de la LONGITUD del pase ya publicado: aquí manda el ritmo, no
la distancia. El IQR mide la dispersión del centro del ritmo sin que
un solo extremo lo arrastre, heredado por cada pase.
SELECCIÓN/MECÁNICA DECLARADA: solo se conoce al final (look-ahead);
posesión de 1 pase no tiene intervalo y la de 2 tiene un solo intervalo,
así que ambas valen IQR 0 por construcción y cargan la banda <0.5
(sensibilidad sin 1 pase y 5+ pases). Con pocos intervalos el IQR es
grueso y crece con el número de pases (se declara; sensibilidad 5+
pases). El timestamp se reinicia cada periodo: intervalos solo dentro
del periodo inicial.
Sensibilidad: bandas finas, sin 1 pase, solo 1º pase y 5+ pases.
Uso: python3 football/src/wc2022_pass_entropy_possession_interval_iqr.py
Salida: docs/data/wc2022_pass_entropy_possession_interval_iqr.json
Solo stdlib.
"""

from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
GROUPS=[("baja","IQR intervalo <0.5 s"),("media","IQR intervalo [0.5,1.5) s"),("alta","IQR intervalo [1.5,3) s"),("muyalta","IQR intervalo ≥3 s")]
FINE=[("f1","IQR intervalo 0"),("f2","IQR intervalo (0,0.5)"),("f3","IQR intervalo [0.5,1)"),("f4","IQR intervalo [1,1.5)"),("f5","IQR intervalo [1.5,3)"),("f6","IQR intervalo ≥3")]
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
def secs(e):
    h,m,sec=e["timestamp"].split(":"); return int(h)*3600+int(m)*60+float(sec)
def band(v): return "baja" if v<0.5 else "media" if v<1.5 else "alta" if v<3.0 else "muyalta"
def quantile(sv,q):
    if not sv: return 0.0
    pos=q*(len(sv)-1); lo=int(pos); hi=min(lo+1,len(sv)-1)
    return sv[lo]+(sv[hi]-sv[lo])*(pos-lo)
def fine(v): return "f1" if v==0 else "f2" if v<0.5 else "f3" if v<1 else "f4" if v<1.5 else "f5" if v<3.0 else "f6"
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "mean_of_interval_iqr":round(statistics.mean(p["iqr_len"] for p in poss),2) if poss else None,
      "median_of_interval_iqr":round(statistics.median(p["iqr_len"] for p in poss),2) if poss else None,
      "interval_iqr_median":round(statistics.median(p["iqr_len"] for p in poss),3) if poss else None,
      "interval_iqr_mean":round(statistics.mean(p["iqr_len"] for p in poss),2) if poss else None,
      "single_pass_share":round(statistics.mean(p["npass"]==1 for p in poss),4) if poss else None,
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
        for pid,es in by_poss.items():
            passes=[e for e in es if e["type"]["name"]=="Pass"]
            xs=[]; ys=[]; lengths=[]
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
                if loc and end:
                    dx=end[0]-loc[0]; dy=end[1]-loc[1]
                    lengths.append((e.get("pass") or {}).get("length") or (dx*dx+dy*dy)**.5)
            npass=len(passes)
            mu=statistics.mean(lengths) if lengths else 0.0
            if passes:
                fp=passes[0]["period"]
                if len({e["period"] for e in passes})>1: counts["posesiones_cruzan_periodo"]+=1
                ts=[secs(e) for e in passes if e["period"]==fp]
            else:
                ts=[]
            gaps=[b-a for a,b in zip(ts,ts[1:])]
            sg=sorted(gaps); var=(quantile(sg,.75)-quantile(sg,.25)) if gaps else 0.0
            possessions[pid]={"shot":0,"xg":0.0,"var":var,
              "iqr_len":var,"mean_len":mu,
              "perim":(2*((max(ys)-min(ys))+(max(xs)-min(xs)))) if xs else None,
              "width":(max(ys)-min(ys)) if ys else None,"npass":npass}
            for e in es:
                if e["type"]["name"]=="Shot":
                    possessions[pid]["shot"]=1
                    possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); counts["passes"]+=1; ordinal[pid]+=1
            p=possessions[pid]; pp=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=pp.get("end_location") or loc
            completed="outcome" not in pp
            rows.append({"team":e["team"]["name"],"pid":pid,"group":band(p["iqr_len"]),
              "fine":fine(p["iqr_len"]),"ordinal":ordinal[pid],"npass":p["npass"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    poss_with={r["pid"] for r in rows}
    def psel(sel): return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with])}
    def build(key,order,suffix="",filt=None):
        out=[]
        for k,lab in order:
            sel=[r for r in rows if r[key]==k and (filt is None or filt(r))]
            if sel: out.append({"group":lab+suffix,"share_group":k,**profile(sel,psel(sel))})
        return out
    by_group=build("group",GROUPS)
    fine_bands=build("fine",FINE," · banda fina")
    no_single=build("group",GROUPS," · sin posesión de 1 pase",lambda r:r["npass"]>1)
    first=[]; longposs_only=[]
    for k,lab in GROUPS:
        s1=[r for r in rows if r["group"]==k and r["ordinal"]==1]
        first.append({"group":lab+" · solo 1º pase","share_group":k,**profile(s1,psel(s1))})
        s5=[r for r in rows if r["group"]==k and r["npass"]>=5]
        if s5: longposs_only.append({"group":lab+" · posesión 5+ pases","share_group":k,**profile(s5,psel(s5))})
    G={x["share_group"]:x for x in by_group}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100),
                          ("passes_per_possession","Pases/posesión",1)):
        contrasts.append({"group":lab,"key":key,
          "media_menos_baja":round(scale*(G["media"][key]-G["baja"][key]),4 if key=="xt_per_pass" else 3),
          "alta_menos_media":round(scale*(G["alta"][key]-G["media"][key]),4 if key=="xt_per_pass" else 3),
          "muyalta_menos_alta":round(scale*(G["muyalta"][key]-G["alta"][key]),4 if key=="xt_per_pass" else 3),
          "muyalta_menos_baja":round(scale*(G["muyalta"][key]-G["baja"][key]),4 if key=="xt_per_pass" else 3)})
    corrs=[]
    for lab,pairs in (("Mediana de IQR del intervalo vs entropía (bandas finas)",[(c["median_of_interval_iqr"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Perímetro mediano vs entropía (bandas finas)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Pases/posesión vs entropía (bandas finas)",[(c["passes_per_possession"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Entropía vs tiro (bandas finas)",[(c["joint_entropy_bits"],c["shot_possession_pct"]) for c in fine_bands])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    dist=Counter(band(possessions[i]["iqr_len"]) for i in poss_with)
    vars_sorted=sorted(possessions[i]["iqr_len"] for i in poss_with)
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),
      "single_pass_possessions":sum(1 for i in poss_with if possessions[i]["npass"]==1),
      "zero_interval_iqr_possessions":sum(1 for i in poss_with if possessions[i]["iqr_len"]==0),
      "possessions_cross_period":counts.get("posesiones_cruzan_periodo",0),
      "median_of_interval_iqrs":round(statistics.median(vars_sorted),3),
      "interval_iqr_p25":round(vars_sorted[int(.25*(len(vars_sorted)-1))],3),
      "interval_iqr_p75":round(vars_sorted[int(.75*(len(vars_sorted)-1))],3),
      "interval_iqr_band_possessions":{k:dist[k] for k,_ in GROUPS},
      "limit_label":"SELECCIÓN/MECÁNICA DECLARADA: IQR (Q3 menos Q1, cuantil lineal) del intervalo entre pases consecutivos de la posesión, heredado por cada pase; 388 cubrió la media de esos intervalos, 392 su mediana, 384 su varianza, 396 su máximo, 400 su mínimo y 404 su rango, y el IQR de longitud de pase ya existía: aquí manda la dispersión central del ritmo (<0.5 s contra ≥3 s). Solo se conoce al final (look-ahead); posesión de 1 pase y de 2 pases valen IQR 0 por construcción y cargan la banda baja, y con pocos intervalos el IQR es grueso (sensibilidad sin 1 pase y 5+ pases). Intervalos solo dentro del periodo inicial (el timestamp se reinicia); periodo 5 excluido.",
      "method":"Bandas de IQR del intervalo entre pases <0.5 / [0.5,1.5) / [1.5,3) / ≥3 s; H(origen,destino) 3x3 por banda; sensibilidad bandas finas, sin posesión de 1 pase, solo primer pase y posesión 5+ pases; contraste media-baja, alta-media, muyalta-alta y muyalta-baja."},
      "league":league,"by_share_group":by_group,"fine_bands":fine_bands,"no_single_groups":no_single,
      "first_pass_only":first,"longposs_only":longposs_only,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_interval_iqr.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"bands",dict(dist)); print(league)
    print(by_group); print(fine_bands); print(no_single); print(first); print(longposs_only); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
