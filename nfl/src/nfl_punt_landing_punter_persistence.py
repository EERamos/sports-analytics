#!/usr/bin/env python3
"""
Persistencia de la zona de caída POR PUNTER — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: la pieza 214 declaró el hueco de hang time (cero
columnas) y perfiló la caída proxy agregada, con tabla de punters 100+ en
promedio total. Aquí la pregunta es si la caída es una habilidad repetible
del punter: residuo contra lo esperado por banda de origen (yardline_100 en
bandas de 5), persistencia split-half (despejes alternos) y año a año
(30+ despejes por año), para caída residual, inside-10 y touchback.
Sin hang time (sigue sin existir en el pbp): no se inventa.
Límites: kick_distance no es tracking (el bote mueve el punto real); el
residuo mezcla pierna, cobertura, clima y órdenes del equipo (despejar
corto a propósito); bloqueados excluidos; 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_landing_punter_persistence.py
Salida: docs/data/nfl_punt_landing_persistence.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def band(yard): return int(yard//5)*5
def metrics(sel):
    return {"n":len(sel),
      "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
      "landing_resid":round(statistics.mean(r["landing_resid"] for r in sel),2),
      "inside10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
      "inside10_resid_pp":round(100*statistics.mean(r["inside10_resid"] for r in sel),2),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "touchback_resid_pp":round(100*statistics.mean(r["touchback_resid"] for r in sel),2),
      "final_resid":round(statistics.mean(r["final_resid"] for r in sel),2),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1)}
def main():
    counts=Counter(); punts=[]; columns=set()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0
                ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                punts.append({"year":year,"punter":r["punter_player_id"],
                  "punter_name":r["punter_player_name"],"gross":gross,
                  "yardline":yard,"landing":landing,"ret":ret,
                  "final":80.0 if tb else landing+ret,"touchback":tb,
                  "inside20":1 if r["punt_inside_twenty"]=="1" else 0})
    hang_cols=[c for c in sorted(columns) if any(p in c.lower() for p in
               ("hang","flight","air_time","airtime","punt_time","time_in_air"))]
    # Esperado de liga por banda de origen (5 yd): el residuo es la habilidad.
    by_band=defaultdict(list)
    for r in punts: by_band[band(r["yardline"])].append(r)
    expected={}
    for b,sel in by_band.items():
        expected[b]={"landing":statistics.mean(r["landing"] for r in sel),
          "inside10":statistics.mean(1<=r["landing"]<=10 for r in sel),
          "touchback":statistics.mean(r["touchback"] for r in sel),
          "final":statistics.mean(r["final"] for r in sel)}
    for r in punts:
        e=expected[band(r["yardline"])]
        r["landing_resid"]=r["landing"]-e["landing"]
        r["inside10_resid"]=(1 if 1<=r["landing"]<=10 else 0)-e["inside10"]
        r["touchback_resid"]=r["touchback"]-e["touchback"]
        r["final_resid"]=r["final"]-e["final"]
    origin_rows=[]
    for b in sorted(expected):
        sel=by_band[b]
        if len(sel)>=50:
            origin_rows.append({"group":f"Origen {b}–{b+4}","band":b,**metrics(sel)})
    pg=defaultdict(list)
    for r in punts:
        if r["punter"]: pg[(r["punter"],r["punter_name"])].append(r)
    punters=[]; split_pairs=defaultdict(list); yoy_pairs=defaultdict(list)
    for (pid,name),sel in pg.items():
        if len(sel)>=100:
            a=metrics(sel)
            punters.append({"punter":name,"group":name,"punts":len(sel),**a})
        if len(sel)>=100:
            h1,h2=sel[0::2],sel[1::2]
            if len(h1)>=50 and len(h2)>=50:
                for key in ("landing_resid","inside10_resid_pp","touchback_resid_pp","final_resid","landing_mean"):
                    split_pairs[key].append((metrics(h1)[key],metrics(h2)[key]))
        by_year=defaultdict(list)
        for r in sel: by_year[r["year"]].append(r)
        years=sorted(by_year)
        for y1,y2 in zip(years,years[1:]):
            if y2==y1+1 and len(by_year[y1])>=30 and len(by_year[y2])>=30:
                for key in ("landing_resid","inside10_resid_pp","touchback_resid_pp","final_resid"):
                    yoy_pairs[key].append((metrics(by_year[y1])[key],metrics(by_year[y2])[key]))
    punters.sort(key=lambda r:r["landing_resid"])
    labels={"landing_resid":"Caída residual (yd vs esperado por origen)",
      "inside10_resid_pp":"Inside-10 residual (pp)","touchback_resid_pp":"Touchback residual (pp)",
      "final_resid":"Posición final residual (yd)","landing_mean":"Caída media cruda (yd)"}
    persistence=[]
    for kind,pairs_map in (("Split-half (alternos)",split_pairs),("Año a año",yoy_pairs)):
        for key,pairs in pairs_map.items():
            r,n=corr(pairs)
            persistence.append({"group":f"{kind} · {labels[key]}","kind":kind,
                                "key":key,"r":r,"pairs":n})
    by_year=[]
    for year in range(2021,2027):
        sel=[r for r in punts if r["year"]==year]
        if sel: by_year.append({"group":str(year),"year":year,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "hang_time_columns":hang_cols,"counts":dict(counts),
      "punts_analyzed":len(punts),"punters_qualified":len(punters),
      "limit_label":"Persistencia de la caída proxy por punter (residuo vs esperado por banda de origen de 5 yd; split-half y año a año), distinta de 214 (caída agregada; punters solo en promedio total) y 206/210 (continuidad). Sin hang time: sigue sin existir en el pbp. kick_distance no es tracking; órdenes del equipo y cobertura mezcladas.",
      "method":"Esperado de liga por banda de origen; residuo por punter 100+; correlación split-half (alternos, 50+ por mitad) y año a año (30+ por año)."},
      "persistence":persistence,"by_origin":origin_rows,"by_year":by_year,
      "punters":punters}
    dest=REPO/"docs/data/nfl_punt_landing_persistence.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang_cols,dict(counts),"n",len(punts))
    print(persistence); print(punters[:6]); print(punters[-4:]); print("->",dest)
if __name__=="__main__": main()
