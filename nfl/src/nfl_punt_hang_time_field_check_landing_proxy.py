#!/usr/bin/env python3
"""
Hang time del despeje: VERIFICACIÓN DE CAMPOS y pivote — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: se buscaron columnas de hang time/tiempo de vuelo en
las 372 columnas del pbp (hang, flight, air_time, punt_time...): CERO.
Sin hang time no hay pieza de hang time; se declara el hueco y se pivota a
lo observable vecino: la ZONA DE CAÍDA proxy = yardline_100 - kick_distance
(dónde termina el vuelo según la distancia registrada), validada contra
punt_inside_twenty / punt_in_endzone, y su resultado (fair catch, retorno,
touchback, posición final). Distinto de 50 (decisión), 206/210
(continuidad/retorno por pareja) y 194/198 (carga).
Límites: kick_distance es distancia registrada del despeje, no tracking de
la caída (un bote puede mover el punto real); sin hang time ni cobertura,
la zona de caída mezcla distancia y posición de origen; bloqueados
excluidos; 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_hang_time_field_check_landing_proxy.py
Salida: docs/data/nfl_punt_landing_proxy.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
HANG_PATTERNS=("hang","flight","air_time","airtime","punt_time","time_in_air")
LANDING=[("En la endzone (≤0)",-999,1),("Caída 1–5",1,6),("Caída 6–10",6,11),
         ("Caída 11–20",11,21),("Caída 21–40",21,41),("Caída 41+",41,999)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    if not sel: return {"n":0}
    attempted=[r for r in sel if r["attempted"]]
    return {"n":len(sel),
      "fair_catch_pct":round(statistics.mean(r["fair_catch"] for r in sel),4),
      "attempted_pct":round(len(attempted)/len(sel),4),
      "return_yards_mean":round(statistics.mean(r["ret"] for r in sel),2),
      "return_10plus_pct":round(statistics.mean(r["ret"]>=10 for r in sel),4),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "inside20_pct":round(statistics.mean(r["inside20"] for r in sel),4),
      "downed_oob_pct":round(statistics.mean(r["downed_oob"] for r in sel),4),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1),
      "yardline100_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "final_yardline100_mean":round(statistics.mean(r["final"] for r in sel),1)}
def main():
    counts=Counter(); columns_by_year={}; punts=[]
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns_by_year[year]=reader.fieldnames
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                fair=1 if r["punt_fair_catch"]=="1" else 0
                tb=1 if r["touchback"]=="1" else 0
                ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                # Posición final proxy: touchback sale a la 20 rival
                # (yardline_100=80 desde el que despeja).
                final=80.0 if tb else landing+ret
                punts.append({"year":year,"team":r["posteam"],
                  "punter":r["punter_player_id"],"punter_name":r["punter_player_name"],
                  "gross":gross,"yardline":yard,"landing":landing,"ret":ret,
                  "final":final,"fair_catch":fair,"touchback":tb,
                  "attempted":1 if r["punt_returner_player_id"] and not fair else 0,
                  "inside20":1 if r["punt_inside_twenty"]=="1" else 0,
                  "in_endzone":1 if r["punt_in_endzone"]=="1" else 0,
                  "downed_oob":1 if (r["punt_downed"]=="1" or r["punt_out_of_bounds"]=="1") else 0})
    all_cols=sorted({c for cols in columns_by_year.values() for c in cols})
    hang_cols=[c for c in all_cols if any(p in c.lower() for p in HANG_PATTERNS)]
    punt_cols=[c for c in all_cols if "punt" in c or "kick" in c or "return" in c]
    # Validación del proxy contra las banderas oficiales.
    inside=[r for r in punts if r["inside20"]]
    endzone=[r for r in punts if r["in_endzone"]]
    validation={
      "inside20_n":len(inside),
      "inside20_landing_1_20_pct":round(statistics.mean(1<=r["landing"]<=20 for r in inside),4) if inside else None,
      "in_endzone_n":len(endzone),
      "in_endzone_landing_le0_pct":round(statistics.mean(r["landing"]<=0 for r in endzone),4) if endzone else None}
    by_landing=[]
    for label,lo,hi in LANDING:
        sel=[r for r in punts if lo<=r["landing"]<hi]
        if sel: by_landing.append({"group":label,"landing_band":label,**agg(sel)})
    # Control por origen: misma caída, distinto punto de partida.
    by_origin=[]
    for label,lo,hi in (("Origen campo propio (61+)",61,999),
                        ("Origen medio campo (41–60)",41,61),
                        ("Origen campo rival (≤40)",0,41)):
        for llabel,llo,lhi in (("caída ≤10",-999,11),("caída 11–20",11,21),
                               ("caída 21+",21,999)):
            sel=[r for r in punts if lo<=r["yardline"]<hi and llo<=r["landing"]<lhi]
            if sel: by_origin.append({"group":f"{label} · {llabel}",
                                      "origin_band":label,**agg(sel)})
    by_year=[]
    for year in range(2021,2027):
        sel=[r for r in punts if r["year"]==year]
        if sel: by_year.append({"group":str(year),"year":year,**agg(sel)})
    pg=defaultdict(list)
    for r in punts:
        if r["punter"]: pg[(r["punter"],r["punter_name"])].append(r)
    punters=[]
    for (pid,name),sel in pg.items():
        if len(sel)<100: continue
        a=agg(sel)
        punters.append({"punter":name,"punts":len(sel),
          "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
          "landing_1_10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
          **{k:a[k] for k in ("fair_catch_pct","return_yards_mean",
                              "touchback_pct","inside20_pct","gross_mean",
                              "final_yardline100_mean")}})
    punters.sort(key=lambda r:-r["inside20_pct"])
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(all_cols),
      "hang_time_columns":hang_cols,"punt_related_columns":punt_cols,
      "counts":dict(counts),"punts_analyzed":len(punts),
      "validation":validation,
      "limit_label":"HUECO DECLARADO: cero columnas de hang time en 372 del pbp; pivote a zona de caída proxy (yardline_100 − kick_distance), distinta de 50 (decisión), 206/210 (continuidad/retorno) y 194/198 (carga). kick_distance no es tracking de la caída; sin hang time ni cobertura; bloqueados excluidos.",
      "method":"Verificación de campos hang/flight/air_time en todos los años; resultado por banda de caída proxy validada contra inside_twenty/in_endzone, control por origen; punters 100+."},
      "by_landing":by_landing,"by_origin":by_origin,"by_year":by_year,
      "punters":punters}
    dest=REPO/"docs/data/nfl_punt_landing_proxy.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(all_cols),"hang",hang_cols,dict(counts),"n",len(punts))
    print("validation",validation)
    for k in ("by_landing","by_origin","by_year","punters"):
        print(k,out[k][:12])
    print("->",dest)
if __name__=="__main__": main()
