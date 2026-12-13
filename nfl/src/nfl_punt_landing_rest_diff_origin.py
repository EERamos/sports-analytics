#!/usr/bin/env python3
"""
Caída del despeje: DIFERENCIAL DE DESCANSO proxy (propio − rival) x ORIGEN.
Datos: nflverse (CC-BY 4.0) play_by_play, REG 2021-2025.
Verificación/pivote: 294 descanso propio derivado; aquí el DIFERENCIAL contra
el rival receptor (defteam): días desde el partido anterior del posteam menos
días desde el anterior del defteam, misma temporada (sin cruzar receso;
primer partido de cualquiera de los dos excluido y contado). Buckets:
desventaja fuerte ≤−3, desventaja −2..−1, parejo 0, ventaja +1..+2, ventaja
fuerte ≥+3, x origen, residual contra parejo (0) por origen de 5 yd.
Sensibilidades: diferencial exacto recortado, primetime dentro del bucket, POST.
Límites: sin hang time; el diferencial mezcla bye/jueves/viaje/ventana TV de
ambos equipos y el retornador rival; kick_distance no es tracking.
Uso: python3 nfl/src/nfl_punt_landing_rest_diff_origin.py
Salida: docs/data/nfl_punt_landing_rest_diff_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, datetime, gzip, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),("bombazo","Bombazo · 71+",71,200)]
DAYS=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
SLOTS=[("desv_fuerte","Desventaja fuerte · ≤−3"),("desv","Desventaja · −2 a −1"),("parejo","Parejo · 0"),("vent","Ventaja · +1 a +2"),("vent_fuerte","Ventaja fuerte · ≥+3")]
def slot_of(diff): return "desv_fuerte" if diff<=-3 else "desv" if diff<0 else "parejo" if diff==0 else "vent" if diff<=2 else "vent_fuerte"
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
def metrics(sel):
    notb=[r for r in sel if not r["touchback"]]
    return {"n":len(sel),"small_cell":bool(len(sel)<100),
      "prime_share":round(statistics.mean(r["prime"] for r in sel),4),"rest_mean":round(statistics.mean(r["rest"] for r in sel),2),"opp_rest_mean":round(statistics.mean(r["opp_rest"] for r in sel),2),"diff_mean":round(statistics.mean(r["diff"] for r in sel),2),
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
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); day_counts=Counter(); games={}
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","defteam","stadium","roof","start_time","game_date","home_team","away_team"} <= set(reader.fieldnames)
            for r in reader:
                if r["game_id"] not in games and r["game_date"]:
                    games[r["game_id"]]=(r["game_date"],r["home_team"],r["away_team"],r["season"])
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
                try: gd=datetime.date.fromisoformat(r["game_date"])
                except ValueError:
                    counts["sin_game_date"]+=1; continue
                wd=DAYS[gd.weekday()]
                # Cruce con fecha de start_time "M/D/YY, HH:MM:SS"
                m=re.match(r"(\d+)/(\d+)/(\d+),\s*(\d+):",r["start_time"] or "")
                if not m:
                    counts["sin_start_time"]+=1; continue
                sd=datetime.date(2000+int(m.group(3)),int(m.group(1)),int(m.group(2)))
                if sd!=gd: counts["start_time_fecha_distinta_game_date"]+=1
                hour=int(m.group(4)); prime=1 if hour>=19 else 0
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1; day_counts[wd]+=1
                punts.append({"year":year,"gtype":gtype,"prime":prime,"hour":hour,"weekday":wd,
                  "slot":None,"rest":None,"game_id":r["game_id"],"gross":gross,"yardline":yard,
                  "landing":landing,"final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),"opp":(r["defteam"] or "").strip(),"roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "div":1 if r["div_game"]=="1" else 0,"spread":fnum(r.get("spread_line")),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    team_dates={}
    for gid,(gd,home,away,season) in games.items():
        try: d=datetime.date.fromisoformat(gd)
        except ValueError: continue
        for t in (home,away):
            if t: team_dates.setdefault(t,[]).append((d,gid,season))
    for t in team_dates: team_dates[t]=sorted(set(team_dates[t]))
    def rest_of(team,gd,gid,year):
        prev=[d for d,g,season in team_dates.get(team,[]) if g!=gid and d<gd and str(season)==str(year)]
        return (gd-max(prev)).days if prev else None
    kept=[]
    for r in punts:
        gd=datetime.date.fromisoformat(games[r["game_id"]][0])
        own=rest_of(r["team"],gd,r["game_id"],r["year"])
        if own is None:
            counts["sin_partido_anterior_propio"]+=1; continue
        if not r["opp"]:
            counts["sin_defteam"]+=1; continue
        opp=rest_of(r["opp"],gd,r["game_id"],r["year"])
        if opp is None:
            counts["sin_partido_anterior_rival"]+=1; continue
        r["rest"]=own; r["opp_rest"]=opp; r["diff"]=own-opp; r["slot"]=slot_of(r["diff"]); kept.append(r)
    punts=kept
    main=[r for r in punts if r["year"]<=2025 and r["gtype"]=="REG"]
    post=[r for r in punts if r["year"]<=2025 and r["gtype"]=="POST"]
    base=[r for r in main if r["slot"]=="parejo"]
    by_o5=defaultdict(list)
    for r in base: by_o5[origin5(r["yardline"])].append(r)
    def exp_of(sel):
        return {"landing":statistics.mean(r["landing"] for r in sel),
            "inside10":statistics.mean(1<=r["landing"]<=10 for r in sel),
            "touchback":statistics.mean(r["touchback"] for r in sel),
            "final":statistics.mean(r["final"] for r in sel)}
    exp={b:exp_of(sel) for b,sel in by_o5.items()}
    # Respaldo declarado: el parejo (0) no puebla algún bucket de 5 yd de pin
    # extremo; se usa el bucket de 10 yd y luego el estrato de origen parejo.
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
    for slot,slab in SLOTS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in main if r["slot"]==slot and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{slab} · {olab}","slot":slot,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{slab} · {olab}","slot":slot,"slot_label":slab,"origin":okey,"origin_label":olab,**metrics(sel)})
    by_slot=[{"group":slab,"slot":slot,"slot_label":slab,**metrics([r for r in main if r["slot"]==slot])} for slot,slab in SLOTS]
    by_day=[]
    for diff in sorted({r["diff"] for r in main}):
        sel=[r for r in main if r["diff"]==diff]
        if sel: by_day.append({"group":f"Diferencial {diff:+d} días","diff_days":diff,**metrics(sel)})
    post_cells=[]
    for slot,slab in SLOTS:
        sel=[r for r in post if r["slot"]==slot]
        if sel: post_cells.append({"group":f"POST {slab}","slot":slot,"slot_label":slab,**metrics(sel)})
    prime_cells=[]
    for slot,slab in SLOTS:
        for prime,plab in ((1,"primetime proxy"),(0,"no primetime")):
            sel=[r for r in main if r["slot"]==slot and r["prime"]==prime]
            if sel: prime_cells.append({"group":f"{slab} · {plab}","slot":slot,"prime":prime,**metrics(sel)})
    C={(c["slot"],c["origin"]):c for c in cells}
    contrasts=[]
    for slot,slab in SLOTS:
        if slot=="parejo": continue
        row={"group":f"{slab} menos parejo (0)","slot":slot}
        for okey,olab,lo,hi in ORIGINS:
            a,b=C[("parejo",okey)],C[(slot,okey)]
            row[f"final_{okey}"]=round(b["final_resid"]-a["final_resid"],2)
            row[f"landing_{okey}"]=round(b["landing_resid"]-a["landing_resid"],2)
            row[f"n_{okey}"]=b["n"]
        row["final_interaction_bombazo_menos_pin"]=round(row["final_bombazo"]-row["final_pin"],2)
        row["landing_interaction_bombazo_menos_pin"]=round(row["landing_bombazo"]-row["landing_pin"],2)
        contrasts.append(row)
    weekday_cols=sorted(c for c in columns if any(k in c.lower() for k in ("rest","bye","days")))
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG diferencial de descanso proxy propio menos rival vs parejo 0, 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "rest_columns_found":weekday_cols,"games_in_cache":len(games),
      "start_time_missing_punts":counts.get("sin_start_time",0),
      "start_time_date_mismatch_punts":counts.get("start_time_fecha_distinta_game_date",0),
      "day_counts_all":dict(day_counts),
      "year_counts":{str(y):year_counts[y] for y in YEARS},"counts":dict(counts),
      "punts_analyzed":len(main),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,"expected_fallback_counts":dict(fallback),"parejo_base_n":len(base),"small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Diferencial PROXY derivado (descanso propio menos descanso del defteam receptor; verificado sin columna rest/bye/days en 372; días calendario desde el partido anterior de cada equipo en la misma temporada, sin cruzar receso; primer partido de cualquiera excluido y contado) x origen, REG 2021-2025, residual contra parejo (0) por origen de 5 yd. Distinta de 294 (descanso propio), 290 (día) y 286 (primetime): mezcla bye/jueves/viaje de ambos y al retornador. REG 2026 parcial excluido. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; diferencial=descanso posteam menos defteam; esperado parejo (0) REG 2021-2025 por origen de 5 yd (respaldo 10 yd/estrato si el bucket parejo está vacío, contado en meta); contraste buckets menos parejo del residual por estrato e interacción bombazo menos pin; sensibilidades primetime, diferencial exacto y POST; celdas <100 marcadas chicas."},
      "cells":cells,"by_slot":by_slot,"by_day":by_day,"post_cells":post_cells,
      "prime_cells":prime_cells,"contrasts":contrasts}
    dest=REPO/"docs/data/nfl_punt_landing_rest_diff_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),weekday_cols,dict(day_counts),dict(counts),"n",len(punts))
    print(cells); print(by_slot); print(by_day); print(post_cells); print(prime_cells); print(contrasts); print("->",dest)
if __name__=="__main__": main()
