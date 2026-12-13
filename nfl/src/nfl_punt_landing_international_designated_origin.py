#!/usr/bin/env python3
"""
Caída del despeje: INTERNACIONAL (proxy) x DESIGNADO x ORIGEN 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: 306 fue designado local/visitante total x origen, 314
internacional proxy total x origen y 326 pool de estadio; el cruce
internacional x designado x origen como pieza primaria, con
diferencia-en-diferencias contra el designado equivalente en sede Home, no
existía (solo aparecía como sensibilidad sin contraste Home). Aquí intl
local designado vs visitante designado por origen, contra Home local y Home
visitante respectivamente; pool de estadio (326) y año como sensibilidad.
Límites: intl 197 despejes/24 partidos, celdas designado x origen chicas;
designado en neutral es administrativo; mezcla viaje/clima/selección; sin
hang time: caída proxy.
Uso: python3 nfl/src/nfl_punt_landing_international_designated_origin.py
Salida: docs/data/nfl_punt_landing_international_designated_origin.json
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
      "abs_spread_mean":round(statistics.mean(abs(r["spread"]) for r in sel if r["spread"] is not None),2) if any(r["spread"] is not None for r in sel) else None,
      "teams":len({r["team"] for r in sel}),"stadiums":len({r["stadium"] for r in sel}),
      "games":len({r["game_id"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); home_stadiums=set(); neutral_games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","defteam","stadium","roof","start_time","game_date","home_team","away_team","location"} <= set(reader.fieldnames)
            for r in reader:
                if (r["season_type"] or "").strip()=="REG" and year<=2025:
                    st=(r["stadium"] or "").strip()
                    if (r["location"] or "").strip()=="Home" and st: home_stadiums.add(st)
                    elif (r["location"] or "").strip()=="Neutral":
                        neutral_games[r["game_id"]]={"year":year,"stadium":st or "(sin estadio)",
                          "start_time":r["start_time"],"home_team":r["home_team"],"away_team":r["away_team"]}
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
                team=(r["posteam"] or "").strip(); home=(r["home_team"] or "").strip(); away_team=(r["away_team"] or "").strip()
                if team==home: designated_away=0
                elif team==away_team: designated_away=1
                else:
                    counts["posteam_ni_local_ni_visitante"]+=1; continue
                loc=(r["location"] or "").strip()
                if loc=="Home": away=0
                elif loc=="Neutral": away=1
                else:
                    counts[f"location_otro_{loc or 'vacio'}"]+=1; continue
                m=re.match(r"(\d+)/(\d+)/(\d+),\s*(\d+):",r["start_time"] or "")
                hour=int(m.group(4)) if m else None
                if hour is None: counts["sin_start_time"]+=1
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                punts.append({"year":year,"gtype":gtype,"hour":hour,"away":away,
                  "game_id":r["game_id"],"designated_away":designated_away,"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":team,"opp":(r["defteam"] or "").strip(),"roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,"spread":fnum(r.get("spread_line")),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    for r in punts:
        if r["away"]==1:
            if r["stadium"] in home_stadiums: r["away"]=3
            else: r["away"]=1
    main=[r for r in punts if r["year"]<=2025 and r["gtype"]=="REG"]
    post=[r for r in punts if r["year"]<=2025 and r["gtype"]=="POST"]
    base=[r for r in main if r["away"]==0]
    by_o5=defaultdict(list)
    for r in base: by_o5[origin5(r["yardline"])].append(r)
    def exp_of(sel):
        return {"landing":statistics.mean(r["landing"] for r in sel),
            "inside10":statistics.mean(1<=r["landing"]<=10 for r in sel),
            "touchback":statistics.mean(r["touchback"] for r in sel),
            "final":statistics.mean(r["final"] for r in sel)}
    exp={b:exp_of(sel) for b,sel in by_o5.items()}
    by_o10=defaultdict(list); by_stratum=defaultdict(list)
    for r in base:
        by_o10[int(r["yardline"]//10)*10].append(r)
        by_stratum["pin" if r["yardline"]<=50 else "medio" if r["yardline"]<=70 else "bombazo"].append(r)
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
    def build(rows,suffix=""):
        cells=[]; absent=[]
        for away,alab in SIDES:
            for okey,olab,lo,hi in ORIGINS:
                sel=[r for r in rows if r["away"]==away and lo<=r["yardline"]<=hi]
                if not sel:
                    absent.append({"group":f"{alab} · {olab}{suffix}","side":away,"origin":okey,"absent":True,"n":0}); continue
                cells.append({"group":f"{alab} · {olab}{suffix}","side":away,"site_label":alab,"origin":okey,"origin_label":olab,**metrics(sel)})
        return cells,absent
    cells,absent=build(main)
    neutral_rows=[r for r in main if r["away"]==1]  # intl total
    nm_cells=[]
    for da,dlab in ((0,"Intl · local designado"),(1,"Intl · visitante designado")):
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in neutral_rows if r["designated_away"]==da and lo<=r["yardline"]<=hi]
            if sel: nm_cells.append({"group":f"{dlab} · {olab}","side":1,"designated_away":da,"origin":okey,"origin_label":olab,**metrics(sel)})
    nm_absent=[]
    post_cells,post_absent=build(post," · POST")
    by_side=[{"group":alab,"side":away,"site_label":alab,**metrics([r for r in main if r["away"]==away])} for away,alab in SIDES]
    by_year=[]
    for y in range(2021,2026):
        for away,alab in SIDES:
            sel=[r for r in main if r["year"]==y and r["away"]==away]
            if sel: by_year.append({"group":f"{y} · {alab.lower()}","year":y,"side":away,**metrics(sel)})
    C={(c["side"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        a,b=C[(0,okey)],C[(1,okey)]; e=C.get((3,okey))
        contrasts.append({"group":f"Intl menos Home · {olab}","origin":okey,
          "final_intl_menos_home":round(b["final_resid"]-a["final_resid"],2),
          "landing_intl_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_intl_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "inside10_intl_menos_home_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
          "final_domestica_menos_home":round(e["final_resid"]-a["final_resid"],2) if e else None,
          "n_home":a["n"],"n_intl":b["n"],"n_domestica":e["n"] if e else 0})
    inter={"group":"Interacción bombazo menos pin (intl−Home)","origin":"interaccion",
      "final_intl_menos_home":round(contrasts[2]["final_intl_menos_home"]-contrasts[0]["final_intl_menos_home"],2),
      "landing_intl_menos_home":round(contrasts[2]["landing_intl_menos_home"]-contrasts[0]["landing_intl_menos_home"],2)}
    contrasts.append(inter)
    # tendencia por año: intl total y por origen, pendiente OLS
    def slope(points):
        # points: (year,value,n)
        if len(points)<3: return None,None
        xs=[q[0] for q in points]; ys=[q[1] for q in points]
        mx,my=statistics.mean(xs),statistics.mean(ys)
        den=sum((x-mx)**2 for x in xs)
        un=round(sum((x-mx)*(y-my) for x,y in zip(xs,ys))/den,3) if den else None
        w=sum(q[2] for q in points); wmx=sum(q[0]*q[2] for q in points)/w; wmy=sum(q[1]*q[2] for q in points)/w
        wden=sum(q[2]*(q[0]-wmx)**2 for q in points)
        wn=round(sum(q[2]*(q[0]-wmx)*(q[1]-wmy) for q in points)/wden,3) if wden else None
        return un,wn
    intl_year=[r for r in by_year if r["side"]==1]
    home_year={r["year"]:r for r in by_year if r["side"]==0}
    year_trend=[]
    for r in intl_year:
        h=home_year[r["year"]]
        year_trend.append({"group":f"{r['year']} · intl menos Home","year":r["year"],"n":r["n"],"games":r["games"],
          "small_cell":bool(r["n"]<100),"final_resid":r["final_resid"],"landing_resid":r["landing_resid"],
          "final_intl_menos_home":round(r["final_resid"]-h["final_resid"],2),
          "landing_intl_menos_home":round(r["landing_resid"]-h["landing_resid"],2),
          "touchback_resid_pp":r["touchback_resid_pp"],"inside10_resid_pp":r["inside10_resid_pp"],
          "origin_mean":r["origin_mean"],"gross_mean":r["gross_mean"]})
    trend={}
    for key in ("final_intl_menos_home","landing_intl_menos_home","final_resid","landing_resid"):
        un,wn=slope([(r["year"],r[key],r["n"]) for r in year_trend])
        trend[key]={"slope_per_year":un,"slope_weighted_per_year":wn,"years":len(year_trend)}
    pools=[]
    for lab,years in (("Temprano 2021–22",(2021,2022)),("Medio 2023",(2023,)),("Tardío 2024–25",(2024,2025))):
        sel=[r for r in neutral_rows if r["year"] in years]
        hsel=[r for r in main if r["away"]==0 and r["year"] in years]
        if sel:
            m=metrics(sel); hm=metrics(hsel)
            pools.append({"group":f"Intl · {lab}","pool":lab,**m,
              "final_intl_menos_home":round(m["final_resid"]-hm["final_resid"],2),
              "landing_intl_menos_home":round(m["landing_resid"]-hm["landing_resid"],2)})
    if len(pools)>=3:
        trend["tardio_menos_temprano_final"]=round(pools[2]["final_intl_menos_home"]-pools[0]["final_intl_menos_home"],2)
        trend["tardio_menos_temprano_landing"]=round(pools[2]["landing_intl_menos_home"]-pools[0]["landing_intl_menos_home"],2)
    year_origin_cells=[]; year_origin_absent=[]
    for y in range(2021,2026):
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in neutral_rows if r["year"]==y and lo<=r["yardline"]<=hi]
            if not sel:
                year_origin_absent.append({"group":f"{y} · intl · {olab}","year":y,"origin":okey,"absent":True,"n":0}); continue
            year_origin_cells.append({"group":f"{y} · intl · {olab}","year":y,"side":1,"origin":okey,"origin_label":olab,**metrics(sel)})
    origin_trend=[]
    for okey,olab,lo,hi in ORIGINS:
        pts=[(c["year"],c["final_resid"],c["n"]) for c in year_origin_cells if c["origin"]==okey]
        un,wn=slope(pts)
        origin_trend.append({"group":f"Pendiente final resid. · {olab}","origin":okey,
          "slope_per_year":un,"slope_weighted_per_year":wn,"years":len(pts),
          "n_total":sum(q[2] for q in pts)})
    morning=[r for r in main if r["away"]==1]
    morning_cells=[]
    for okey,olab,lo,hi in ORIGINS:
        sel=[r for r in morning if lo<=r["yardline"]<=hi]
        if sel: morning_cells.append({"group":f"Internacional total · {olab}","side":1,"origin":okey,"origin_label":olab,**metrics(sel)})
    # pools de estadio internacional (proxy), declarados por tamaño
    POOL_DEFS=[("tottenham","Tottenham Hotspur Stadium",("Tottenham Hotspur Stadium",)),
               ("wembley","Wembley Stadium",("Wembley Stadium",)),
               ("frankfurt","Frankfurt Stadium",("Frankfurt Stadium",)),
               ("resto","Resto de estadios intl (pool)",None)]
    named={st for _,_,sts in POOL_DEFS if sts for st in sts}
    def pool_of_stadium(st):
        for key,lab,sts in POOL_DEFS:
            if sts and st in sts: return key
        return "resto"
    home_total=metrics([r for r in main if r["away"]==0])
    stadium_pools=[]; stadium_pool_origin=[]; stadium_pool_absent=[]
    for key,lab,sts in POOL_DEFS:
        sel=[r for r in neutral_rows if pool_of_stadium(r["stadium"])==key]
        if sel:
            m=metrics(sel)
            stadium_pools.append({"group":f"Intl · {lab}","pool":key,"pool_label":lab,
              "stadium_names":sorted({r["stadium"] for r in sel}),**m,
              "final_intl_menos_home":round(m["final_resid"]-home_total["final_resid"],2),
              "landing_intl_menos_home":round(m["landing_resid"]-home_total["landing_resid"],2),
              "share_of_intl":round(len(sel)/len(neutral_rows),4)})
        for okey,olab,lo,hi in ORIGINS:
            osel=[r for r in sel if lo<=r["yardline"]<=hi]
            if not osel:
                stadium_pool_absent.append({"group":f"{lab} · {olab}","pool":key,"origin":okey,"absent":True,"n":0}); continue
            stadium_pool_origin.append({"group":f"{lab} · {olab}","pool":key,"pool_label":lab,
              "origin":okey,"origin_label":olab,**metrics(osel),
              "final_intl_menos_home":round(metrics(osel)["final_resid"]-C[(0,okey)]["final_resid"],2)})
    stadium_cells=[]
    for st in sorted({r["stadium"] for r in neutral_rows}):
        sel=[r for r in neutral_rows if r["stadium"]==st]
        m=metrics(sel)
        stadium_cells.append({"group":st,"stadium":st,"pool":pool_of_stadium(st),**m,
          "final_intl_menos_home":round(m["final_resid"]-home_total["final_resid"],2),
          "landing_intl_menos_home":round(m["landing_resid"]-home_total["landing_resid"],2)})
    stadium_cells.sort(key=lambda c:-c["n"])
    sin_tott=[r for r in neutral_rows if r["stadium"]!="Tottenham Hotspur Stadium"]
    m_st=metrics(sin_tott); m_all=metrics(neutral_rows)
    pool_contrasts=[
      {"group":"Intl sin Tottenham menos intl total (final resid.)","origin":"sin_tottenham",
       "final_sin_tott_menos_total":round(m_st["final_resid"]-m_all["final_resid"],2),
       "final_sin_tott_menos_home":round(m_st["final_resid"]-home_total["final_resid"],2),
       "n_sin_tott":len(sin_tott),"n_total":len(neutral_rows)}]
    P={p["pool"]:p for p in stadium_pools}
    if "tottenham" in P and "resto" in P:
        pool_contrasts.append({"group":"Resto (pool) menos Tottenham (final intl−Home)","origin":"resto_menos_tottenham",
          "final_resto_menos_tottenham":round(P["resto"]["final_intl_menos_home"]-P["tottenham"]["final_intl_menos_home"],2),
          "n_resto":P["resto"]["n"],"n_tottenham":P["tottenham"]["n"]})
    stadium_rows=[]
    for st in sorted({g["stadium"] for g in neutral_games.values()}):
        gs=[g for g in neutral_games.values() if g["stadium"]==st]
        sel=[r for r in main if r["stadium"]==st and r["away"] in (1,2,3)]
        stadium_rows.append({"group":st,"stadium":st,"proxy":"domestica" if st in home_stadiums else "internacional",
          "neutral_games":len(gs),"punts":len(sel),
          "morning_games":sum(1 for g in gs if (lambda m: int(m.group(4))<13 if m else False)(re.match(r"(\d+)/(\d+)/(\d+),\s*(\d+):",g["start_time"] or "")))})
    nm={(c["designated_away"],c["origin"]):c for c in nm_cells}
    nm_contrasts=[{"group":f"Intl · visitante designado menos local designado · {olab}","origin":okey,
      "final_visitante_menos_local":round(nm[(1,okey)]["final_resid"]-nm[(0,okey)]["final_resid"],2),
      "n_local":nm[(0,okey)]["n"],"n_visitante":nm[(1,okey)]["n"]} for okey,olab,lo,hi in ORIGINS if (0,okey) in nm and (1,okey) in nm]
    designated_cells=[]; designated_absent=[]
    for away,alab in ((0,"Home"),(1,"Intl"),(3,"Doméstica")):
        for da,dlab in ((0,"local designado"),(1,"visitante designado")):
            for okey,olab,lo,hi in ORIGINS:
                sel=[r for r in main if r["away"]==away and r["designated_away"]==da and lo<=r["yardline"]<=hi]
                if not sel:
                    designated_absent.append({"group":f"{alab} · {dlab} · {olab}","side":away,"designated_away":da,"origin":okey,"absent":True,"n":0}); continue
                designated_cells.append({"group":f"{alab} · {dlab} · {olab}","side":away,"site_label":alab,"designated_away":da,"designated_label":dlab,"origin":okey,"origin_label":olab,**metrics(sel)})
    D={(c["side"],c["designated_away"],c["origin"]):c for c in designated_cells}
    designated_contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        hl,hv,il,iv=D[(0,0,okey)],D[(0,1,okey)],D[(1,0,okey)],D[(1,1,okey)]
        designated_contrasts.append({"group":f"Intl designado · {olab}","origin":okey,
          "final_intl_local_menos_home_local":round(il["final_resid"]-hl["final_resid"],2),
          "final_intl_visitante_menos_home_visitante":round(iv["final_resid"]-hv["final_resid"],2),
          "final_intl_visitante_menos_local":round(iv["final_resid"]-il["final_resid"],2),
          "final_home_visitante_menos_local":round(hv["final_resid"]-hl["final_resid"],2),
          "did_visitante_menos_local":round((iv["final_resid"]-hv["final_resid"])-(il["final_resid"]-hl["final_resid"]),2),
          "landing_did_visitante_menos_local":round((iv["landing_resid"]-hv["landing_resid"])-(il["landing_resid"]-hl["landing_resid"]),2),
          "touchback_did_pp":round((iv["touchback_resid_pp"]-hv["touchback_resid_pp"])-(il["touchback_resid_pp"]-hl["touchback_resid_pp"]),2),
          "n_intl_local":il["n"],"n_intl_visitante":iv["n"],"n_home_local":hl["n"],"n_home_visitante":hv["n"]})
    designated_totals=[]
    for away,alab in ((0,"Home"),(1,"Intl"),(3,"Doméstica")):
        for da,dlab in ((0,"local designado"),(1,"visitante designado")):
            sel=[r for r in main if r["away"]==away and r["designated_away"]==da]
            if sel: designated_totals.append({"group":f"{alab} · {dlab}","side":away,"designated_away":da,**metrics(sel)})
    DT={(c["side"],c["designated_away"]):c for c in designated_totals}
    designated_contrasts.append({"group":"Intl designado · total","origin":"total",
      "final_intl_local_menos_home_local":round(DT[(1,0)]["final_resid"]-DT[(0,0)]["final_resid"],2),
      "final_intl_visitante_menos_home_visitante":round(DT[(1,1)]["final_resid"]-DT[(0,1)]["final_resid"],2),
      "final_intl_visitante_menos_local":round(DT[(1,1)]["final_resid"]-DT[(1,0)]["final_resid"],2),
      "final_home_visitante_menos_local":round(DT[(0,1)]["final_resid"]-DT[(0,0)]["final_resid"],2),
      "did_visitante_menos_local":round((DT[(1,1)]["final_resid"]-DT[(0,1)]["final_resid"])-(DT[(1,0)]["final_resid"]-DT[(0,0)]["final_resid"]),2),
      "landing_did_visitante_menos_local":round((DT[(1,1)]["landing_resid"]-DT[(0,1)]["landing_resid"])-(DT[(1,0)]["landing_resid"]-DT[(0,0)]["landing_resid"]),2),
      "touchback_did_pp":round((DT[(1,1)]["touchback_resid_pp"]-DT[(0,1)]["touchback_resid_pp"])-(DT[(1,0)]["touchback_resid_pp"]-DT[(0,0)]["touchback_resid_pp"]),2),
      "n_intl_local":DT[(1,0)]["n"],"n_intl_visitante":DT[(1,1)]["n"],"n_home_local":DT[(0,0)]["n"],"n_home_visitante":DT[(0,1)]["n"]})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG internacional (proxy estadio) x designado x origen vs Home, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"intl_designated_absent_cells":nm_absent,"year_origin_absent_cells":year_origin_absent,"post_absent_cells":post_absent,
      "expected_fallback_counts":dict(fallback),"home_base_n":len(base),"intl_n":len(neutral_rows),"intl_games":len({r["game_id"] for r in neutral_rows}),"domestica_n":sum(1 for r in main if r["away"]==3),"domestica_games":len({r["game_id"] for r in main if r["away"]==3}),"neutral_games_total":len(neutral_games),"home_stadiums":len(home_stadiums),"year_small_cells":sum(1 for c in year_trend if c["small_cell"]),"year_origin_small_cells":sum(1 for c in year_origin_cells if c["small_cell"]),
      "small_cells":sum(1 for c in cells if c["small_cell"]),"designated_small_cells":sum(1 for c in designated_cells if c["small_cell"]),"designated_absent_cells":designated_absent,
      "stadium_pool_small_cells":sum(1 for c in stadium_pools if c["small_cell"]),"stadium_pool_origin_small_cells":sum(1 for c in stadium_pool_origin if c["small_cell"]),"stadium_small_cells":sum(1 for c in stadium_cells if c["small_cell"]),"stadium_pool_absent_cells":stadium_pool_absent,
      "limit_label":"Internacional proxy de 314 (estadio neutral que nunca alberga Home; 197 despejes, 24 partidos) x designado local/visitante x origen, distinto de 306 (designado total), 314 (intl total) y 326 (pool de estadio): diferencia-en-diferencias contra el designado equivalente en Home. Celdas intl designado x origen chicas (<100); designado en neutral es administrativo, no ventaja de localía. REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado Home REG 2021-2025 por origen de 5 yd (respaldo contado); residual intl local/visitante designado por origen contra Home local/visitante y DiD visitante menos local; sensibilidades pool de estadio (326), año/tendencia y POST; celdas <100 chicas."},
      "cells":cells,"designated_cells":designated_cells,"designated_totals":designated_totals,"designated_contrasts":designated_contrasts,"stadium_pools":stadium_pools,"stadium_pool_origin_cells":stadium_pool_origin,"stadium_cells":stadium_cells,"pool_contrasts":pool_contrasts,"by_site":by_side,"by_year":by_year,"year_trend":year_trend,"trend":trend,"pools":pools,"year_origin_cells":year_origin_cells,"origin_trend":origin_trend,"intl_designated_cells":nm_cells,"intl_origin_cells":morning_cells,"stadium_rows":stadium_rows,
      "post_cells":post_cells,"contrasts":contrasts,"intl_designated_contrasts":nm_contrasts}
    dest=REPO/"docs/data/nfl_punt_landing_international_designated_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"n",len(punts),"main",len(main))
    print(cells); print(by_side); print(by_year); print(nm_cells); print(post_cells); print(contrasts); print(nm_contrasts); print("->",dest)
if __name__=="__main__": main()
