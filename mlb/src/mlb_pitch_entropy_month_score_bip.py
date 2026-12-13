#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x MARCADOR, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: mes x entrada/bases/outs/conteo (279/283/287/291),
marcador x outs/entrada/bases/conteo (251/255/259/263) y día x marcador
(307) ya existen; aquí mes (game_date, mar-sep) x pool de marcador
(bat_score_diff, perspectiva del bateo: perdiendo 5+, perdiendo 2-4,
cerrado |dif|<=1, ganando 2-4, ganando 5+), pools primera mitad (mar-jun)
contra segunda (jul-sep) e interacción; tabla mes x 7 bandas como
sensibilidad. Marzo parcial, sin octubre en caché.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el marcador al contacto
ya seleccionó el guion); el mes mezcla calendario/parques/rotaciones/
rosters de septiembre y el marcador entrada/bullpen; una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_entropy_month_score_bip.py
Salida: docs/data/mlb_pitch_entropy_month_score.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
DAYS=["Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre"]
MONTH_NUM={m:i+3 for i,m in enumerate(DAYS)}
POOLS=[("perdiendo5","Perdiendo por 5+"),("perdiendo24","Perdiendo 2–4"),
       ("cerrado","Cerrado |dif|≤1"),("ganando24","Ganando 2–4"),("ganando5","Ganando por 5+")]
BUCKETS=[("le_-5","Perdiendo por 5+ (≤−5)"),("-4_-2","Perdiendo 2–4"),
         ("-1","Perdiendo por 1"),("0","Empate"),("1","Ganando por 1"),
         ("2_4","Ganando 2–4"),("ge_5","Ganando por 5+ (≥+5)")]
def pool_of(d):
    return "perdiendo5" if d<=-5 else "perdiendo24" if d<=-2 else "cerrado" if d<=1 else "ganando24" if d<=4 else "ganando5"
def bucket(d):
    if d<=-5: return "le_-5"
    if d<=-2: return "-4_-2"
    if d==-1: return "-1"
    if d==0: return "0"
    if d==1: return "1"
    if d<=4: return "2_4"
    return "ge_5"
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
                assert {"game_date","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                diff=num(r.get("bat_score_diff"))
                if diff is None:
                    excluded["sin_diferencia"]+=1; continue
                day=DAYS[gd.month-3] if 3<=gd.month<=9 else None
                if day is None:
                    excluded[f"mes_fuera_{gd.month}"]+=1; continue
                pool=pool_of(diff); b=bucket(diff); pt=r["pitch_type"]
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
                absent.append({"group":f"{day} · {plab}","month":day,"month_num":MONTH_NUM[day],"pool":pool,
                               "absent":True,"bip":0}); continue
            rec=row(f"{day} · {plab}",cell[(day,pool)],cx[(day,pool)],ch[(day,pool)])
            rec.update({"month":day,"month_num":MONTH_NUM[day],"pool":pool,"pool_label":plab,
                        "second_half":day in DAYS[4:],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_cells=[]; state_absent=[]
    for day in DAYS:
        for b,blab in BUCKETS:
            if sum(scell[(day,b)].values())==0:
                state_absent.append({"group":f"{day} · {blab}","month":day,"month_num":MONTH_NUM[day],
                                     "bucket":b,"absent":True,"bip":0}); continue
            rec=row(f"{day} · {blab}",scell[(day,b)],sx[(day,b)],sh[(day,b)])
            rec.update({"month":day,"month_num":MONTH_NUM[day],"bucket":b,"bucket_label":blab,
                        "pool":pool_of({"le_-5":-5,"-4_-2":-3,"-1":-1,"0":0,"1":1,"2_4":3,"ge_5":5}[b]),
                        "small_cell":bool(rec["bip"]<500)})
            state_cells.append(rec)
    day_rows=[]
    for day in DAYS:
        xs=[x for pool,_ in POOLS for x in cx[(day,pool)]]
        hs=[x for pool,_ in POOLS for x in ch[(day,pool)]]
        rec=row(day,by_day[day],xs,hs); rec.update({"month":day,"month_num":MONTH_NUM[day],"second_half":day in DAYS[4:]})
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
            pools.append({"group":f"{half_lab} · {plab}","pool_months":half_key,
                          "pool_months_label":half_lab,"pool":pool,"pool_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_half[half_key]=recs
    gaps={pool:round(recs_by_half["segunda_mitad"][pool]["entropy_bits"]
                   -recs_by_half["primera_mitad"][pool]["entropy_bits"],3) for pool,_ in POOLS}
    contrasts=[
      {"group":"Entropía segunda mitad − primera mitad (bits)","key":"entropy_bits",
       **gaps,
       "interaction_ganando5_menos_cerrado":round(gaps["ganando5"]-gaps["cerrado"],3),
       "interaction_perdiendo5_menos_cerrado":round(gaps["perdiendo5"]-gaps["cerrado"],3)},
      {"group":"Entropía marcador − cerrado por mitad (bits)","key":"entropy_bits",
       "ganando5_primera_mitad":round(recs_by_half["primera_mitad"]["ganando5"]["entropy_bits"]-recs_by_half["primera_mitad"]["cerrado"]["entropy_bits"],3),
       "ganando5_segunda_mitad":round(recs_by_half["segunda_mitad"]["ganando5"]["entropy_bits"]-recs_by_half["segunda_mitad"]["cerrado"]["entropy_bits"],3),
       "perdiendo5_primera_mitad":round(recs_by_half["primera_mitad"]["perdiendo5"]["entropy_bits"]-recs_by_half["primera_mitad"]["cerrado"]["entropy_bits"],3),
       "perdiendo5_segunda_mitad":round(recs_by_half["segunda_mitad"]["perdiendo5"]["entropy_bits"]-recs_by_half["segunda_mitad"]["cerrado"]["entropy_bits"],3)}]
    C={(c["month"],c["pool"]):c for c in cells}
    day_contrasts=[{"group":day,"month":day,"month_num":MONTH_NUM[day],"second_half":day in DAYS[4:],
      "entropy_cerrado":C[(day,"cerrado")]["entropy_bits"],
      "entropy_ganando5":C[(day,"ganando5")]["entropy_bits"],
      "entropy_ganando5_menos_cerrado":round(C[(day,"ganando5")]["entropy_bits"]-C[(day,"cerrado")]["entropy_bits"],3),
      "entropy_perdiendo5_menos_cerrado":round(C[(day,"perdiendo5")]["entropy_bits"]-C[(day,"cerrado")]["entropy_bits"],3),
      "bip_cerrado":C[(day,"cerrado")]["bip"],"bip_ganando5":C[(day,"ganando5")]["bip"]} for day in DAYS]
    corrs=[]
    pool_idx={p:i for i,(p,_) in enumerate(POOLS)}
    for name,pairs in (("Pool de marcador vs entropía (celdas)",[(pool_idx[c["pool"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce mes (game_date, mar-sep) x pool de marcador (bat_score_diff, perspectiva del bateo), distinto de mes x entrada/bases/outs/conteo (279/283/287/291), marcador x outs/entrada/bases/conteo (251/255/259/263) y día x marcador (307). Marzo parcial, sin octubre. BIP-condicional (sin tomas/whiffs/K/BB): el marcador al contacto ya seleccionó el guion; el mes mezcla calendario/parques/rotaciones/rosters; una temporada 2026.",
      "method":"H(tipo) en mes x pool de marcador (perdiendo 5+/2-4, cerrado |dif|<=1, ganando 2-4/5+) con composición/xwOBA/HR; pools primera mitad (mar-jun)/segunda (jul-sep) x marcador; contraste segunda menos primera por marcador e interacción paliza menos cerrado; tabla mes x 7 bandas; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_month":day_rows,"by_pool":pool_rows,"pools":pools,
      "contrasts":contrasts,"month_contrasts":day_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_score.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(cells); print(day_rows); print(pool_rows)
    print(pools); print(contrasts); print(day_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
