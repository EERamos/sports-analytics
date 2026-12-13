#!/usr/bin/env python3
"""
Caída del despeje: INTERNACIONAL (proxy) x FASE DE SEMANA x ORIGEN 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: fase de semana x origen total ya existía y 314/318/322/
326/330 internacional x total/mañana/año/estadio/designado; internacional x
fase de semana (temprana 1-6 / media 7-12 / tardía 13-18, definición previa)
x origen no existía. Hallazgo de cobertura: el internacional solo cae en
semanas 1-11, así que la fase tardía intl es AUSENTE (declarada, no cero).
Contraste: intl menos Home de la misma fase y origen; DiD media menos temprana.
Límites: intl 197 despejes/24 partidos, celdas fase x origen chicas; la fase
mezcla calendario/equipos/clima; sin hang time: caída proxy.
Uso: python3 nfl/src/nfl_punt_landing_international_week_phase_origin.py
Salida: docs/data/nfl_punt_landing_international_week_phase_origin.json
Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),("bombazo","Bombazo · 71+",71,200)]
SIDES=[(0,"Sede local (Home)"),(1,"Neutral internacional (proxy)"),(3,"Neutral doméstica (proxy)")]
PHASES=[("temprana","Temprana · semanas 1–6"),("media","Media · semanas 7–12"),("tardia","Tardía · semanas 13–18")]
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def phase_of(w): return "temprana" if w<=6 else "media" if w<=12 else "tardia"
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
      "teams":len({r["team"] for r in sel}),"stadiums":len({r["stadium"] for r in sel}),
      "games":len({r["game_id"] for r in sel}),
      "week_min":min(r["week"] for r in sel),"week_max":max(r["week"] for r in sel)}
def main():
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); home_stadiums=set(); neutral_games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","stadium","home_team","away_team","location"} <= set(reader.fieldnames)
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
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                punts.append({"year":year,"gtype":gtype,"week":int(week),"phase":phase_of(int(week)),
                  "away":away,"game_id":r["game_id"],"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    for r in punts:
        if r["away"]==1:
            r["away"]=3 if r["stadium"] in home_stadiums else 1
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
        for ph,plab in PHASES:
            for okey,olab,lo,hi in ORIGINS:
                sel=[r for r in main_rows if r["away"]==away and r["phase"]==ph and lo<=r["yardline"]<=hi]
                if not sel:
                    absent.append({"group":f"{alab} · {plab} · {olab}","side":away,"phase":ph,"origin":okey,"absent":True,"n":0}); continue
                cells.append({"group":f"{alab} · {plab} · {olab}","side":away,"site_label":alab,
                  "phase":ph,"phase_label":plab,"origin":okey,"origin_label":olab,**metrics(sel)})
    phase_totals=[]; phase_absent=[]
    for away,alab in SIDES:
        for ph,plab in PHASES:
            sel=[r for r in main_rows if r["away"]==away and r["phase"]==ph]
            if not sel:
                phase_absent.append({"group":f"{alab} · {plab}","side":away,"phase":ph,"absent":True,"n":0}); continue
            phase_totals.append({"group":f"{alab} · {plab}","side":away,"site_label":alab,
              "phase":ph,"phase_label":plab,**metrics(sel)})
    by_side=[{"group":alab,"side":away,"site_label":alab,**metrics([r for r in main_rows if r["away"]==away])} for away,alab in SIDES]
    intl=[r for r in main_rows if r["away"]==1]
    week_counts=Counter(r["week"] for r in intl)
    week_cells=[]
    for w in sorted(week_counts):
        sel=[r for r in intl if r["week"]==w]
        week_cells.append({"group":f"Intl · semana {w}","week":w,"phase":phase_of(w),**metrics(sel)})
    C={(c["side"],c["phase"],c["origin"]):c for c in cells}
    contrasts=[]
    for ph,plab in PHASES[:2]:
        for okey,olab,lo,hi in ORIGINS:
            a,b=C[(0,ph,okey)],C[(1,ph,okey)]; e=C.get((3,ph,okey))
            contrasts.append({"group":f"Intl menos Home · {plab} · {olab}","phase":ph,"origin":okey,
              "final_intl_menos_home":round(b["final_resid"]-a["final_resid"],2),
              "landing_intl_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
              "touchback_intl_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
              "inside10_intl_menos_home_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
              "final_domestica_menos_home":round(e["final_resid"]-a["final_resid"],2) if e else None,
              "n_home":a["n"],"n_intl":b["n"],"n_domestica":e["n"] if e else 0})
    did=[]
    for okey,olab,lo,hi in ORIGINS:
        t=[c for c in contrasts if c["phase"]=="temprana" and c["origin"]==okey][0]
        m=[c for c in contrasts if c["phase"]=="media" and c["origin"]==okey][0]
        did.append({"group":f"DiD media menos temprana (intl−Home) · {olab}","origin":okey,
          "final_did":round(m["final_intl_menos_home"]-t["final_intl_menos_home"],2),
          "landing_did":round(m["landing_intl_menos_home"]-t["landing_intl_menos_home"],2),
          "touchback_did_pp":round(m["touchback_intl_menos_home_pp"]-t["touchback_intl_menos_home_pp"],2),
          "n_intl_temprana":t["n_intl"],"n_intl_media":m["n_intl"]})
    T={(c["side"],c["phase"]):c for c in phase_totals}
    phase_contrasts=[]
    for ph,plab in PHASES[:2]:
        a,b=T[(0,ph)],T[(1,ph)]
        phase_contrasts.append({"group":f"Intl menos Home · {plab} · total","phase":ph,"origin":"total",
          "final_intl_menos_home":round(b["final_resid"]-a["final_resid"],2),
          "landing_intl_menos_home":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_intl_menos_home_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
          "n_home":a["n"],"n_intl":b["n"],"games_intl":b["games"]})
    did_total={"group":"DiD media menos temprana (intl−Home) · total","origin":"total",
      "final_did":round(phase_contrasts[1]["final_intl_menos_home"]-phase_contrasts[0]["final_intl_menos_home"],2),
      "landing_did":round(phase_contrasts[1]["landing_intl_menos_home"]-phase_contrasts[0]["landing_intl_menos_home"],2),
      "touchback_did_pp":round(phase_contrasts[1]["touchback_intl_menos_home_pp"]-phase_contrasts[0]["touchback_intl_menos_home_pp"],2),
      "n_intl_temprana":phase_contrasts[0]["n_intl"],"n_intl_media":phase_contrasts[1]["n_intl"]}
    # sensibilidad: fase fina intl (1-4/5-6/7-9/10-12) contra Home misma ventana
    FINE=[("s1_4","Semanas 1–4",1,4),("s5_6","Semanas 5–6",5,6),("s7_9","Semanas 7–9",7,9),("s10_12","Semanas 10–12",10,12)]
    fine_cells=[]; fine_contrasts=[]
    for key,lab,lo,hi in FINE:
        isel=[r for r in intl if lo<=r["week"]<=hi]
        hsel=[r for r in base if lo<=r["week"]<=hi]
        if isel:
            m=metrics(isel); hm=metrics(hsel)
            fine_cells.append({"group":f"Intl · {lab}","window":key,"window_label":lab,**m})
            fine_contrasts.append({"group":f"Intl menos Home · {lab}","window":key,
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
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG internacional (proxy estadio) x fase de semana x origen vs Home, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main_rows),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"phase_absent_cells":phase_absent,"post_absent_cells":post_absent,
      "expected_fallback_counts":dict(fallback),"home_base_n":len(base),
      "intl_n":len(intl),"intl_games":len({r["game_id"] for r in intl}),
      "intl_week_counts":{str(w):week_counts[w] for w in sorted(week_counts)},
      "intl_week_min":min(week_counts),"intl_week_max":max(week_counts),
      "domestica_n":sum(1 for r in main_rows if r["away"]==3),
      "neutral_games_total":len(neutral_games),"home_stadiums":len(home_stadiums),
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "intl_small_cells":sum(1 for c in cells if c["side"]==1 and c["small_cell"]),
      "limit_label":"Internacional proxy de 314 (estadio neutral que nunca alberga Home; 197 despejes, 24 partidos, semanas 1-11) x fase de semana (temprana 1-6/media 7-12/tardía 13-18) x origen, distinto de fase x origen total y de 314/318/322/326/330 (intl total/mañana/año/estadio/designado). La fase tardía intl es ausente (sin juegos), no cero. Celdas intl fase x origen chicas (<100). REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado Home REG 2021-2025 por origen de 5 yd (respaldo contado); residual intl menos Home de la misma fase y origen y DiD media menos temprana; sensibilidad ventanas finas de semana, año y POST; celdas <100 chicas y ausentes declaradas."},
      "cells":cells,"phase_totals":phase_totals,"phase_contrasts":phase_contrasts,
      "contrasts":contrasts,"did":did,"did_total":did_total,
      "fine_cells":fine_cells,"fine_contrasts":fine_contrasts,
      "week_cells":week_cells,"by_site":by_side,"by_year":by_year,"post_cells":post_cells}
    dest=REPO/"docs/data/nfl_punt_landing_international_week_phase_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(counts),"n",len(punts),"main",len(main_rows))
    print(phase_totals); print(phase_contrasts); print(contrasts); print(did,did_total)
    print(fine_contrasts); print(week_cells); print("absent",absent,phase_absent); print("->",dest)
if __name__=="__main__": main()
