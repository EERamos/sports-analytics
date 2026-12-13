#!/usr/bin/env python3
"""
Entropía de la mezcla: DÍA DE SEMANA x CONTEO, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 291 mes x conteo, 299 día x outs, 275 día x entrada,
295 día x bases; aquí día (game_date) x pool de conteo al contacto
(balls/strikes verificados, pools de 291: 2 strikes / bateador 2-0,3-0,3-1 /
temprano-neutro resto), pools entre semana contra fin de semana e interacción
2 strikes menos bateador; tabla día x 12 conteos como sensibilidad.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo al contacto ya
seleccionó swing y supervivencia); el día mezcla calendario/parques/series/
rotaciones; una temporada 2026 sin octubre en caché.
Uso: python3 mlb/src/mlb_pitch_entropy_weekday_count_bip.py
Salida: docs/data/mlb_pitch_entropy_weekday_count.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
POOLS=[("temprano","Temprano/neutro"),("bateador","Conteo de bateador"),("dos_strikes","2 strikes")]
def pool_of(b,s):
    return "dos_strikes" if s==2 else "bateador" if (b,s) in ((2,0),(3,0),(3,1)) else "temprano"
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
                assert {"game_date","balls","strikes","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                day=DAYS[gd.weekday()]
                b,s=num(r.get("balls")),num(r.get("strikes"))
                if b not in (0.0,1.0,2.0,3.0) or s not in (0.0,1.0,2.0):
                    excluded["conteo_fuera"]+=1; continue
                pool=pool_of(int(b),int(s)); pt=r["pitch_type"]
                slabel=f"{int(b)}-{int(s)}"
                cell[(day,pool)][pt]+=1; scell[(day,slabel)][pt]+=1
                by_day[day][pt]+=1; by_pool[pool][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,pool)].append(hr); sh[(day,slabel)].append(hr); lh.append(hr)
                if xw is not None:
                    cx[(day,pool)].append(xw); sx[(day,slabel)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for pool,plab in POOLS:
            if sum(cell[(day,pool)].values())==0:
                absent.append({"group":f"{day} · {plab}","weekday":day,"pool":pool,
                               "absent":True,"bip":0}); continue
            rec=row(f"{day} · {plab}",cell[(day,pool)],cx[(day,pool)],ch[(day,pool)])
            rec.update({"weekday":day,"pool":pool,"pool_label":plab,
                        "weekend":day in DAYS[5:],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_cells=[]; state_absent=[]
    for day in DAYS:
        for b in range(4):
         for s in range(3):
            slabel=f"{b}-{s}"
            if sum(scell[(day,slabel)].values())==0:
                state_absent.append({"group":f"{day} · {slabel}","weekday":day,
                                     "state":slabel,"absent":True,"bip":0}); continue
            rec=row(f"{day} · {slabel}",scell[(day,slabel)],sx[(day,slabel)],sh[(day,slabel)])
            rec.update({"weekday":day,"state":slabel,"balls":b,"strikes":s,
                        "pool":pool_of(b,s),"small_cell":bool(rec["bip"]<500)})
            state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"weekday":day,"weekend":day in DAYS[5:]})
        day_rows.append(rec)
    pool_rows=[]
    for pool,plab in POOLS:
        xs=[x for day in DAYS for x in cx[(day,pool)]]
        hs=[x for day in DAYS for x in ch[(day,pool)]]
        rec=row(plab,by_pool[pool],xs,hs); rec.update({"pool":pool,"pool_label":plab})
        pool_rows.append(rec)
    HALVES=[("entre_semana","Entre semana (lun–vie)",DAYS[:5]),
            ("fin_semana","Fin de semana (sáb–dom)",DAYS[5:])]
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
    gaps={pool:round(recs_by_half["fin_semana"][pool]["entropy_bits"]
                   -recs_by_half["entre_semana"][pool]["entropy_bits"],3) for pool,_ in POOLS}
    contrasts=[
      {"group":"Entropía fin de semana − entre semana (bits)","key":"entropy_bits",
       "temprano":gaps["temprano"],"bateador":gaps["bateador"],"dos_strikes":gaps["dos_strikes"],
       "interaction_2strikes_menos_bateador":round(gaps["dos_strikes"]-gaps["bateador"],3)},
      {"group":"Entropía 2 strikes − bateador por pool de días (bits)","key":"entropy_bits",
       "entre_semana":round(recs_by_half["entre_semana"]["dos_strikes"]["entropy_bits"]
                            -recs_by_half["entre_semana"]["bateador"]["entropy_bits"],3),
       "fin_semana":round(recs_by_half["fin_semana"]["dos_strikes"]["entropy_bits"]
                          -recs_by_half["fin_semana"]["bateador"]["entropy_bits"],3)}]
    C={(c["weekday"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"weekday":day,"weekend":day in DAYS[5:],
      "entropy_bateador":C[(day,"bateador")]["entropy_bits"],
      "entropy_dos_strikes":C[(day,"dos_strikes")]["entropy_bits"],
      "entropy_2strikes_menos_bateador":round(C[(day,"dos_strikes")]["entropy_bits"]-C[(day,"bateador")]["entropy_bits"],3),
      "bip_bateador":C[(day,"bateador")]["bip"],"bip_dos_strikes":C[(day,"dos_strikes")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={"temprano":0,"bateador":1,"dos_strikes":2}
    for name,pairs in (("Pool de conteo vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
                       ("Fin de semana vs entropía (celdas)",[(1 if c["weekend"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Día vs entropía (celdas)",[(DAYS.index(c["weekday"]),c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce día de semana (game_date) x pool de conteo al contacto (balls/strikes; pools de 291), distinto de 291 (mes x conteo), 299 (día x outs), 275 (día x entrada) y 295 (día x bases). BIP-condicional (sin tomas/whiffs/K/BB): el conteo al contacto ya seleccionó swing/supervivencia; el día mezcla calendario/parques/series/rotaciones; una temporada 2026 sin octubre en caché.",
      "method":"H(tipo) en día x pool de conteo con composición/xwOBA/HR; pools entre semana (lun-vie)/fin de semana (sáb-dom) x conteo; contraste fin menos entre por conteo e interacción 2 strikes menos bateador; tabla día x 12 conteos; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_weekday":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"weekday_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_weekday_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
