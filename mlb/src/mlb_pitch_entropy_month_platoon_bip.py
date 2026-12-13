#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x PLATOON, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: día x platoon era la 399 y mes x entrada/conteo/
outs/bases/marcador ya existían; aquí mes (game_date, marzo-septiembre en
la caché; sin octubre) x platoon (mismo lado stand=p_throws contra lado
contrario), pools primera mitad (mar-jun) contra segunda (jul-sep) e
interacción; tabla mes x combo bateador-lanzador (LL/LR/RL/RR) como
sensibilidad. Marzo es parcial y se declara.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el platoon al contacto
ya seleccionó quién batea/lanza, switch-hitters y bullpen de matchup);
el mes mezcla clima/rosters/call-ups de septiembre/calendario/parques;
una temporada 2026 sin octubre en caché.
Uso: python3 mlb/src/mlb_pitch_entropy_month_platoon_bip.py
Salida: docs/data/mlb_pitch_entropy_month_platoon.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
MONTHS=[(3,"Marzo"),(4,"Abril"),(5,"Mayo"),(6,"Junio"),(7,"Julio"),(8,"Agosto"),(9,"Septiembre")]
DAYS=[lab for _,lab in MONTHS]
POOLS=[("mismo","Mismo lado"),("contrario","Lado contrario")]
BUCKETS=[("LL","Zurdo vs zurdo (LL)"),("LR","Zurdo vs diestro (LR)"),
         ("RL","Diestro vs zurdo (RL)"),("RR","Diestro vs diestro (RR)")]
def pool_of(stand,p_throws):
    s=(stand or "").strip().upper(); p=(p_throws or "").strip().upper()
    if s not in ("L","R") or p not in ("L","R"): return None
    return "mismo" if s==p else "contrario"
def bucket(stand,p_throws):
    s=(stand or "").strip().upper(); p=(p_throws or "").strip().upper()
    return s+p if s in ("L","R") and p in ("L","R") else None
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
    by_day=defaultdict(Counter); by_pool=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"game_date","stand","p_throws","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                pool=pool_of(r.get("stand"),r.get("p_throws"))
                if pool is None:
                    excluded["sin_platoon_valido"]+=1; continue
                day=dict(MONTHS).get(gd.month)
                if day is None:
                    excluded["mes_fuera_mar_sep"]+=1; continue
                b=bucket(r.get("stand"),r.get("p_throws")); pt=r["pitch_type"]
                cell[(day,pool)][pt]+=1; scell[(day,b)][pt]+=1
                by_day[day][pt]+=1; by_pool[pool][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,pool)].append(hr); sh[(day,b)].append(hr); lh.append(hr)
                if xw is not None:
                    cx[(day,pool)].append(xw); sx[(day,b)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for pool,plab in POOLS:
            if sum(cell[(day,pool)].values())==0:
                absent.append({"group":f"{day} · {plab}","month":day,"pool":pool,
                               "absent":True,"bip":0}); continue
            rec=row(f"{day} · {plab}",cell[(day,pool)],cx[(day,pool)],ch[(day,pool)])
            rec.update({"month":day,"pool":pool,"pool_label":plab,
                        "second_half":day in DAYS[4:],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_cells=[]; state_absent=[]
    for day in DAYS:
        for b,blab in BUCKETS:
            if sum(scell[(day,b)].values())==0:
                state_absent.append({"group":f"{day} · {blab}","month":day,
                                     "bucket":b,"absent":True,"bip":0}); continue
            rec=row(f"{day} · {blab}",scell[(day,b)],sx[(day,b)],sh[(day,b)])
            rec.update({"month":day,"bucket":b,"bucket_label":blab,
                        "pool":"mismo" if b in ("LL","RR") else "contrario",
                        "small_cell":bool(rec["bip"]<500)})
            state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"month":day,"second_half":day in DAYS[4:]})
        day_rows.append(rec)
    pool_rows=[]
    for pool,plab in POOLS:
        xs=[x for day in DAYS for x in cx[(day,pool)]]
        hs=[x for day in DAYS for x in ch[(day,pool)]]
        rec=row(plab,by_pool[pool],xs,hs); rec.update({"pool":pool,"pool_label":plab})
        pool_rows.append(rec)
    HALVES=[("primera_mitad","Primera mitad (mar–jun)",DAYS[:4]),
            ("segunda_mitad","Segunda mitad (jul–sep)",DAYS[4:])]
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
            pools.append({"group":f"{half_lab} · {plab}","pool_days":half_key,
                          "pool_days_label":half_lab,"pool":pool,"pool_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    gaps={pool:round(recs_by_half["segunda_mitad"][pool]["entropy_bits"]
                   -recs_by_half["primera_mitad"][pool]["entropy_bits"],3) for pool,_ in POOLS}
    contrasts=[
      {"group":"Entropía segunda mitad − primera mitad por platoon (bits)","key":"entropy_bits",
       **gaps,
       "interaction_contrario_menos_mismo":round(gaps["contrario"]-gaps["mismo"],3)},
      {"group":"Entropía contrario − mismo por mitad (bits)","key":"entropy_bits",
       "contrario_menos_mismo_primera_mitad":round(recs_by_half["primera_mitad"]["contrario"]["entropy_bits"]-recs_by_half["primera_mitad"]["mismo"]["entropy_bits"],3),
       "contrario_menos_mismo_segunda_mitad":round(recs_by_half["segunda_mitad"]["contrario"]["entropy_bits"]-recs_by_half["segunda_mitad"]["mismo"]["entropy_bits"],3)}]
    C={(c["month"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"month":day,"second_half":day in DAYS[4:],
      "entropy_mismo":C[(day,"mismo")]["entropy_bits"],
      "entropy_contrario":C[(day,"contrario")]["entropy_bits"],
      "entropy_contrario_menos_mismo":round(C[(day,"contrario")]["entropy_bits"]-C[(day,"mismo")]["entropy_bits"],3),
      "bip_mismo":C[(day,"mismo")]["bip"],"bip_contrario":C[(day,"contrario")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Platoon vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Segunda mitad vs entropía (celdas)",[(1 if c["second_half"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Mes vs entropía (celdas)",[(DAYS.index(c["month"]),c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,"state_absent_cells":state_absent,
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "state_small_cells":sum(1 for c in state_cells if c["small_cell"]),
      "limit_label":"Cruce mes (game_date, marzo-septiembre; marzo parcial, sin octubre en caché) x platoon (mismo lado stand=p_throws contra lado contrario); pivote verificado: día x platoon ya era la 399 y mes x entrada/conteo/outs/bases/marcador ya existían. BIP-condicional (sin tomas/whiffs/K/BB): el platoon al contacto ya seleccionó quién batea/lanza (switch-hitters, bullpen de matchup); el mes mezcla clima/rosters/call-ups de septiembre/calendario/parques; una temporada 2026.",
      "method":"H(tipo) en mes x platoon (mismo/contrario) con composición/xwOBA/HR; pools primera mitad (mar-jun)/segunda mitad (jul-sep) x platoon; contraste segunda menos primera por platoon, contrario menos mismo por mitad e interacción; tabla mes x combo LL/LR/RL/RR; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_month":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"month_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_platoon.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
