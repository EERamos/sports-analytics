#!/usr/bin/env python3
"""
Caída del despeje: RONDA DE PLAYOFF x ORIGEN — NFL 2021-2025.
Datos: nflverse (CC-BY 4.0) play_by_play.
Verificación/pivote: 278 agregó POST contra REG; aquí se abre POST por
ronda usando week (verificado: POST solo semanas 19-22, 6/4/2/1 partidos
por temporada 2021-2025 = Wild Card/Divisional/Conferencia/Super Bowl;
POST 2026 ausente, REG 2026 parcial fuera). Despejes POST no bloqueados:
WC 213, Div 139, Conf 71, SB 49 (472 total) x origen (pin ≤50 / medio
51-70 / bombazo 71+): las celdas Conf/SB son CHICAS por diseño y se marcan
(<100); pool temprano (WC+Div) contra tardío (Conf+SB) como contraste
principal legible. Residual contra esperado REG 2021-2025 por origen de
5 yd, como en 278.
Límites: sin hang time; avanzar de ronda selecciona equipos, clima de
enero/febrero, estadios (SB neutral/techado frecuente) y guion; n chico
manda en Conf/SB; kick_distance no es tracking; bloqueados excluidos.
Uso: python3 nfl/src/nfl_punt_landing_playoff_round_origin.py
Salida: docs/data/nfl_punt_landing_playoff_round_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
YEARS=list(range(2021,2027))
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
ROUNDS=[("REG","Regular (REG)"),("WC","Wild Card (sem. 19)"),
        ("DIV","Divisional (sem. 20)"),("CONF","Conferencia (sem. 21)"),
        ("SB","Super Bowl (sem. 22)")]
WEEK_ROUND={19:"WC",20:"DIV",21:"CONF",22:"SB"}
def fnum(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def origin5(y): return int(y//5)*5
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
    counts=Counter(); punts=[]; columns=set(); year_counts=Counter(); round_counts=Counter()
    games=defaultdict(set)
    for year in YEARS:
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"season","season_type","week","yardline_100","posteam","stadium","roof"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]=="POST":
                    games[(year,r["week"])].add(r["game_id"])
                if r["punt_attempt"]!="1": continue
                gtype=(r["season_type"] or "").strip()
                if gtype not in ("REG","POST"):
                    counts[f"season_type_otro_{gtype or 'vacio'}"]+=1; continue
                week=fnum(r["week"])
                if gtype=="POST" and int(week or 0) not in WEEK_ROUND:
                    counts[f"post_semana_otra_{int(week or 0)}"]+=1; continue
                counts["punts"]+=1; counts[f"punts_{gtype}"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; year_counts[year]+=1
                rnd="REG" if gtype=="REG" else WEEK_ROUND[int(week)]
                round_counts[(year,rnd)]+=1
                punts.append({"year":year,"gtype":gtype,"round":rnd,"week":int(week) if week else 0,
                  "gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "team":(r["posteam"] or "").strip(),
                  "roof":(r["roof"] or "").strip() or "sin_dato",
                  "wind":fnum(r["wind"]),"temp":fnum(r["temp"]),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    main=[r for r in punts if r["year"]<=2025]
    reg=[r for r in main if r["gtype"]=="REG"]; post=[r for r in main if r["gtype"]=="POST"]
    by_o5=defaultdict(list)
    for r in reg: by_o5[origin5(r["yardline"])].append(r)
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
    for rnd,rlab in ROUNDS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in main if r["round"]==rnd and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{rlab} · {olab}","round":rnd,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{rlab} · {olab}","round":rnd,"round_label":rlab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_round=[{"group":rlab,"round":rnd,"round_label":rlab,
              **metrics([r for r in main if r["round"]==rnd])} for rnd,rlab in ROUNDS]
    pools=[]
    for pkey,plab,rnds in (("temprano","Playoff temprano (WC+Div)",("WC","DIV")),
                           ("tardio","Playoff tardío (Conf+SB)",("CONF","SB"))):
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in main if r["round"] in rnds and lo<=r["yardline"]<=hi]
            if sel:
                pools.append({"group":f"{plab} · {olab}","pool":pkey,"pool_label":plab,
                              "origin":okey,"origin_label":olab,**metrics(sel)})
    C={(c["round"],c["origin"]):c for c in cells}
    P={(c["pool"],c["origin"]):c for c in pools}
    contrasts=[]
    for rnd,rlab in ROUNDS[1:]:
        for okey,olab,lo,hi in ORIGINS:
            a,b=C[("REG",okey)],C[(rnd,okey)]
            contrasts.append({"group":f"{rlab} · {olab}","round":rnd,"origin":okey,
              "n_reg":a["n"],"n_round":b["n"],"small_cell":b["small_cell"],
              "final_resid_reg":a["final_resid"],"final_resid_round":b["final_resid"],
              "final_round_menos_reg":round(b["final_resid"]-a["final_resid"],2),
              "landing_round_menos_reg":round(b["landing_resid"]-a["landing_resid"],2),
              "touchback_round_menos_reg_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2),
              "inside10_round_menos_reg_pp":round(b["inside10_resid_pp"]-a["inside10_resid_pp"],2),
              "gross_round_menos_reg":round(b["gross_mean"]-a["gross_mean"],1),
              "temp_round_menos_reg":round(b["temp_mean"]-a["temp_mean"],1) if a["temp_mean"] is not None and b["temp_mean"] is not None else None})
    K={(c["round"],c["origin"]):c for c in contrasts}
    interactions=[{"group":f"Interacción {rlab} (bombazo − pin)","round":rnd,
      "final_interaction":round(K[(rnd,"bombazo")]["final_round_menos_reg"]-K[(rnd,"pin")]["final_round_menos_reg"],2),
      "landing_interaction":round(K[(rnd,"bombazo")]["landing_round_menos_reg"]-K[(rnd,"pin")]["landing_round_menos_reg"],2),
      "n_pin":K[(rnd,"pin")]["n_round"],"n_bombazo":K[(rnd,"bombazo")]["n_round"]}
      for rnd,rlab in ROUNDS[1:]]
    pool_contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        a,b=P[("temprano",okey)],P[("tardio",okey)]
        pool_contrasts.append({"group":olab,"origin":okey,"n_temprano":a["n"],"n_tardio":b["n"],
          "final_tardio_menos_temprano":round(b["final_resid"]-a["final_resid"],2),
          "landing_tardio_menos_temprano":round(b["landing_resid"]-a["landing_resid"],2),
          "touchback_tardio_menos_temprano_pp":round(b["touchback_resid_pp"]-a["touchback_resid_pp"],2)})
    roof_cells=[]
    for rnd,rlab in ROUNDS:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in main if r["round"]==rnd and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{rlab} · {lab}","round":rnd,
                                   "pool":lab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG vs rondas POST 2021-2025",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "year_counts":{str(y):year_counts[y] for y in YEARS},
      "round_counts":{f"{y}_{r}":round_counts[(y,r)] for y in YEARS for r,_ in ROUNDS},
      "post_games_per_week":{f"{y}_sem{w}":len(games[(y,w)]) for y in YEARS for w in ("19","20","21","22")},
      "counts":dict(counts),"punts_analyzed":len(main),
      "reg_2021_2025":len(reg),"post_2021_2025":len(post),
      "reg_2026_parcial_excluido":sum(1 for r in punts if r["year"]==2026),
      "absent_cells":absent,
      "small_cells":sum(1 for c in cells if c["small_cell"] and c["round"]!="REG"),
      "limit_label":"Ronda de playoff por week (POST verificado solo semanas 19-22 = WC/Div/Conf/SB, 6/4/2/1 partidos por temporada) x origen (pin/medio/bombazo), distinta de 278 que agregó POST. Celdas Conf/SB chicas marcadas (<100) y pool temprano/tardío como contraste legible. REG 2026 parcial excluido, POST 2026 ausente. Avanzar selecciona equipos/clima/estadio/guion. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado REG 2021-2025 por origen de 5 yd; contraste ronda menos REG del residual por estrato, interacción bombazo menos pin por ronda y pool tardío (Conf+SB) menos temprano (WC+Div); sensibilidad techo; celdas <100 marcadas chicas."},
      "cells":cells,"by_round":by_round,"pools":pools,
      "contrasts":contrasts,"interactions":interactions,
      "pool_contrasts":pool_contrasts,"roof_cells":roof_cells}
    dest=REPO/"docs/data/nfl_punt_landing_playoff_round_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(year_counts),dict(counts),"n",len(punts))
    print(cells); print(by_round); print(pools); print(contrasts); print(interactions)
    print(pool_contrasts); print(roof_cells); print("->",dest)
if __name__=="__main__": main()
