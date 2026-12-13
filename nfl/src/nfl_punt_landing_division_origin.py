#!/usr/bin/env python3
"""
Caída del despeje: DIVISIONAL x ORIGEN — NFL 2021-2026 (pivote de altitud).
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación de campo (altitud): en las 372 columnas del pbp NO hay ninguna
columna de altitud/elevación/latitud/longitud/coordenadas (búsqueda por
'altitude','elevation','latitude','longitude','coord'); hay `stadium`/
`stadium_id`/`game_stadium` pero sin coordenadas, así que la altitud del
estadio exigiría una tabla externa que no está en la fuente: NO se inventa.
PIVOTE DECLARADO a partido divisional (`div_game`, verificado) x estrato de
origen (pin ≤50 / medio 51-70 / bombazo 71+), residual contra esperado de
liga por origen de 5 yd. Distinto de primetime/divisional EPA (no despejes)
y de 234 (curva de origen) / 258 (techo x superficie).
Límites: sin hang time; divisional mezcla familiaridad, clima compartido y
calendario; kick_distance no es tracking; bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_division_origin.py
Salida: docs/data/nfl_punt_landing_division_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
DIVS=[("div","Divisional"),("nodiv","No divisional")]
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
ALT_TERMS=("altitude","elevation","latitude","longitude","coord")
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
      "stadiums":len({r["stadium"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set()
    div_counts=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"div_game","stadium","roof","yardline_100"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                div="div" if r["div_game"]=="1" else "nodiv"
                div_counts[div]+=1
                roof=(r["roof"] or "").strip() or "sin_dato"
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "div":div,"roof":roof,"wind":fnum(r["wind"]),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    alt_columns=sorted(c for c in columns if any(t in c.lower() for t in ALT_TERMS))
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
    cells=[]; absent=[]
    for div,dlab in DIVS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in punts if r["div"]==div and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{dlab} · {olab}","div":div,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{dlab} · {olab}","div":div,"div_label":dlab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_div=[{"group":dlab,"div":div,"div_label":dlab,
             **metrics([r for r in punts if r["div"]==div])} for div,dlab in DIVS]
    by_origin=[{"group":olab,"origin":okey,"origin_label":olab,
                **metrics([r for r in punts if lo<=r["yardline"]<=hi])} for okey,olab,lo,hi in ORIGINS]
    C={(c["div"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        d,nd=C[("div",okey)],C[("nodiv",okey)]
        contrasts.append({"group":olab,"origin":okey,"n_div":d["n"],"n_nodiv":nd["n"],
          "final_resid_div_menos_nodiv":round(d["final_resid"]-nd["final_resid"],2),
          "landing_resid_div_menos_nodiv":round(d["landing_resid"]-nd["landing_resid"],2),
          "touchback_resid_gap_pp":round(d["touchback_resid_pp"]-nd["touchback_resid_pp"],2),
          "inside10_resid_gap_pp":round(d["inside10_resid_pp"]-nd["inside10_resid_pp"],2)})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción divisional (bombazo − pin)",
      "final_resid_interaction":round(K["bombazo"]["final_resid_div_menos_nodiv"]-K["pin"]["final_resid_div_menos_nodiv"],2),
      "landing_resid_interaction":round(K["bombazo"]["landing_resid_div_menos_nodiv"]-K["pin"]["landing_resid_div_menos_nodiv"],2),
      "final_resid_medio_menos_pin":round(K["medio"]["final_resid_div_menos_nodiv"]-K["pin"]["final_resid_div_menos_nodiv"],2)}
    roof_cells=[]
    for div,dlab in DIVS:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in punts if r["div"]==div and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{dlab} · {lab}","div":div,"div_label":dlab,
                                   "pool":lab,**metrics(sel)})
    seasons=[]
    for year in range(2021,2027):
        for div,dlab in DIVS:
            sel=[r for r in punts if r["year"]==year and r["div"]==div]
            if sel:
                seasons.append({"group":f"{year} · {dlab}","year":year,"div":div,
                                "div_label":dlab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "altitude_columns_found":alt_columns,
      "stadium_field_present":"stadium" in columns,
      "div_game_field_present":"div_game" in columns,
      "div_counts":dict(div_counts.most_common()),"counts":dict(counts),
      "punts_analyzed":len(punts),"absent_cells":absent,
      "limit_label":"PIVOTE DECLARADO: altitud del estadio NO soportada — cero columnas de altitud/elevación/latitud/longitud/coordenadas en las 372 del pbp y sin tabla externa en la fuente; no se inventa. Aquí divisional (div_game) x origen (pin/medio/bombazo), distinto de primetime/divisional EPA y de 234/258. Divisional mezcla familiaridad y calendario. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; contraste divisional menos no divisional por estrato de origen e interacción bombazo menos pin; sensibilidades techo y temporada; celdas <100 marcadas chicas."},
      "cells":cells,"by_div":by_div,"by_origin":by_origin,
      "contrasts":contrasts,"interaction":interaction,
      "roof_cells":roof_cells,"seasons":seasons}
    dest=REPO/"docs/data/nfl_punt_landing_division_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"alt_cols",alt_columns,dict(div_counts),dict(counts),"n",len(punts))
    print(cells); print(by_div); print(contrasts); print(interaction)
    print(roof_cells); print(seasons); print("->",dest)
if __name__=="__main__": main()
