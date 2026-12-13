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
Uso: python3 mlb/src/mlb_pitch_entropy_weekday_base_bip.py
Salida: docs/data/mlb_pitch_entropy_weekday_base.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
STATES=[(0,0,0,"Vacías"),(1,0,0,"1ª"),(0,1,0,"2ª"),(0,0,1,"3ª"),
        (1,1,0,"1ª y 2ª"),(1,0,1,"1ª y 3ª"),(0,1,1,"2ª y 3ª"),(1,1,1,"Llenas")]
POOLS=[("vacias","Vacías"),("solo_1a","Solo 1ª"),("risp","RISP (2ª o 3ª)")]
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
                assert {"game_date","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                day=DAYS[gd.weekday()]
                state=tuple(1 if (r.get(k) or "").strip() not in ("","0","0.0") else 0 for k in ("on_1b","on_2b","on_3b"))
                pool=pool_of(state); pt=r["pitch_type"]
                slabel=dict((st[:3],st[3]) for st in STATES)[state]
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
        for st in STATES:
            slabel=st[3]
            if sum(scell[(day,slabel)].values())==0:
                state_absent.append({"group":f"{day} · {slabel}","weekday":day,
                                     "state":slabel,"absent":True,"bip":0}); continue
            rec=row(f"{day} · {slabel}",scell[(day,slabel)],sx[(day,slabel)],sh[(day,slabel)])
            rec.update({"weekday":day,"state":slabel,"pool":pool_of(st[:3]),
                        "small_cell":bool(rec["bip"]<500)})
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
       "vacias":gaps["vacias"],"solo_1a":gaps["solo_1a"],"risp":gaps["risp"],
       "interaction_risp_menos_vacias":round(gaps["risp"]-gaps["vacias"],3)},
      {"group":"Entropía RISP − vacías por pool de días (bits)","key":"entropy_bits",
       "entre_semana":round(recs_by_half["entre_semana"]["risp"]["entropy_bits"]
                            -recs_by_half["entre_semana"]["vacias"]["entropy_bits"],3),
       "fin_semana":round(recs_by_half["fin_semana"]["risp"]["entropy_bits"]
                          -recs_by_half["fin_semana"]["vacias"]["entropy_bits"],3)}]
    C={(c["weekday"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"weekday":day,"weekend":day in DAYS[5:],
      "entropy_vacias":C[(day,"vacias")]["entropy_bits"],
      "entropy_risp":C[(day,"risp")]["entropy_bits"],
      "entropy_risp_menos_vacias":round(C[(day,"risp")]["entropy_bits"]-C[(day,"vacias")]["entropy_bits"],3),
      "bip_vacias":C[(day,"vacias")]["bip"],"bip_risp":C[(day,"risp")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={"vacias":-1,"solo_1a":0,"risp":1}
    for name,pairs in (("Pool bases vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce día de semana (game_date) x pool de bases (vacías/solo 1ª/RISP desde on_1b/on_2b/on_3b), distinto de 275 (día x entrada), 283 (mes x bases) y 211 (bases marginal). BIP-condicional (sin tomas/whiffs/K/BB): con RISP el BIP ya seleccionó turno/bullpen; el día mezcla calendario/parques/series/rotaciones; una temporada 2026 sin octubre en caché.",
      "method":"H(tipo) en día x pool de bases con composición/xwOBA/HR; pools entre semana (lun-vie)/fin de semana (sáb-dom) x bases; contraste fin menos entre por pool e interacción RISP menos vacías; tabla día x 8 estados; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_weekday":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"weekday_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_weekday_base.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
