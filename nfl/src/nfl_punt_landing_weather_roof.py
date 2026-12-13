#!/usr/bin/env python3
"""
Zona de caída del despeje por TECHO y CLIMA — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: 214 perfiló la caída proxy agregada (hueco de hang time
declarado), 218 su persistencia por punter; techo/clima (138) fue EPA general,
no despejes. Aquí la caída proxy (yardline_100 − kick_distance) por techo
(outdoors/dome/closed/open), viento y temperatura al aire libre, con residuo
contra lo esperado por banda de origen de 5 yd para no confundir posición de
campo con clima. Sin hang time (sigue sin existir en el pbp): no se inventa.
Límites: kick_distance no es tracking (el bote mueve el punto real); viento/
temperatura faltan bajo techo y en parte de exteriores (denominadores
declarados); el residuo mezcla pierna, cobertura y órdenes del equipo;
bloqueados excluidos; 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_landing_weather_roof.py
Salida: docs/data/nfl_punt_landing_weather_roof.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def band(yard): return int(yard//5)*5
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
    counts=Counter(); punts=[]; columns=set(); roof_values=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"roof","wind","temp","weather"} <= set(reader.fieldnames)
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
                landing=yard-gross; roof=(r["roof"] or "").strip() or "sin_dato"
                roof_values[roof]+=1
                punts.append({"year":year,"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,
                  "touchback":tb,"roof":roof,
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"])})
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
    roof_labels={"outdoors":"Aire libre","dome":"Domo","closed":"Techo cerrado",
                 "open":"Techo abierto","sin_dato":"Sin dato de techo"}
    by_roof=[]
    for roof in sorted(roof_values,key=lambda x:-roof_values[x]):
        sel=[r for r in punts if r["roof"]==roof]
        by_roof.append({"group":roof_labels.get(roof,roof),"roof":roof,
          "wind_known":sum(1 for r in sel if r["wind"] is not None),
          "temp_known":sum(1 for r in sel if r["temp"] is not None),**metrics(sel)})
    outdoor=[r for r in punts if r["roof"] in ("outdoors","open")]
    def wind_bucket(w):
        if w is None: return None
        return "0–5 mph" if w<=5 else "6–10 mph" if w<=10 else "11–15 mph" if w<=15 else "16+ mph"
    def temp_bucket(t):
        if t is None: return None
        return "<40 °F" if t<40 else "40–59 °F" if t<60 else "60–79 °F" if t<80 else "80+ °F"
    by_wind=[]; by_temp=[]
    for label in ("0–5 mph","6–10 mph","11–15 mph","16+ mph"):
        sel=[r for r in outdoor if wind_bucket(r["wind"])==label]
        if sel: by_wind.append({"group":f"Viento {label}","bucket":label,**metrics(sel)})
    for label in ("<40 °F","40–59 °F","60–79 °F","80+ °F"):
        sel=[r for r in outdoor if temp_bucket(r["temp"])==label]
        if sel: by_temp.append({"group":f"Temperatura {label}","bucket":label,**metrics(sel)})
    # Cruce techo x origen corto/largo: ¿el clima mueve el pin o el bombazo?
    cross=[]
    for roof in ("outdoors","dome","closed"):
        for label,lo,hi in (("origen ≤50 (pin)",0,50),("origen 51+ (bombazo)",51,200)):
            sel=[r for r in punts if r["roof"]==roof and lo<=r["yardline"]<=hi]
            if len(sel)>=50:
                cross.append({"group":f"{roof_labels[roof]} · {label}",
                              "roof":roof,"origin":label,**metrics(sel)})
    gaps=[]
    base=next((x for x in by_roof if x["roof"]=="outdoors"),None)
    if base:
        for row in by_roof:
            if row["roof"]=="outdoors": continue
            gaps.append({"group":f"{row['group']} − aire libre","roof":row["roof"],
              "n":row["n"],
              "landing_resid_gap":round(row["landing_resid"]-base["landing_resid"],2),
              "gross_gap":round(row["gross_mean"]-base["gross_mean"],1),
              "touchback_resid_gap_pp":round(row["touchback_resid_pp"]-base["touchback_resid_pp"],2),
              "final_resid_gap":round(row["final_resid"]-base["final_resid"],2)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "hang_time_columns":hang_cols,"counts":dict(counts),
      "punts_analyzed":len(punts),"roof_values":dict(roof_values),
      "outdoor_wind_known":sum(1 for r in outdoor if r["wind"] is not None),
      "outdoor_temp_known":sum(1 for r in outdoor if r["temp"] is not None),
      "outdoor_n":len(outdoor),
      "limit_label":"Caída proxy por techo/viento/temperatura con residuo vs esperado por banda de origen de 5 yd, distinta de 214 (caída agregada), 218 (persistencia por punter) y 138 (techo/clima en EPA). Sin hang time: sigue sin existir en el pbp. Viento/temperatura con faltantes declarados; kick_distance no es tracking.",
      "method":"Esperado de liga por banda de origen; residuo por techo, por viento y temperatura al aire libre, y cruce techo × origen corto/largo."},
      "by_roof":by_roof,"by_wind":by_wind,"by_temp":by_temp,
      "roof_x_origin":cross,"gaps_vs_outdoors":gaps}
    dest=REPO/"docs/data/nfl_punt_landing_weather_roof.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang_cols,dict(counts),"n",len(punts),dict(roof_values))
    print(by_roof); print(by_wind); print(by_temp); print(cross); print(gaps)
    print("->",dest)
if __name__=="__main__": main()
