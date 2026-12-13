#!/usr/bin/env python3
"""
Entropía del pase por TASA DE SWITCHES de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 304 fue el CONTEO de switches estrictos por posesión
(0/1/2+); aquí la TASA = switches estrictos / pases de la posesión, en bandas
0 / (0,10%] / (10,20%] / >20%, heredada por cada pase. Distinta de 60/168
(switch a nivel pase) y 300 (transición de canal inicio→fin).
SELECCIÓN/MECÁNICA DECLARADA: la tasa solo se conoce al final (look-ahead) y
una tasa alta exige posesiones CORTAS (1 switch en pocos pases la dispara);
se reportan pases, perímetro y tiro por banda. Sensibilidad: bandas finas,
tasa |Δy|>=30, solo primer pase y posesión 5+ pases (donde la tasa no es
trivial). Abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_switch_rate.py
Salida: docs/data/wc2022_pass_entropy_possession_switch_rate.json
Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
GROUPS=[("0","Tasa 0"),("baja","Tasa (0,10%]"),("media","Tasa (10,20%]"),("alta","Tasa >20%")]
FINE=[("0","Tasa 0"),("f1","Tasa (0,5%]"),("f2","Tasa (5,10%]"),("media","Tasa (10,20%]"),("alta","Tasa >20%")]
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
def band(r): return "0" if r==0 else "baja" if r<=0.10 else "media" if r<=0.20 else "alta"
def fine(r): return "0" if r==0 else "f1" if r<=0.05 else "f2" if r<=0.10 else "media" if r<=0.20 else "alta"
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "switches_per_possession":round(statistics.mean(p["switches"] for p in poss),3) if poss else None,
      "switch_rate_mean":round(statistics.mean(p["rate"] for p in poss),4) if poss else None,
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
            xs=[]; ys=[]; switches=0; switches30=0
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
                if loc and end:
                    if {channel(loc[1]),channel(end[1])}=={"Canal A","Canal B"}: switches+=1
                    if abs(end[1]-loc[1])>=30: switches30+=1
            npass=len(passes)
            possessions[pid]={"shot":0,"xg":0.0,"switches":switches,"switches30":switches30,
              "rate":switches/npass if npass else 0.0,"rate30":switches30/npass if npass else 0.0,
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
            rows.append({"team":e["team"]["name"],"pid":pid,"group":band(p["rate"]),
              "fine":fine(p["rate"]),"group30":band(p["rate30"]),
              "ordinal":ordinal[pid],"npass":p["npass"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    poss_with={r["pid"] for r in rows}
    def psel(sel): return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with])}
    def build(key,order,suffix=""):
        out=[]
        for k,lab in order:
            sel=[r for r in rows if r[key]==k]
            if sel: out.append({"group":lab+suffix,"rate_group":k,**profile(sel,psel(sel))})
        return out
    by_group=build("group",GROUPS)
    fine_bands=build("fine",FINE," · banda fina")
    dy30=build("group30",[(k,lab+" |Δy|≥30") for k,lab in GROUPS])
    first=[]; long_only=[]
    for k,lab in GROUPS:
        s1=[r for r in rows if r["group"]==k and r["ordinal"]==1]
        first.append({"group":lab+" · solo 1º pase","rate_group":k,**profile(s1,psel(s1))})
        s5=[r for r in rows if r["group"]==k and r["npass"]>=5]
        if s5: long_only.append({"group":lab+" · posesión 5+ pases","rate_group":k,**profile(s5,psel(s5))})
    G={x["rate_group"]:x for x in by_group}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100),
                          ("passes_per_possession","Pases/posesión",1)):
        contrasts.append({"group":lab,"key":key,
          "baja_menos_cero":round(scale*(G["baja"][key]-G["0"][key]),4 if key=="xt_per_pass" else 3),
          "media_menos_baja":round(scale*(G["media"][key]-G["baja"][key]),4 if key=="xt_per_pass" else 3),
          "alta_menos_media":round(scale*(G["alta"][key]-G["media"][key]),4 if key=="xt_per_pass" else 3),
          "alta_menos_cero":round(scale*(G["alta"][key]-G["0"][key]),4 if key=="xt_per_pass" else 3)})
    corrs=[]
    for lab,pairs in (("Tasa media vs entropía (bandas finas)",[(c["switch_rate_mean"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Perímetro mediano vs entropía (bandas finas)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Pases/posesión vs entropía (bandas finas)",[(c["passes_per_possession"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Entropía vs tiro (bandas finas)",[(c["joint_entropy_bits"],c["shot_possession_pct"]) for c in fine_bands])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    rate_dist=Counter(band(possessions[i]["rate"]) for i in poss_with)
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),
      "strict_switch_passes":sum(possessions[i]["switches"] for i in poss_with),
      "rate_band_possessions":{k:rate_dist[k] for k,_ in GROUPS},
      "limit_label":"SELECCIÓN/MECÁNICA DECLARADA: tasa = switches estrictos (tercio lateral→opuesto, def. 168) / pases de la posesión, heredada por cada pase; distinta del conteo 0/1/2+ de 304. La tasa solo se conoce al final (look-ahead) y una tasa alta exige posesiones cortas. Periodo 5 excluido.",
      "method":"Bandas de tasa 0 / (0,10%] / (10,20%] / >20%; H(origen,destino) 3×3 por banda; sensibilidad bandas finas, tasa |Δy|>=30, solo primer pase y posesión 5+ pases; contraste baja-0, media-baja, alta-media y alta-0."},
      "league":league,"by_rate_group":by_group,"fine_bands":fine_bands,"dy30_groups":dy30,
      "first_pass_only":first,"long_only":long_only,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_switch_rate.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"bands",dict(rate_dist)); print(league)
    print(by_group); print(fine_bands); print(dy30); print(first); print(long_only); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
