#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x OUTS, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 239 mes marginal, 215 outs marginal, 279 mes x
entrada, 283 mes x bases; aquí mes (game_date, marzo-septiembre en la
caché; sin octubre) x outs al contacto (outs_when_up 0/1/2 verificado),
pools primera mitad (mar-jun) contra segunda (jul-sep) por outs e
interacción 2 outs menos 0; tabla mes x outs x pool de bases como
sensibilidad (celdas chicas marcadas). Marzo parcial declarado.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; con 2 outs el BIP ya
sobrevivió al turno y selecciona conteo/bullpen); el mes mezcla clima,
rosters, call-ups de septiembre, calendario y parques; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_month_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_month_outs.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
MONTHS=[(3,"Marzo"),(4,"Abril"),(5,"Mayo"),(6,"Junio"),(7,"Julio"),(8,"Agosto"),(9,"Septiembre")]
DAYS=[lab for _,lab in MONTHS]
STATES=[(0,0,0,"Vacías"),(1,0,0,"1ª"),(0,1,0,"2ª"),(0,0,1,"3ª"),
        (1,1,0,"1ª y 2ª"),(1,0,1,"1ª y 3ª"),(0,1,1,"2ª y 3ª"),(1,1,1,"Llenas")]
POOLS=[("outs0","0 outs",0),("outs1","1 out",1),("outs2","2 outs",2)]
BASE_POOLS=[("vacias","Vacías"),("solo_1a","Solo 1ª"),("risp","RISP")]
def base_pool_of(state):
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
                assert {"game_date","outs_when_up","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                if gd.month not in dict(MONTHS):
                    excluded["mes_fuera_mar_sep"]+=1; continue
                state=tuple(1 if (r.get(k) or "").strip() not in ("","nan","NaN") else 0
                            for k in ("on_1b","on_2b","on_3b"))
                o=num(r.get("outs_when_up"))
                if o not in (0.0,1.0,2.0):
                    excluded["outs_fuera_0_2"]+=1; continue
                day=dict(MONTHS)[gd.month]; pool=f"outs{int(o)}"; pt=r["pitch_type"]
                cell[(day,pool)][pt]+=1; scell[(day,pool,base_pool_of(state))][pt]+=1
                by_day[day][pt]+=1; by_pool[pool][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,pool)].append(hr); sh[(day,pool,base_pool_of(state))].append(hr); lh.append(hr)
                if xw is not None:
                    cx[(day,pool)].append(xw); sx[(day,pool,base_pool_of(state))].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for pool,plab,_ in POOLS:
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
        for pool,plab,_ in POOLS:
            for bkey,blab in BASE_POOLS:
                if sum(scell[(day,pool,bkey)].values())==0:
                    state_absent.append({"group":f"{day} · {plab} · {blab}","month":day,
                                         "pool":pool,"base_pool":bkey,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {plab} · {blab}",scell[(day,pool,bkey)],
                        sx[(day,pool,bkey)],sh[(day,pool,bkey)])
                rec.update({"month":day,"pool":pool,"pool_label":plab,
                            "base_pool":bkey,"base_pool_label":blab,
                            "small_cell":bool(rec["bip"]<500)})
                state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"month":day,"second_half":day in DAYS[4:]})
        day_rows.append(rec)
    pool_rows=[]
    for pool,plab,_ in POOLS:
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
        for pool,plab,_ in POOLS:
            rec=pooled(days,pool); recs[pool]=rec
            pools.append({"group":f"{half_lab} · {plab}","half":half_key,
                          "half_label":half_lab,"pool":pool,"pool_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    gaps={pool:round(recs_by_half["segunda_mitad"][pool]["entropy_bits"]
                   -recs_by_half["primera_mitad"][pool]["entropy_bits"],3) for pool,_,_ in POOLS}
    contrasts=[
      {"group":"Entropía segunda mitad − primera mitad (bits)","key":"entropy_bits",
       "outs0":gaps["outs0"],"outs1":gaps["outs1"],"outs2":gaps["outs2"],
       "interaction_2outs_menos_0":round(gaps["outs2"]-gaps["outs0"],3)},
      {"group":"Entropía 2 outs − 0 outs por mitad (bits)","key":"entropy_bits",
       "primera_mitad":round(recs_by_half["primera_mitad"]["outs2"]["entropy_bits"]
                            -recs_by_half["primera_mitad"]["outs0"]["entropy_bits"],3),
       "segunda_mitad":round(recs_by_half["segunda_mitad"]["outs2"]["entropy_bits"]
                          -recs_by_half["segunda_mitad"]["outs0"]["entropy_bits"],3)}]
    C={(c["month"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"month":day,"second_half":day in DAYS[4:],
      "entropy_outs0":C[(day,"outs0")]["entropy_bits"],
      "entropy_outs2":C[(day,"outs2")]["entropy_bits"],
      "entropy_2outs_menos_0":round(C[(day,"outs2")]["entropy_bits"]-C[(day,"outs0")]["entropy_bits"],3),
      "bip_outs0":C[(day,"outs0")]["bip"],"bip_outs2":C[(day,"outs2")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={"outs0":0,"outs1":1,"outs2":2}
    for name,pairs in (("Outs vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Segunda mitad vs entropía (celdas)",[(1 if c["second_half"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Mes vs entropía (celdas)",[([lab for _,lab in MONTHS].index(c["month"])+3,c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce mes (game_date, marzo-septiembre en caché, sin octubre; marzo parcial) x outs al contacto (outs_when_up 0/1/2), distinto de 239 (mes marginal), 215 (outs marginal), 279 (mes x entrada) y 283 (mes x bases). BIP-condicional (sin tomas/whiffs/K/BB): con 2 outs el BIP ya sobrevivió al turno; el mes mezcla clima/rosters/call-ups/calendario; una temporada.",
      "method":"H(tipo) en mes x outs con composición/xwOBA/HR; pools primera mitad (mar-jun)/segunda (jul-sep) x outs; contraste segunda menos primera por outs e interacción 2 menos 0; tabla mes x outs x pool de bases; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_month":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"month_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
