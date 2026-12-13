#!/usr/bin/env python3
"""
Entropía de la mezcla: MES x CONTEO x MITAD DE ENTRADA, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (plate_x/plate_z
existen en la caché; no hay columnas de día/noche).
Verificación/pivote: mes x conteo ya existía, mes x mitad de entrada
era la 407, mes x outs x mitad la 411 y mes x bases x mitad la 415; el
triple mes (game_date, marzo-septiembre en la caché; sin octubre) x
pool de conteo al contacto (temprano/neutro / conteo de bateador
2-0,3-0,3-1 / 2 strikes, balls/strikes verificados) x mitad de entrada
(alta = Top, batea el visitante; baja = Bot, batea el local) no
existía. Pools primera mitad de temporada (mar-jun) contra segunda
(jul-sep) por conteo x mitad e interacción; tabla mes x conteo x mitad
x platoon como sensibilidad. Marzo parcial.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo y la mitad
al contacto ya seleccionaron swing, supervivencia del turno y quién
batea/lanza, y el local batea último); el mes mezcla clima/rosters/
call-ups de septiembre/calendario/parques; una temporada 2026 sin
octubre.
Uso: python3 mlb/src/mlb_pitch_entropy_month_count_half_bip.py
Salida: docs/data/mlb_pitch_entropy_month_count_half.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
MONTHS=[(3,"Marzo"),(4,"Abril"),(5,"Mayo"),(6,"Junio"),(7,"Julio"),(8,"Agosto"),(9,"Septiembre")]
DAYS=[lab for _,lab in MONTHS]
OUTS=[("temprano","Temprano/neutro"),("bateador","Conteo de bateador"),("dos_strikes","2 strikes")]  # pool de conteo
HALVES=[("alta","Mitad alta (batea visitante)"),("baja","Mitad baja (batea local)")]
def platoon_of(stand,p_throws):
    s=(stand or "").strip().upper(); p=(p_throws or "").strip().upper()
    if s not in ("L","R") or p not in ("L","R"): return None
    return "mismo" if s==p else "contrario"
def half_of(topbot):
    t=(topbot or "").strip()
    return "alta" if t=="Top" else "baja" if t=="Bot" else None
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
    by_month=defaultdict(Counter); mx=defaultdict(list); mh=defaultdict(list)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"game_date","stand","p_throws","pitch_type","inning_topbot","balls","strikes","plate_x","plate_z"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError:
                    excluded["sin_game_date_valida"]+=1; continue
                half=half_of(r.get("inning_topbot"))
                if half is None:
                    excluded["sin_mitad_valida"]+=1; continue
                b,stk=num(r.get("balls")),num(r.get("strikes"))
                if b is None or stk is None or not (0<=b<=3 and 0<=stk<=2):
                    excluded["conteo_invalido"]+=1; continue
                outs="dos_strikes" if stk==2 else "bateador" if (b,stk) in ((2,0),(3,0),(3,1)) else "temprano"
                month=dict(MONTHS).get(gd.month)
                if month is None:
                    excluded["mes_fuera_mar_sep"]+=1; continue
                pl=platoon_of(r.get("stand"),r.get("p_throws")); pt=r["pitch_type"]
                key=(month,outs,half); skey=(month,outs,half,pl)
                cell[key][pt]+=1
                if pl: scell[skey][pt]+=1
                by_month[month][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[key].append(hr); mh[month].append(hr); lh.append(hr)
                if pl: sh[skey].append(hr)
                if xw is not None:
                    cx[key].append(xw); mx[month].append(xw); lx.append(xw)
                    if pl: sx[skey].append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for month in DAYS:
        for outs,olab in OUTS:
            for half,hlab in HALVES:
                key=(month,outs,half)
                if sum(cell[key].values())==0:
                    absent.append({"group":f"{month} · {olab} · {hlab}","month":month,"count_pool":outs,"half":half,
                                   "absent":True,"bip":0}); continue
                rec=row(f"{month} · {olab} · {hlab}",cell[key],cx[key],ch[key])
                rec.update({"month":month,"count_pool":outs,"count_pool_label":olab,"half":half,"half_label":hlab,
                            "second_half_season":month in DAYS[4:],
                            "small_cell":bool(rec["bip"]<500),
                            "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
                cells.append(rec)
    state_cells=[]; state_absent=[]
    for month in DAYS:
        for outs,olab in OUTS:
            for half,hlab in HALVES:
                for pl,plab in (("mismo","mismo lado"),("contrario","lado contrario")):
                    skey=(month,outs,half,pl)
                    if sum(scell[skey].values())==0:
                        state_absent.append({"group":f"{month} · {olab} · {hlab} · {plab}","month":month,
                                             "count_pool":outs,"half":half,"platoon":pl,"absent":True,"bip":0}); continue
                    rec=row(f"{month} · {olab} · {hlab} · {plab}",scell[skey],sx[skey],sh[skey])
                    rec.update({"month":month,"count_pool":outs,"count_pool_label":olab,"half":half,"half_label":hlab,
                                "platoon":pl,"small_cell":bool(rec["bip"]<500)})
                    state_cells.append(rec)
    month_rows=[]
    for month in DAYS:
        rec=row(month,by_month[month],mx[month],mh[month])
        rec.update({"month":month,"second_half_season":month in DAYS[4:]})
        month_rows.append(rec)
    SEASONS=[("primera_mitad","Primera mitad (mar–jun)",DAYS[:4]),
             ("segunda_mitad","Segunda mitad (jul–sep)",DAYS[4:])]
    def pooled(months,outs,half):
        c=Counter(); xs=[]; hs=[]
        for month in months:
            key=(month,outs,half); c.update(cell[key]); xs+=cx[key]; hs+=ch[key]
        return row("pool",c,xs,hs)
    pools=[]; recs={}
    for skey,slab,months in SEASONS:
        for outs,olab in OUTS:
            for half,hlab in HALVES:
                rec=pooled(months,outs,half); recs[(skey,outs,half)]=rec
                pools.append({"group":f"{slab} · {olab} · {hlab}","season_half":skey,
                              "season_half_label":slab,"count_pool":outs,"count_pool_label":olab,
                              "half":half,"half_label":hlab,
                              **{k:v for k,v in rec.items() if k!="group"}})
    contrasts=[]
    for outs,olab in OUTS:
        gaps={half:round(recs[("segunda_mitad",outs,half)]["entropy_bits"]
                         -recs[("primera_mitad",outs,half)]["entropy_bits"],3) for half,_ in HALVES}
        baja_alta={skey:round(recs[(skey,outs,"baja")]["entropy_bits"]
                              -recs[(skey,outs,"alta")]["entropy_bits"],3) for skey,_,_ in SEASONS}
        contrasts.append({"group":f"{olab}: segunda − primera mitad de temporada por mitad de entrada (bits)",
          "count_pool":outs,"count_pool_label":olab,**gaps,
          "interaction_baja_menos_alta":round(gaps["baja"]-gaps["alta"],3),
          "baja_menos_alta_primera_mitad":baja_alta["primera_mitad"],
          "baja_menos_alta_segunda_mitad":baja_alta["segunda_mitad"],
          "bip_primera_alta":recs[("primera_mitad",outs,"alta")]["bip"],
          "bip_primera_baja":recs[("primera_mitad",outs,"baja")]["bip"],
          "bip_segunda_alta":recs[("segunda_mitad",outs,"alta")]["bip"],
          "bip_segunda_baja":recs[("segunda_mitad",outs,"baja")]["bip"]})
    C={(c["month"],c["count_pool"],c["half"]):c for c in cells}
    month_contrasts=[]
    for month in DAYS:
        for outs,olab in OUTS:
            a=C[(month,outs,"alta")]; b=C[(month,outs,"baja")]
            month_contrasts.append({"group":f"{month} · {olab}","month":month,"count_pool":outs,"count_pool_label":olab,
              "second_half_season":month in DAYS[4:],
              "entropy_alta":a["entropy_bits"],"entropy_baja":b["entropy_bits"],
              "entropy_baja_menos_alta":round(b["entropy_bits"]-a["entropy_bits"],3),
              "bip_alta":a["bip"],"bip_baja":b["bip"]})
    corrs=[]
    for name,pairs in (("Pool de conteo (bateador/temprano/2 strikes) vs entropía (celdas)",[({"bateador":-1,"temprano":0,"dos_strikes":1}[c["count_pool"]],c["entropy_bits"]) for c in cells]),
                       ("Mitad baja vs entropía (celdas)",[(1 if c["half"]=="baja" else 0,c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Triple mes (game_date, marzo-septiembre; marzo parcial, sin octubre en caché) x pool de conteo al contacto (temprano/neutro / conteo de bateador 2-0,3-0,3-1 / 2 strikes, balls/strikes) x mitad de entrada (alta=Top batea el visitante / baja=Bot batea el local); pivote verificado: mes x conteo ya existía, mes x mitad era la 407, mes x outs x mitad la 411 y mes x bases x mitad la 415. BIP-condicional (sin tomas/whiffs/K/BB): conteo y mitad al contacto ya seleccionaron swing, supervivencia del turno y quién batea/lanza, con el local bateando último; el mes mezcla clima/rosters/call-ups de septiembre/calendario/parques; una temporada 2026. La caché trae plate_x/plate_z y no trae columnas de día/noche.",
      "method":"H(tipo) en mes x conteo x mitad de entrada con composición/xwOBA/HR; pools primera mitad de temporada (mar-jun)/segunda (jul-sep) x conteo x mitad; contraste segunda menos primera por conteo y mitad, baja menos alta por conteo y mitad de temporada e interacción; tabla mes x conteo x mitad x platoon; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"state_cells":state_cells,
      "by_month":month_rows,"pools":pools,
      "contrasts":contrasts,"month_contrasts":month_contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_month_count_half.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]),
          "state_small",sum(1 for c in state_cells if c["small_cell"]))
    print(league_row); print(pools); print(contrasts); print(month_contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
