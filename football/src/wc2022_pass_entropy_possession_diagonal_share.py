#!/usr/bin/env python3
"""
Entropía del pase por CUOTA DIAGONAL de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 172 fue diagonal larga a nivel pase (≥35, |Δy| 20–29),
180 lateral dominante, 312/316/320 cuotas atrás/adelante/lateral DE LA
POSESIÓN; cuota DIAGONAL de la posesión no existía. Aquí pase diagonal =
ángulo 30–60° contra el eje longitudinal (0.577≤|Δy|/|Δx|≤1.732, Δx≠0;
21,145 pases, 30.86%, de ellos 13,349 hacia adelante), cuota por posesión
(mediana 27.3%), bandas <15% / [15,30%) / [30,45%) / ≥45%, heredada.
SELECCIÓN/MECÁNICA DECLARADA: la cuota solo se conoce al final (look-ahead);
≥45% exige posesiones que cambian de carril en diagonal y <15% posesiones
rectas o cortas; se reportan pases, perímetro y tiro por banda.
Sensibilidad: bandas finas, diagonal estrecha 40–50° (0.839–1.192),
solo primer pase y posesión 5+ pases.
Uso: python3 football/src/wc2022_pass_entropy_possession_diagonal_share.py
Salida: docs/data/wc2022_pass_entropy_possession_diagonal_share.json
Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
GROUPS=[("baja","Cuota diagonal <15%"),("media","Cuota diagonal [15,30%)"),("alta","Cuota diagonal [30,45%)"),("muyalta","Cuota diagonal ≥45%")]
FINE=[("f1","Cuota diagonal <10%"),("f2","Cuota diagonal [10,20%)"),("f3","Cuota diagonal [20,35%)"),("f4","Cuota diagonal [35,50%)"),("alta","Cuota diagonal ≥50%")]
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
def band(r): return "baja" if r<0.15 else "media" if r<0.30 else "alta" if r<0.45 else "muyalta"
def fine(r): return "f1" if r<0.10 else "f2" if r<0.20 else "f3" if r<0.35 else "f4" if r<0.50 else "alta"
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "diagonal_per_possession":round(statistics.mean(p["diagonal"] for p in poss),3) if poss else None,
      "diagonal_share_mean":round(statistics.mean(p["share"] for p in poss),4) if poss else None,
      "diagonal_pass_share":round(statistics.mean(r["diagonal"] for r in sel),4),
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
            xs=[]; ys=[]; diagonal=0; forward=0; backward=0; strict=0; fdiag=0
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
                if loc and end:
                    dx=end[0]-loc[0]; dy=end[1]-loc[1]
                    if dx!=0 and 0.577350269<=abs(dy)/abs(dx)<=1.732050808:
                        diagonal+=1
                        if dx>0: fdiag+=1
                    if dx>0: forward+=1
                    if dx<0: backward+=1
                    if dx!=0 and 0.839099631<=abs(dy)/abs(dx)<=1.191753593: strict+=1
            npass=len(passes)
            possessions[pid]={"shot":0,"xg":0.0,"diagonal":diagonal,"forward":forward,"backward":backward,"strict":strict,"fdiag":fdiag,
              "share":diagonal/npass if npass else 0.0,"share_strict":strict/npass if npass else 0.0,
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
            rows.append({"team":e["team"]["name"],"pid":pid,"group":band(p["share"]),
              "fine":fine(p["share"]),"group_strict":band(p["share_strict"]),
              "ordinal":ordinal[pid],"npass":p["npass"],
              "diagonal":1 if (end[0]-loc[0])!=0 and 0.577350269<=abs(end[1]-loc[1])/abs(end[0]-loc[0])<=1.732050808 else 0,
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
            if sel: out.append({"group":lab+suffix,"share_group":k,**profile(sel,psel(sel))})
        return out
    by_group=build("group",GROUPS)
    fine_bands=build("fine",FINE," · banda fina")
    strict_groups=build("group_strict",[(k,lab+" estrecha 40–50°") for k,lab in GROUPS])
    first=[]; long_only=[]
    for k,lab in GROUPS:
        s1=[r for r in rows if r["group"]==k and r["ordinal"]==1]
        first.append({"group":lab+" · solo 1º pase","share_group":k,**profile(s1,psel(s1))})
        s5=[r for r in rows if r["group"]==k and r["npass"]>=5]
        if s5: long_only.append({"group":lab+" · posesión 5+ pases","share_group":k,**profile(s5,psel(s5))})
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
    for lab,pairs in (("Cuota media vs entropía (bandas finas)",[(c["diagonal_share_mean"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Perímetro mediano vs entropía (bandas finas)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Pases/posesión vs entropía (bandas finas)",[(c["passes_per_possession"],c["joint_entropy_bits"]) for c in fine_bands]),
                      ("Entropía vs tiro (bandas finas)",[(c["joint_entropy_bits"],c["shot_possession_pct"]) for c in fine_bands])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    share_dist=Counter(band(possessions[i]["share"]) for i in poss_with)
    shares=sorted(possessions[i]["share"] for i in poss_with)
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),
      "diagonal_passes":sum(possessions[i]["diagonal"] for i in poss_with),
      "forward_diagonal_passes":sum(possessions[i]["fdiag"] for i in poss_with),
      "forward_passes":sum(possessions[i]["forward"] for i in poss_with),
      "backward_passes":sum(possessions[i]["backward"] for i in poss_with),
      "exact_lateral_passes":counts["passes"]-sum(possessions[i]["forward"]+possessions[i]["backward"] for i in poss_with),
      "narrow_diagonal_passes":sum(possessions[i]["strict"] for i in poss_with),
      "share_full_possessions":sum(1 for i in poss_with if possessions[i]["share"]==1),
      "share_median":round(statistics.median(shares),4),
      "share_band_possessions":{k:share_dist[k] for k,_ in GROUPS},
      "limit_label":"SELECCIÓN/MECÁNICA DECLARADA: cuota = pases diagonales (ángulo 30–60° contra el eje longitudinal, 0.577≤|Δy|/|Δx|≤1.732; 21,145 pases, 30.86%, 13,349 hacia adelante) entre pases de la posesión, heredada por cada pase; distinta de 172 (diagonal larga a nivel pase) y de 312/316/320 (cuotas atrás/adelante/lateral). Mediana de cuota 27.3%. La cuota solo se conoce al final (look-ahead). Periodo 5 excluido.",
      "method":"Bandas de cuota diagonal <15% / [15,30%) / [30,45%) / ≥45% (mediana 27.3%); H(origen,destino) 3×3 por banda; sensibilidad bandas finas, diagonal estrecha 40–50°, solo primer pase y posesión 5+ pases; contraste media-baja, alta-media, muyalta-alta y muyalta-baja."},
      "league":league,"by_share_group":by_group,"fine_bands":fine_bands,"strict_groups":strict_groups,
      "first_pass_only":first,"long_only":long_only,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_diagonal_share.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"bands",dict(share_dist)); print(league)
    print(by_group); print(fine_bands); print(strict_groups); print(first); print(long_only); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
