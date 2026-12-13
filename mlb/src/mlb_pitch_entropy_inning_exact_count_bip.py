#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA EXACTA x POOL DE CONTEO, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 315 ya fue fase de entrada (1-3/4-6/7-9/10+) x conteo
(con la exacta solo como sensibilidad) y 323/327/331 entrada exacta x
bases/outs/marcador; entrada exacta 1-9 x pool de conteo (2 strikes /
bateador 2-0,3-0,3-1 / temprano-neutro resto) como pieza primaria, con
pendiente por entrada y brechas contra temprano-neutro, no existía.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo al contacto ya
seleccionó swing/supervivencia y la entrada mezcla bullpen/tercera vuelta);
extras 10+ con ghost runner y celdas chicas; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_exact_count_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_exact_count.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=[f"Entrada {i}" for i in range(1,10)]+["Extras 10+"]
MONTH_NUM={m:i for i,m in enumerate(DAYS)}
POOLS=[("dos_strikes","2 strikes"),("bateador","Bateador (2-0/3-0/3-1)"),("temprano","Temprano-neutro")]
BUCKETS=[("perdiendo5","Perdiendo por 5+"),("perdiendo24","Perdiendo 2–4"),("cerrado","Cerrado |dif|≤1"),("ganando24","Ganando 2–4"),("ganando5","Ganando por 5+")]
def score_pool(d):
    return "perdiendo5" if d<=-5 else "perdiendo24" if d<=-2 else "cerrado" if d<=1 else "ganando24" if d<=4 else "ganando5"
def pool_of(count):
    b,st=count
    return "dos_strikes" if st==2 else "bateador" if (b,st) in ((2,0),(3,0),(3,1)) else "temprano"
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
                assert {"inning","balls","strikes","outs_when_up","bat_score_diff","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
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
                outs=num(r.get("bat_score_diff"))
                if outs is None:
                    excluded["sin_marcador_valido"]+=1; continue
                inn=int(inn); count=(int(balls),int(strikes))
                day=phase_of(inn)
                pool=pool_of(count); b=score_pool(int(outs)); pt=r["pitch_type"]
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
                        "pool":b,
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
    gap5_slope=slope([(i+1,round(C[(DAYS[i],"dos_strikes")]["entropy_bits"]-C[(DAYS[i],"temprano")]["entropy_bits"],3)) for i in range(9)])
    gapm5_slope=slope([(i+1,round(C[(DAYS[i],"bateador")]["entropy_bits"]-C[(DAYS[i],"temprano")]["entropy_bits"],3)) for i in range(9)])
    contrasts=[
      {"group":"Pendiente entropía por entrada 1–9 (bits/entrada)","key":"entropy_bits",**slopes,
       "interaction_dos_strikes_menos_temprano":round(slopes["dos_strikes"]-slopes["temprano"],4),
       "interaction_bateador_menos_temprano":round(slopes["bateador"]-slopes["temprano"],4),
       "gap_dos_strikes_temprano_slope":gap5_slope,"gap_bateador_temprano_slope":gapm5_slope},
      {"group":"Brecha 2 strikes − temprano por fase (bits, puente 315)","key":"entropy_bits",
       **{f"gap_{h}":round(recs_by_half[h]["dos_strikes"]["entropy_bits"]-recs_by_half[h]["temprano"]["entropy_bits"],3) for h,_,_ in HALVES},
       "interaction_7_9_menos_1_3":round((recs_by_half["7_9"]["dos_strikes"]["entropy_bits"]-recs_by_half["7_9"]["temprano"]["entropy_bits"])-(recs_by_half["1_3"]["dos_strikes"]["entropy_bits"]-recs_by_half["1_3"]["temprano"]["entropy_bits"]),3)},
      {"group":"Brecha bateador − temprano por fase (bits, puente 315)","key":"entropy_bits",
       **{f"gap_{h}":round(recs_by_half[h]["bateador"]["entropy_bits"]-recs_by_half[h]["temprano"]["entropy_bits"],3) for h,_,_ in HALVES},
       "interaction_7_9_menos_1_3":round((recs_by_half["7_9"]["bateador"]["entropy_bits"]-recs_by_half["7_9"]["temprano"]["entropy_bits"])-(recs_by_half["1_3"]["bateador"]["entropy_bits"]-recs_by_half["1_3"]["temprano"]["entropy_bits"]),3)},
      {"group":"Entropía entrada 9 − entrada 1 por pool (bits)","key":"entropy_bits",
       **{pool:round(C[(DAYS[8],pool)]["entropy_bits"]-C[(DAYS[0],pool)]["entropy_bits"],3) for pool,_ in POOLS}}]
    day_contrasts=[{"group":day,"phase":day,"phase_idx":MONTH_NUM[day],"late":day in DAYS[6:],
      "entropy_temprano":C[(day,"temprano")]["entropy_bits"],
      "entropy_dos_strikes":C[(day,"dos_strikes")]["entropy_bits"],
      "entropy_bateador":C[(day,"bateador")]["entropy_bits"],
      "entropy_dos_strikes_menos_temprano":round(C[(day,"dos_strikes")]["entropy_bits"]-C[(day,"temprano")]["entropy_bits"],3),
      "entropy_bateador_menos_temprano":round(C[(day,"bateador")]["entropy_bits"]-C[(day,"temprano")]["entropy_bits"],3),
      "bip_temprano":C[(day,"temprano")]["bip"],"bip_dos_strikes":C[(day,"dos_strikes")]["bip"],"bip_bateador":C[(day,"bateador")]["bip"]} for day in DAYS]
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
    for name,pairs in (("Pool conteo vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Entrada exacta 1-9 (+extras) x pool de conteo al contacto, distinta de 315 (fase 1-3/4-6/7-9/10+ x conteo, exacta solo sensibilidad) y 323/327/331 (entrada exacta x bases/outs/marcador): aquí pendiente por entrada y brechas 2 strikes/bateador menos temprano-neutro por entrada exacta, con pools de fase como puente. BIP-condicional (sin tomas/whiffs/K/BB): el conteo al contacto seleccionó swing; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en entrada exacta x pool de conteo con composición/xwOBA/HR; brechas 2 strikes/bateador menos temprano-neutro por entrada, pendiente OLS 1-9 por pool e interacción; pools de fase (puente 315); sensibilidad entrada exacta x 8 estados de bases y x pool de marcador; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_phase":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"inning_contrasts":day_contrasts,"exact_state_cells":exact_cells,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_exact_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
