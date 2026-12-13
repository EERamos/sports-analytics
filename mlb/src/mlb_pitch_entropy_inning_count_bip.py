#!/usr/bin/env python3
"""
Entropía de la mezcla: ENTRADA x CONTEO, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entrada x marcador/bases (255/271), conteo x
outs/marcador/bases (243/263/267), mes/día x conteo (291/303) ya existen;
entrada x conteo no. Aquí fase de entrada (1-3 / 4-6 / 7-9 / 10+ extras)
x pool de conteo al contacto (2 strikes / bateador 2-0,3-0,3-1 /
temprano-neutro resto incl. 2-1; pools de 291/303), pools primera mitad
(1-6) contra tardía (7+) e interacción; tabla fase x 12 conteos exactos
y entrada exacta 1-9/10+ x pool como sensibilidad.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo al contacto ya
seleccionó swing/supervivencia y la fase bullpen/tercera vuelta); extras
10+ con ghost runner y celdas chicas; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_count_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_count.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=["Entradas 1–3","Entradas 4–6","Entradas 7–9","Extras 10+"]
MONTH_NUM={m:i for i,m in enumerate(DAYS)}
POOLS=[("dos_strikes","2 strikes"),("bateador","Bateador (2-0/3-0/3-1)"),
       ("temprano","Temprano-neutro")]
BUCKETS=[(f"{b}-{st}",f"Conteo {b}-{st}") for b in range(4) for st in range(3)]
def pool_of(count):
    b,st=count
    return "dos_strikes" if st==2 else "bateador" if (b,st) in ((2,0),(3,0),(3,1)) else "temprano"
def bucket(count):
    return f"{count[0]}-{count[1]}"
def phase_of(inn):
    return DAYS[0] if inn<=3 else DAYS[1] if inn<=6 else DAYS[2] if inn<=9 else DAYS[3]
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
                assert {"inning","balls","strikes","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning")); balls=num(r.get("balls")); strikes=num(r.get("strikes"))
                if inn is None or inn<1:
                    excluded["sin_entrada_valida"]+=1; continue
                if balls is None or strikes is None or not (0<=balls<=3 and 0<=strikes<=2):
                    excluded["sin_conteo_valido"]+=1; continue
                inn=int(inn); count=(int(balls),int(strikes))
                day=phase_of(inn)
                pool=pool_of(count); b=bucket(count); pt=r["pitch_type"]
                ecell[(inn if inn<=9 else 10,pool)][pt]+=1
                ex=ecx[(inn if inn<=9 else 10,pool)]; eh=ech[(inn if inn<=9 else 10,pool)]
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
                        "late":day in DAYS[2:],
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
                        "pool":pool_of((int(b[0]),int(b[2]))),
                        "small_cell":bool(rec["bip"]<500)})
            state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"phase":day,"phase_idx":MONTH_NUM[day],"late":day in DAYS[2:]})
        day_rows.append(rec)
    pool_rows=[]
    for pool,plab in POOLS:
        xs=[x for day in DAYS for x in cx[(day,pool)]]
        hs=[x for day in DAYS for x in ch[(day,pool)]]
        rec=row(plab,by_pool[pool],xs,hs); rec.update({"pool":pool,"pool_label":plab})
        pool_rows.append(rec)
    HALVES=[("primera_mitad","Entradas 1–6",DAYS[:2]),
            ("segunda_mitad","Entradas 7+ (con extras)",DAYS[2:])]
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
    gaps={pool:round(recs_by_half["segunda_mitad"][pool]["entropy_bits"]
                   -recs_by_half["primera_mitad"][pool]["entropy_bits"],3) for pool,_ in POOLS}
    contrasts=[
      {"group":"Entropía entradas 7+ − 1–6 (bits)","key":"entropy_bits",
       **gaps,
       "interaction_dos_strikes_menos_temprano":round(gaps["dos_strikes"]-gaps["temprano"],3),
       "interaction_bateador_menos_temprano":round(gaps["bateador"]-gaps["temprano"],3)},
      {"group":"Entropía conteo − temprano-neutro por mitad (bits)","key":"entropy_bits",
       "dos_strikes_primera_mitad":round(recs_by_half["primera_mitad"]["dos_strikes"]["entropy_bits"]-recs_by_half["primera_mitad"]["temprano"]["entropy_bits"],3),
       "dos_strikes_segunda_mitad":round(recs_by_half["segunda_mitad"]["dos_strikes"]["entropy_bits"]-recs_by_half["segunda_mitad"]["temprano"]["entropy_bits"],3),
       "bateador_primera_mitad":round(recs_by_half["primera_mitad"]["bateador"]["entropy_bits"]-recs_by_half["primera_mitad"]["temprano"]["entropy_bits"],3),
       "bateador_segunda_mitad":round(recs_by_half["segunda_mitad"]["bateador"]["entropy_bits"]-recs_by_half["segunda_mitad"]["temprano"]["entropy_bits"],3)}]
    C={(c["phase"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"phase":day,"phase_idx":MONTH_NUM[day],"late":day in DAYS[2:],
      "entropy_temprano":C[(day,"temprano")]["entropy_bits"],
      "entropy_dos_strikes":C[(day,"dos_strikes")]["entropy_bits"],
      "entropy_dos_strikes_menos_temprano":round(C[(day,"dos_strikes")]["entropy_bits"]-C[(day,"temprano")]["entropy_bits"],3),
      "entropy_bateador_menos_temprano":round(C[(day,"bateador")]["entropy_bits"]-C[(day,"temprano")]["entropy_bits"],3),
      "bip_temprano":C[(day,"temprano")]["bip"],"bip_dos_strikes":C[(day,"dos_strikes")]["bip"]} for day in DAYS]
    exact_cells=[]; exact_absent=[]
    for inn in list(range(1,10))+[10]:
        lab=f"Entrada {inn}" if inn<=9 else "Extras 10+"
        for pool,plab in POOLS:
            if sum(ecell[(inn,pool)].values())==0:
                exact_absent.append({"group":f"{lab} · {plab}","inning":inn,"pool":pool,"absent":True,"bip":0}); continue
            rec=row(f"{lab} · {plab}",ecell[(inn,pool)],ecx[(inn,pool)],ech[(inn,pool)])
            rec.update({"inning":inn,"pool":pool,"pool_label":plab,"small_cell":bool(rec["bip"]<500)})
            exact_cells.append(rec)
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool de conteo vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Fase tardía vs entropía (celdas)",[(1 if c["late"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Fase vs entropía (celdas)",[(DAYS.index(c["phase"]),c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce fase de entrada (1-3/4-6/7-9/10+) x pool de conteo al contacto (2 strikes / bateador 2-0,3-0,3-1 / temprano-neutro), distinto de entrada x marcador/bases (255/271), conteo x outs/marcador/bases (243/263/267) y mes/día x conteo (291/303). BIP-condicional (sin tomas/whiffs/K/BB): el conteo al contacto ya seleccionó swing/supervivencia y la fase bullpen/tercera vuelta; extras 10+ con ghost runner; una temporada 2026.",
      "method":"H(tipo) en fase de entrada x pool de conteo con composición/xwOBA/HR; pools entradas 1-6/7+ x conteo; contraste tardía menos temprana por conteo e interacción; tabla fase x 12 conteos exactos y entrada exacta 1-9/10+ x pool; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_phase":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"phase_contrasts":day_contrasts,"exact_inning_cells":exact_cells,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
