#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x CONTEO x PLATOON (triple), BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 383 entrada exacta x bases x platoon, 379 marcador x
platoon, entrada exacta x conteo sin platoon y conteo x bases ya existían; el
TRIPLE entrada exacta (1-9 + extras) x pool de conteo al contacto (2 strikes /
bateador 2-0,3-0,3-1 / temprano-neutro) x platoon (mismo lado stand=p_throws
contra lado contrario), con brecha 2 strikes menos temprano por platoon y
brecha contrario menos mismo por conteo, no existía.
SELECCIÓN DECLARADA: el conteo al contacto seleccionó swing (BIP-condicional)
y el platoon mezcla quién batea/lanza (switch-hitters, bullpen de matchup).
Límites: BIP-condicional (sin tomas/whiffs/K/BB); 60 celdas con chicas
(<500) marcadas y ausentes declaradas; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_count_platoon_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_count_platoon.json · Solo stdlib.
"""

from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
POOLS=[("temprano","Temprano-neutro"),("bateador","Bateador (2-0/3-0/3-1)"),("dos_strikes","2 strikes")]
SCORES=[("mismo","Mismo lado"),("contrario","Lado contrario")]
def pool_of(balls,strikes):
    return "dos_strikes" if strikes==2 else "bateador" if (balls,strikes) in ((2,0),(3,0),(3,1)) else "temprano"
def score_of(stand,p_throws):
    s=(stand or "").strip().upper(); p=(p_throws or "").strip().upper()
    if s not in ("L","R") or p not in ("L","R"): return None
    return "mismo" if s==p else "contrario"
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
                assert {"inning","balls","strikes","stand","p_throws","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                balls=num(r.get("balls")); strikes=num(r.get("strikes"))
                if balls is None or strikes is None or not (0<=balls<=3 and 0<=strikes<=2):
                    excluded["sin_conteo_valido"]+=1; continue
                if score_of(r.get("stand"),r.get("p_throws")) is None:
                    excluded["sin_platoon_valido"]+=1; continue
                inn=int(inn); day=DAYS[inn-1] if inn<=9 else DAYS[9]
                pool=pool_of(int(balls),int(strikes)); score=score_of(r.get("stand"),r.get("p_throws")); pt=r["pitch_type"]; key=(day,pool,score)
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
                    absent.append({"group":f"{day} · {plab} · {slab}","phase":day,"count_pool":pool,"platoon":score,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {slab}",cell[key],cx[key],ch[key])
                rec.update({"phase":day,"phase_idx":DAYS.index(day),"count_pool":pool,"count_label":plab,
                            "platoon":score,"platoon_label":slab,"late":day in DAYS[6:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    C={(c["phase"],c["count_pool"],c["platoon"]):c for c in cells}
    def pooled(keys):
        c=Counter(); xs=[]; hs=[]
        for k in keys: c.update(cell[k]); xs+=cx[k]; hs+=ch[k]
        return row("pool",c,xs,hs) if sum(c.values()) else None
    pair_score=[]; pair_base=[]
    for day in DAYS:
        for pool,plab in POOLS:
            rec=pooled([(day,pool,s) for s,_ in SCORES])
            if rec: pair_score.append({"group":f"{day} · {plab}","phase":day,"count_pool":pool,"count_label":plab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        for score,slab in SCORES:
            rec=pooled([(day,p,score) for p,_ in POOLS])
            if rec: pair_base.append({"group":f"{day} · {slab}","phase":day,"platoon":score,"platoon_label":slab,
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
                              "pool_phases_label":half_lab,"count_pool":pool,"count_label":plab,
                              "platoon":score,"platoon_label":slab,
                              **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def pgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[("temprano",score)]["entropy_bits"],3) if recs.get((pool,score)) and recs.get(("temprano",score)) else None
    def sgap(recs,pool,score):
        return round(recs[(pool,score)]["entropy_bits"]-recs[(pool,"mismo")]["entropy_bits"],3) if recs.get((pool,score)) and recs.get((pool,"mismo")) else None
    inning_contrasts=[]
    for day in DAYS:
        rec={"group":day,"phase":day,"phase_idx":DAYS.index(day),"late":day in DAYS[6:]}
        for score,_ in SCORES:
            rec[f"gap_dos_strikes_temprano_{score}"]=round(C[(day,"dos_strikes",score)]["entropy_bits"]-C[(day,"temprano",score)]["entropy_bits"],3) if (day,"dos_strikes",score) in C and (day,"temprano",score) in C else None
            rec[f"bip_dos_strikes_{score}"]=C[(day,"dos_strikes",score)]["bip"] if (day,"dos_strikes",score) in C else 0
        for pool,_ in POOLS:
            rec[f"gap_contrario_mismo_{pool}"]=round(C[(day,pool,"contrario")]["entropy_bits"]-C[(day,pool,"mismo")]["entropy_bits"],3) if (day,pool,"contrario") in C and (day,pool,"mismo") in C else None
        a,b=rec["gap_dos_strikes_temprano_contrario"],rec["gap_dos_strikes_temprano_mismo"]
        rec["interaction_contrario_gap_dos_strikes_menos_temprano"]=round(a-b,3) if a is not None and b is not None else None
        inning_contrasts.append(rec)
    contrasts=[
      {"group":"Brecha 2 strikes − temprano por platoon y fase (bits, puente)",
       **{f"gap_{h}_{s}":pgap(recs_by_half[h],"dos_strikes",s) for h,_,_ in HALVES for s,_ in SCORES},
       **{f"interaction_contrario_{h}":(round(pgap(recs_by_half[h],"dos_strikes","contrario")-pgap(recs_by_half[h],"dos_strikes","mismo"),3) if pgap(recs_by_half[h],"dos_strikes","contrario") is not None and pgap(recs_by_half[h],"dos_strikes","mismo") is not None else None) for h,_,_ in HALVES}},
      {"group":"Brecha contrario − mismo por conteo y fase (bits, puente)",
       **{f"gap_{h}_{p}":sgap(recs_by_half[h],p,"contrario") for h,_,_ in HALVES for p,_ in POOLS},
       **{f"interaction_{h}":(round(sgap(recs_by_half[h],"dos_strikes","contrario")-sgap(recs_by_half[h],"temprano","contrario"),3) if sgap(recs_by_half[h],"dos_strikes","contrario") is not None and sgap(recs_by_half[h],"temprano","contrario") is not None else None) for h,_,_ in HALVES}},
      {"group":"Pendiente por entrada 1–9 de la brecha contrario − mismo (bits/entrada)",
       **{f"slope_{p}":slope([(i+1,inning_contrasts[i][f"gap_contrario_mismo_{p}"]) for i in range(9) if inning_contrasts[i][f"gap_contrario_mismo_{p}"] is not None]) for p,_ in POOLS},
       "slope_interaction":slope([(i+1,inning_contrasts[i]["interaction_contrario_gap_dos_strikes_menos_temprano"]) for i in range(9) if inning_contrasts[i]["interaction_contrario_gap_dos_strikes_menos_temprano"] is not None])},
      {"group":"Entropía entrada 9 − entrada 1 por conteo×platoon (bits)",
       **{f"{p}_{s}":round(C[(DAYS[8],p,s)]["entropy_bits"]-C[(DAYS[0],p,s)]["entropy_bits"],3) for p,_ in POOLS for s,_ in SCORES if (DAYS[8],p,s) in C and (DAYS[0],p,s) in C}}]
    corrs=[]; pool_idx={p:i for i,(p,_) in enumerate(POOLS)}; base_idx={s:i for i,(s,_) in enumerate(SCORES)}
    for name,pairs in (("Conteo vs entropía (celdas triple)",[(pool_idx[c["count_pool"]],c["entropy_bits"]) for c in cells]),
                       ("Platoon vs entropía (celdas triple)",[(base_idx[c["platoon"]],c["entropy_bits"]) for c in cells]),
                       ("Entrada vs entropía (celdas triple)",[(DAYS.index(c["phase"]),c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas triple)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values()); assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,"small_cells":sum(1 for c in cells if c["small_cell"]),
      "cells_total":len(cells)+len(absent),
      "limit_label":"Triple entrada exacta 1-9 (+extras) x pool de conteo al contacto (2 strikes / bateador 2-0,3-0,3-1 / temprano-neutro) x platoon (mismo lado stand=p_throws contra lado contrario), distinto de 383 (bases x platoon), 379 (marcador x platoon), entrada exacta x conteo sin platoon y conteo x bases: aquí brecha 2 strikes menos temprano por platoon y brecha contrario menos mismo por conteo, con pools de fase y pares como puente. El platoon mezcla switch-hitters y bullpen de matchup; el conteo al contacto seleccionó swing. BIP-condicional (sin tomas/whiffs/K/BB); 60 celdas con chicas (<500) marcadas y ausentes declaradas; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x conteo x platoon con composición/xwOBA/HR; brecha 2 strikes menos temprano por platoon y entrada, brecha contrario menos mismo por conteo, interacción y pendiente OLS 1-9; pools de fase y pares entrada×conteo / entrada×platoon como puente; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"pair_count_cells":pair_score,"pair_platoon_cells":pair_base,
      "pools":pools,"contrasts":contrasts,"inning_contrasts":inning_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_count_platoon.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),"/",len(cells))
    print(league_row); print(pools); print(contrasts); print(inning_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
