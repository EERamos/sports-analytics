#!/usr/bin/env python3
"""
Zona de caída del despeje por ESTADO DEL MARCADOR — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: 214 caída proxy agregada, 218 persistencia por punter,
222 techo/clima; estado del marcador fue EPA/garbage (58) y hurry-up (146),
no despejes. Aquí la caída proxy (yardline_100 − kick_distance) por diferencia
de marcador del equipo que despeja (score_differential verificado), con residuo
contra lo esperado por banda de origen de 5 yd, y cruce con tramo tardío
(Q4/prórroga) para separar guion de posición de campo. Sin hang time: no existe.
Límites: kick_distance no es tracking (el bote mueve el punto real); el marcador
mezcla calidad de equipo, reloj y órdenes (pin vs bombazo); bloqueados excluidos;
2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_landing_score_state.py
Salida: docs/data/nfl_punt_landing_score_state.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
BUCKETS=[("perdiendo15","Perdiendo por 15+"),("perdiendo8_14","Perdiendo 8–14"),
         ("perdiendo1_7","Perdiendo 1–7"),("empate","Empate"),
         ("ganando1_7","Ganando 1–7"),("ganando8_14","Ganando 8–14"),
         ("ganando15","Ganando por 15+")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def band(yard): return int(yard//5)*5
def bucket(d):
    if d<=-15: return "perdiendo15"
    if d<=-8: return "perdiendo8_14"
    if d<=-1: return "perdiendo1_7"
    if d==0: return "empate"
    if d<=7: return "ganando1_7"
    if d<=14: return "ganando8_14"
    return "ganando15"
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
      "origin_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "diff_mean":round(statistics.mean(r["diff"] for r in sel),1)}
def main():
    counts=Counter(); punts=[]; columns=set()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert "score_differential" in reader.fieldnames
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                diff=fnum(r["score_differential"]); qtr=fnum(r["qtr"])
                if gross is None or yard is None or diff is None:
                    counts["sin_distancia_yardline_o_marcador"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0
                ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                punts.append({"year":year,"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,
                  "touchback":tb,"diff":diff,"bucket":bucket(diff),
                  "late":1 if (qtr or 0)>=4 else 0})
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
    by_bucket=[]
    for key,label in BUCKETS:
        sel=[r for r in punts if r["bucket"]==key]
        if sel: by_bucket.append({"group":label,"bucket":key,**metrics(sel)})
    # Cruce marcador x tramo: ¿el guion tardío mueve el pin o el bombazo?
    cross=[]
    for key,label in BUCKETS:
        for late,llab in ((0,"Q1–Q3"),(1,"Q4/prórroga")):
            sel=[r for r in punts if r["bucket"]==key and r["late"]==late]
            if len(sel)>=50:
                cross.append({"group":f"{label} · {llab}","bucket":key,
                              "late":llab,**metrics(sel)})
    # Origen corto (pin) vs largo (bombazo) dentro de cada estado.
    cross_origin=[]
    for key,label in BUCKETS:
        for olab,lo,hi in (("origen ≤50 (pin)",0,50),("origen 51+ (bombazo)",51,200)):
            sel=[r for r in punts if r["bucket"]==key and lo<=r["yardline"]<=hi]
            if len(sel)>=50:
                cross_origin.append({"group":f"{label} · {olab}","bucket":key,
                                     "origin":olab,**metrics(sel)})
    base=next(x for x in by_bucket if x["bucket"]=="empate")
    gaps=[{"group":f"{row['group']} − empate","bucket":row["bucket"],"n":row["n"],
           "landing_resid_gap":round(row["landing_resid"]-base["landing_resid"],2),
           "gross_gap":round(row["gross_mean"]-base["gross_mean"],1),
           "touchback_resid_gap_pp":round(row["touchback_resid_pp"]-base["touchback_resid_pp"],2),
           "final_resid_gap":round(row["final_resid"]-base["final_resid"],2)}
          for row in by_bucket if row["bucket"]!="empate"]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "hang_time_columns":hang_cols,"counts":dict(counts),
      "punts_analyzed":len(punts),
      "limit_label":"Caída proxy por estado del marcador (score_differential del equipo que despeja) con residuo vs esperado por banda de origen de 5 yd, distinta de 214 (agregada), 218 (punter), 222 (techo/clima) y 58/146 (EPA/tempo por marcador). Sin hang time: sigue sin existir en el pbp. El marcador mezcla equipo, reloj y órdenes; kick_distance no es tracking.",
      "method":"Esperado de liga por banda de origen; residuo por cubeta de marcador, cruce con Q4/prórroga y con origen corto/largo; brechas contra empate."},
      "by_bucket":by_bucket,"bucket_x_late":cross,
      "bucket_x_origin":cross_origin,"gaps_vs_tie":gaps}
    dest=REPO/"docs/data/nfl_punt_landing_score_state.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang_cols,dict(counts),"n",len(punts))
    print(by_bucket); print(cross); print(gaps); print("->",dest)
if __name__=="__main__": main()
