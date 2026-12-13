#!/usr/bin/env python3
"""
Caída del despeje por BANDA DE DIFERENCIAL con control de origen — NFL.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2026.
Verificación/pivote: 226 fue cubetas de marcador con cruce origen grueso
(≤50/51+) y titular perdiendo-15 gross; 234 fue curva marginal por origen.
Aquí bandas simétricas finas (≤-15/-14..-9/-8..-1/0/+1..+8/+9..+14/≥+15)
con residuo vs esperado por banda de origen de 5 yd, e interacción
pre-declarada: (ganando grande − perdiendo grande) dentro de cada estrato
de origen (pin ≤50 / medio 51-70 / bombazo 71+).
Límites: sin hang time (no existe en pbp); kick_distance no es tracking;
marcador mezcla equipo, reloj y órdenes; bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_score_bands_origin_control.py
Salida: docs/data/nfl_punt_landing_score_bands_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
BANDS=[("≤−15",-999,-15),("−14 a −9",-14,-9),("−8 a −1",-8,-1),("0 empate",0,0),
       ("+1 a +8",1,8),("+9 a +14",9,14),("≥+15",15,999)]
ORIGINS=[("Pin · origen ≤50",0,50),("Medio · 51–70",51,70),("Bombazo · 71+",71,200)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def band_of(d):
    for lab,lo,hi in BANDS:
        if lo<=d<=hi: return lab
def origin5(y): return int(y//5)*5
def metrics(sel):
    return {"n":len(sel),"diff_mean":round(statistics.mean(r["diff"] for r in sel),1),
      "origin_mean":round(statistics.mean(r["yardline"] for r in sel),1),
      "gross_mean":round(statistics.mean(r["gross"] for r in sel),1),
      "landing_mean":round(statistics.mean(r["landing"] for r in sel),1),
      "landing_resid":round(statistics.mean(r["landing_resid"] for r in sel),2),
      "inside10_pct":round(statistics.mean(1<=r["landing"]<=10 for r in sel),4),
      "inside10_resid_pp":round(100*statistics.mean(r["inside10_resid"] for r in sel),2),
      "touchback_pct":round(statistics.mean(r["touchback"] for r in sel),4),
      "touchback_resid_pp":round(100*statistics.mean(r["touchback_resid"] for r in sel),2),
      "final_mean":round(statistics.mean(r["final"] for r in sel),1),
      "final_resid":round(statistics.mean(r["final_resid"] for r in sel),2)}
def corr(pairs):
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def main():
    counts=Counter(); punts=[]; columns=set()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert "score_differential" in reader.fieldnames and "yardline_100" in reader.fieldnames
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"]); diff=fnum(r["score_differential"])
                if gross is None or yard is None or diff is None:
                    counts["sin_distancia_yardline_o_marcador"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"diff":diff,"band":band_of(diff)})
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
    by_band=[]
    for lab,_,_ in BANDS:
        sel=[r for r in punts if r["band"]==lab]
        if sel: by_band.append({"group":lab,"band":lab,**metrics(sel)})
    assert sum(x["n"] for x in by_band)==len(punts)
    tie=next(x for x in by_band if x["band"]=="0 empate")
    for x in by_band:
        x["final_resid_gap_vs_tie"]=round(x["final_resid"]-tie["final_resid"],2)
        x["landing_resid_gap_vs_tie"]=round(x["landing_resid"]-tie["landing_resid"],2)
    # Interacción: grande = |diff|>=9, dentro de estrato de origen
    cells=[]; contrasts=[]
    for olab,lo,hi in ORIGINS:
        row={}
        for glab,pred in (("Perdiendo grande ≤−9",lambda d:d<=-9),
                          ("Cerrado −8..+8",lambda d:-8<=d<=8),
                          ("Ganando grande ≥+9",lambda d:d>=9)):
            sel=[r for r in punts if lo<=r["yardline"]<=hi and pred(r["diff"])]
            rec={"group":f"{olab} · {glab}","origin":olab,"state":glab,**metrics(sel)}
            cells.append(rec); row[glab]=rec
        w,l=row["Ganando grande ≥+9"],row["Perdiendo grande ≤−9"]
        contrasts.append({"group":olab,"origin":olab,"n_win_big":w["n"],"n_lose_big":l["n"],
          "final_resid_win_minus_lose":round(w["final_resid"]-l["final_resid"],2),
          "landing_resid_win_minus_lose":round(w["landing_resid"]-l["landing_resid"],2),
          "gross_win_minus_lose":round(w["gross_mean"]-l["gross_mean"],1),
          "touchback_resid_gap_pp":round(w["touchback_resid_pp"]-l["touchback_resid_pp"],2),
          "inside10_resid_gap_pp":round(w["inside10_resid_pp"]-l["inside10_resid_pp"],2)})
    corrs=[]
    for key,lab in (("final_resid","Diferencial medio vs residuo final (bandas)"),
                    ("landing_resid","Diferencial medio vs residuo de caída (bandas)"),
                    ("touchback_resid_pp","Diferencial medio vs residuo touchback (bandas)"),
                    ("gross_mean","Diferencial medio vs gross (bandas)")):
        corrs.append({"group":lab,"key":key,"r":corr([(x["diff_mean"],x[key]) for x in by_band]),"bands":len(by_band)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),"hang_time_columns":hang,
      "counts":dict(counts),"punts_analyzed":len(punts),
      "limit_label":"Bandas simétricas de diferencial con residuo vs origen de 5 yd e interacción grande×estrato de origen, distinta de 226 (cubetas con origen grueso, titular perdiendo-15) y 234 (curva por origen). Sin hang time; kick_distance no es tracking; marcador mezcla reloj y órdenes.",
      "method":"Caída proxy=yardline_100−kick_distance; esperado de liga por banda de origen de 5 yd; residuo por banda de diferencial; contraste ganando grande (≥+9) menos perdiendo grande (≤−9) dentro de pin ≤50/medio 51–70/bombazo 71+."},
      "by_band":by_band,"origin_cells":cells,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/nfl_punt_landing_score_bands_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"hang",hang,dict(counts),"n",len(punts))
    print(by_band); print(cells); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
