#!/usr/bin/env python3
"""
Zona de caída del despeje por CUARTO Y RELOJ — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: 214 caída proxy agregada, 218 persistencia por punter,
222 techo/clima, 226 marcador (con cruce Q4/prórroga grueso); reloj fue tempo/
hurry-up en ofensiva, no despejes. Aquí la caída proxy (yardline_100 −
kick_distance) por cuarto (qtr) y por tiempo restante en el cuarto
(quarter_seconds_remaining verificado), con residuo contra lo esperado por
banda de origen de 5 yd y cruce cuarto × últimos 2 minutos.
Límites: kick_distance no es tracking (el bote mueve el punto real); el reloj
mezcla marcador, timeouts y órdenes (pin vs bombazo); sin hang time: no
existe; bloqueados excluidos; 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_landing_quarter_time.py
Salida: docs/data/nfl_punt_landing_quarter_time.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
TIME_BUCKETS=[("gt10","Más de 10:00 en el cuarto"),("5_10","5:00–10:00"),
              ("2_5","2:00–5:00"),("lt2","Últimos 2:00 del cuarto")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def band(yard): return int(yard//5)*5
def time_bucket(s):
    if s>600: return "gt10"
    if s>300: return "5_10"
    if s>120: return "2_5"
    return "lt2"
def metrics(sel):
    return {"n":len(sel),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1),
      "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
      "landing_resid":round(statistics.mean(r["landing_resid"] for r in sel),2),
      "inside10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
      "inside10_resid_pp":round(100*statistics.mean(r["inside10_resid"] for r in sel),2),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "touchback_resid_pp":round(100*statistics.mean(r["touchback_resid"] for r in sel),2),
      "final_mean":round(statistics.mean(r["final"] for r in sel),1),
      "final_resid":round(statistics.mean(r["final_resid"] for r in sel),2),
      "origin_mean":round(statistics.mean(r["yardline"] for r in sel),1)}
def main():
    counts=Counter(); punts=[]; columns=set()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert "qtr" in reader.fieldnames and "quarter_seconds_remaining" in reader.fieldnames
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                qtr=fnum(r["qtr"]); qsr=fnum(r["quarter_seconds_remaining"])
                if gross is None or yard is None or qtr is None or qsr is None:
                    counts["sin_distancia_yardline_cuarto_o_reloj"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0
                ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                punts.append({"year":year,"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,
                  "touchback":tb,"qtr":int(qtr),"qsr":qsr,
                  "tbucket":time_bucket(qsr)})
    hang_cols=[c for c in sorted(columns) if any(p in c.lower() for p in
               ("hang","flight","air_time","airtime","punt_time","time_in_air"))]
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
    by_quarter=[]
    for q in sorted({r["qtr"] for r in punts}):
        sel=[r for r in punts if r["qtr"]==q]
        lab=f"Q{q}" if q<=4 else "Prórroga"
        by_quarter.append({"group":lab,"qtr":q,**metrics(sel)})
    by_time=[]
    for key,label in TIME_BUCKETS:
        sel=[r for r in punts if r["tbucket"]==key]
        if sel: by_time.append({"group":label,"tbucket":key,**metrics(sel)})
    cross=[]
    for q in (1,2,3,4):
        for late,llab in ((0,"más de 2:00"),(1,"últimos 2:00")):
            sel=[r for r in punts if r["qtr"]==q and (1 if r["qsr"]<=120 else 0)==late]
            if len(sel)>=50:
                cross.append({"group":f"Q{q} · {llab}","qtr":q,"late":llab,**metrics(sel)})
    halves=[]
    for lab,pred in (("Últimos 2:00 de la 1ª mitad (Q2)",lambda r:r["qtr"]==2 and r["qsr"]<=120),
                     ("Últimos 2:00 del partido (Q4)",lambda r:r["qtr"]==4 and r["qsr"]<=120),
                     ("Resto de despejes",lambda r:not((r["qtr"] in (2,4)) and r["qsr"]<=120))):
        sel=[r for r in punts if pred(r)]
        halves.append({"group":lab,**metrics(sel)})
    base=next(x for x in by_quarter if x["qtr"]==1)
    gaps=[{"group":f"{row['group']} − Q1","qtr":row["qtr"],"n":row["n"],
           "landing_resid_gap":round(row["landing_resid"]-base["landing_resid"],2),
           "gross_gap":round(row["gross_mean"]-base["gross_mean"],1),
           "touchback_resid_gap_pp":round(row["touchback_resid_pp"]-base["touchback_resid_pp"],2),
           "final_resid_gap":round(row["final_resid"]-base["final_resid"],2)}
          for row in by_quarter if row["qtr"]!=1]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "hang_time_columns":hang_cols,"counts":dict(counts),
      "punts_analyzed":len(punts),
      "limit_label":"Caída proxy por cuarto y reloj del cuarto (quarter_seconds_remaining) con residuo vs esperado por banda de origen de 5 yd, distinta de 214 (agregada), 218 (punter), 222 (techo/clima) y 226 (marcador, cruce Q4 grueso). Sin hang time: sigue sin existir. El reloj mezcla marcador, timeouts y órdenes; kick_distance no es tracking.",
      "method":"Esperado de liga por banda de origen; residuo por cuarto, por tramo de reloj del cuarto, cruce cuarto × últimos 2:00 y cierre de cada mitad; brechas contra Q1."},
      "by_quarter":by_quarter,"by_time":by_time,
      "quarter_x_late":cross,"half_closes":halves,"gaps_vs_q1":gaps}
    dest=REPO/"docs/data/nfl_punt_landing_quarter_time.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang_cols,dict(counts),"n",len(punts))
    print(by_quarter); print(by_time); print(cross); print(halves); print(gaps); print("->",dest)
if __name__=="__main__": main()
