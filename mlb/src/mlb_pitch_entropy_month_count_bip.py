#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x CONTEO, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 239 mes marginal, 243 conteo x outs, 279 mes x
entrada, 283 mes x bases, 287 mes x outs; aquí mes (game_date,
marzo-septiembre en la caché; sin octubre) x pool de conteo al contacto
(balls/strikes verificados): 2 strikes (s=2) / bateador (2-0,3-0,3-1) /
temprano-neutro (resto, incl. 2-1 para agotar; 243 lo omitía en su fase),
pools primera mitad (mar-jun) contra segunda (jul-sep) e interacción
2 strikes menos bateador; tabla mes x 12 conteos como sensibilidad
(celdas chicas marcadas). Marzo parcial declarado.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo al contacto ya
seleccionó swing y supervivencia del turno); el mes mezcla clima,
rosters, call-ups de septiembre, calendario y parques; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_month_count_bip.py
Salida: docs/data/mlb_pitch_entropy_month_count.json · Solo stdlib.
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
                if gd.month not in dict(MONTHS):
                    excluded["mes_fuera_mar_sep"]+=1; continue
                b,s=num(r.get("balls")),num(r.get("strikes"))
                if b is None or s is None or not (0<=b<=3 and 0<=s<=2):
                    excluded["conteo_invalido"]+=1; continue
                b,s=int(b),int(s)
                day=dict(MONTHS)[gd.month]; pool=pool_of(b,s); pt=r["pitch_type"]
                cell[(day,pool)][pt]+=1; scell[(day,f"{b}-{s}")][pt]+=1
                by_day[day][pt]+=1; by_pool[pool][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,pool)].append(hr); sh[(day,f"{b}-{s}")].append(hr); lh.append(hr)
                if xw is not None:
                    cx[(day,pool)].append(xw); sx[(day,f"{b}-{s}")].append(xw); lx.append(xw)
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
        for b in range(4):
            for s_ in range(3):
                cnt=f"{b}-{s_}"
                if sum(scell[(day,cnt)].values())==0:
                    state_absent.append({"group":f"{day} · {cnt}","month":day,
                                         "count":cnt,"absent":True,"bip":0}); continue
                rec=row(f"{day} · {cnt}",scell[(day,cnt)],sx[(day,cnt)],sh[(day,cnt)])
                rec.update({"month":day,"count":cnt,"balls":b,"strikes":s_,
                            "pool":pool_of(b,s_),"small_cell":bool(rec["bip"]<500)})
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
            pools.append({"group":f"{half_lab} · {plab}","half":half_key,
                          "half_label":half_lab,"pool":pool,"pool_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    gaps={pool:round(recs_by_half["segunda_mitad"][pool]["entropy_bits"]
                   -recs_by_half["primera_mitad"][pool]["entropy_bits"],3) for pool,_ in POOLS}
    contrasts=[
      {"group":"Entropía segunda mitad − primera mitad (bits)","key":"entropy_bits",
       "temprano":gaps["temprano"],"bateador":gaps["bateador"],"dos_strikes":gaps["dos_strikes"],
       "interaction_dos_strikes_menos_bateador":round(gaps["dos_strikes"]-gaps["bateador"],3)},
      {"group":"Entropía 2 strikes − bateador por mitad (bits)","key":"entropy_bits",
       "primera_mitad":round(recs_by_half["primera_mitad"]["dos_strikes"]["entropy_bits"]
                            -recs_by_half["primera_mitad"]["bateador"]["entropy_bits"],3),
       "segunda_mitad":round(recs_by_half["segunda_mitad"]["dos_strikes"]["entropy_bits"]
                          -recs_by_half["segunda_mitad"]["bateador"]["entropy_bits"],3)}]
    C={(c["month"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"month":day,"second_half":day in DAYS[4:],
      "entropy_bateador":C[(day,"bateador")]["entropy_bits"],
      "entropy_dos_strikes":C[(day,"dos_strikes")]["entropy_bits"],
      "entropy_dos_strikes_menos_bateador":round(C[(day,"dos_strikes")]["entropy_bits"]-C[(day,"bateador")]["entropy_bits"],3),
      "bip_bateador":C[(day,"bateador")]["bip"],"bip_dos_strikes":C[(day,"dos_strikes")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={"bateador":-1,"temprano":0,"dos_strikes":1}
    for name,pairs in (("Pool conteo vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce mes (game_date, marzo-septiembre en caché, sin octubre; marzo parcial) x pool de conteo al contacto (2 strikes s=2 / bateador 2-0,3-0,3-1 / temprano-neutro resto incl. 2-1), distinto de 239 (mes marginal), 243 (conteo x outs), 279 (mes x entrada), 283 (mes x bases) y 287 (mes x outs). BIP-condicional (sin tomas/whiffs/K/BB): el conteo al contacto ya seleccionó swing; el mes mezcla clima/rosters/call-ups/calendario; una temporada.",
      "method":"H(tipo) en mes x pool de conteo con composición/xwOBA/HR; pools primera mitad (mar-jun)/segunda (jul-sep) x conteo; contraste segunda menos primera por pool e interacción 2 strikes menos bateador; tabla mes x 12 conteos; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_month":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"month_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
