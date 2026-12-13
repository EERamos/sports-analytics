#!/usr/bin/env python3
"""
Entropía del pase por CUOTA MEDIA (10–<30) de la posesión — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 328 cuota larga (30+) y 332 cuota corta (<10) DE LA
POSESIÓN ya existían, igual que 312/316/320/324; la cuota MEDIA (pases de
longitud 10–<30 entre pases de la posesión) no existía como pieza: es el
residuo 1−corta−larga, pero sus bandas y su mapa no son los de ninguna de
las dos (declarado). Bandas <35% / [35,55%) / [55,75%) / ≥75%, heredada.
SELECCIÓN/MECÁNICA DECLARADA: la cuota solo se conoce al final (look-ahead);
<35% mezcla posesiones de extremos (cortas o largas) y ≥75% selecciona
posesiones de pase estándar; se reportan pases, perímetro y tiro por banda.
Sensibilidad: bandas finas, media estrecha 12–<25, solo 1º pase y 5+ pases.
Uso: python3 football/src/wc2022_pass_entropy_possession_medium_share.py
Salida: docs/data/wc2022_pass_entropy_possession_medium_share.json
Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
GROUPS=[("baja","Cuota media <35%"),("media","Cuota media [35,55%)"),("alta","Cuota media [55,75%)"),("muyalta","Cuota media ≥75%")]
FINE=[("f1","Cuota media <25%"),("f2","Cuota media [25,45%)"),("f3","Cuota media [45,60%)"),("f4","Cuota media [60,80%)"),("alta","Cuota media ≥80%")]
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
def band(r): return "baja" if r<0.35 else "media" if r<0.55 else "alta" if r<0.75 else "muyalta"
def fine(r): return "f1" if r<0.25 else "f2" if r<0.45 else "f3" if r<0.60 else "f4" if r<0.80 else "alta"
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "width_median":round(statistics.median(p["width"] for p in poss),1) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "medium_per_possession":round(statistics.mean(p["medium"] for p in poss),3) if poss else None,
      "medium_share_mean":round(statistics.mean(p["share"] for p in poss),4) if poss else None,
      "medium_pass_share":round(statistics.mean(r["medium"] for r in sel),4),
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
            xs=[]; ys=[]; long=0; forward=0; backward=0; strict=0; flong=0
            for e in passes:
                loc=e.get("location"); end=(e.get("pass") or {}).get("end_location")
                for pt in (loc,end):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
                if loc and end:
                    dx=end[0]-loc[0]; dy=end[1]-loc[1]
                    length=(e.get("pass") or {}).get("length") or (dx*dx+dy*dy)**.5
                    if 10<=length<30:
                        long+=1
                        if dx>0: flong+=1
                    if dx>0: forward+=1
                    if dx<0: backward+=1
                    if 12<=length<25: strict+=1
            npass=len(passes)
            possessions[pid]={"shot":0,"xg":0.0,"medium":long,"forward":forward,"backward":backward,"strict":strict,"flong":flong,
              "share":long/npass if npass else 0.0,"share_strict":strict/npass if npass else 0.0,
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
              "medium":1 if 10<=((pp.get("length") or ((end[0]-loc[0])**2+(end[1]-loc[1])**2)**.5))<30 else 0,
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
    strict_groups=build("group_strict",[(k,lab+" · media estrecha 12–<25") for k,lab in GROUPS])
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
    for lab,pairs in (("Cuota media vs entropía (bandas finas)",[(c["medium_share_mean"],c["joint_entropy_bits"]) for c in fine_bands]),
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
      "medium_passes":sum(possessions[i]["medium"] for i in poss_with),
      "forward_medium_passes":sum(possessions[i]["flong"] for i in poss_with),
      "forward_passes":sum(possessions[i]["forward"] for i in poss_with),
      "backward_passes":sum(possessions[i]["backward"] for i in poss_with),
      "exact_lateral_passes":counts["passes"]-sum(possessions[i]["forward"]+possessions[i]["backward"] for i in poss_with),
      "narrow_medium_passes":sum(possessions[i]["strict"] for i in poss_with),
      "share_full_possessions":sum(1 for i in poss_with if possessions[i]["share"]==1),
      "share_median":round(statistics.median(shares),4),
      "share_band_possessions":{k:share_dist[k] for k,_ in GROUPS},
      "limit_label":"SELECCIÓN/MECÁNICA DECLARADA: cuota = pases medios (longitud 10–<30, pass.length) entre pases de la posesión, heredada por cada pase; distinta de 328 (cuota larga 30+) y 332 (cuota corta <10) y de 312/316/320/324: es el residuo 1−corta−larga, declarado, pero con bandas propias. La cuota solo se conoce al final (look-ahead): <35% mezcla extremos y ≥75% selecciona pase estándar. Periodo 5 excluido.",
      "method":"Bandas de cuota media <35% / [35,55%) / [55,75%) / ≥75%; H(origen,destino) 3x3 por banda; sensibilidad bandas finas, media estrecha 12–<25, solo primer pase y posesión 5+ pases; contraste media-baja, alta-media, muyalta-alta y muyalta-baja."},
      "league":league,"by_share_group":by_group,"fine_bands":fine_bands,"strict_groups":strict_groups,
      "first_pass_only":first,"longposs_only":longposs_only,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_medium_share.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"bands",dict(share_dist)); print(league)
    print(by_group); print(fine_bands); print(strict_groups); print(first); print(longposs_only); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
