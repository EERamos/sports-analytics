#!/usr/bin/env python3
"""
Caída del despeje por BANDA DE POSICIÓN DE CAMPO (origen) — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: 214 cruzó origen grueso (3 bandas) x caída y validó el
proxy; 218/222/226/230 usaron el origen solo como esperado/residuo (bandas
de 5 yd) para otro eje. Aquí el origen ES el eje: curva marginal fina por
yardline_100 (81-100 ... <=20) de gross, caída proxy (yardline_100 -
kick_distance), cuantiles, pin dentro de 5/10/20, touchback, fair catch,
retorno y posición final, más gross contra lo necesario para caer en la 10.
Límites: kick_distance no es tracking (el bote mueve el punto real); sin
hang time (no existe); la banda mezcla punter, marcador y orden (pin vs
bombazo); bloqueados excluidos; 2026 en curso; asociación.
Uso: python3 nfl/src/nfl_punt_landing_field_position_bands.py
Salida: docs/data/nfl_punt_landing_field_position.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
BANDS=[("Origen 81–100 (propia ≤19)",81,101),("Origen 71–80",71,81),("Origen 61–70",61,71),
       ("Origen 51–60",51,61),("Origen 41–50",41,51),("Origen 31–40",31,41),
       ("Origen 21–30",21,31),("Origen ≤20 (rival)",0,21)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def quant(vals,q):
    vals=sorted(vals); i=min(len(vals)-1,max(0,int(q*len(vals)))); return round(vals[i],1)
def metrics(sel):
    att=[r for r in sel if r["attempted"]]
    return {"n":len(sel),"origin_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1),
      "gross_median":quant([r["gross"] for r in sel],.5),
      "needed_to_10_mean":round(statistics.mean(r["yardline"]-10 for r in sel),1),
      "gross_minus_needed10":round(statistics.mean(r["gross"]-(r["yardline"]-10) for r in sel),1),
      "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
      "landing_median":quant([r["landing"] for r in sel],.5),
      "landing_p25":quant([r["landing"] for r in sel],.25),
      "landing_p75":quant([r["landing"] for r in sel],.75),
      "inside5_pct":round(statistics.mean(1<=r["landing"]<=5 for r in sel),4),
      "inside10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
      "inside20_pct":round(statistics.mean(1<=r["landing"]<=20 for r in sel),4),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "fair_catch_pct":round(statistics.mean(r["fair_catch"] for r in sel),4),
      "attempted_pct":round(len(att)/len(sel),4),
      "return_yards_mean":round(statistics.mean(r["ret"] for r in att),2) if att else None,
      "final_mean":round(statistics.mean(r["final"] for r in sel),1),
      "final_median":quant([r["final"] for r in sel],.5)}
def corr(pairs):
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def main():
    counts=Counter(); punts=[]; columns=set()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert "yardline_100" in reader.fieldnames and "kick_distance" in reader.fieldnames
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
                landing=yard-gross
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "fair_catch":1 if r["punt_fair_catch"]=="1" else 0,
                  "attempted":1 if (r["punt_returner_player_id"] and r["punt_fair_catch"]!="1" and not tb) else 0})
    hang_cols=[c for c in sorted(columns) if any(p in c.lower() for p in
               ("hang","flight","air_time","airtime","punt_time","time_in_air"))]
    by_band=[]
    for label,lo,hi in BANDS:
        sel=[r for r in punts if lo<=r["yardline"]<hi]
        if sel: by_band.append({"group":label,"band":label,**metrics(sel)})
    assert sum(x["n"] for x in by_band)==len(punts)
    by_year=[]
    for year in range(2021,2027):
        sel=[r for r in punts if r["year"]==year]
        if sel: by_year.append({"group":str(year),"year":year,**metrics(sel)})
    corrs=[]
    for key,lab in (("gross_mean","Origen medio vs gross medio (bandas)"),
                    ("inside10_pct","Origen medio vs caída dentro de 10 (bandas)"),
                    ("touchback_pct","Origen medio vs touchback (bandas)"),
                    ("final_mean","Origen medio vs posición final (bandas)")):
        big=[x for x in by_band if x["n"]>=50]
        corrs.append({"group":lab,"key":key,"r":corr([(x["origin_mean"],x[key]) for x in big]),"bands":len(big)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "hang_time_columns":hang_cols,"counts":dict(counts),"punts_analyzed":len(punts),
      "limit_label":"Curva marginal fina por banda de origen (yardline_100), distinta de 214 (cruce origen grueso x caída) y de 218/222/226/230 (origen como residuo para otro eje). Sin hang time: sigue sin existir. kick_distance no es tracking; la banda mezcla punter, marcador y orden.",
      "method":"Caída proxy = yardline_100 - kick_distance; por banda de origen: gross vs necesario para caer en la 10, cuantiles de caída, pin 5/10/20, touchback, fair catch, retorno y posición final (touchback=80)."},
      "by_band":by_band,"by_year":by_year,"correlations":corrs}
    dest=REPO/"docs/data/nfl_punt_landing_field_position.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang_cols,dict(counts),"n",len(punts))
    print(by_band); print(by_year); print(corrs); print("->",dest)
if __name__=="__main__": main()
