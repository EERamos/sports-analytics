#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x FASE DE ENTRADA, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 239 mes marginal, 207 entrada marginal, 275 día x
entrada, 271 entrada x bases; aquí mes (game_date, marzo-septiembre en
la caché; sin octubre) x fase (1-3/4-6/7-9/10+), pools primera mitad
(mar-jun) contra segunda (jul-sep) por fase e interacción 7-9 menos 1-3;
extras 10+ aparte por celda chica (ghost runner declarado). Marzo es
parcial (3,698 BIP) y se declara.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; tarde el BIP ya
seleccionó bullpen/turno); el mes mezcla clima, rosters, call-ups de
septiembre, calendario y parques; una temporada; asociación, no efecto
del mes.
Uso: python3 mlb/src/mlb_pitch_entropy_month_inning_bip.py
Salida: docs/data/mlb_pitch_entropy_month_inning.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
MONTHS=[(3,"Marzo"),(4,"Abril"),(5,"Mayo"),(6,"Junio"),(7,"Julio"),(8,"Agosto"),(9,"Septiembre")]
DAYS=[lab for _,lab in MONTHS]
PHASES=[("1_3","Entradas 1–3"),("4_6","Entradas 4–6"),
        ("7_9","Entradas 7–9"),("10p","Extras 10+")]
POOLS=[("primera_mitad","Primera mitad (mar–jun)",DAYS[:4]),
       ("segunda_mitad","Segunda mitad (jul–sep)",DAYS[4:])]
def phase(i):
    return "1_3" if i<=3 else "4_6" if i<=6 else "7_9" if i<=9 else "10p"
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
    by_day=defaultdict(Counter); by_phase=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"game_date","inning","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning"))
                if inn is None or inn<1:
                    excluded["sin_entrada"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                if gd.month not in dict(MONTHS):
                    excluded["mes_fuera_mar_sep"]+=1; continue
                day=dict(MONTHS)[gd.month]; ph=phase(int(inn)); pt=r["pitch_type"]
                cell[(day,ph)][pt]+=1; by_day[day][pt]+=1; by_phase[ph][pt]+=1
                league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(day,ph)].append(hr); lh.append(hr)
                if xw is not None: cx[(day,ph)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for day in DAYS:
        for ph,plab in PHASES:
            if sum(cell[(day,ph)].values())==0:
                absent.append({"group":f"{day} · {plab}","month":day,"phase":ph,
                               "absent":True,"bip":0}); continue
            rec=row(f"{day} · {plab}",cell[(day,ph)],cx[(day,ph)],ch[(day,ph)])
            rec.update({"month":day,"phase":ph,"phase_label":plab,
                        "second_half":day in DAYS[4:],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for ph,_ in PHASES for x in cx[(day,ph)]]
        hs=[x for ph,_ in PHASES for x in ch[(day,ph)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"month":day,"second_half":day in DAYS[4:]})
        day_rows.append(rec)
    phase_rows=[]
    for ph,plab in PHASES:
        xs=[x for day in DAYS for x in cx[(day,ph)]]
        hs=[x for day in DAYS for x in ch[(day,ph)]]
        rec=row(plab,by_phase[ph],xs,hs); rec.update({"phase":ph,"phase_label":plab})
        phase_rows.append(rec)
    def pooled(days,ph):
        c=Counter(); xs=[]; hs=[]
        for day in days:
            c.update(cell[(day,ph)]); xs+=cx[(day,ph)]; hs+=ch[(day,ph)]
        return row("pool",c,xs,hs)
    pools=[]; recs_by_pool={}
    for pool_key,pool_lab,days in POOLS:
        recs={}
        for ph,plab in PHASES:
            rec=pooled(days,ph); recs[ph]=rec
            pools.append({"group":f"{pool_lab} · {plab}","pool":pool_key,
                          "pool_label":pool_lab,"phase":ph,"phase_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_pool[pool_key]=recs
    gaps={ph:round(recs_by_pool["segunda_mitad"][ph]["entropy_bits"]
                   -recs_by_pool["primera_mitad"][ph]["entropy_bits"],3) for ph,_ in PHASES}
    contrasts=[
      {"group":"Entropía segunda mitad − primera mitad (bits)","key":"entropy_bits",
       "p1_3":gaps["1_3"],"p4_6":gaps["4_6"],"p7_9":gaps["7_9"],"p10p":gaps["10p"],
       "interaction_7_9_menos_1_3":round(gaps["7_9"]-gaps["1_3"],3)},
      {"group":"Entropía 7–9 − 1–3 por pool (bits)","key":"entropy_bits",
       "primera_mitad":round(recs_by_pool["primera_mitad"]["7_9"]["entropy_bits"]
                            -recs_by_pool["primera_mitad"]["1_3"]["entropy_bits"],3),
       "segunda_mitad":round(recs_by_pool["segunda_mitad"]["7_9"]["entropy_bits"]
                          -recs_by_pool["segunda_mitad"]["1_3"]["entropy_bits"],3)}]
    C={(c["month"],c["phase"]):c for c in cells}
    day_contrasts=[{"group":day,"month":day,"second_half":day in DAYS[4:],
      "entropy_1_3":C[(day,"1_3")]["entropy_bits"],"entropy_7_9":C[(day,"7_9")]["entropy_bits"],
      "entropy_7_9_menos_1_3":round(C[(day,"7_9")]["entropy_bits"]-C[(day,"1_3")]["entropy_bits"],3),
      "bip_1_3":C[(day,"1_3")]["bip"],"bip_7_9":C[(day,"7_9")]["bip"]} for day in DAYS]
    corrs=[]
    phase_idx={"1_3":1,"4_6":2,"7_9":3,"10p":4}
    for name,pairs in (("Fase vs entropía (celdas)",[(phase_idx[c["phase"]],c["entropy_bits"]) for c in cells]),
                       ("Segunda mitad vs entropía (celdas)",[(1 if c["second_half"] else 0,c["entropy_bits"]) for c in cells]),
                       ("Mes vs entropía (celdas)",[([lab for _,lab in MONTHS].index(c["month"])+3,c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Cruce mes (game_date, marzo-septiembre en caché, sin octubre; marzo parcial) x fase de entrada (1-3/4-6/7-9/10+), distinto de 239 (mes marginal), 207 (entrada marginal), 275 (día x entrada) y 271 (entrada x bases). BIP-condicional (sin tomas/whiffs/K/BB): tarde el BIP ya seleccionó bullpen/turno; el mes mezcla clima/rosters/call-ups/calendario; extras 10+ con ghost runner y celdas chicas; una temporada.",
      "method":"H(tipo) en mes x fase de entrada con composición/xwOBA/HR; pools primera mitad (mar-jun)/segunda (jul-sep) x fase; contraste segunda menos primera por fase e interacción 7-9 menos 1-3; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"by_month":day_rows,
      "by_phase":phase_rows,"pools":pools,"contrasts":contrasts,
      "month_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_inning.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(phase_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
