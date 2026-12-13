#!/usr/bin/env python3
"""
Caída del despeje: PRECIPITACIÓN (texto weather) x ORIGEN, control bajo
techo — NFL 2021-2026. Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación de campos/pivote: NO hay columna numérica de precipitación en
las 372 columnas del pbp (cero columnas precip/rain/snow/hang); solo existe
`weather`, texto libre del partido ("Rain Temp: 51° F, Humidity: 92%, ...").
Pivote declarado: clasificar la condición textual previa a " Temp:" en
lluvia/nieve/niebla/amenaza-pronóstico/seco/sin condición, con reglas
explícitas y auditoría de textos crudos. Amenaza/chance/forecast NO cuenta
como precipitación. Interacción x estrato de origen (pin/medio/bombazo,
como 242/246) con control bajo techo (dome/closed).
Límites: sin hang time; condición es del partido, no del momento del
despeje, sin cantidad ni intensidad de precipitación; mezcla mes/ciudad/
viento/temperatura; kick_distance no es tracking; bloqueados excluidos;
asociación. Nieve y niebla son celdas chicas: se marcan.
Uso: python3 nfl/src/nfl_punt_landing_precip_origin_control.py
Salida: docs/data/nfl_punt_landing_precip_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
ORIGINS=[("Pin · origen ≤50",0,50),("Medio · 51–70",51,70),("Bombazo · 71+",71,200)]
CATS=[("lluvia","Lluvia (texto)"),("nieve","Nieve (texto)"),
      ("niebla","Niebla/bruma (texto)"),("amenaza","Amenaza/pronóstico"),
      ("seco","Seco declarado"),("sin_condicion","Sin condición en texto")]
def classify(weather):
    w=(weather or "").strip()
    cond=re.split(r"\s+Temp:",w)[0].strip().lower()
    if not cond or cond.startswith("temp:") or cond.startswith("n/a") or "controlled climate" in cond:
        return "sin_condicion",cond
    if any(x in cond for x in ("threat of","chance of","forecast","possible","expected")):
        return "amenaza",cond
    if any(x in cond for x in ("snow","flurr","flakes")):
        return "nieve",cond
    if any(x in cond for x in ("rain","drizzle","shower")):
        return "lluvia",cond
    if any(x in cond for x in ("fog","mist")):
        return "niebla",cond
    return "seco",cond
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
def metrics(sel):
    notb=[r for r in sel if not r["touchback"]]
    return {"n":len(sel),"small_cell":bool(len(sel)<100),
      "origin_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1),
      "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
      "landing_resid":round(statistics.mean(r["landing_resid"] for r in sel),2),
      "inside10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
      "inside10_resid_pp":round(100*statistics.mean(r["inside10_resid"] for r in sel),2),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "touchback_resid_pp":round(100*statistics.mean(r["touchback_resid"] for r in sel),2),
      "return_mean_notb":round(statistics.mean(r["ret"] for r in notb),1) if notb else None,
      "final_mean":round(statistics.mean(r["final"] for r in sel),1),
      "final_resid":round(statistics.mean(r["final_resid"] for r in sel),2),
      "wind_mean":round(statistics.mean(r["wind"] for r in sel if r["wind"] is not None),1) if any(r["wind"] is not None for r in sel) else None,
      "temp_mean":round(statistics.mean(r["temp"] for r in sel if r["temp"] is not None),1) if any(r["temp"] is not None for r in sel) else None}
def main():
    counts=Counter(); punts=[]; columns=set(); raw_cond=Counter(); missing=defaultdict(Counter)
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"roof","wind","temp","weather","yardline_100"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; roof=(r["roof"] or "").strip() or "sin_dato"
                cat,cond=classify(r["weather"])
                if roof in ("outdoors","open"):
                    raw_cond[(cat,cond)]+=1
                    missing[year]["n"]+=1
                    if cat=="sin_condicion": missing[year]["sin_condicion"]+=1
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "roof":roof,"wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "precip_cat":cat})
    precip_cols=[c for c in sorted(columns) if any(p in c.lower() for p in
                 ("precip","rain","snow","hang","flight","air_time"))]
    by_o5=defaultdict(list)
    for r in punts: by_o5[origin5(r["yardline"])].append(r)
    exp={b:{"landing":statistics.mean(r["landing"] for r in sel),
            "inside10":statistics.mean(1<=r["landing"]<=10 for r in sel),
            "touchback":statistics.mean(r["touchback"] for r in sel),
            "final":statistics.mean(r["final"] for r in sel)} for b,sel in by_o5.items()}
    for r in punts:
        e=exp[origin5(r["yardline"])]
        r["landing_resid"]=r["landing"]-e["landing"]
        r["inside10_resid"]=(1 if 1<=r["landing"]<=10 else 0)-e["inside10"]
        r["touchback_resid"]=r["touchback"]-e["touchback"]
        r["final_resid"]=r["final"]-e["final"]
    outdoor=[r for r in punts if r["roof"] in ("outdoors","open")]
    indoor=[r for r in punts if r["roof"] in ("dome","closed")]
    by_cat=[]
    for cat,lab in CATS:
        sel=[r for r in outdoor if r["precip_cat"]==cat]
        if sel: by_cat.append({"group":f"Aire libre · {lab}","precip_cat":cat,
                               "precip_label":lab,**metrics(sel)})
    dry=[x for x in by_cat if x["precip_cat"]=="seco"][0]
    for x in by_cat:
        x["final_resid_gap_vs_dry"]=round(x["final_resid"]-dry["final_resid"],2)
        x["landing_resid_gap_vs_dry"]=round(x["landing_resid"]-dry["landing_resid"],2)
    cells=[]; contrasts=[]
    for olab,lo,hi in ORIGINS:
        row={}
        for cat,lab in CATS:
            sel=[r for r in outdoor if lo<=r["yardline"]<=hi and r["precip_cat"]==cat]
            if sel:
                rec={"group":f"{olab} · {lab}","origin":olab,"precip_cat":cat,
                     "precip_label":lab,**metrics(sel)}
                cells.append(rec); row[cat]=rec
        sel=[r for r in indoor if lo<=r["yardline"]<=hi]
        rec={"group":f"{olab} · Bajo techo (control)","origin":olab,
             "precip_cat":"bajo_techo","precip_label":"Bajo techo",**metrics(sel)}
        cells.append(rec); row["bajo_techo"]=rec
        rain,snow,dryc,ind=row["lluvia"],row.get("nieve"),row["seco"],row["bajo_techo"]
        contrasts.append({"group":olab,"origin":olab,
          "n_lluvia":rain["n"],"n_nieve":snow["n"] if snow else 0,
          "n_seco":dryc["n"],"n_indoor":ind["n"],
          "final_resid_lluvia_menos_seco":round(rain["final_resid"]-dryc["final_resid"],2),
          "landing_resid_lluvia_menos_seco":round(rain["landing_resid"]-dryc["landing_resid"],2),
          "touchback_resid_gap_pp":round(rain["touchback_resid_pp"]-dryc["touchback_resid_pp"],2),
          "return_gap_notb":round(rain["return_mean_notb"]-dryc["return_mean_notb"],1),
          "final_resid_nieve_menos_seco":round(snow["final_resid"]-dryc["final_resid"],2) if snow else None,
          "final_resid_indoor_menos_seco":round(ind["final_resid"]-dryc["final_resid"],2)})
    missing_rows=[{"group":f"{y} · aire libre","year":y,"n":c["n"],
                   "sin_condicion":c["sin_condicion"],
                   "sin_condicion_pct":round(c["sin_condicion"]/c["n"],4)}
                  for y,c in sorted(missing.items())]
    raw_top=[{"group":f"{cat} · {cond or '(vacío)'}","precip_cat":cat,"condition_text":cond,"n":n}
             for (cat,cond),n in raw_cond.most_common(30)]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "precip_or_hang_columns":precip_cols,"counts":dict(counts),
      "punts_analyzed":len(punts),"outdoor_n":len(outdoor),"indoor_n":len(indoor),
      "limit_label":"PIVOTE DECLARADO: no hay columna numérica de precipitación ni hang time en las 372 columnas; se clasifica el texto `weather` del partido (lluvia/nieve/niebla/amenaza/seco/sin condición) x origen con control bajo techo, distinto de 222 (clima marginal), 242 (viento) y 246 (temperatura). Sin cantidad/intensidad ni momento del despeje; amenaza/pronóstico no es precipitación.",
      "method":"Condición = texto weather previo a ' Temp:'; reglas: amenaza/chance/forecast/possible/expected primero, luego snow/flurr/flakes, rain/drizzle/shower, fog/mist, resto seco. Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; pin/medio/bombazo; control dome/closed; celdas <100 marcadas chicas."},
      "by_precip":by_cat,"origin_cells":cells,"contrasts":contrasts,
      "missing_condition":missing_rows,"raw_condition_top":raw_top}
    dest=REPO/"docs/data/nfl_punt_landing_precip_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"precip/hang cols",precip_cols,dict(counts),
          "n",len(punts),"outdoor",len(outdoor),"indoor",len(indoor))
    print(by_cat); print(cells); print(contrasts); print(missing_rows); print(raw_top)
    print("->",dest)
if __name__=="__main__": main()
