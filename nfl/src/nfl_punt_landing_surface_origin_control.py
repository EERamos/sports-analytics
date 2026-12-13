#!/usr/bin/env python3
"""
Caída del despeje: SUPERFICIE (grass/artificial) x ORIGEN — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación de campo: `surface` SÍ existe en las 372 columnas del pbp
(grass 5,802; fieldturf 2,610; matrixturf 892; sportturf 624; astroturf
403; a_turf 285; vacío 1,328, de los que 982 son de 2026: el faltante se
concentra en el año parcial y se declara, no se imputa). Grupo: grass vs
artificial (todo turf con nombre) vs sin dato. Interacción x estrato de
origen (pin/medio/bombazo, como 242/246/250) con sensibilidad solo aire
libre y control bajo techo, porque superficie y techo se confunden
(dome/closed casi todo artificial; grass bajo techo existe: bandeja).
Límites: sin hang time; superficie es del estadio, no estado del campo
(humedad/desgaste no registrados); mezcla ciudad/mes/viento; kick_distance
no es tracking; bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_surface_origin_control.py
Salida: docs/data/nfl_punt_landing_surface_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
ORIGINS=[("Pin · origen ≤50",0,50),("Medio · 51–70",51,70),("Bombazo · 71+",71,200)]
GROUPS=[("grass","Grass (natural)"),("artificial","Artificial (turf)"),
        ("sin_dato","Sin dato de superficie")]
def group(surface):
    s=(surface or "").strip().lower()
    if not s: return "sin_dato"
    return "grass" if s=="grass" else "artificial"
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
      "wind_mean":round(statistics.mean(r["wind"] for r in sel if r["wind"] is not None),1) if any(r["wind"] is not None for r in sel) else None}
def main():
    counts=Counter(); punts=[]; columns=set()
    surface_counts=Counter(); missing_by_year=defaultdict(Counter)
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"surface","roof","yardline_100"} <= set(reader.fieldnames)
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
                surface=(r["surface"] or "").strip().lower() or "(vacío)"
                surface_counts[surface]+=1
                missing_by_year[year]["n"]+=1
                if surface=="(vacío)": missing_by_year[year]["sin_dato"]+=1
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "roof":roof,"wind":fnum(r["wind"]),
                  "surface":surface,"surface_group":group(r["surface"])})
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
    by_group=[]
    for g,lab in GROUPS:
        sel=[r for r in punts if r["surface_group"]==g]
        by_group.append({"group":lab,"surface_group":g,"surface_label":lab,**metrics(sel)})
    grass=[x for x in by_group if x["surface_group"]=="grass"][0]
    for x in by_group:
        x["final_resid_gap_vs_grass"]=round(x["final_resid"]-grass["final_resid"],2)
        x["landing_resid_gap_vs_grass"]=round(x["landing_resid"]-grass["landing_resid"],2)
    exact=[]
    for surface,n in surface_counts.most_common():
        sel=[r for r in punts if r["surface"]==surface]
        exact.append({"group":surface,"surface":surface,
                      "surface_group":group("" if surface=="(vacío)" else surface),
                      **metrics(sel)})
    cells=[]; outdoor_cells=[]; contrasts=[]
    for olab,lo,hi in ORIGINS:
        row={}; orow={}
        for g,lab in GROUPS:
            sel=[r for r in punts if lo<=r["yardline"]<=hi and r["surface_group"]==g]
            rec={"group":f"{olab} · {lab}","origin":olab,"surface_group":g,
                 "surface_label":lab,**metrics(sel)}
            cells.append(rec); row[g]=rec
            osel=[r for r in outdoor if lo<=r["yardline"]<=hi and r["surface_group"]==g]
            if osel:
                orec={"group":f"{olab} · {lab} · aire libre","origin":olab,
                      "surface_group":g,"surface_label":lab,**metrics(osel)}
                outdoor_cells.append(orec); orow[g]=orec
        isel=[r for r in indoor if lo<=r["yardline"]<=hi]
        irec={"group":f"{olab} · Bajo techo (control)","origin":olab,
              "surface_group":"bajo_techo","surface_label":"Bajo techo",**metrics(isel)}
        cells.append(irec)
        art,gr,sd=row["artificial"],row["grass"],row["sin_dato"]
        oart,ogr=orow.get("artificial"),orow.get("grass")
        contrasts.append({"group":olab,"origin":olab,
          "n_grass":gr["n"],"n_artificial":art["n"],"n_sin_dato":sd["n"],
          "n_indoor":irec["n"],
          "final_resid_artificial_menos_grass":round(art["final_resid"]-gr["final_resid"],2),
          "landing_resid_artificial_menos_grass":round(art["landing_resid"]-gr["landing_resid"],2),
          "touchback_resid_gap_pp":round(art["touchback_resid_pp"]-gr["touchback_resid_pp"],2),
          "return_gap_notb":round(art["return_mean_notb"]-gr["return_mean_notb"],1),
          "final_resid_sin_dato_menos_grass":round(sd["final_resid"]-gr["final_resid"],2),
          "final_resid_indoor_menos_grass":round(irec["final_resid"]-gr["final_resid"],2),
          "aire_libre_final_artificial_menos_grass":round(oart["final_resid"]-ogr["final_resid"],2) if oart and ogr else None,
          "aire_libre_landing_artificial_menos_grass":round(oart["landing_resid"]-ogr["landing_resid"],2) if oart and ogr else None,
          "aire_libre_n_grass":ogr["n"] if ogr else 0,
          "aire_libre_n_artificial":oart["n"] if oart else 0})
    missing_rows=[{"group":f"{y}","year":y,"n":c["n"],"sin_dato":c["sin_dato"],
                   "sin_dato_pct":round(c["sin_dato"]/c["n"],4)}
                  for y,c in sorted(missing_by_year.items())]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "surface_field_present":"surface" in columns,
      "surface_counts":dict(surface_counts.most_common()),"counts":dict(counts),
      "punts_analyzed":len(punts),"outdoor_n":len(outdoor),"indoor_n":len(indoor),
      "limit_label":"Campo `surface` verificado en las 372 columnas: grass vs artificial (fieldturf/matrixturf/sportturf/astroturf/a_turf) vs sin dato (1,328; 982 en 2026, faltante concentrado declarado, no imputado) x origen pin/medio/bombazo, con sensibilidad aire libre y control bajo techo. Distinta de 222/242/246/250 (clima/viento/temperatura/precipitación texto). Sin hang time ni estado del campo.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; contraste artificial menos grass por origen, total y solo aire libre; detalle por superficie exacta; celdas <100 marcadas chicas."},
      "by_surface_group":by_group,"exact_surfaces":exact,"origin_cells":cells,
      "outdoor_cells":outdoor_cells,"contrasts":contrasts,
      "missing_by_year":missing_rows}
    dest=REPO/"docs/data/nfl_punt_landing_surface_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(surface_counts),dict(counts),
          "n",len(punts),"outdoor",len(outdoor),"indoor",len(indoor))
    print(by_group); print(exact); print(cells); print(outdoor_cells)
    print(contrasts); print(missing_rows); print("->",dest)
if __name__=="__main__": main()
