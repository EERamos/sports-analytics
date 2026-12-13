#!/usr/bin/env python3
"""
Caída del despeje: VIENTO × ORIGEN con control bajo techo — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: wind/temp/roof/weather existen (372 columnas); 222 ya
hizo bandas marginales de viento (0-5/6-10/11-15/16+) y techo/frío. Aquí el
pivote es la interacción viento (0-4/5-9/10-14/15+ mph, aire libre) × estrato
de origen (pin ≤50/medio 51-70/bombazo 71+), con control bajo techo
(dome/closed) en los mismos estratos, descomposición retorno=final-caída
(sin touchback) y auditoría de viento faltante por año/techo.
Límites: sin hang time; wind es velocidad del partido, sin dirección útil
respecto al despeje (la orientación del campo no está en el pbp); viento
faltante en parte de exteriores (2026 sobre todo) y bajo techo por diseño;
kick_distance no es tracking; bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_wind_origin_control.py
Salida: docs/data/nfl_punt_landing_wind_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
WINDS=[("0–4 mph",0,4),("5–9 mph",5,9),("10–14 mph",10,14),("15+ mph",15,999)]
ORIGINS=[("Pin · origen ≤50",0,50),("Medio · 51–70",51,70),("Bombazo · 71+",71,200)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def wind_band(w):
    for lab,lo,hi in WINDS:
        if lo<=w<=hi: return lab
def origin5(y): return int(y//5)*5
def metrics(sel):
    notb=[r for r in sel if not r["touchback"]]
    return {"n":len(sel),"wind_mean":round(statistics.mean(r["wind"] for r in sel if r["wind"] is not None),1) if any(r["wind"] is not None for r in sel) else None,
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
      "final_resid":round(statistics.mean(r["final_resid"] for r in sel),2)}
def corr(pairs):
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def main():
    counts=Counter(); punts=[]; columns=set(); missing=defaultdict(Counter)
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
                wind=fnum(r["wind"])
                missing[(year,roof)]["n"]+=1
                if wind is None: missing[(year,roof)]["wind_missing"]+=1
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "roof":roof,"wind":wind,"temp":fnum(r["temp"])})
    hang=[c for c in sorted(columns) if any(p in c.lower() for p in ("hang","flight","air_time","airtime","punt_time","time_in_air"))]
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
    outdoor=[r for r in punts if r["roof"] in ("outdoors","open") and r["wind"] is not None]
    indoor=[r for r in punts if r["roof"] in ("dome","closed")]
    by_wind=[]
    for lab,lo,hi in WINDS:
        sel=[r for r in outdoor if wind_band(r["wind"])==lab]
        if sel: by_wind.append({"group":f"Aire libre · viento {lab}","wind_band":lab,**metrics(sel)})
    calm=by_wind[0]
    for x in by_wind:
        x["final_resid_gap_vs_calm"]=round(x["final_resid"]-calm["final_resid"],2)
        x["landing_resid_gap_vs_calm"]=round(x["landing_resid"]-calm["landing_resid"],2)
    cells=[]; contrasts=[]
    for olab,lo,hi in ORIGINS:
        row={}
        for lab,wlo,whi in WINDS:
            sel=[r for r in outdoor if lo<=r["yardline"]<=hi and wind_band(r["wind"])==lab]
            if sel:
                rec={"group":f"{olab} · {lab}","origin":olab,"wind_band":lab,**metrics(sel)}
                cells.append(rec); row[lab]=rec
        sel=[r for r in indoor if lo<=r["yardline"]<=hi]
        rec={"group":f"{olab} · Bajo techo (control)","origin":olab,"wind_band":"Bajo techo",**metrics(sel)}; rec["wind_mean"]=None
        cells.append(rec); row["Bajo techo"]=rec
        hi_w,lo_w,ind=row["15+ mph"],row["0–4 mph"],row["Bajo techo"]
        contrasts.append({"group":olab,"origin":olab,"n_windy":hi_w["n"],"n_calm":lo_w["n"],"n_indoor":ind["n"],
          "final_resid_windy_minus_calm":round(hi_w["final_resid"]-lo_w["final_resid"],2),
          "landing_resid_windy_minus_calm":round(hi_w["landing_resid"]-lo_w["landing_resid"],2),
          "touchback_resid_gap_pp":round(hi_w["touchback_resid_pp"]-lo_w["touchback_resid_pp"],2),
          "return_gap_notb":round(hi_w["return_mean_notb"]-lo_w["return_mean_notb"],1),
          "final_resid_indoor_minus_calm":round(ind["final_resid"]-lo_w["final_resid"],2),
          "landing_resid_indoor_minus_calm":round(ind["landing_resid"]-lo_w["landing_resid"],2)})
    missing_rows=[{"group":f"{y} · {roof}","year":y,"roof":roof,"n":c["n"],
                   "wind_missing":c["wind_missing"],
                   "wind_missing_pct":round(c["wind_missing"]/c["n"],4)}
                  for (y,roof),c in sorted(missing.items())]
    corrs=[]
    for key,lab in (("final_resid","Viento medio vs residuo final (bandas)"),
                    ("landing_resid","Viento medio vs residuo de caída (bandas)"),
                    ("touchback_resid_pp","Viento medio vs residuo touchback (bandas)"),
                    ("return_mean_notb","Viento medio vs retorno sin TB (bandas)")):
        corrs.append({"group":lab,"key":key,"r":corr([(x["wind_mean"],x[key]) for x in by_wind]),"bands":len(by_wind)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),"hang_time_columns":hang,
      "counts":dict(counts),"punts_analyzed":len(punts),
      "outdoor_wind_known":len(outdoor),"indoor_n":len(indoor),
      "limit_label":"Interacción viento×origen con control bajo techo, distinta de 222 (bandas marginales de viento y techo/frío). Sin hang time; wind es velocidad del partido sin dirección útil respecto al despeje; viento faltante declarado por año/techo (2026 exteriores sobre todo); kick_distance no es tracking.",
      "method":"Caída proxy=yardline_100−kick_distance; esperado de liga por origen de 5 yd; bandas de viento 0–4/5–9/10–14/15+ mph al aire libre × pin/medio/bombazo; control dome/closed en los mismos estratos; retorno medio sin touchback."},
      "by_wind":by_wind,"origin_cells":cells,"contrasts":contrasts,
      "missing_wind":missing_rows,"correlations":corrs}
    dest=REPO/"docs/data/nfl_punt_landing_wind_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang,dict(counts),"n",len(punts),"outdoor_wind",len(outdoor),"indoor",len(indoor))
    print(by_wind); print(cells); print(contrasts); print(missing_rows); print(corrs); print("->",dest)
if __name__=="__main__": main()
