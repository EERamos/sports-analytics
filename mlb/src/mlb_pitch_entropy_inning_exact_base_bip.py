#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x BASES, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 271 ya fue fase de entrada (1-3/4-6/7-9/10+) x 8
estados/pools de bases; entrada exacta 1-9 x pool de bases (vacías / solo
1ª / RISP) y su pendiente por entrada no existían. Aquí entrada exacta
(1-9 + extras 10+) x pool de bases, brecha RISP menos vacías por entrada,
pendiente OLS de entropía por entrada (1-9) por pool e interacción de
pendientes; pools de fase de 271 como puente y entrada x 8 estados y
entrada x conteo como sensibilidad.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; tarde y con RISP el BIP ya
seleccionó bullpen/turno); extras 10+ con ghost runner y celdas chicas;
una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_base_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_base.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
MONTH_NUM={m:i for i,m in enumerate(DAYS)}
POOLS=[("vacias","Vacías"),("solo_1a","Solo 1ª"),("risp","RISP (2ª o 3ª)")]
BUCKETS=[(f"{b}-{st}",f"Conteo {b}-{st}") for b in range(4) for st in range(3)]
def pool_of(state):
    return "vacias" if state==(0,0,0) else "solo_1a" if state==(1,0,0) else "risp"
def count_pool(count):
    b,st=count
    return "dos_strikes" if st==2 else "bateador" if (b,st) in ((2,0),(3,0),(3,1)) else "temprano"
def bucket(count):
    return f"{count[0]}-{count[1]}"
def phase_of(inn):
    return DAYS[inn-1] if inn<=9 else DAYS[9]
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
def main():
    cell=defaultdict(Counter); cx=defaultdict(list); ch=defaultdict(list)
    scell=defaultdict(Counter); sx=defaultdict(list); sh=defaultdict(list)
    ecell=defaultdict(Counter); ecx=defaultdict(list); ech=defaultdict(list)
    by_day=defaultdict(Counter); by_pool=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"inning","balls","strikes","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); balls=num(r.get("balls")); strikes=num(r.get("strikes"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if balls is None or strikes is None or not (0<=balls<=3 and 0<=strikes<=2):
                    excluded["sin_conteo_valido"]+=1; continue
                state=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                inn=int(inn); count=(int(balls),int(strikes))
                day=phase_of(inn)
                pool=pool_of(state); b=bucket(count); pt=r["pitch_type"]
                scode=f"{state[0]}{state[1]}{state[2]}"
                ecell[(inn if inn<=9 else 10,scode)][pt]+=1
                ex=ecx[(inn if inn<=9 else 10,scode)]; eh=ech[(inn if inn<=9 else 10,scode)]
                cell[(day,pool)][pt]+=1; scell[(day,b)][pt]+=1
                by_day[day][pt]+=1; by_pool[pool][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,pool)].append(hr); sh[(day,b)].append(hr); lh.append(hr); eh.append(hr)
                if xw is not None:
                    cx[(day,pool)].append(xw); sx[(day,b)].append(xw); lx.append(xw); ex.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for pool,plab in POOLS:
            if sum(cell[(day,pool)].values())==0:
                absent.append({"group":f"{day} · {plab}","phase":day,"phase_idx":MONTH_NUM[day],"pool":pool,
                               "absent":True,"bip":0}); continue
            rec=row(f"{day} · {plab}",cell[(day,pool)],cx[(day,pool)],ch[(day,pool)])
            rec.update({"phase":day,"phase_idx":MONTH_NUM[day],"pool":pool,"pool_label":plab,
                        "late":day in DAYS[6:],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_cells=[]; state_absent=[]
    for day in DAYS:
        for b,blab in BUCKETS:
            if sum(scell[(day,b)].values())==0:
                state_absent.append({"group":f"{day} · {blab}","phase":day,"phase_idx":MONTH_NUM[day],
                                     "bucket":b,"absent":True,"bip":0}); continue
            rec=row(f"{day} · {blab}",scell[(day,b)],sx[(day,b)],sh[(day,b)])
            rec.update({"phase":day,"phase_idx":MONTH_NUM[day],"bucket":b,"bucket_label":blab,
                        "pool":count_pool((int(b[0]),int(b[2]))),
                        "small_cell":bool(rec["bip"]<500)})
            state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"phase":day,"phase_idx":MONTH_NUM[day],"late":day in DAYS[6:]})
        day_rows.append(rec)
    pool_rows=[]
    for pool,plab in POOLS:
        xs=[x for day in DAYS for x in cx[(day,pool)]]
        hs=[x for day in DAYS for x in ch[(day,pool)]]
        rec=row(plab,by_pool[pool],xs,hs); rec.update({"pool":pool,"pool_label":plab})
        pool_rows.append(rec)
    HALVES=[("1_3","Entradas 1–3",DAYS[:3]),("4_6","Entradas 4–6",DAYS[3:6]),
            ("7_9","Entradas 7–9",DAYS[6:9]),("10p","Extras 10+",DAYS[9:])]
    def pooled(days,pool):
        c=Counter(); xs=[]; hs=[]
        for day in days:
            c.update(cell[(day,pool)]); xs+=cx[(day,pool)]; hs+=ch[(day,pool)]
        return row("pool",c,xs,hs)
    pools=[]; recs_by_half={}
    for half_key,half_lab,days in HALVES:
        recs={}
        for pool,plab in POOLS:
            rec=pooled(days,pool); recs[pool]=rec
            pools.append({"group":f"{half_lab} · {plab}","pool_phases":half_key,
                          "pool_phases_label":half_lab,"pool":pool,"pool_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    def slope(points):
        xs=[q[0] for q in points]; ys=[q[1] for q in points]
        mx,my=statistics.mean(xs),statistics.mean(ys)
        den=sum((x-mx)**2 for x in xs)
        return round(sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den,4) if den else None
    C={(c["phase"],c["pool"]):c for c in cells}
    slopes={pool:slope([(i+1,C[(DAYS[i],pool)]["entropy_bits"]) for i in range(9)]) for pool,_ in POOLS}
    gap_slope=slope([(i+1,round(C[(DAYS[i],"risp")]["entropy_bits"]-C[(DAYS[i],"vacias")]["entropy_bits"],3)) for i in range(9)])
    contrasts=[
      {"group":"Pendiente entropía por entrada 1–9 (bits/entrada)","key":"entropy_bits",**slopes,
       "interaction_risp_menos_vacias":round(slopes["risp"]-slopes["vacias"],4),
       "gap_risp_vacias_slope":gap_slope},
      {"group":"Brecha RISP − vacías por fase (bits, puente 271)","key":"entropy_bits",
       **{f"gap_{h}":round(recs_by_half[h]["risp"]["entropy_bits"]-recs_by_half[h]["vacias"]["entropy_bits"],3) for h,_,_ in HALVES},
       "interaction_7_9_menos_1_3":round((recs_by_half["7_9"]["risp"]["entropy_bits"]-recs_by_half["7_9"]["vacias"]["entropy_bits"])-(recs_by_half["1_3"]["risp"]["entropy_bits"]-recs_by_half["1_3"]["vacias"]["entropy_bits"]),3)},
      {"group":"Entropía entrada 9 − entrada 1 por pool (bits)","key":"entropy_bits",
       **{pool:round(C[(DAYS[8],pool)]["entropy_bits"]-C[(DAYS[0],pool)]["entropy_bits"],3) for pool,_ in POOLS}}]
    day_contrasts=[{"group":day,"phase":day,"phase_idx":MONTH_NUM[day],"late":day in DAYS[6:],
      "entropy_vacias":C[(day,"vacias")]["entropy_bits"],
      "entropy_risp":C[(day,"risp")]["entropy_bits"],
      "entropy_risp_menos_vacias":round(C[(day,"risp")]["entropy_bits"]-C[(day,"vacias")]["entropy_bits"],3),
      "entropy_solo1a_menos_vacias":round(C[(day,"solo_1a")]["entropy_bits"]-C[(day,"vacias")]["entropy_bits"],3),
      "bip_vacias":C[(day,"vacias")]["bip"],"bip_risp":C[(day,"risp")]["bip"]} for day in DAYS]
    exact_cells=[]; exact_absent=[]
    STATES=[("000","Vacías"),("100","1ª"),("010","2ª"),("001","3ª"),("110","1ª y 2ª"),("101","1ª y 3ª"),("011","2ª y 3ª"),("111","Llenas")]
    for inn in list(range(1,10))+[10]:
        lab=f"Entrada {inn}" if inn<=9 else "Extras 10+"
        for scode,slab in STATES:
            if sum(ecell[(inn,scode)].values())==0:
                exact_absent.append({"group":f"{lab} · {slab}","inning":inn,"state_code":scode,"absent":True,"bip":0}); continue
            rec=row(f"{lab} · {slab}",ecell[(inn,scode)],ecx[(inn,scode)],ech[(inn,scode)])
            rec.update({"inning":inn,"state":slab,"state_code":scode,"small_cell":bool(rec["bip"]<500)})
            exact_cells.append(rec)
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool de bases vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Entrada tardía vs entropía (celdas)",[(1 if c["late"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Entrada vs entropía (celdas)",[(DAYS.index(c["phase"]),c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,"state_absent_cells":state_absent,"exact_absent_cells":exact_absent,"exact_small_cells":sum(1 for c in exact_cells if c["small_cell"]),
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "state_small_cells":sum(1 for c in state_cells if c["small_cell"]),
      "limit_label":"Entrada exacta 1-9 (+extras) x pool de bases (vacías/solo 1ª/RISP), distinta de 271 (fase 1-3/4-6/7-9/10+ x bases): aquí pendiente por entrada y brecha por entrada exacta, con pools de fase como puente. BIP-condicional (sin tomas/whiffs/K/BB): tarde y con RISP el BIP ya seleccionó bullpen/turno; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x pool de bases con composición/xwOBA/HR; brecha RISP menos vacías por entrada, pendiente OLS 1-9 por pool e interacción; pools de fase (puente 271); sensibilidad entrada x 8 estados y entrada exacta x 12 conteos; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_phase":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"inning_contrasts":day_contrasts,"exact_state_cells":exact_cells,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_base.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
