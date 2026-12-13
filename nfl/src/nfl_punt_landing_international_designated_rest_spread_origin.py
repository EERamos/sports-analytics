#!/usr/bin/env python3
"""
Caída del despeje: INTERNACIONAL (proxy) x DESIGNADO x DESCANSO x SPREAD x ORIGEN 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: internacional x designado x descanso era la 382,
x spread propio la 406 y x descanso x total la 414; el cruce descanso
(corto ≤6 / normal 7 / largo 8-13 / bye+ 14+ días desde el partido
anterior del posteam, proxy de game_date) x banda de spread propio
(no favorito ≤-3 / parejo (-3,3) / favorito ≥3; spread_line positivo =
local designado favorito, signo invertido para el visitante designado)
dentro de designado y origen no existía. En la muestra internacional
solo hay descanso normal y largo de 8 días: corto y bye+ quedan
ausentes declarados y el titular se apoya en descanso normal por banda
de spread; largo es sensibilidad flaca. Contra Home del mismo
designado, descanso, spread y origen.
Contraste: intl menos Home; DiD visitante designado menos local
designado dentro de descanso x spread; DiD spread parejo y favorito
menos no favorito dentro de descanso normal.
Límites: celdas designado x descanso x spread x origen chicas o
ausentes declaradas; descanso y spread mezclan bye/viaje/fuerza de
equipos/sede/mercado; designado en neutral es administrativo; sin
hang time; no es consejo de apuestas.
Uso: python3 nfl/src/nfl_punt_landing_international_designated_rest_spread_origin.py
Salida: docs/data/nfl_punt_landing_international_designated_rest_spread_origin.json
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
RESTS=[("corto","Corto · ≤6 días"),("normal","Normal · 7 días"),("largo","Largo · 8–13 días"),("bye","Bye+ · 14+ días")]
TOTALS=[("nofav","No favorito ≤−3"),("parejo","Parejo (−3,3)"),("fav","Favorito ≥3")]  # banda de spread propio
ROOFS=[(f"{r}_{t}",f"{rlab} · {tlab}") for r,rlab in RESTS for t,tlab in TOTALS]  # descanso x spread
def spread_of(v,designated_away):
    if v is None: return None
    own=-v if designated_away else v
    return "nofav" if own<=-3 else "parejo" if own<3 else "fav"
def rest_of(d): return "corto" if d<=6 else "normal" if d==7 else "largo" if d<=13 else "bye"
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
      "rest_mean":round(statistics.mean(r["rest"] for r in sel),2),
      "spread_line_mean":round(statistics.mean(r["spread_line"] for r in sel if r["spread_line"] is not None),1) if any(r["spread_line"] is not None for r in sel) else None,
      "own_spread_mean":round(statistics.mean(r["own_spread"] for r in sel if r["own_spread"] is not None),1) if any(r["own_spread"] is not None for r in sel) else None,
      "teams":len({r["team"] for r in sel}),"stadiums":len({r["stadium"] for r in sel}),
      "games":len({r["game_id"] for r in sel}),
      "week_min":min(r["week"] for r in sel),"week_max":max(r["week"] for r in sel)}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); home_stadiums=set(); neutral_games={}; games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","stadium","home_team","away_team","location","game_date","spread_line"} <= set(reader.fieldnames)
            for r in reader:
                if r["game_id"] not in games and r["game_date"]:
                    games[r["game_id"]]=(r["game_date"],r["home_team"],r["away_team"],r["season"])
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
                punts.append({"year":year,"gtype":gtype,"week":int(week),
                  "away":away,"designated_away":designated_away,"rest":None,"spread_line":fnum(r["spread_line"]),"own_spread":(None if fnum(r["spread_line"]) is None else -fnum(r["spread_line"]) if designated_away else fnum(r["spread_line"])),"game_id":r["game_id"],"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    for r in punts:
        if r["away"]==1:
            r["away"]=3 if r["stadium"] in home_stadiums else 1
    team_dates={}
    for gid,(gd,home,away_t,season) in games.items():
        try: d=datetime.date.fromisoformat(gd)
        except ValueError: continue
        for t in (home,away_t):
            if t: team_dates.setdefault(t,[]).append((d,gid,season))
    for t in team_dates: team_dates[t]=sorted(set(team_dates[t]))
    kept=[]
    for r in punts:
        gd=datetime.date.fromisoformat(games[r["game_id"]][0])
        prev=[d for d,gid,season in team_dates.get(r["team"],[]) if gid!=r["game_id"] and d<gd and str(season)==str(r["year"])]
        if not prev:
            counts["sin_partido_anterior_en_cache"]+=1; continue
        r["rest"]=(gd-max(prev)).days; kept.append(r)
    punts=kept
    for r in punts: r["roof"]=f"{rest_of(r['rest'])}_{spread_of(r['spread_line'],r['designated_away'])}" if spread_of(r["spread_line"],r["designated_away"]) else None
    counts["sin_spread_line"]=sum(1 for r in punts if not r["roof"])
    punts=[r for r in punts if r["roof"]]
    main_rows=[r for r in punts if r["year"]<=2025 and r["gtype"]=="REG"]
    post=[r for r in punts if r["year"]<=2025 and r["gtype"]=="POST"]
    base=[r for r in main_rows if r["away"]==0]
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
    cells=[]; absent=[]
    for away,alab in SIDES:
        for desig,dlab in DESIG:
            for ph,plab in ROOFS:
                for okey,olab,lo,hi in ORIGINS:
                    sel=[r for r in main_rows if r["away"]==away and r["designated_away"]==desig and r["roof"]==ph and lo<=r["yardline"]<=hi]
                    if not sel:
                        absent.append({"group":f"{alab} · {dlab} · {plab} · {olab}","side":away,"designated_away":desig,"rest_bucket":ph,"origin":okey,"absent":True,"n":0}); continue
                    cells.append({"group":f"{alab} · {dlab} · {plab} · {olab}","side":away,"site_label":alab,
                      "designated_away":desig,"designated_label":dlab,
                      "rest_bucket":ph,"rest_label":plab,"origin":okey,"origin_label":olab,**metrics(sel)})
    roof_totals=[]; roof_absent=[]
    for away,alab in SIDES:
        for desig,dlab in DESIG:
            for ph,plab in ROOFS:
                sel=[r for r in main_rows if r["away"]==away and r["designated_away"]==desig and r["roof"]==ph]
                if not sel:
                    roof_absent.append({"group":f"{alab} · {dlab} · {plab}","side":away,"designated_away":desig,"rest_bucket":ph,"absent":True,"n":0}); continue
                roof_totals.append({"group":f"{alab} · {dlab} · {plab}","side":away,"site_label":alab,
                  "designated_away":desig,"designated_label":dlab,
                  "rest_bucket":ph,"rest_label":plab,**metrics(sel)})
    by_side=[{"group":alab,"side":away,"site_label":alab,**metrics([r for r in main_rows if r["away"]==away])} for away,alab in SIDES]
    intl=[r for r in main_rows if r["away"]==1]
    roof_counts=Counter(r["roof"] for r in intl)
    week_cells=[]
    for w,_lab in ROOFS:
        sel=[r for r in intl if r["roof"]==w]
        if sel: week_cells.append({"group":f"Intl · {_lab}","rest_bucket":w,**metrics(sel)})
    C={(c["side"],c["designated_away"],c["rest_bucket"],c["origin"]):c for c in cells}
    contrasts=[]
    for desig,dlab in DESIG:
        for ph,plab in ROOFS:
            for okey,olab,lo,hi in ORIGINS:
                if (1,desig,ph,okey) not in C or (0,desig,ph,okey) not in C: continue
                a,b=C[(0,desig,ph,okey)],C[(1,desig,ph,okey)]; e=C.get((3,desig,ph,okey))
                contrasts.append({"group":f"Intl menos Home · {dlab} · {plab} · {olab}","designated_away":desig,"designated_label":dlab,"rest_bucket":ph,"origin":okey,
                  "final_intl_menos_home":round(b["final_resid"]-a["final_resid"],2),
                  "landing_intl_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
                  "touchback_intl_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
                  "inside10_intl_menos_home_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
                  "final_domestica_menos_home":round(e["final_resid"]-a["final_resid"],2) if e else None,
                  "n_home":a["n"],"n_intl":b["n"],"games_intl":b["games"],"n_domestica":e["n"] if e else 0,
                  "small_cell":bool(b["n"]<100)})
    did=[]
    for desig,dlab in DESIG:
        for ph,plab in ROOFS:
            if ph.startswith("normal_"): continue
            for okey,olab,lo,hi in ORIGINS:
                ref="normal_"+ph.split("_",1)[1]
                t=[c for c in contrasts if c["designated_away"]==desig and c["rest_bucket"]==ref and c["origin"]==okey]
                m=[c for c in contrasts if c["designated_away"]==desig and c["rest_bucket"]==ph and c["origin"]==okey]
                if t and m:
                    did.append({"group":f"DiD {plab} menos normal mismo spread (intl−Home) · {dlab} · {olab}","designated_away":desig,"rest_bucket":ph,"origin":okey,
                      "final_did":round(m[0]["final_intl_menos_home"]-t[0]["final_intl_menos_home"],2),
                      "landing_did":round(m[0]["landing_intl_menos_home"]-t[0]["landing_intl_menos_home"],2),
                      "touchback_did_pp":round(m[0]["touchback_intl_menos_home_pp"]-t[0]["touchback_intl_menos_home_pp"],2),
                      "n_intl_normal":t[0]["n_intl"],"n_intl_bucket":m[0]["n_intl"]})
    T={(c["side"],c["designated_away"],c["rest_bucket"]):c for c in roof_totals}
    roof_contrasts=[]
    for desig,dlab in DESIG:
        for ph,plab in ROOFS:
            if (1,desig,ph) not in T or (0,desig,ph) not in T: continue
            a,b=T[(0,desig,ph)],T[(1,desig,ph)]
            roof_contrasts.append({"group":f"Intl menos Home · {dlab} · {plab} · total","designated_away":desig,"designated_label":dlab,"rest_bucket":ph,"origin":"total",
              "final_intl_menos_home":round(b["final_resid"]-a["final_resid"],2),
              "landing_intl_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
              "touchback_intl_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
              "n_home":a["n"],"n_intl":b["n"],"games_intl":b["games"],"small_cell":bool(b["n"]<100)})
    _rc={(c["designated_away"],c["rest_bucket"]):c for c in roof_contrasts}
    did_total=[]
    for desig,dlab in DESIG:
        for ph,plab in ROOFS:
            ref="normal_"+ph.split("_",1)[1]
            if ph.startswith("normal_") or (desig,ph) not in _rc or (desig,ref) not in _rc: continue
            did_total.append({"group":f"DiD {plab} menos normal mismo spread (intl−Home) · {dlab} · total","designated_away":desig,"rest_bucket":ph,"origin":"total",
              "final_did":round(_rc[(desig,ph)]["final_intl_menos_home"]-_rc[(desig,ref)]["final_intl_menos_home"],2),
              "landing_did":round(_rc[(desig,ph)]["landing_intl_menos_home"]-_rc[(desig,ref)]["landing_intl_menos_home"],2),
              "touchback_did_pp":round(_rc[(desig,ph)]["touchback_intl_menos_home_pp"]-_rc[(desig,ref)]["touchback_intl_menos_home_pp"],2),
              "n_intl_normal":_rc[(desig,ref)]["n_intl"],"n_intl_bucket":_rc[(desig,ph)]["n_intl"]})
    # DiD designado: visitante menos local dentro de condición (intl−Home, total)
    designated_did=[]
    for ph,plab in ROOFS:
        if (1,ph) in _rc and (0,ph) in _rc:
            designated_did.append({"group":f"DiD visitante designado menos local designado · {plab} · total","rest_bucket":ph,"origin":"total",
              "final_did":round(_rc[(1,ph)]["final_intl_menos_home"]-_rc[(0,ph)]["final_intl_menos_home"],2),
              "landing_did":round(_rc[(1,ph)]["landing_intl_menos_home"]-_rc[(0,ph)]["landing_intl_menos_home"],2),
              "n_intl_local":_rc[(0,ph)]["n_intl"],"n_intl_visitante":_rc[(1,ph)]["n_intl"],
              "games_local":_rc[(0,ph)]["games_intl"],"games_visitante":_rc[(1,ph)]["games_intl"]})
    # interacción spread dentro de descanso normal: DiD designado por banda
    _dd={c["rest_bucket"]:c for c in designated_did}
    spread_interaction=[]
    for tot,tlab in TOTALS[1:]:
        a=_dd.get("normal_nofav"); b=_dd.get(f"normal_{tot}")
        if a and b:
            spread_interaction.append({"group":f"DiD designado {tlab} menos No favorito ≤−3 · descanso normal","spread_band":tot,
              "final_did":round(b["final_did"]-a["final_did"],2),
              "landing_did":round(b["landing_did"]-a["landing_did"],2),
              "n_intl_local":b["n_intl_local"],"n_intl_visitante":b["n_intl_visitante"]})
    # sensibilidad: descanso exacto en días, intl contra Home mismo descanso (total)
    fine_cells=[]; fine_contrasts=[]
    for w in sorted({r["rest"] for r in intl}):
        wlab=f"{w} días de descanso"
        isel=[r for r in intl if r["rest"]==w]
        hsel=[r for r in base if r["rest"]==w]
        if not isel: continue
        m=metrics(isel)
        fine_cells.append({"group":f"Intl · {wlab}","rest_days":w,"rest_bucket":rest_of(w),**m})
        if hsel:
            hm=metrics(hsel)
            fine_contrasts.append({"group":f"Intl menos Home · {wlab}","rest_days":w,"rest_bucket":rest_of(w),
              "final_intl_menos_home":round(m["final_resid"]-hm["final_resid"],2),
              "landing_intl_menos_home":round(m["landing_resid"]-hm["landing_resid"],2),
              "n_intl":len(isel),"games_intl":m["games"],"n_home":len(hsel)})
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
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG internacional (proxy estadio) x designado x descanso (proxy) x spread propio x origen vs Home, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main_rows),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"rest_absent_cells":roof_absent,"post_absent_cells":post_absent,
      "expected_fallback_counts":dict(fallback),"home_base_n":len(base),
      "intl_n":len(intl),"intl_games":len({r["game_id"] for r in intl}),
      "intl_rest_spread_counts":dict(roof_counts),
      "intl_designated_rest_spread_counts":{f"{d}_{w}":sum(1 for r in intl if r["designated_away"]==d and r["roof"]==w) for d,_ in DESIG for w,_l in ROOFS},
      "intl_rest_days_counts":{str(k):v for k,v in sorted(Counter(r["rest"] for r in intl).items())},
      "rest_counts":dict(Counter(r["roof"] for r in main_rows)),
      "domestica_n":sum(1 for r in main_rows if r["away"]==3),
      "neutral_games_total":len(neutral_games),"home_stadiums":len(home_stadiums),
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "intl_small_cells":sum(1 for c in cells if c["side"]==1 and c["small_cell"]),
      "limit_label":"Cruce internacional proxy x designado administrativo x descanso proxy (corto ≤6 / normal 7 / largo 8-13 / bye+ 14+ días desde el partido anterior del posteam en la misma temporada) x banda de spread propio (no favorito ≤-3 / parejo (-3,3) / favorito ≥3; spread_line positivo = local designado favorito, signo invertido para el visitante) x origen, contra Home del mismo designado, descanso, spread y origen; pivote verificado: designado x descanso ya era la 382, x spread la 406 y x descanso x total la 414. En internacional solo hay descanso normal y largo de 8 días: corto y bye+ ausentes declarados y largo es sensibilidad flaca. Celdas chicas (<100) y ausentes declaradas; descanso y spread mezclan bye/viaje/fuerza de equipos/sede/mercado y el designado en neutral es administrativo: composición, no efecto ni consejo de apuestas. REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado Home REG 2021-2025 por origen de 5 yd (respaldo contado); designado por posteam=home_team/away_team; descanso proxy en días calendario desde el partido anterior del posteam en la misma temporada y banda de spread propio del partido; residual intl menos Home del mismo designado, descanso, spread y origen, DiD visitante menos local designado por descanso x spread, DiD descanso contra normal del mismo spread e interacción de spread dentro de descanso normal; sensibilidad descanso exacto, año y POST; celdas <100 chicas y ausentes declaradas."},
      "cells":cells,"rest_totals":roof_totals,"rest_contrasts":roof_contrasts,
      "contrasts":contrasts,"did":did,"did_total":did_total,"designated_did":designated_did,"spread_interaction":spread_interaction,
      "fine_cells":fine_cells,"fine_contrasts":fine_contrasts,
      "rest_bucket_cells":week_cells,"by_site":by_side,"by_year":by_year,"post_cells":post_cells}
    dest=REPO/"docs/data/nfl_punt_landing_international_designated_rest_spread_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"n",len(punts),"main",len(main_rows))
    print(roof_totals); print(roof_contrasts); print(contrasts); print(did,did_total)
    print(designated_did); print(roof_contrasts); print(fine_contrasts); print(week_cells); print("absent",absent,roof_absent); print("->",dest)
if __name__=="__main__": main()
