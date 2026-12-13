#!/usr/bin/env python3
"""
Caída del despeje: TIPO DE PARTIDO (regular/playoff) x ORIGEN — NFL 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play.
Verificación/pivote: todas las piezas de caída previas (234/242/246/250/
254/258/262/266/270/274) filtraron season_type=REG; aquí se verifica el
campo: solo REG y POST en 372 columnas, POST 2021-2025 con 472 despejes
no bloqueados y cero POST 2026 (temporada parcial). Por comparabilidad el
contraste principal es REG 2021-2025 (temporadas completas) contra POST
2021-2025, x estrato de origen (pin ≤50 / medio 51-70 / bombazo 71+),
residual contra esperado REG por origen de 5 yd agrupado 2021-2025.
REG 2026 parcial (1,475) queda fuera del contraste y se declara.
Límites: sin hang time; playoff selecciona equipos, clima de enero,
estadios y guion de marcador; n POST chico por origen; kick_distance no
es tracking; bloqueados excluidos.
Uso: python3 nfl/src/nfl_punt_landing_game_type_origin.py
Salida: docs/data/nfl_punt_landing_game_type_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
def metrics(sel):
    notb=[r for r in sel if not r["touchback"]]
    return {"n":len(sel),"small_cell":bool(len(sel)<100),
      "origin_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "week_mean":round(statistics.mean(r["week"] for r in sel),1),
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
      "temp_mean":round(statistics.mean(r["temp"] for r in sel if r["temp"] is not None),1) if any(r["temp"] is not None for r in sel) else None,
      "teams":len({r["team"] for r in sel}),
      "stadiums":len({r["stadium"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); type_counts=Counter()
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","stadium","roof"} <= set(reader.fieldnames)
            for r in reader:
                if r["punt_attempt"]!="1": continue
                gtype=(r["season_type"] or "").strip()
                if gtype not in ("REG","POST"):
                    counts[f"season_type_otro_{gtype or 'vacio'}"]+=1; continue
                counts["punts"]+=1; counts[f"punts_{gtype}"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"]); week=fnum(r["week"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1; type_counts[(year,gtype)]+=1
                punts.append({"year":year,"gtype":gtype,"week":int(week) if week else 0,
                  "gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    main=[r for r in punts if r["year"]<=2025]
    reg=[r for r in main if r["gtype"]=="REG"]; post=[r for r in main if r["gtype"]=="POST"]
    by_o5=defaultdict(list)
    for r in reg: by_o5[origin5(r["yardline"])].append(r)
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
    TYPES=[("REG","Regular (REG)"),("POST","Playoff (POST)")]
    cells=[]; absent=[]
    for gtype,tlab in TYPES:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in main if r["gtype"]==gtype and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{tlab} · {olab}","gtype":gtype,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{tlab} · {olab}","gtype":gtype,"gtype_label":tlab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_type=[{"group":tlab,"gtype":gtype,"gtype_label":tlab,
              **metrics([r for r in main if r["gtype"]==gtype])} for gtype,tlab in TYPES]
    by_origin=[{"group":olab,"origin":okey,"origin_label":olab,
                **metrics([r for r in main if lo<=r["yardline"]<=hi])} for okey,olab,lo,hi in ORIGINS]
    year_type=[]
    for year in YEARS:
        for gtype,tlab in TYPES:
            sel=[r for r in punts if r["year"]==year and r["gtype"]==gtype]
            if not sel:
                absent.append({"group":f"{year} · {tlab}","year":year,"gtype":gtype,"absent":True,"n":0}); continue
            year_type.append({"group":f"{year} · {tlab}","year":year,"gtype":gtype,
                              "gtype_label":tlab,**metrics(sel)})
    C={(c["gtype"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        a,b=C[("REG",okey)],C[("POST",okey)]
        contrasts.append({"group":olab,"origin":okey,
          "n_reg":a["n"],"n_post":b["n"],
          "final_resid_reg":a["final_resid"],"final_resid_post":b["final_resid"],
          "final_post_menos_reg":round(b["final_resid"]-a["final_resid"],2),
          "landing_post_menos_reg":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_post_menos_reg_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "inside10_post_menos_reg_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
          "gross_post_menos_reg":round(b["gross_mean"]-a["gross_mean"],1),
          "origin_post_menos_reg":round(b["origin_mean"]-a["origin_mean"],1),
          "week_mean_post":b["week_mean"],"temp_post_menos_reg":round(b["temp_mean"]-a["temp_mean"],1) if a["temp_mean"] is not None and b["temp_mean"] is not None else None})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción playoff (bombazo − pin)",
      "final_interaction":round(K["bombazo"]["final_post_menos_reg"]-K["pin"]["final_post_menos_reg"],2),
      "landing_interaction":round(K["bombazo"]["landing_post_menos_reg"]-K["pin"]["landing_post_menos_reg"],2),
      "final_medio_menos_pin":round(K["medio"]["final_post_menos_reg"]-K["pin"]["final_post_menos_reg"],2),
      "touchback_interaction_pp":round(K["bombazo"]["touchback_post_menos_reg_pp"]-K["pin"]["touchback_post_menos_reg_pp"],2)}
    roof_cells=[]
    for gtype,tlab in TYPES:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in main if r["gtype"]==gtype and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{tlab} · {lab}","gtype":gtype,
                                   "pool":lab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG vs POST 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},
      "type_counts":{f"{y}_{g}":type_counts[(y,g)] for y in YEARS for g in ("REG","POST")},
      "counts":dict(counts),"punts_analyzed":len(main),
      "reg_2021_2025":len(reg),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,
      "limit_label":"Tipo de partido season_type (REG/POST, verificado: solo esos dos valores) x origen (pin/medio/bombazo), distinto de 234/242/246/250/254/258/262/266/270/274 que filtraron REG. Contraste REG 2021-2025 vs POST 2021-2025; REG 2026 parcial excluido y POST 2026 ausente declarado. Playoff selecciona equipos/clima de enero/guion; n POST chico. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado REG 2021-2025 por origen de 5 yd; contraste POST menos REG del residual por estrato e interacción bombazo menos pin; sensibilidad techo y tabla año x tipo; celdas <100 marcadas chicas."},
      "cells":cells,"by_type":by_type,"by_origin":by_origin,"year_type":year_type,
      "contrasts":contrasts,"interaction":interaction,"roof_cells":roof_cells}
    dest=REPO/"docs/data/nfl_punt_landing_game_type_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(year_counts),dict(counts),"n",len(punts))
    print(cells); print(by_type); print(year_type); print(contrasts); print(interaction)
    print(roof_cells); print("->",dest)
if __name__=="__main__": main()
