#!/usr/bin/env python3
"""
Caída del despeje: FASE DE TEMPORADA (semana) x ORIGEN — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación/pivote: `week` presente en las 372 columnas del pbp (semanas
1-18 REG); 234 curva de origen, 242/246/250/254/258/262/266 origen x
viento/temperatura/precipitación/superficie/techo/divisional/conferencia,
238 cuarto/reloj dentro del partido. Aquí fase temprana (sem 1-6) / media
(7-12) / tardía (13-18) x estrato de origen (pin ≤50 / medio 51-70 /
bombazo 71+), residual contra esperado de liga por origen de 5 yd.
Límites: sin hang time; la fase mezcla clima, lesiones, planteles y
calendario (no es tratamiento ni fatiga medida); 2026 parcial puede pesar
en fase temprana; kick_distance no es tracking; bloqueados excluidos.
Uso: python3 nfl/src/nfl_punt_landing_week_phase_origin.py
Salida: docs/data/nfl_punt_landing_week_phase_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
PHASES=[("temprana","Temprana · sem 1–6",1,6),("media","Media · sem 7–12",7,12),
        ("tardia","Tardía · sem 13–18",13,18)]
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
def phase_of(week):
    for key,_,lo,hi in PHASES:
        if lo<=week<=hi: return key
    return None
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
    counts=Counter(); punts=[]; columns=set()
    phase_counts=Counter(); week_counts=Counter(); season_phase=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"week","yardline_100","posteam","stadium","roof"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"]); week=fnum(r["week"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if week is None or phase_of(int(week)) is None:
                    counts["sin_semana"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; ph=phase_of(int(week))
                phase_counts[ph]+=1; week_counts[int(week)]+=1; season_phase[(year,ph)]+=1
                roof=(r["roof"] or "").strip() or "sin_dato"
                punts.append({"year":year,"week":int(week),"phase":ph,
                  "gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),"roof":roof,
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
    for ph,plab,lo_w,hi_w in PHASES:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in punts if r["phase"]==ph and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{plab} · {olab}","phase":ph,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{plab} · {olab}","phase":ph,"phase_label":plab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_phase=[{"group":plab,"phase":ph,"phase_label":plab,
             **metrics([r for r in punts if r["phase"]==ph])} for ph,plab,_,_ in PHASES]
    by_origin=[{"group":olab,"origin":okey,"origin_label":olab,
                **metrics([r for r in punts if lo<=r["yardline"]<=hi])} for okey,olab,lo,hi in ORIGINS]
    C={(c["phase"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        t,m,l=C[("temprana",okey)],C[("media",okey)],C[("tardia",okey)]
        contrasts.append({"group":olab,"origin":okey,"n_temprana":t["n"],"n_media":m["n"],"n_tardia":l["n"],
          "final_resid_tardia_menos_temprana":round(l["final_resid"]-t["final_resid"],2),
          "final_resid_media_menos_temprana":round(m["final_resid"]-t["final_resid"],2),
          "landing_resid_tardia_menos_temprana":round(l["landing_resid"]-t["landing_resid"],2),
          "touchback_resid_gap_pp":round(l["touchback_resid_pp"]-t["touchback_resid_pp"],2),
          "inside10_resid_gap_pp":round(l["inside10_resid_pp"]-t["inside10_resid_pp"],2)})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción fase (bombazo − pin)",
      "final_resid_interaction":round(K["bombazo"]["final_resid_tardia_menos_temprana"]-K["pin"]["final_resid_tardia_menos_temprana"],2),
      "landing_resid_interaction":round(K["bombazo"]["landing_resid_tardia_menos_temprana"]-K["pin"]["landing_resid_tardia_menos_temprana"],2),
      "final_resid_medio_menos_pin":round(K["medio"]["final_resid_tardia_menos_temprana"]-K["pin"]["final_resid_tardia_menos_temprana"],2)}
    roof_cells=[]
    for ph,plab,_,_ in PHASES:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in punts if r["phase"]==ph and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{plab} · {lab}","phase":ph,"phase_label":plab,
                                   "pool":lab,**metrics(sel)})
    seasons=[]
    for year in range(2021,2027):
        for ph,plab,_,_ in PHASES:
            sel=[r for r in punts if r["year"]==year and r["phase"]==ph]
            if sel:
                seasons.append({"group":f"{year} · {plab}","year":year,"phase":ph,
                                "phase_label":plab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "week_field_present":"week" in columns,
      "week_counts":{str(k):week_counts[k] for k in sorted(week_counts)},
      "phase_counts":dict(phase_counts.most_common()),"counts":dict(counts),
      "punts_analyzed":len(punts),"absent_cells":absent,
      "season_phase_counts":{f"{y}-{ph}":n for (y,ph),n in sorted(season_phase.items())},
      "limit_label":"Fase de temporada por semana (temprana 1-6/media 7-12/tardía 13-18, campo week verificado) x origen (pin/medio/bombazo), distinto de 234/238/242/246/250/254/258/262/266. La fase mezcla clima, lesiones, planteles y calendario: no es tratamiento ni fatiga medida; 2026 parcial declarado en season_phase_counts. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; contraste tardía menos temprana por estrato de origen e interacción bombazo menos pin; sensibilidades techo y temporada×fase; celdas <100 marcadas chicas."},
      "cells":cells,"by_phase":by_phase,"by_origin":by_origin,
      "contrasts":contrasts,"interaction":interaction,
      "roof_cells":roof_cells,"seasons":seasons}
    dest=REPO/"docs/data/nfl_punt_landing_week_phase_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(phase_counts),dict(counts),"n",len(punts))
    print(cells); print(by_phase); print(contrasts); print(interaction)
    print(roof_cells); print(seasons); print("->",dest)
if __name__=="__main__": main()
