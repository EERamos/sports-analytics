#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x MARCADOR x MITAD (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 371 conteo x mitad, 367 bases x mitad, 363 outs x mitad,
355 conteo x marcador, 351 conteo x outs, 347 bases x marcador, 343 marcador
x outs (triples) y 331 entrada exacta x marcador ya existían; el TRIPLE
entrada exacta (1-9 + extras) x pool de marcador (perdiendo 5+/2-4, cerrado
|dif|≤1, ganando 2-4/5+, bat_score_diff, pools de 331) x mitad (alta Top /
baja Bot), con brecha ganando/perdiendo 5+ menos cerrado por mitad y brecha
baja menos alta por marcador, no existía.
SELECCIÓN DECLARADA: la baja de la 9ª no se juega si el local va ganando y
termina al tomar ventaja (walk-off), así que baja 9/extras es muestra
seleccionada por marcador — aquí el marcador es el eje, así que celdas
ganando en baja 9/extras pueden ser chicas o ausentes por construcción;
mitad mezcla local/visitante que batea y bullpen; extras con ghost runner.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; marcador extremo mezcla
bullpen de baja palanca); 100 celdas con chicas (<500) marcadas y ausentes
declaradas; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_score_half_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_score_half.json · Solo stdlib.
"""

from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("perdiendo5","Perdiendo por 5+"),("perdiendo24","Perdiendo 2–4"),("cerrado","Cerrado |dif|≤1"),("ganando24","Ganando 2–4"),("ganando5","Ganando por 5+")]
SCORES=[("alta","Parte alta"),("baja","Parte baja")]
def pool_of(d):
    if d<=-5: return "perdiendo5"
    if d<=-2: return "perdiendo24"
    if d<=1: return "cerrado"
    if d<=4: return "ganando24"
    return "ganando5"
def score_of(topbot):
    return "alta" if topbot=="Top" else "baja" if topbot=="Bot" else None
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
    mx,my=statistics.mean(xs),statistics.mean(ys); den=sum((x-mx)**2 for x in xs)
    return round(sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den,4) if den else None
def main():
    cell=defaultdict(Counter); cx=defaultdict(list); ch=defaultdict(list)
    league=Counter(); lx=[]; lh=[]; total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"inning","bat_score_diff","inning_topbot","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); balls=num(r.get("bat_score_diff")); strikes=0
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if balls is None:
                    excluded["sin_marcador_valido"]+=1; continue
                if score_of((r.get("inning_topbot") or "").strip()) is None:
                    excluded["sin_mitad_valida"]+=1; continue
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(int(balls)); score=score_of((r.get("inning_topbot") or "").strip()); pt=r["pitch_type"]; key=(day,pool,score)
                cell[key][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[key].append(hr); lh.append(hr)
                if xw is not None: cx[key].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh); cells=[]; absent=[]
    for day in DAYS:
        for pool,plab in POOLS:
            for score,slab in SCORES:
                key=(day,pool,score)
                if sum(cell[key].values())==0:
                    absent.append({"group":f"{day} · {plab} · {slab}","phase":day,"score_pool":pool,"half":score,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {slab}",cell[key],cx[key],ch[key])
                rec.update({"phase":day,"phase_idx":DAYS.index(day),"score_pool":pool,"score_label":plab,
                            "half":score,"half_label":slab,"late":day in DAYS[6:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    C={(c["phase"],c["score_pool"],c["half"]):c for c in cells}
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs) if sum(c.values()) else None
    pair_score=[]; pair_base=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,s) for s,_ in SCORES])
            if rec: pair_score.append({"group":f"{day} · {plab}","phase":day,"score_pool":pool,"score_label":plab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        for score,slab in SCORES:
            rec=pooled([(day,p,score) for p,_ in POOLS])
            if rec: pair_base.append({"group":f"{day} · {slab}","phase":day,"half":score,"half_label":slab,
                              **{k:v for k,v in rec.items() if k!="group"}})
    HALVES=[("1_3","Entradas 1–3",DAYS[:3]),("4_6","Entradas 4–6",DAYS[3:6]),
            ("7_9","Entradas 7–9",DAYS[6:9]),("10p","Extras 10+",DAYS[9:])]
    pools=[]; recs_by_half={}
    for half_key,half_lab,days in HALVES:
        recs={}
        for pool,plab in POOLS:
            for score,slab in SCORES:
                rec=pooled([(d,pool,score) for d in days]); recs[(pool,score)]=rec
                if rec: pools.append({"group":f"{half_lab} · {plab} · {slab}","pool_phases":half_key,
                              "pool_phases_label":half_lab,"score_pool":pool,"score_label":plab,
                              "half":score,"half_label":slab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def pgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[("cerrado",score)]["entropy_bits"],3) if recs.get((pool,score)) and recs.get(("cerrado",score)) else None
    def sgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[(pool,"alta")]["entropy_bits"],3) if recs.get((pool,score)) and recs.get((pool,"alta")) else None
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for score,_ in SCORES:
            rec[f"gap_ganando5_cerrado_{score}"]=round(C[(day,"ganando5",score)]["entropy_bits"]-C[(day,"cerrado",score)]["entropy_bits"],3) if (day,"ganando5",score) in C and (day,"cerrado",score) in C else None
            rec[f"bip_ganando5_{score}"]=C[(day,"ganando5",score)]["bip"] if (day,"ganando5",score) in C else 0
        for pool,_ in POOLS:
            rec[f"gap_baja_alta_{pool}"]=round(C[(day,pool,"baja")]["entropy_bits"]-C[(day,pool,"alta")]["entropy_bits"],3) if (day,pool,"baja") in C and (day,pool,"alta") in C else None
        a,b=rec["gap_ganando5_cerrado_baja"],rec["gap_ganando5_cerrado_alta"]
        rec["interaction_baja_gap_ganando5_menos_cerrado"]=round(a-b,3) if a is not None and b is not None else None
        inning_contrasts.append(rec)
    contrasts=[
      {"group":"Brecha ganando 5+ − cerrado por mitad y fase (bits, puente)",
       **{f"gap_{h}_{s}":pgap(recs_by_half[h],"ganando5",s) for h,_,_ in HALVES for s,_ in SCORES},
       **{f"interaction_baja_{h}":(round(pgap(recs_by_half[h],"ganando5","baja")-pgap(recs_by_half[h],"ganando5","alta"),3) if pgap(recs_by_half[h],"ganando5","baja") is not None and pgap(recs_by_half[h],"ganando5","alta") is not None else None) for h,_,_ in HALVES}},
      {"group":"Brecha baja − alta por marcador y fase (bits, puente)",
       **{f"gap_{h}_{p}":sgap(recs_by_half[h],p,"baja") for h,_,_ in HALVES for p,_ in POOLS},
       **{f"interaction_{h}":(round(sgap(recs_by_half[h],"ganando5","baja")-sgap(recs_by_half[h],"cerrado","baja"),3) if sgap(recs_by_half[h],"ganando5","baja") is not None and sgap(recs_by_half[h],"cerrado","baja") is not None else None) for h,_,_ in HALVES}},
      {"group":"Pendiente por entrada 1–9 de la brecha baja − alta (bits/entrada)",
       **{f"slope_{p}":slope([(i+1,inning_contrasts[i][f"gap_baja_alta_{p}"]) for i in range(9) if inning_contrasts[i][f"gap_baja_alta_{p}"] is not None]) for p,_ in POOLS},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_baja_gap_ganando5_menos_cerrado"]) for i in range(9) if inning_contrasts[i]["interaction_baja_gap_ganando5_menos_cerrado"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por marcador×mitad (bits)",
       **{f"{p}_{s}":round(C[(DAYS[8],p,s)]["entropy_bits"]-C[(DAYS[0],p,s)]["entropy_bits"],3) for p,_ in POOLS for s,_ in SCORES if (DAYS[8],p,s) in C and (DAYS[0],p,s) in C}}]
    corrs=[]; pool_idx={p:i for i,(p,_) in enumerate(POOLS)}; base_idx={s:i for i,(s,_) in enumerate(SCORES)}
    for name,pairs in (("Marcador vs entropía (celdas triple)",[(pool_idx[c["score_pool"]],c["entropy_bits"]) for c in cells]),
                       ("Mitad vs entropía (celdas triple)",[(base_idx[c["half"]],c["entropy_bits"]) for c in cells]),
                       ("Entrada vs entropía (celdas triple)",[(DAYS.index(c["phase"]),c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas triple)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values()); assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "cells_total":len(cells)+len(absent),
      "limit_label":"Triple entrada exacta 1-9 (+extras) x pool de marcador (bat_score_diff: perdiendo 5+/2-4, cerrado |dif|≤1, ganando 2-4/5+) x mitad (alta Top/baja Bot), distinto de 371 (conteo x mitad), 367 (bases x mitad), 363 (outs x mitad), 355/351/347/343 (triples de marcador con conteo/outs/bases) y 331 (entrada exacta x marcador): aquí brecha ganando/perdiendo 5+ menos cerrado por mitad y brecha baja menos alta por marcador, con pools de fase y pares como puente. SELECCIÓN: la baja de la 9ª no se juega si el local va ganando y termina en walk-off, así que ganando en baja 9/extras es chica o ausente por construcción; extras con ghost runner. BIP-condicional (sin tomas/whiffs/K/BB; marcador extremo mezcla bullpen de baja palanca); 100 celdas con chicas (<500) marcadas y ausentes declaradas; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x marcador x mitad con composición/xwOBA/HR; brecha ganando 5+ menos cerrado por mitad y entrada, brecha baja menos alta por marcador, interacción y pendiente OLS 1-9; pools de fase y pares entrada×marcador / entrada×mitad como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_score_cells":pair_score,"pair_half_cells":pair_base,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_score_half.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
