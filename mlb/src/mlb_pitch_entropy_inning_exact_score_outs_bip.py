#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x MARCADOR x OUTS (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 331 entrada exacta x marcador, 327 entrada exacta x
outs y 339 triple entrada exacta x bases x outs ya existían; el TRIPLE
entrada exacta (1-9 + extras) x pool de marcador (perdiendo 5+/2–4, cerrado
|dif|≤1, ganando 2–4/5+, bat_score_diff) x outs (0/1/2) como primaria, con
interacción brecha ganando 5+ − cerrado por outs y su pendiente por entrada,
no existía. Pools de fase y pares como puente.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; marcador/outs al contacto ya
seleccionaron turno/bullpen); 150 celdas con muchas chicas (<500) marcadas;
extras 10+ con ghost runner; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_score_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_score_outs.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("perdiendo5","Perdiendo por 5+"),("perdiendo24","Perdiendo 2–4"),("cerrado","Cerrado |dif|≤1"),("ganando24","Ganando 2–4"),("ganando5","Ganando por 5+")]
OUTS=[(0,"0 outs"),(1,"1 out"),(2,"2 outs")]
def pool_of(d):
    return "perdiendo5" if d<=-5 else "perdiendo24" if d<=-2 else "cerrado" if d<=1 else "ganando24" if d<=4 else "ganando5"
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def row(label,counter,xws,hrs):
    n=sum(counter.values()); h=entropy(counter); top=counter.most_common(1)[0]
    return {"group":label,"bip":n,"entropy_bits":round(h,3),"effective_types":round(2**h,2),
      "top_type":top[0],"top_share":round(top[1]/n,4),
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None,
      "hr_share":round(statistics.mean(hrs),4) if hrs else None}
def slope(points):
    xs=[q[0] for q in points]; ys=[q[1] for q in points]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=sum((x-mx)**2 for x in xs)
    return round(sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den,4) if den else None
def main():
    cell=defaultdict(Counter); cx=defaultdict(list); ch=defaultdict(list)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"inning","outs_when_up","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); outs=num(r.get("outs_when_up")); diff=num(r.get("bat_score_diff"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if outs is None or outs not in (0,1,2):
                    excluded["sin_outs_validos"]+=1; continue
                if diff is None:
                    excluded["sin_marcador_valido"]+=1; continue
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(int(diff)); pt=r["pitch_type"]; key=(day,pool,int(outs))
                cell[key][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[key].append(hr); lh.append(hr)
                if xw is not None: cx[key].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for pool,plab in POOLS:
            for outs,olab in OUTS:
                key=(day,pool,outs)
                if sum(cell[key].values())==0:
                    absent.append({"group":f"{day} · {plab} · {olab}","phase":day,"pool":pool,"outs":outs,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {olab}",cell[key],cx[key],ch[key])
                rec.update({"phase":day,"phase_idx":DAYS.index(day),"pool":pool,"pool_label":plab,
                            "outs":outs,"outs_label":olab,"late":day in DAYS[6:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    C={(c["phase"],c["pool"],c["outs"]):c for c in cells}
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs) if sum(c.values()) else None
    pair_score=[]; pair_outs=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,o) for o,_ in OUTS])
            if rec is None: continue
            pair_score.append({"group":f"{day} · {plab}","phase":day,"pool":pool,"pool_label":plab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        for outs,olab in OUTS:
            rec=pooled([(day,p,outs) for p,_ in POOLS])
            if rec is None: continue
            pair_outs.append({"group":f"{day} · {olab}","phase":day,"outs":outs,"outs_label":olab,
                              **{k:v for k,v in rec.items() if k!="group"}})
    HALVES=[("1_3","Entradas 1–3",DAYS[:3]),("4_6","Entradas 4–6",DAYS[3:6]),
            ("7_9","Entradas 7–9",DAYS[6:9]),("10p","Extras 10+",DAYS[9:])]
    pools=[]; recs_by_half={}
    for half_key,half_lab,days in HALVES:
        recs={}
        for pool,plab in POOLS:
            for outs,olab in OUTS:
                rec=pooled([(d,pool,outs) for d in days]); recs[(pool,outs)]=rec
                if rec is None: continue
                pools.append({"group":f"{half_lab} · {plab} · {olab}","pool_phases":half_key,
                              "pool_phases_label":half_lab,"pool":pool,"pool_label":plab,
                              "outs":outs,"outs_label":olab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def gap(recs,pool,outs): return round(recs[(pool,outs)]["entropy_bits"]-recs[("cerrado",outs)]["entropy_bits"],3) if recs.get((pool,outs)) and recs.get(("cerrado",outs)) else None
    def gap_2outs(recs,pool): return round(recs[(pool,2)]["entropy_bits"]-recs[(pool,0)]["entropy_bits"],3)
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for pool in ("ganando5","perdiendo5"):
            for outs,olab in OUTS:
                rec[f"gap_{pool}_cerrado_{outs}outs"]=round(C[(day,pool,outs)]["entropy_bits"]-C[(day,"cerrado",outs)]["entropy_bits"],3) if (day,pool,outs) in C and (day,"cerrado",outs) in C else None
                rec[f"bip_{pool}_{outs}outs"]=C[(day,pool,outs)]["bip"] if (day,pool,outs) in C else 0
            rec[f"interaction_{pool}_gap_2outs_menos_0outs"]=round(rec[f"gap_{pool}_cerrado_2outs"]-rec[f"gap_{pool}_cerrado_0outs"],3) if rec[f"gap_{pool}_cerrado_2outs"] is not None and rec[f"gap_{pool}_cerrado_0outs"] is not None else None
        for outs,olab in OUTS:
            rec[f"bip_cerrado_{outs}outs"]=C[(day,"cerrado",outs)]["bip"] if (day,"cerrado",outs) in C else 0
        inning_contrasts.append(rec)
    contrasts=[
      {"group":"Brecha ganando 5+ − cerrado por outs y fase (bits, puente)",
       **{f"gap_{h}_{o}outs":gap(recs_by_half[h],"ganando5",o) for h,_,_ in HALVES for o,_ in OUTS},
       **{f"interaction_{h}":(round(gap(recs_by_half[h],"ganando5",2)-gap(recs_by_half[h],"ganando5",0),3) if gap(recs_by_half[h],"ganando5",2) is not None and gap(recs_by_half[h],"ganando5",0) is not None else None) for h,_,_ in HALVES},
       "interaction_7_9_menos_1_3":round((gap(recs_by_half["7_9"],"ganando5",2)-gap(recs_by_half["7_9"],"ganando5",0))-(gap(recs_by_half["1_3"],"ganando5",2)-gap(recs_by_half["1_3"],"ganando5",0)),3)},
      {"group":"Brecha perdiendo 5+ − cerrado por outs y fase (bits, puente)",
       **{f"gap_{h}_{o}outs":gap(recs_by_half[h],"perdiendo5",o) for h,_,_ in HALVES for o,_ in OUTS},
       **{f"interaction_{h}":(round(gap(recs_by_half[h],"perdiendo5",2)-gap(recs_by_half[h],"perdiendo5",0),3) if gap(recs_by_half[h],"perdiendo5",2) is not None and gap(recs_by_half[h],"perdiendo5",0) is not None else None) for h,_,_ in HALVES}},
      {"group":"Pendiente por entrada 1–9 de la brecha ganando 5+ − cerrado (bits/entrada)",
       **{f"slope_{o}outs":slope([(i+1,inning_contrasts[i][f"gap_ganando5_cerrado_{o}outs"]) for i in range(9) if inning_contrasts[i][f"gap_ganando5_cerrado_{o}outs"] is not None]) for o,_ in OUTS},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_ganando5_gap_2outs_menos_0outs"]) for i in range(9) if inning_contrasts[i]["interaction_ganando5_gap_2outs_menos_0outs"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por marcador×outs (bits)",
       **{f"{p}_{o}outs":round(C[(DAYS[8],p,o)]["entropy_bits"]-C[(DAYS[0],p,o)]["entropy_bits"],3) for p,_ in POOLS for o,_ in OUTS if (DAYS[8],p,o) in C and (DAYS[0],p,o) in C}}]
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool marcador vs entropía (celdas triple)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Outs vs entropía (celdas triple)",[(c["outs"],c["entropy_bits"]) for c in cells]),
                       ("Entrada vs entropía (celdas triple)",[(DAYS.index(c["phase"]),c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas triple)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "cells_total":len(cells)+len(absent),
      "limit_label":"Triple entrada exacta 1-9 (+extras) x pool de marcador (bat_score_diff) x outs (0/1/2), distinta de 331 (entrada exacta x marcador), 327 (entrada exacta x outs) y 339 (triple con bases): aquí interacción brecha ganando/perdiendo 5+ − cerrado por outs y su pendiente por entrada, con pools de fase y pares como puente. BIP-condicional (sin tomas/whiffs/K/BB): marcador/outs al contacto seleccionaron turno/bullpen; 150 celdas con chicas (<500) marcadas; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x marcador x outs con composición/xwOBA/HR; brecha ganando/perdiendo 5+ − cerrado por outs y entrada, interacción 2 outs menos 0 outs, pendiente OLS 1-9; pools de fase y pares entrada×marcador / entrada×outs como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_score_cells":pair_score,"pair_outs_cells":pair_outs,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_score_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
