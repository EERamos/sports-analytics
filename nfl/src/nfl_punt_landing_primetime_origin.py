#!/usr/bin/env python3
"""
Caída del despeje: PRIMETIME (proxy) x ORIGEN — NFL REG 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play.
Verificación de campo/pivote: NO hay columna primetime/weekday/gametime en
las 372 columnas; start_time ("M/D/YY, HH:MM:SS", hora del Este) está
completo en los despejes 2021-2026 (0 sin hora) y el proxy ya usado en la
pieza de primetime EPA es inicio >=19:00 ET (la ventana tardía de domingo
16:25 queda fuera; no es la ventana TV oficial). Aquí ese proxy x origen
(pin <=50 / medio 51-70 / bombazo 71+) en REG 2021-2025, residual contra
esperado NO-primetime REG por origen de 5 yd. Sensibilidades: POST
primetime/no (celdas chicas), techo y día de semana desde game_date.
REG/POST 2026 parcial/ausente fuera del contraste principal.
Límites: sin hang time; primetime selecciona partidos atractivos
(|spread| medio reportado), equipos, clima nocturno y estadio; el proxy
mezcla jueves/domingo noche/lunes; kick_distance no es tracking;
bloqueados excluidos.
Uso: python3 nfl/src/nfl_punt_landing_primetime_origin.py
Salida: docs/data/nfl_punt_landing_primetime_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, gzip, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
SLOTS=[("no","No primetime (<19:00 ET)"),("prime","Primetime proxy (≥19:00 ET)")]
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
def metrics(sel):
    notb=[r for r in sel if not r["touchback"]]
    return {"n":len(sel),"small_cell":bool(len(sel)<100),
      "prime_share":round(statistics.mean(r["prime"] for r in sel),4),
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
      "temp_mean":round(statistics.mean(r["temp"] for r in sel if r["temp"] is not None),1) if any(r["temp"] is not None for r in sel) else None,
      "div_share":round(statistics.mean(r["div"] for r in sel),4),
      "abs_spread_mean":round(statistics.mean(abs(r["spread"]) for r in sel if r["spread"] is not None),2) if any(r["spread"] is not None for r in sel) else None,
      "teams":len({r["team"] for r in sel}),
      "stadiums":len({r["stadium"] for r in sel}),
      "games":len({r["game_id"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter()
    hour_counts=Counter(); games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam",
                    "stadium","roof","start_time","game_date"} <= set(reader.fieldnames)
            for r in reader:
                if r["punt_attempt"]!="1": continue
                gtype=(r["season_type"] or "").strip()
                if gtype not in ("REG","POST"):
                    counts[f"season_type_otro_{gtype or 'vacio'}"]+=1; continue
                counts["punts"]+=1; counts[f"punts_{gtype}"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                m=re.search(r",\s*(\d+):",r["start_time"] or "")
                hour=int(m.group(1)) if m else None
                if hour is None:
                    counts["sin_start_time"]+=1; continue
                hour_counts[hour]+=1
                prime=1 if hour>=19 else 0
                games[r["game_id"]]=prime
                try: wd=DAYS[datetime.date.fromisoformat(r["game_date"]).weekday()]
                except ValueError: wd="sin_dato"
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                punts.append({"year":year,"gtype":gtype,"prime":prime,"hour":hour,
                  "weekday":wd,"game_id":r["game_id"],
                  "gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,
                  "spread":fnum(r.get("spread_line")),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    main=[r for r in punts if r["year"]<=2025 and r["gtype"]=="REG"]
    post=[r for r in punts if r["year"]<=2025 and r["gtype"]=="POST"]
    base=[r for r in main if not r["prime"]]
    by_o5=defaultdict(list)
    for r in base: by_o5[origin5(r["yardline"])].append(r)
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
    for slot,slab in SLOTS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in main if r["prime"]==(slot=="prime") and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{slab} · {olab}","slot":slot,"origin":okey,
                               "absent":True,"n":0}); continue
            cells.append({"group":f"{slab} · {olab}","slot":slot,"slot_label":slab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_slot=[{"group":slab,"slot":slot,"slot_label":slab,
              **metrics([r for r in main if r["prime"]==(slot=="prime")])}
             for slot,slab in SLOTS]
    post_cells=[]
    for slot,slab in SLOTS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in post if r["prime"]==(slot=="prime") and lo<=r["yardline"]<=hi]
            if sel:
                post_cells.append({"group":f"POST {slab} · {olab}","slot":slot,
                                   "origin":okey,"origin_label":olab,**metrics(sel)})
    C={(c["slot"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        a,b=C[("no",okey)],C[("prime",okey)]
        contrasts.append({"group":olab,"origin":okey,"n_no":a["n"],"n_prime":b["n"],
          "final_prime_menos_no":round(b["final_resid"]-a["final_resid"],2),
          "landing_prime_menos_no":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_prime_menos_no_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "inside10_prime_menos_no_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
          "gross_prime_menos_no":round(b["gross_mean"]-a["gross_mean"],1),
          "temp_prime_menos_no":round(b["temp_mean"]-a["temp_mean"],1) if a["temp_mean"] is not None and b["temp_mean"] is not None else None,
          "abs_spread_prime":b["abs_spread_mean"],"abs_spread_no":a["abs_spread_mean"]})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción primetime (bombazo − pin)",
      "final_interaction":round(K["bombazo"]["final_prime_menos_no"]-K["pin"]["final_prime_menos_no"],2),
      "landing_interaction":round(K["bombazo"]["landing_prime_menos_no"]-K["pin"]["landing_prime_menos_no"],2)}
    weekday_cells=[]
    for day in DAYS:
        sel=[r for r in main if r["weekday"]==day]
        if sel:
            weekday_cells.append({"group":day,"weekday":day,**metrics(sel)})
    roof_cells=[]
    for slot,slab in SLOTS:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in main if r["prime"]==(slot=="prime") and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{slab} · {lab}","slot":slot,
                                   "pool":lab,**metrics(sel)})
    prime_time_cols=sorted(c for c in columns if any(k in c.lower()
                           for k in ("prime","weekday","gametime")))
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG primetime proxy vs no 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "primetime_columns_found":prime_time_cols,
      "start_time_missing_punts":counts.get("sin_start_time",0),
      "hour_counts":{str(h):hour_counts[h] for h in sorted(hour_counts)},
      "games_prime":sum(games.values()),"games_no":len(games)-sum(games.values()),
      "year_counts":{str(y):year_counts[y] for y in YEARS},
      "counts":dict(counts),"punts_analyzed":len(main),
      "reg_prime_2021_2025":sum(r["prime"] for r in main),
      "reg_no_2021_2025":sum(1-r["prime"] for r in main),
      "post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "post_small_cells":sum(1 for c in post_cells if c["small_cell"]),
      "limit_label":"Primetime es PROXY por start_time >=19:00 ET (verificado: sin columna primetime/weekday/gametime en 372; start_time completo en despejes, 0 sin hora; domingo 16:25 fuera, no es ventana TV oficial) x origen, REG 2021-2025. Selección de partidos/equipos/clima nocturno (|spread| reportado); REG 2026 parcial excluido, POST como sensibilidad chica. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado no-primetime REG 2021-2025 por origen de 5 yd; contraste primetime menos no del residual por estrato e interacción bombazo menos pin; sensibilidades POST, techo y día de semana (game_date); celdas <100 marcadas chicas."},
      "cells":cells,"by_slot":by_slot,"post_cells":post_cells,
      "contrasts":contrasts,"interaction":interaction,
      "weekday_cells":weekday_cells,"roof_cells":roof_cells}
    dest=REPO/"docs/data/nfl_punt_landing_primetime_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),prime_time_cols,dict(year_counts),dict(counts),"n",len(punts))
    print(cells); print(by_slot); print(post_cells); print(contrasts); print(interaction)
    print(weekday_cells); print(roof_cells); print("->",dest)
if __name__=="__main__": main()
