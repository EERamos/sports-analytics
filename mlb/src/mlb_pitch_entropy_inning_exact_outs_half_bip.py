#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x OUTS x MITAD (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entrada exacta x outs x marcador YA era la 343
(entropia-entrada-exacta-marcador-outs); duplicado verificado. Se pivota a
la MITAD de la entrada (alta Top / baja Bot, inning_topbot), dimensión no
cruzada en triple: 319 entrada exacta x outs y home/away total ya existían;
el TRIPLE entrada exacta (1-9 + extras) x outs (0/1/2) x mitad, con brecha
baja menos alta por outs y brecha 2 outs menos 0 por mitad, no existía.
SELECCIÓN DECLARADA: la baja de la 9ª no se juega si el local va ganando y
termina al tomar ventaja (walk-off), así que baja 9/extras es muestra
seleccionada por marcador; mitad mezcla local/visitante que batea y bullpen.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; outs/mitad al contacto ya
seleccionaron turno/supervivencia/bullpen); 60 celdas con chicas (<500)
marcadas y ausentes declaradas; extras 10+ con ghost runner; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_outs_half_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_outs_half.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("0outs","0 outs"),("1out","1 out"),("2outs","2 outs")]
SCORES=[("alta","Parte alta"),("baja","Parte baja")]
def pool_of(outs):
    return "0outs" if outs==0 else "1out" if outs==1 else "2outs"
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
                assert {"inning","outs_when_up","inning_topbot","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); outs=num(r.get("outs_when_up"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if outs is None or outs not in (0,1,2):
                    excluded["sin_outs_validos"]+=1; continue
                if score_of((r.get("inning_topbot") or "").strip()) is None:
                    excluded["sin_mitad_valida"]+=1; continue
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(int(outs)); score=score_of((r.get("inning_topbot") or "").strip()); pt=r["pitch_type"]; key=(day,pool,score)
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
                    absent.append({"group":f"{day} · {plab} · {slab}","phase":day,"outs":pool,"half":score,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {slab}",cell[key],cx[key],ch[key])
                rec.update({"phase":day,"phase_idx":DAYS.index(day),"outs":pool,"outs_label":plab,
                            "half":score,"half_label":slab,"late":day in DAYS[6:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    C={(c["phase"],c["outs"],c["half"]):c for c in cells}
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs) if sum(c.values()) else None
    pair_count=[]; pair_base=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,s) for s,_ in SCORES])
            if rec: pair_count.append({"group":f"{day} · {plab}","phase":day,"outs":pool,"outs_label":plab,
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
                              "pool_phases_label":half_lab,"outs":pool,"outs_label":plab,
                              "half":score,"half_label":slab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def pgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[("0outs",score)]["entropy_bits"],3) if recs.get((pool,score)) and recs.get(("0outs",score)) else None
    def sgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[(pool,"alta")]["entropy_bits"],3) if recs.get((pool,score)) and recs.get((pool,"alta")) else None
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for score,_ in SCORES:
            rec[f"gap_2outs_0outs_{score}"]=round(C[(day,"2outs",score)]["entropy_bits"]-C[(day,"0outs",score)]["entropy_bits"],3) if (day,"2outs",score) in C and (day,"0outs",score) in C else None
            rec[f"bip_2outs_{score}"]=C[(day,"2outs",score)]["bip"] if (day,"2outs",score) in C else 0
        for pool,_ in POOLS:
            rec[f"gap_baja_alta_{pool}"]=round(C[(day,pool,"baja")]["entropy_bits"]-C[(day,pool,"alta")]["entropy_bits"],3) if (day,pool,"baja") in C and (day,pool,"alta") in C else None
        a,b=rec["gap_2outs_0outs_baja"],rec["gap_2outs_0outs_alta"]
        rec["interaction_baja_gap_2outs_menos_0outs"]=round(a-b,3) if a is not None and b is not None else None
        inning_contrasts.append(rec)
    contrasts=[
      {"group":"Brecha 2 outs − 0 outs por mitad y fase (bits, puente)",
       **{f"gap_{h}_{s}":pgap(recs_by_half[h],"2outs",s) for h,_,_ in HALVES for s,_ in SCORES},
       **{f"interaction_baja_{h}":(round(pgap(recs_by_half[h],"2outs","baja")-pgap(recs_by_half[h],"2outs","alta"),3) if pgap(recs_by_half[h],"2outs","baja") is not None and pgap(recs_by_half[h],"2outs","alta") is not None else None) for h,_,_ in HALVES}},
      {"group":"Brecha baja − alta por outs y fase (bits, puente)",
       **{f"gap_{h}_{p}":sgap(recs_by_half[h],p,"baja") for h,_,_ in HALVES for p,_ in POOLS},
       **{f"interaction_{h}":(round(sgap(recs_by_half[h],"2outs","baja")-sgap(recs_by_half[h],"0outs","baja"),3) if sgap(recs_by_half[h],"2outs","baja") is not None and sgap(recs_by_half[h],"0outs","baja") is not None else None) for h,_,_ in HALVES}},
      {"group":"Pendiente por entrada 1–9 de la brecha baja − alta (bits/entrada)",
       **{f"slope_{p}":slope([(i+1,inning_contrasts[i][f"gap_baja_alta_{p}"]) for i in range(9) if inning_contrasts[i][f"gap_baja_alta_{p}"] is not None]) for p,_ in POOLS},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_baja_gap_2outs_menos_0outs"]) for i in range(9) if inning_contrasts[i]["interaction_baja_gap_2outs_menos_0outs"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por outs×mitad (bits)",
       **{f"{p}_{s}":round(C[(DAYS[8],p,s)]["entropy_bits"]-C[(DAYS[0],p,s)]["entropy_bits"],3) for p,_ in POOLS for s,_ in SCORES if (DAYS[8],p,s) in C and (DAYS[0],p,s) in C}}]
    corrs=[]; pool_idx={p:i for i,(p,_) in enumerate(POOLS)}; base_idx={s:i for i,(s,_) in enumerate(SCORES)}
    for name,pairs in (("Outs vs entropía (celdas triple)",[(pool_idx[c["outs"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"PIVOTE: entrada exacta x outs x marcador ya era la 343; primaria nueva = triple entrada exacta 1-9 (+extras) x outs (0/1/2) x mitad (alta Top/baja Bot), distinto de 319 (entrada exacta x outs) y home/away total: aquí brecha baja menos alta por outs y brecha 2 outs menos 0 por mitad, con pools de fase y pares como puente. SELECCIÓN: la baja de la 9ª no se juega si el local va ganando y termina en walk-off, muestra seleccionada por marcador. BIP-condicional (sin tomas/whiffs/K/BB); 60 celdas con chicas (<500) marcadas y ausentes declaradas; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x outs x mitad con composición/xwOBA/HR; brecha 2 outs menos 0 por mitad y entrada, brecha baja menos alta por outs, interacción y pendiente OLS 1-9; pools de fase y pares entrada×outs / entrada×mitad como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_outs_cells":pair_count,"pair_half_cells":pair_base,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_outs_half.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
