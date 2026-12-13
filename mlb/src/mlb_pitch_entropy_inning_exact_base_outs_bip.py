#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x BASES x OUTS (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 323 entrada exacta x bases, 327 entrada exacta x outs y
los cruces de fase bases×outs ya existían; el TRIPLE entrada exacta (1-9 +
extras) x pool de bases (vacías/solo 1ª/RISP) x outs (0/1/2) como pieza
primaria, con interacción RISP−vacías por outs y su pendiente por entrada,
no existía. Pools de fase (1-3/4-6/7-9/10+) como puente.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; bases/outs al contacto ya
seleccionaron turno/bullpen); 90 celdas con muchas chicas (<500) marcadas;
extras 10+ con ghost runner; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_base_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_base_outs.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("vacias","Vacías"),("solo_1a","Solo 1ª"),("risp","RISP (2ª o 3ª)")]
OUTS=[(0,"0 outs"),(1,"1 out"),(2,"2 outs")]
def pool_of(state):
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
                assert {"inning","outs_when_up","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); outs=num(r.get("outs_when_up"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if outs is None or outs not in (0,1,2):
                    excluded["sin_outs_validos"]+=1; continue
                state=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(state); pt=r["pitch_type"]; key=(day,pool,int(outs))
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
    # puentes: pares entrada x bases y entrada x outs (pooled desde el triple)
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs)
    pair_base=[]; pair_outs=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,o) for o,_ in OUTS])
            pair_base.append({"group":f"{day} · {plab}","phase":day,"pool":pool,"pool_label":plab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        for outs,olab in OUTS:
            rec=pooled([(day,p,outs) for p,_ in POOLS])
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
                pools.append({"group":f"{half_lab} · {plab} · {olab}","pool_phases":half_key,
                              "pool_phases_label":half_lab,"pool":pool,"pool_label":plab,
                              "outs":outs,"outs_label":olab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def gap_risp(recs,outs): return round(recs[("risp",outs)]["entropy_bits"]-recs[("vacias",outs)]["entropy_bits"],3)
    def gap_2outs(recs,pool): return round(recs[(pool,2)]["entropy_bits"]-recs[(pool,0)]["entropy_bits"],3)
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for outs,olab in OUTS:
            rec[f"gap_risp_vacias_{outs}outs"]=round(C[(day,"risp",outs)]["entropy_bits"]-C[(day,"vacias",outs)]["entropy_bits"],3) if (day,"risp",outs) in C and (day,"vacias",outs) in C else None
            rec[f"bip_risp_{outs}outs"]=C[(day,"risp",outs)]["bip"] if (day,"risp",outs) in C else 0
            rec[f"bip_vacias_{outs}outs"]=C[(day,"vacias",outs)]["bip"] if (day,"vacias",outs) in C else 0
        for pool,plab in POOLS:
            rec[f"gap_2outs_0outs_{pool}"]=round(C[(day,pool,2)]["entropy_bits"]-C[(day,pool,0)]["entropy_bits"],3) if (day,pool,2) in C and (day,pool,0) in C else None
        rec["interaction_risp_gap_2outs_menos_0outs"]=round(rec["gap_risp_vacias_2outs"]-rec["gap_risp_vacias_0outs"],3) if rec["gap_risp_vacias_2outs"] is not None and rec["gap_risp_vacias_0outs"] is not None else None
        inning_contrasts.append(rec)
    contrasts=[
      {"group":"Brecha RISP − vacías por outs y fase (bits, puente)",
       **{f"gap_{h}_{o}outs":gap_risp(recs_by_half[h],o) for h,_,_ in HALVES for o,_ in OUTS},
       **{f"interaction_{h}":round(gap_risp(recs_by_half[h],2)-gap_risp(recs_by_half[h],0),3) for h,_,_ in HALVES},
       "interaction_7_9_menos_1_3":round((gap_risp(recs_by_half["7_9"],2)-gap_risp(recs_by_half["7_9"],0))-(gap_risp(recs_by_half["1_3"],2)-gap_risp(recs_by_half["1_3"],0)),3)},
      {"group":"Brecha 2 outs − 0 outs por bases y fase (bits, puente)",
       **{f"gap_{h}_{p}":gap_2outs(recs_by_half[h],p) for h,_,_ in HALVES for p,_ in POOLS},
       "interaction_risp_menos_vacias_7_9":round(gap_2outs(recs_by_half["7_9"],"risp")-gap_2outs(recs_by_half["7_9"],"vacias"),3),
       "interaction_risp_menos_vacias_1_3":round(gap_2outs(recs_by_half["1_3"],"risp")-gap_2outs(recs_by_half["1_3"],"vacias"),3)},
      {"group":"Pendiente por entrada 1–9 de la brecha RISP − vacías (bits/entrada)",
       **{f"slope_{o}outs":slope([(i+1,inning_contrasts[i][f"gap_risp_vacias_{o}outs"]) for i in range(9) if inning_contrasts[i][f"gap_risp_vacias_{o}outs"] is not None]) for o,_ in OUTS},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_risp_gap_2outs_menos_0outs"]) for i in range(9) if inning_contrasts[i]["interaction_risp_gap_2outs_menos_0outs"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por bases×outs (bits)",
       **{f"{p}_{o}outs":round(C[(DAYS[8],p,o)]["entropy_bits"]-C[(DAYS[0],p,o)]["entropy_bits"],3) for p,_ in POOLS for o,_ in OUTS if (DAYS[8],p,o) in C and (DAYS[0],p,o) in C}}]
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool bases vs entropía (celdas triple)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Triple entrada exacta 1-9 (+extras) x pool de bases (vacías/solo 1ª/RISP) x outs (0/1/2), distinta de 323 (entrada exacta x bases) y 327 (entrada exacta x outs): aquí interacción brecha RISP−vacías por outs y su pendiente por entrada, con pools de fase y pares como puente. BIP-condicional (sin tomas/whiffs/K/BB): bases/outs al contacto seleccionaron turno/bullpen; 90 celdas con chicas (<500) marcadas; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x bases x outs con composición/xwOBA/HR; brecha RISP−vacías por outs y entrada, interacción 2 outs menos 0 outs, pendiente OLS 1-9; pools de fase y pares entrada×bases / entrada×outs como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_base_cells":pair_base,"pair_outs_cells":pair_outs,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_base_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
