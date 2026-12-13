#!/usr/bin/env python3
"""
Caída del despeje: INTERNACIONAL (proxy) x DESIGNADO x DÍA/VENTANA x ORIGEN 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: internacional x designado x ventana de inicio era
la 100, x línea total la 402 y x spread propio la 406; día de semana
sin designado ya existía marginal. El cruce internacional x designado
(local/visitante administrativo) x día de semana derivado de game_date
(domingo contra no domingo: viernes/lunes) x origen, contra Home del
mismo designado y origen (Home de todo el periodo, declarado), no
existía. No hay columna weekday en el play_by_play: se deriva de
game_date y se cruza con la fecha de start_time (mismatches contados).
En la muestra internacional el domingo coincide con la ventana de
mañana ET y el no domingo con la noche: día y ventana no se separan
(se declara; conteos de hora en meta).
Contraste: intl menos Home mismo designado/origen; DiD visitante
designado menos local designado dentro de día; DiD no domingo menos
domingo por designado. Titular: residual de posición final.
Límites: intl 197 despejes/24 partidos, no domingo es una fracción
chica: celdas designado x día x origen chicas o ausentes declaradas;
el día selecciona sede/año/equipos (Brasil de noche contra Europa de
mañana): composición, no efecto del día; designado en neutral es
administrativo; sin hang time; no es consejo de apuestas.
Uso: python3 nfl/src/nfl_punt_landing_international_designated_weekday_origin.py
Salida: docs/data/nfl_punt_landing_international_designated_weekday_origin.json
Solo stdlib.
"""


from __future__ import annotations
import csv, datetime, gzip, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),("bombazo","Bombazo · 71+",71,200)]
SIDES=[(0,"Sede local (Home)"),(1,"Neutral internacional (proxy)"),(3,"Neutral doméstica (proxy)")]
DESIG=[(0,"Local designado"),(1,"Visitante designado")]
POOLS=[("domingo","Domingo",None),("nodomingo","No domingo (vie/lun)",None)]
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
def pool_of(weekday):
    if weekday is None: return None
    return "domingo" if weekday=="Domingo" else "nodomingo"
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
      "temp_mean":round(statistics.mean(r["temp"] for r in sel if r["temp"] is not None),1) if any(r["temp"] is not None for r in sel) else None,
      "div_share":round(statistics.mean(r["div"] for r in sel),4),
      "week_mean":round(statistics.mean(r["week"] for r in sel),2),
      "hour_mean":round(statistics.mean(r["hour"] for r in sel if r["hour"] is not None),2) if any(r["hour"] is not None for r in sel) else None,
      "teams":len({r["team"] for r in sel}),"stadiums":len({r["stadium"] for r in sel}),
      "games":len({r["game_id"] for r in sel}),
      "week_min":min(r["week"] for r in sel),"week_max":max(r["week"] for r in sel)}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); home_stadiums=set(); neutral_games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","stadium","home_team","away_team","location","game_date","start_time","game_date"} <= set(reader.fieldnames)
            for r in reader:
                if (r["season_type"] or "").strip()=="REG" and year<=2025:
                    st=(r["stadium"] or "").strip()
                    if (r["location"] or "").strip()=="Home" and st: home_stadiums.add(st)
                    elif (r["location"] or "").strip()=="Neutral":
                        neutral_games[r["game_id"]]={"year":year,"stadium":st or "(sin estadio)"}
                if r["punt_attempt"]!="1": continue
                gtype=(r["season_type"] or "").strip()
                if gtype not in ("REG","POST"):
                    counts[f"season_type_otro_{gtype or 'vacio'}"]+=1; continue
                counts["punts"]+=1; counts[f"punts_{gtype}"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"]); week=fnum(r["week"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if week is None:
                    counts["sin_week"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                loc=(r["location"] or "").strip()
                if loc=="Home": away=0
                elif loc=="Neutral": away=1
                else:
                    counts[f"location_otro_{loc or 'vacio'}"]+=1; continue
                team=(r["posteam"] or "").strip(); home_t=(r["home_team"] or "").strip(); away_t=(r["away_team"] or "").strip()
                if team==home_t: designated_away=0
                elif team==away_t: designated_away=1
                else:
                    counts["posteam_ni_local_ni_visitante"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                stadium=(r["stadium"] or "").strip() or "(sin estadio)"
                mh=re.match(r"(\d+)/(\d+)/(\d+),\s*(\d+):",r["start_time"] or "")
                hour=int(mh.group(4)) if mh else None
                if hour is None: counts["sin_start_time"]+=1
                try: gd=datetime.date.fromisoformat((r.get("game_date") or "").strip())
                except ValueError: gd=None
                weekday=DAYS[gd.weekday()] if gd else None
                if weekday is None: counts["sin_game_date_valida"]+=1
                if mh and gd:
                    sd=datetime.date(2000+int(mh.group(3)),int(mh.group(1)),int(mh.group(2)))
                    if sd!=gd: counts["start_time_fecha_distinta_game_date"]+=1
                punts.append({"year":year,"gtype":gtype,"week":int(week),
                  "away":away,"designated_away":designated_away,"pool":pool_of(weekday),"weekday":weekday,"hour":hour,
                  "game_id":r["game_id"],"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":team,"wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,"stadium":stadium})
    for r in punts:
        if r["away"]==1:
            r["away"]=3 if r["stadium"] in home_stadiums else 1
    main_rows=[r for r in punts if r["year"]<=2025 and r["gtype"]=="REG"]
    post=[r for r in punts if r["year"]<=2025 and r["gtype"]=="POST"]
    base=[r for r in main_rows if r["away"]==0]
    intl=[r for r in main_rows if r["away"]==1]
    def exp_of(sel):
        return {"landing":statistics.mean(r["landing"] for r in sel),
            "inside10":statistics.mean(1<=r["landing"]<=10 for r in sel),
            "touchback":statistics.mean(r["touchback"] for r in sel),
            "final":statistics.mean(r["final"] for r in sel)}
    by_o5=defaultdict(list); by_o10=defaultdict(list); by_stratum=defaultdict(list)
    for r in base:
        by_o5[origin5(r["yardline"])].append(r)
        by_o10[int(r["yardline"]//10)*10].append(r)
        by_stratum["pin" if r["yardline"]<=50 else "medio" if r["yardline"]<=70 else "bombazo"].append(r)
    exp={b:exp_of(sel) for b,sel in by_o5.items()}
    exp10={b:exp_of(sel) for b,sel in by_o10.items()}
    exp_stratum={b:exp_of(sel) for b,sel in by_stratum.items()}
    fallback=Counter()
    for r in punts:
        b=origin5(r["yardline"])
        if b in exp: e=exp[b]
        elif int(r["yardline"]//10)*10 in exp10:
            e=exp10[int(r["yardline"]//10)*10]; fallback["bucket_10yd"]+=1
        else:
            e=exp_stratum["pin" if r["yardline"]<=50 else "medio" if r["yardline"]<=70 else "bombazo"]; fallback["estrato"]+=1
        r["landing_resid"]=r["landing"]-e["landing"]
        r["inside10_resid"]=(1 if 1<=r["landing"]<=10 else 0)-e["inside10"]
        r["touchback_resid"]=r["touchback"]-e["touchback"]
        r["final_resid"]=r["final"]-e["final"]
    # Home de referencia: mismo designado x origen y mismo designado total
    home_cells={}
    for desig,dlab in DESIG:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in base if r["designated_away"]==desig and lo<=r["yardline"]<=hi]
            home_cells[(desig,okey)]={"group":f"Sede local (Home) · {dlab} · {olab}","side":0,
              "designated_away":desig,"designated_label":dlab,"origin":okey,"origin_label":olab,**metrics(sel)}
        sel=[r for r in base if r["designated_away"]==desig]
        home_cells[(desig,"total")]={"group":f"Sede local (Home) · {dlab} · total","side":0,
          "designated_away":desig,"designated_label":dlab,"origin":"total",**metrics(sel)}
    cells=[]; absent=[]
    for desig,dlab in DESIG:
        for pool,plab,_sts in POOLS:
            for okey,olab,lo,hi in ORIGINS:
                sel=[r for r in intl if r["designated_away"]==desig and r["pool"]==pool and lo<=r["yardline"]<=hi]
                if not sel:
                    absent.append({"group":f"Neutral internacional (proxy) · {dlab} · {plab} · {olab}",
                      "side":1,"designated_away":desig,"pool":pool,"origin":okey,"absent":True,"n":0}); continue
                cells.append({"group":f"Neutral internacional (proxy) · {dlab} · {plab} · {olab}","side":1,
                  "site_label":"Neutral internacional (proxy)","designated_away":desig,"designated_label":dlab,
                  "pool":pool,"pool_label":plab,"origin":okey,"origin_label":olab,
                  "stadium_names":sorted({r["stadium"] for r in sel}),**metrics(sel)})
    pool_totals=[]; pool_absent=[]
    for desig,dlab in DESIG:
        for pool,plab,_sts in POOLS:
            sel=[r for r in intl if r["designated_away"]==desig and r["pool"]==pool]
            if not sel:
                pool_absent.append({"group":f"Neutral internacional (proxy) · {dlab} · {plab}",
                  "side":1,"designated_away":desig,"pool":pool,"absent":True,"n":0}); continue
            pool_totals.append({"group":f"Neutral internacional (proxy) · {dlab} · {plab}","side":1,
              "site_label":"Neutral internacional (proxy)","designated_away":desig,"designated_label":dlab,
              "pool":pool,"pool_label":plab,"stadium_names":sorted({r["stadium"] for r in sel}),
              "share_of_intl":round(len(sel)/len(intl),4),**metrics(sel)})
    # pools marginales (puente con la pieza de pool sin designado)
    stadium_pools=[]
    for pool,plab,_sts in POOLS:
        sel=[r for r in intl if r["pool"]==pool]
        if sel: stadium_pools.append({"group":f"Intl · {plab}","pool":pool,"pool_label":plab,
          "stadium_names":sorted({r["stadium"] for r in sel}),"share_of_intl":round(len(sel)/len(intl),4),**metrics(sel)})
    contrasts=[]
    for c in cells:
        a=home_cells[(c["designated_away"],c["origin"])]
        contrasts.append({"group":f"Intl menos Home · {c['designated_label']} · {c['pool_label']} · {c['origin_label']}",
          "designated_away":c["designated_away"],"designated_label":c["designated_label"],
          "pool":c["pool"],"pool_label":c["pool_label"],"origin":c["origin"],
          "final_intl_menos_home":round(c["final_resid"]-a["final_resid"],2),
          "landing_intl_menos_home":round(c["landing_resid"]-a["landing_resid"],2),
          "touchback_intl_menos_home_pp":round(c["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "inside10_intl_menos_home_pp":round(c["inside10_resid_pp"]-a["inside10_resid_pp"],2),
          "n_home":a["n"],"n_intl":c["n"],"games_intl":c["games"],"small_cell":bool(c["n"]<100)})
    pool_contrasts=[]
    for c in pool_totals:
        a=home_cells[(c["designated_away"],"total")]
        pool_contrasts.append({"group":f"Intl menos Home · {c['designated_label']} · {c['pool_label']} · total",
          "designated_away":c["designated_away"],"designated_label":c["designated_label"],
          "pool":c["pool"],"pool_label":c["pool_label"],"origin":"total",
          "final_intl_menos_home":round(c["final_resid"]-a["final_resid"],2),
          "landing_intl_menos_home":round(c["landing_resid"]-a["landing_resid"],2),
          "touchback_intl_menos_home_pp":round(c["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "n_home":a["n"],"n_intl":c["n"],"games_intl":c["games"],"small_cell":bool(c["n"]<100)})
    PC={(c["designated_away"],c["pool"]):c for c in pool_contrasts}
    designated_did=[]
    for pool,plab,_sts in POOLS:
        if (1,pool) in PC and (0,pool) in PC:
            designated_did.append({"group":f"DiD visitante designado menos local designado · {plab} · total",
              "pool":pool,"pool_label":plab,"origin":"total",
              "final_did":round(PC[(1,pool)]["final_intl_menos_home"]-PC[(0,pool)]["final_intl_menos_home"],2),
              "landing_did":round(PC[(1,pool)]["landing_intl_menos_home"]-PC[(0,pool)]["landing_intl_menos_home"],2),
              "n_intl_local":PC[(0,pool)]["n_intl"],"n_intl_visitante":PC[(1,pool)]["n_intl"],
              "games_local":PC[(0,pool)]["games_intl"],"games_visitante":PC[(1,pool)]["games_intl"]})
    pool_did=[]
    for desig,dlab in DESIG:
        for pool,plab,_sts in POOLS:
            if pool=="domingo" or (desig,pool) not in PC or (desig,"domingo") not in PC: continue
            pool_did.append({"group":f"DiD {plab} menos Domingo (intl−Home) · {dlab} · total",
              "designated_away":desig,"pool":pool,"pool_label":plab,"origin":"total",
              "final_did":round(PC[(desig,pool)]["final_intl_menos_home"]-PC[(desig,"domingo")]["final_intl_menos_home"],2),
              "landing_did":round(PC[(desig,pool)]["landing_intl_menos_home"]-PC[(desig,"domingo")]["landing_intl_menos_home"],2),
              "n_intl_domingo":PC[(desig,"domingo")]["n_intl"],"n_intl_pool":PC[(desig,pool)]["n_intl"]})
    # sensibilidad: cada estadio x designado (total)
    stadium_cells=[]
    for st in sorted({r["stadium"] for r in intl}):
        for desig,dlab in DESIG:
            sel=[r for r in intl if r["stadium"]==st and r["designated_away"]==desig]
            if sel: stadium_cells.append({"group":f"{st} · {dlab}","stadium":st,"pool":None,
              "designated_away":desig,"designated_label":dlab,**metrics(sel)})
    stadium_cells.sort(key=lambda c:-c["n"])
    by_side=[{"group":alab,"side":away,"site_label":alab,**metrics([r for r in main_rows if r["away"]==away])} for away,alab in SIDES]
    by_year=[]
    for y in range(2021,2026):
        for away,alab in SIDES:
            sel=[r for r in main_rows if r["year"]==y and r["away"]==away]
            if sel: by_year.append({"group":f"{y} · {alab.lower()}","year":y,"side":away,**metrics(sel)})
    post_cells=[]; post_absent=[]
    for away,alab in SIDES:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in post if r["away"]==away and lo<=r["yardline"]<=hi]
            if not sel:
                post_absent.append({"group":f"{alab} · {olab} · POST","side":away,"origin":okey,"absent":True,"n":0}); continue
            post_cells.append({"group":f"{alab} · {olab} · POST","side":away,"origin":okey,"origin_label":olab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG internacional (proxy estadio) x designado x día de semana (game_date) x origen vs Home, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main_rows),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"pool_absent_cells":pool_absent,"post_absent_cells":post_absent,
      "expected_fallback_counts":dict(fallback),"home_base_n":len(base),
      "intl_n":len(intl),"intl_games":len({r["game_id"] for r in intl}),
      "intl_weekday_pool_counts":dict(Counter(r["pool"] for r in intl)),
      "intl_designated_weekday_counts":{f"{d}_{p}":sum(1 for r in intl if r["designated_away"]==d and r["pool"]==p) for d,_ in DESIG for p,_l,_s in POOLS},
      "intl_weekday_counts":dict(Counter(r["weekday"] for r in intl)),
      "intl_hour_counts":dict(Counter(r["hour"] for r in intl)),
      "intl_weekday_hour_counts":{f"{d}_{h}":sum(1 for r in intl if r["weekday"]==d and r["hour"]==h) for d in sorted({r["weekday"] for r in intl}) for h in sorted({r["hour"] for r in intl if r["hour"] is not None})},
      "domestica_n":sum(1 for r in main_rows if r["away"]==3),
      "neutral_games_total":len(neutral_games),"home_stadiums":len(home_stadiums),
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "pool_small_cells":sum(1 for c in pool_totals if c["small_cell"]),
      "limit_label":"Cruce internacional proxy x designado administrativo (local/visitante) x día de semana derivado de game_date (domingo contra no domingo viernes/lunes; sin columna weekday en el play_by_play, fecha de start_time cruzada y mismatches contados) x origen, contra Home del mismo designado y origen de todo el periodo (declarado); pivote verificado: internacional x designado x ventana de inicio ya era la 100, x línea total la 402 y x spread propio la 406. En la muestra internacional el domingo coincide con la ventana de mañana ET y el no domingo con la noche, así que día y ventana no se separan. Celdas chicas (<100) y ausentes declaradas; 197 despejes internacionales en 24 partidos y el día selecciona sede/año/equipos: composición, no efecto del día ni consejo de apuestas. REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado Home REG 2021-2025 por origen de 5 yd (respaldo contado); designado por posteam=home_team/away_team; día de semana derivado de game_date (domingo/no domingo) cruzado con start_time; residual de posición final intl menos Home del mismo designado y origen, DiD visitante menos local designado por día y DiD no domingo menos domingo por designado; sensibilidad estadio x designado, año x sede y POST; celdas <100 chicas y ausentes declaradas."},
      "cells":cells,"pool_totals":pool_totals,"pool_contrasts":pool_contrasts,
      "contrasts":contrasts,"designated_did":designated_did,"pool_did":pool_did,
      "total_pools":stadium_pools,"stadium_cells":stadium_cells,
      "home_cells":list(home_cells.values()),"by_site":by_side,"by_year":by_year,"post_cells":post_cells}
    dest=REPO/"docs/data/nfl_punt_landing_international_designated_weekday_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"n",len(punts),"main",len(main_rows))
    print(pool_totals); print(pool_contrasts); print(designated_did); print(pool_did)
    print(contrasts); print("absent",absent,pool_absent); print("->",dest)
if __name__=="__main__": main()
