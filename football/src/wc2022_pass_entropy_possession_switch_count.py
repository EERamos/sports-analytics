#!/usr/bin/env python3
"""
Entropía del pase por NÚMERO DE SWITCHES de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 60 switch |Δy|>=30 y 168 switch estricto (tercio lateral
a tercio lateral opuesto) fueron a nivel pase; 300 fue transición de canal
inicio→fin. Aquí el CONTEO de switches estrictos dentro de la posesión
(0 / 1 / 2+, heredado por cada pase), con sensibilidad |Δy|>=30, conteo
exacto 0/1/2/3+, solo primer pase y posesión 3+ pases.
SELECCIÓN/MECÁNICA DECLARADA: el conteo solo se conoce al final (look-ahead)
y más switches exigen posesiones más largas/anchas; se reportan pases,
perímetro y tiro por grupo. Abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_switch_count.py
Salida: docs/data/wc2022_pass_entropy_possession_switch_count.json
Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
GROUPS=[("0","0 switches"),("1","1 switch"),("2+","2+ switches")]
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
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "switches_per_possession":round(statistics.mean(p["switches"] for p in poss),3) if poss else None,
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
def grp(n): return "0" if n==0 else "1" if n==1 else "2+"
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
            possessions[pid]={"shot":0,"xg":0.0,"switches":switches,"switches30":switches30,
              "perim":(2*((max(ys)-min(ys))+(max(xs)-min(xs)))) if xs else None,
              "width":(max(ys)-min(ys)) if ys else None,"npass":len(passes)}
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
            rows.append({"team":e["team"]["name"],"pid":pid,"group":grp(p["switches"]),
              "exact":str(min(p["switches"],3))+"+" if p["switches"]>=3 else str(p["switches"]),
              "group30":grp(p["switches30"]),"ordinal":ordinal[pid],"npass":p["npass"],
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
            if sel: out.append({"group":lab+suffix,key if key!="group" else "switch_group":k,**profile(sel,psel(sel))})
        return out
    by_group=build("group",GROUPS)
    exact=build("exact",[("0","0 switches"),("1","1 switch"),("2","2 switches"),("3+","3+ switches")]," · exacto")
    dy30=build("group30",[("0","0 switches |Δy|≥30"),("1","1 switch |Δy|≥30"),("2+","2+ switches |Δy|≥30")])
    first=[]; long_only=[]
    for k,lab in GROUPS:
        s1=[r for r in rows if r["group"]==k and r["ordinal"]==1]
        first.append({"group":lab+" · solo 1º pase","switch_group":k,**profile(s1,psel(s1))})
        s3=[r for r in rows if r["group"]==k and r["npass"]>=3]
        if s3: long_only.append({"group":lab+" · posesión 3+ pases","switch_group":k,**profile(s3,psel(s3))})
    G={x["switch_group"]:x for x in by_group}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100),
                          ("passes_per_possession","Pases/posesión",1)):
        contrasts.append({"group":lab,"key":key,
          "uno_menos_cero":round(scale*(G["1"][key]-G["0"][key]),4 if key=="xt_per_pass" else 3),
          "dos_mas_menos_uno":round(scale*(G["2+"][key]-G["1"][key]),4 if key=="xt_per_pass" else 3),
          "dos_mas_menos_cero":round(scale*(G["2+"][key]-G["0"][key]),4 if key=="xt_per_pass" else 3)})
    corrs=[]
    for lab,pairs in (("Switches/posesión vs entropía (conteo exacto)",[(c["switches_per_possession"],c["joint_entropy_bits"]) for c in exact]),
                      ("Perímetro mediano vs entropía (conteo exacto)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in exact]),
                      ("Pases/posesión vs entropía (conteo exacto)",[(c["passes_per_possession"],c["joint_entropy_bits"]) for c in exact]),
                      ("Entropía vs tiro (conteo exacto)",[(c["joint_entropy_bits"],c["shot_possession_pct"]) for c in exact])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    switch_dist=Counter(possessions[i]["switches"] for i in poss_with)
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),
      "strict_switch_passes":sum(possessions[i]["switches"] for i in poss_with),
      "switch_count_distribution":{str(k):switch_dist[k] for k in sorted(switch_dist)},
      "limit_label":"SELECCIÓN/MECÁNICA DECLARADA: conteo de switches estrictos (tercio lateral→opuesto, def. 168; 60 usó |Δy|≥30 a nivel pase y 300 la transición de canal inicio→fin) dentro de la posesión, heredado por cada pase. El conteo solo se conoce al final (look-ahead) y exige posesiones más largas/anchas. Periodo 5 excluido.",
      "method":"Grupos 0/1/2+ switches estrictos por posesión; H(origen,destino) 3×3 por grupo; sensibilidad conteo exacto 0/1/2/3+, |Δy|>=30, solo primer pase y posesión 3+ pases; contraste 1-0, 2+-1 y 2+-0."},
      "league":league,"by_switch_group":by_group,"exact_counts":exact,"dy30_groups":dy30,
      "first_pass_only":first,"long_only":long_only,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_switch_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"dist",dict(sorted(switch_dist.items()))); print(league)
    print(by_group); print(exact); print(dy30); print(first); print(long_only); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
