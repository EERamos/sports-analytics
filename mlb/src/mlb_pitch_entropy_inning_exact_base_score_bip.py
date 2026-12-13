#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x BASES x MARCADOR (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 323 entrada exacta x bases, 331 entrada exacta x
marcador, 339 triple con outs y 343 triple marcador x outs ya existían; el
TRIPLE entrada exacta (1-9 + extras) x pool de bases (vacías/solo 1ª/RISP)
x pool de marcador (perdiendo 5+/2–4, cerrado |dif|≤1, ganando 2–4/5+,
bat_score_diff) como primaria, con interacción brecha RISP−vacías por
marcador y su pendiente por entrada, no existía. Pools de fase y pares
como puente.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; bases/marcador al contacto
ya seleccionaron turno/bullpen); 150 celdas con muchas chicas (<500)
marcadas; extras 10+ con ghost runner; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_base_score_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_base_score.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("perdiendo5","Perdiendo por 5+"),("perdiendo24","Perdiendo 2–4"),("cerrado","Cerrado |dif|≤1"),("ganando24","Ganando 2–4"),("ganando5","Ganando por 5+")]
OUTS=[("vacias","Vacías"),("solo_1a","Solo 1ª"),("risp","RISP (2ª o 3ª)")]
def pool_of(d):
    return "perdiendo5" if d<=-5 else "perdiendo24" if d<=-2 else "cerrado" if d<=1 else "ganando24" if d<=4 else "ganando5"
def base_of(state):
    return "vacias" if state==(0,0,0) else "solo_1a" if state==(1,0,0) else "risp"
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
                assert {"inning","on_1b","on_2b","on_3b","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); diff=num(r.get("bat_score_diff"))
                state=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if diff is None:
                    excluded["sin_marcador_valido"]+=1; continue
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(int(diff)); pt=r["pitch_type"]; key=(day,pool,base_of(state))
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
                    absent.append({"group":f"{day} · {plab} · {olab}","phase":day,"pool":pool,"bases":outs,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {olab}",cell[key],cx[key],ch[key])
                rec.update({"phase":day,"phase_idx":DAYS.index(day),"pool":pool,"pool_label":plab,
                            "bases":outs,"bases_label":olab,"late":day in DAYS[6:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    C={(c["phase"],c["pool"],c["bases"]):c for c in cells}
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs) if sum(c.values()) else None
    pair_score=[]; pair_bases=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,o) for o,_ in OUTS])
            if rec is None: continue
            pair_score.append({"group":f"{day} · {plab}","phase":day,"pool":pool,"pool_label":plab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        for outs,olab in OUTS:
            rec=pooled([(day,p,outs) for p,_ in POOLS])
            if rec is None: continue
            pair_bases.append({"group":f"{day} · {olab}","phase":day,"bases":outs,"bases_label":olab,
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
                              "bases":outs,"bases_label":olab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def gap(recs,pool,outs): return round(recs[(pool,outs)]["entropy_bits"]-recs[("cerrado",outs)]["entropy_bits"],3) if recs.get((pool,outs)) and recs.get(("cerrado",outs)) else None
    def gap_2outs(recs,pool): return round(recs[(pool,"risp")]["entropy_bits"]-recs[(pool,"vacias")]["entropy_bits"],3)
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for pool in ("ganando5","perdiendo5","cerrado"):
            rec[f"gap_risp_vacias_{pool}"]=round(C[(day,pool,"risp")]["entropy_bits"]-C[(day,pool,"vacias")]["entropy_bits"],3) if (day,pool,"risp") in C and (day,pool,"vacias") in C else None
            rec[f"bip_risp_{pool}"]=C[(day,pool,"risp")]["bip"] if (day,pool,"risp") in C else 0
            rec[f"bip_vacias_{pool}"]=C[(day,pool,"vacias")]["bip"] if (day,pool,"vacias") in C else 0
        for outs,olab in OUTS:
            rec[f"gap_ganando5_cerrado_{outs}"]=round(C[(day,"ganando5",outs)]["entropy_bits"]-C[(day,"cerrado",outs)]["entropy_bits"],3) if (day,"ganando5",outs) in C and (day,"cerrado",outs) in C else None
            rec[f"bip_cerrado_{outs}"]=C[(day,"cerrado",outs)]["bip"] if (day,"cerrado",outs) in C else 0
        rec["interaction_risp_gap_ganando5_menos_cerrado"]=round(rec["gap_risp_vacias_ganando5"]-rec["gap_risp_vacias_cerrado"],3) if rec["gap_risp_vacias_ganando5"] is not None and rec["gap_risp_vacias_cerrado"] is not None else None
        inning_contrasts.append(rec)
    def pgap(recs,pool,bases):
        return round(recs[(pool,bases)]["entropy_bits"]-recs[("cerrado",bases)]["entropy_bits"],3) if recs.get((pool,bases)) and recs.get(("cerrado",bases)) else None
    def bgap(recs,pool):
        return round(recs[(pool,"risp")]["entropy_bits"]-recs[(pool,"vacias")]["entropy_bits"],3) if recs.get((pool,"risp")) and recs.get((pool,"vacias")) else None
    contrasts=[
      {"group":"Brecha ganando 5+ − cerrado por bases y fase (bits, puente)",
       **{f"gap_{h}_{o}":pgap(recs_by_half[h],"ganando5",o) for h,_,_ in HALVES for o,_ in OUTS},
       **{f"interaction_{h}":(round(pgap(recs_by_half[h],"ganando5","risp")-pgap(recs_by_half[h],"ganando5","vacias"),3) if pgap(recs_by_half[h],"ganando5","risp") is not None and pgap(recs_by_half[h],"ganando5","vacias") is not None else None) for h,_,_ in HALVES}},
      {"group":"Brecha RISP − vacías por marcador y fase (bits, puente)",
       **{f"gap_{h}_{p}":bgap(recs_by_half[h],p) for h,_,_ in HALVES for p,_ in POOLS},
       **{f"interaction_{h}":(round(bgap(recs_by_half[h],"ganando5")-bgap(recs_by_half[h],"cerrado"),3) if bgap(recs_by_half[h],"ganando5") is not None and bgap(recs_by_half[h],"cerrado") is not None else None) for h,_,_ in HALVES}},
      {"group":"Pendiente por entrada 1–9 de la brecha RISP − vacías (bits/entrada)",
       **{f"slope_{p}":slope([(i+1,inning_contrasts[i][f"gap_risp_vacias_{p}"]) for i in range(9) if inning_contrasts[i][f"gap_risp_vacias_{p}"] is not None]) for p in ("ganando5","perdiendo5","cerrado")},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_risp_gap_ganando5_menos_cerrado"]) for i in range(9) if inning_contrasts[i]["interaction_risp_gap_ganando5_menos_cerrado"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por marcador×bases (bits)",
       **{f"{p}_{o}":round(C[(DAYS[8],p,o)]["entropy_bits"]-C[(DAYS[0],p,o)]["entropy_bits"],3) for p,_ in POOLS for o,_ in OUTS if (DAYS[8],p,o) in C and (DAYS[0],p,o) in C}}]
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool marcador vs entropía (celdas triple)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Bases vs entropía (celdas triple)",[(dict(vacias=0,solo_1a=1,risp=2)[c["bases"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Triple entrada exacta 1-9 (+extras) x pool de bases (vacías/solo 1ª/RISP) x pool de marcador (bat_score_diff), distinta de 323 (entrada exacta x bases), 331 (entrada exacta x marcador), 339 (triple con outs) y 343 (triple marcador x outs): aquí interacción brecha RISP−vacías por marcador y su pendiente por entrada, con pools de fase y pares como puente. BIP-condicional (sin tomas/whiffs/K/BB): bases/marcador al contacto seleccionaron turno/bullpen; 150 celdas con chicas (<500) marcadas; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x bases x marcador con composición/xwOBA/HR; brecha RISP−vacías por marcador y entrada, interacción ganando 5+ menos cerrado, pendiente OLS 1-9; pools de fase y pares entrada×marcador / entrada×bases como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_score_cells":pair_score,"pair_bases_cells":pair_bases,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_base_score.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
