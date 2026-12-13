#!/usr/bin/env python3
"""
Caída del despeje: AÑO DE TEMPORADA x ORIGEN (tendencia) — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: 234 curva de origen, 242/246/250/254/258/262/266/270
origen x viento/temperatura/precipitación/superficie/techo/divisional/
conferencia/fase de temporada; aquí año (2021-2026) x estrato de origen
(pin ≤50 / medio 51-70 / bombazo 71+), residual contra esperado de liga
por origen de 5 yd agrupado en los seis años, con pendiente anual por
estrato (OLS sobre las medias anuales, ponderada y sin ponderar),
contraste 2025 menos 2021 y sensibilidad excluyendo 2026.
Límites: sin hang time; 2026 es parcial (declarado en conteos) y su
composición de semanas/clima no es comparable con una temporada completa;
el año mezcla reglas, planteles, clima y calendario, no es tratamiento;
kick_distance no es tracking; bloqueados excluidos.
Uso: python3 nfl/src/nfl_punt_landing_season_origin_trend.py
Salida: docs/data/nfl_punt_landing_season_origin_trend.json · Solo stdlib.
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
def slope(points,weighted=False):
    # points: (year, value, n); pendiente OLS por año
    if weighted:
        sw=sum(n for _,_,n in points)
        mx=sum(x*n for x,_,n in points)/sw; my=sum(y*n for _,y,n in points)/sw
        den=sum(n*(x-mx)**2 for x,_,n in points)
        return round(sum(n*(x-mx)*(y-my) for x,y,n in points)/den,3) if den else None
    mx=statistics.mean(x for x,_,_ in points); my=statistics.mean(y for _,y,_ in points)
    den=sum((x-mx)**2 for x,_,_ in points)
    return round(sum((x-mx)*(y-my) for x,y,_ in points)/den,3) if den else None
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter()
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","week","yardline_100","posteam","stadium","roof"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"]); week=fnum(r["week"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                punts.append({"year":year,"week":int(week) if week else 0,
                  "gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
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
    for year in YEARS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in punts if r["year"]==year and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{year} · {olab}","year":year,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{year} · {olab}","year":year,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_year=[{"group":str(year),"year":year,
              **metrics([r for r in punts if r["year"]==year])} for year in YEARS]
    by_origin=[{"group":olab,"origin":okey,"origin_label":olab,
                **metrics([r for r in punts if lo<=r["yardline"]<=hi])} for okey,olab,lo,hi in ORIGINS]
    C={(c["year"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        pts_f=[(y,C[(y,okey)]["final_resid"],C[(y,okey)]["n"]) for y in YEARS]
        pts_l=[(y,C[(y,okey)]["landing_resid"],C[(y,okey)]["n"]) for y in YEARS]
        pts_tb=[(y,C[(y,okey)]["touchback_resid_pp"],C[(y,okey)]["n"]) for y in YEARS]
        contrasts.append({"group":olab,"origin":okey,
          "n_2021":C[(2021,okey)]["n"],"n_2025":C[(2025,okey)]["n"],"n_2026":C[(2026,okey)]["n"],
          "final_resid_2021":C[(2021,okey)]["final_resid"],
          "final_resid_2025":C[(2025,okey)]["final_resid"],
          "final_resid_2026_parcial":C[(2026,okey)]["final_resid"],
          "final_resid_2025_menos_2021":round(C[(2025,okey)]["final_resid"]-C[(2021,okey)]["final_resid"],2),
          "final_resid_2026_menos_2021":round(C[(2026,okey)]["final_resid"]-C[(2021,okey)]["final_resid"],2),
          "landing_resid_2025_menos_2021":round(C[(2025,okey)]["landing_resid"]-C[(2021,okey)]["landing_resid"],2),
          "touchback_resid_gap_2025_2021_pp":round(C[(2025,okey)]["touchback_resid_pp"]-C[(2021,okey)]["touchback_resid_pp"],2),
          "inside10_resid_gap_2025_2021_pp":round(C[(2025,okey)]["inside10_resid_pp"]-C[(2021,okey)]["inside10_resid_pp"],2),
          "final_slope_yd_por_ano":slope(pts_f),
          "final_slope_ponderada_yd_por_ano":slope(pts_f,True),
          "final_slope_sin_2026_yd_por_ano":slope(pts_f[:-1]),
          "landing_slope_yd_por_ano":slope(pts_l),
          "landing_slope_sin_2026_yd_por_ano":slope(pts_l[:-1]),
          "touchback_slope_pp_por_ano":slope(pts_tb)})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción tendencia (bombazo − pin)",
      "final_slope_interaction":round(K["bombazo"]["final_slope_yd_por_ano"]-K["pin"]["final_slope_yd_por_ano"],3),
      "final_slope_sin_2026_interaction":round(K["bombazo"]["final_slope_sin_2026_yd_por_ano"]-K["pin"]["final_slope_sin_2026_yd_por_ano"],3),
      "final_2025_2021_interaction":round(K["bombazo"]["final_resid_2025_menos_2021"]-K["pin"]["final_resid_2025_menos_2021"],2)}
    roof_cells=[]
    for year in YEARS:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in punts if r["year"]==year and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{year} · {lab}","year":year,
                                   "pool":lab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(punts),"absent_cells":absent,
      "limit_label":"Año de temporada (2021-2026) x origen (pin/medio/bombazo), distinto de 234/242/246/250/254/258/262/266/270. 2026 parcial declarado en year_counts: su composición de semanas/clima no es comparable; pendiente con y sin 2026. El año mezcla reglas, planteles, clima y calendario. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd agrupado 2021-2026; pendiente OLS anual del residual por estrato (ponderada por n y sin ponderar, con y sin 2026), contraste 2025 menos 2021 e interacción bombazo menos pin; sensibilidad techo; celdas <100 marcadas chicas."},
      "cells":cells,"by_year":by_year,"by_origin":by_origin,
      "contrasts":contrasts,"interaction":interaction,"roof_cells":roof_cells}
    dest=REPO/"docs/data/nfl_punt_landing_season_origin_trend.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(year_counts),dict(counts),"n",len(punts))
    print(cells); print(by_year); print(contrasts); print(interaction)
    print(roof_cells); print("->",dest)
if __name__=="__main__": main()
