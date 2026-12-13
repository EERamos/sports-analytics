#!/usr/bin/env python3
"""
Caída del despeje: INTERNACIONAL DE MAÑANA (proxy) x ORIGEN, celdas chicas.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: 314 fue internacional proxy total (197 despejes) y 302
ventana de inicio (mañana <13 ET = 208 despejes, casi todo internacional);
aquí el cruce: internacional proxy DE MAÑANA (180 despejes, 21 partidos)
contra Home (esperado por origen) y contra internacional resto (17 despejes,
3 partidos nocturnos de América: celda chica declarada, no titular).
Proxy estadio de 314 (nunca alberga Home = internacional); sin mapa externo.
Límites: celdas <100 chicas (pin mañana n=31); mezcla viaje/clima/selección/
horario local no observado; sin hang time: caída proxy.
Uso: python3 nfl/src/nfl_punt_landing_international_morning_origin.py
Salida: docs/data/nfl_punt_landing_international_morning_origin.json
Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, gzip, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),("bombazo","Bombazo · 71+",71,200)]
SIDES=[(0,"Sede local (Home)"),(1,"Internacional mañana <13 ET (proxy)"),(2,"Internacional resto ≥13 ET (proxy)"),(3,"Neutral doméstica (proxy)")]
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
            elif r["hour"] is not None and r["hour"]<13: r["away"]=1
            else: r["away"]=2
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
    neutral_rows=[r for r in main if r["away"]==1]  # intl mañana
    nm_cells=[]
    for da,dlab in ((0,"Intl mañana · local designado"),(1,"Intl mañana · visitante designado")):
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
        a,b=C[(0,okey)],C[(1,okey)]; d=C.get((2,okey)); e=C.get((3,okey))
        contrasts.append({"group":f"Intl mañana menos Home · {olab}","origin":okey,
          "final_manana_menos_home":round(b["final_resid"]-a["final_resid"],2),
          "landing_manana_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_manana_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "inside10_manana_menos_home_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
          "final_resto_menos_home":round(d["final_resid"]-a["final_resid"],2) if d else None,
          "final_manana_menos_resto":round(b["final_resid"]-d["final_resid"],2) if d else None,
          "final_domestica_menos_home":round(e["final_resid"]-a["final_resid"],2) if e else None,
          "n_home":a["n"],"n_manana":b["n"],"n_resto":d["n"] if d else 0,"n_domestica":e["n"] if e else 0})
    inter={"group":"Interacción bombazo menos pin (intl mañana−Home)","origin":"interaccion",
      "final_manana_menos_home":round(contrasts[2]["final_manana_menos_home"]-contrasts[0]["final_manana_menos_home"],2),
      "landing_manana_menos_home":round(contrasts[2]["landing_manana_menos_home"]-contrasts[0]["landing_manana_menos_home"],2)}
    contrasts.append(inter)
    morning=[r for r in main if r["away"]==2]  # intl resto, sensibilidad chica
    morning_cells=[]
    for okey,olab,lo,hi in ORIGINS:
        sel=[r for r in morning if lo<=r["yardline"]<=hi]
        if sel: morning_cells.append({"group":f"Internacional resto ≥13 ET · {olab}","side":2,"origin":okey,"origin_label":olab,**metrics(sel)})
    stadium_rows=[]
    for st in sorted({g["stadium"] for g in neutral_games.values()}):
        gs=[g for g in neutral_games.values() if g["stadium"]==st]
        sel=[r for r in main if r["stadium"]==st and r["away"] in (1,2,3)]
        stadium_rows.append({"group":st,"stadium":st,"proxy":"domestica" if st in home_stadiums else "internacional",
          "neutral_games":len(gs),"punts":len(sel),
          "morning_games":sum(1 for g in gs if (lambda m: int(m.group(4))<13 if m else False)(re.match(r"(\d+)/(\d+)/(\d+),\s*(\d+):",g["start_time"] or "")))})
    nm={(c["designated_away"],c["origin"]):c for c in nm_cells}
    nm_contrasts=[{"group":f"Intl mañana · visitante designado menos local designado · {olab}","origin":okey,
      "final_visitante_menos_local":round(nm[(1,okey)]["final_resid"]-nm[(0,okey)]["final_resid"],2),
      "n_local":nm[(0,okey)]["n"],"n_visitante":nm[(1,okey)]["n"]} for okey,olab,lo,hi in ORIGINS if (0,okey) in nm and (1,okey) in nm]
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG internacional mañana/resto (proxy estadio+hora ET) vs Home, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"intl_manana_designated_absent_cells":nm_absent,"post_absent_cells":post_absent,
      "expected_fallback_counts":dict(fallback),"home_base_n":len(base),"intl_manana_n":len(neutral_rows),"intl_manana_games":len({r["game_id"] for r in neutral_rows}),"intl_resto_n":sum(1 for r in main if r["away"]==2),"intl_resto_games":len({r["game_id"] for r in main if r["away"]==2}),"domestica_n":sum(1 for r in main if r["away"]==3),"domestica_games":len({r["game_id"] for r in main if r["away"]==3}),"neutral_games_total":len(neutral_games),"home_stadiums":len(home_stadiums),"resto_intl_n":len(morning),"resto_intl_games":len({r["game_id"] for r in morning}),
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Cruce proxy estadio (314) x mañana <13 ET (302): internacional mañana 180 despejes/21 partidos contra Home esperado por origen e internacional resto 17/3 (nocturnas de América, celda chica declarada, no titular). Distinta de 314 (internacional total 197) y 302 (mañana total 208, incluye doméstica/Home). Celdas <100 chicas: pin mañana n=31. Mezcla viaje/clima/selección/horario local no observado. REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado Home REG 2021-2025 por origen de 5 yd (respaldo 10 yd/estrato contado); contraste intl mañana/resto/doméstica menos Home del residual por estrato, mañana menos resto e interacción bombazo menos pin; sensibilidades local/visitante designado dentro de intl mañana, por temporada, POST y tabla de estadios neutrales; celdas <100 chicas."},
      "cells":cells,"by_site":by_side,"by_year":by_year,"intl_manana_designated_cells":nm_cells,"resto_cells":morning_cells,"stadium_rows":stadium_rows,
      "post_cells":post_cells,"contrasts":contrasts,"intl_manana_designated_contrasts":nm_contrasts}
    dest=REPO/"docs/data/nfl_punt_landing_international_morning_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"n",len(punts),"main",len(main))
    print(cells); print(by_side); print(by_year); print(nm_cells); print(post_cells); print(contrasts); print(nm_contrasts); print("->",dest)
if __name__=="__main__": main()
