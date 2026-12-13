#!/usr/bin/env python3
"""
Caída del despeje: CONFERENCIA (AFC/NFC) x ORIGEN — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación de campo: en las 372 columnas del pbp NO hay columna de
conferencia/división (búsqueda por 'conf','division': cero); sí hay
`posteam` con los 32 códigos. La conferencia se deriva del código del
equipo que despeja con el mapeo explícito de abajo (alineación estándar
AFC/NFC, declarado en el JSON: 32/32 códigos mapeados, ninguno inventado
desde el resultado). Cruce conferencia x estrato de origen (pin ≤50 /
medio 51-70 / bombazo 71+), residual contra esperado de liga por origen
de 5 yd. Distinto de 234 (curva de origen), 258 (techo x superficie) y
262 (divisional x origen).
Límites: sin hang time; conferencia mezcla planteles, estadios y calendario
(16 equipos por lado, no es tratamiento); kick_distance no es tracking;
bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_conference_origin.py
Salida: docs/data/nfl_punt_landing_conference_origin.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
CONFS=[("AFC","AFC"),("NFC","NFC")]
# Alineación estándar de conferencias por código posteam (declarada, no en el pbp).
TEAM_CONF={t:"AFC" for t in ("BAL","BUF","CIN","CLE","DEN","HOU","IND","JAX",
                             "KC","LAC","LV","MIA","NE","NYJ","PIT","TEN")}
TEAM_CONF.update({t:"NFC" for t in ("ARI","ATL","CAR","CHI","DAL","DET","GB","LA",
                                    "MIN","NO","NYG","PHI","SEA","SF","TB","WAS")})
ORIGINS=[("pin","Pin · origen ≤50",0,50),("medio","Medio · 51–70",51,70),
         ("bombazo","Bombazo · 71+",71,200)]
CONF_TERMS=("conf","division")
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
      "teams":len({r["team"] for r in sel}),
      "stadiums":len({r["stadium"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set()
    conf_counts=Counter(); team_counts=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"posteam","stadium","roof","yardline_100"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                team=(r["posteam"] or "").strip()
                conf=TEAM_CONF.get(team)
                if conf is None:
                    counts["sin_conferencia_mapeada"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross
                conf_counts[conf]+=1; team_counts[team]+=1
                roof=(r["roof"] or "").strip() or "sin_dato"
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "conf":conf,"team":team,"roof":roof,"wind":fnum(r["wind"]),
                  "stadium":(r["stadium"] or "").strip() or "(sin estadio)"})
    conf_columns=sorted(c for c in columns if any(t in c.lower() for t in CONF_TERMS))
    assert len(team_counts)==32, team_counts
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
    for conf,clab in CONFS:
        for okey,olab,lo,hi in ORIGINS:
            sel=[r for r in punts if r["conf"]==conf and lo<=r["yardline"]<=hi]
            if not sel:
                absent.append({"group":f"{clab} · {olab}","conf":conf,"origin":okey,"absent":True,"n":0}); continue
            cells.append({"group":f"{clab} · {olab}","conf":conf,"conf_label":clab,
                          "origin":okey,"origin_label":olab,**metrics(sel)})
    by_conf=[{"group":clab,"conf":conf,"conf_label":clab,
             **metrics([r for r in punts if r["conf"]==conf])} for conf,clab in CONFS]
    by_origin=[{"group":olab,"origin":okey,"origin_label":olab,
                **metrics([r for r in punts if lo<=r["yardline"]<=hi])} for okey,olab,lo,hi in ORIGINS]
    C={(c["conf"],c["origin"]):c for c in cells}
    contrasts=[]
    for okey,olab,lo,hi in ORIGINS:
        a,n=C[("AFC",okey)],C[("NFC",okey)]
        contrasts.append({"group":olab,"origin":okey,"n_afc":a["n"],"n_nfc":n["n"],
          "final_resid_afc_menos_nfc":round(a["final_resid"]-n["final_resid"],2),
          "landing_resid_afc_menos_nfc":round(a["landing_resid"]-n["landing_resid"],2),
          "touchback_resid_gap_pp":round(a["touchback_resid_pp"]-n["touchback_resid_pp"],2),
          "inside10_resid_gap_pp":round(a["inside10_resid_pp"]-n["inside10_resid_pp"],2)})
    K={c["origin"]:c for c in contrasts}
    interaction={"group":"Interacción conferencia (bombazo − pin)",
      "final_resid_interaction":round(K["bombazo"]["final_resid_afc_menos_nfc"]-K["pin"]["final_resid_afc_menos_nfc"],2),
      "landing_resid_interaction":round(K["bombazo"]["landing_resid_afc_menos_nfc"]-K["pin"]["landing_resid_afc_menos_nfc"],2),
      "final_resid_medio_menos_pin":round(K["medio"]["final_resid_afc_menos_nfc"]-K["pin"]["final_resid_afc_menos_nfc"],2)}
    roof_cells=[]
    for conf,clab in CONFS:
        for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                          ("Bajo techo (closed+dome)",("closed","dome"))):
            sel=[r for r in punts if r["conf"]==conf and r["roof"] in roofs]
            if sel:
                roof_cells.append({"group":f"{clab} · {lab}","conf":conf,"conf_label":clab,
                                   "pool":lab,**metrics(sel)})
    seasons=[]
    for year in range(2021,2027):
        for conf,clab in CONFS:
            sel=[r for r in punts if r["year"]==year and r["conf"]==conf]
            if sel:
                seasons.append({"group":f"{year} · {clab}","year":year,"conf":conf,
                                "conf_label":clab,**metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "conference_columns_found":conf_columns,
      "posteam_field_present":"posteam" in columns,
      "team_conference_mapping":dict(sorted(TEAM_CONF.items())),
      "teams_mapped":len(team_counts),
      "conf_counts":dict(conf_counts.most_common()),"counts":dict(counts),
      "punts_analyzed":len(punts),"absent_cells":absent,
      "limit_label":"Conferencia derivada de posteam con mapeo explícito declarado (cero columnas de conferencia/división en las 372 del pbp; 32/32 códigos mapeados a la alineación estándar AFC/NFC). Conferencia x origen (pin/medio/bombazo), distinto de 234/258/262. Conferencia mezcla planteles, estadios y calendario: no es tratamiento. Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; contraste AFC menos NFC por estrato de origen e interacción bombazo menos pin; sensibilidades techo y temporada; celdas <100 marcadas chicas."},
      "cells":cells,"by_conf":by_conf,"by_origin":by_origin,
      "contrasts":contrasts,"interaction":interaction,
      "roof_cells":roof_cells,"seasons":seasons}
    dest=REPO/"docs/data/nfl_punt_landing_conference_origin.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),"conf_cols",conf_columns,dict(conf_counts),dict(counts),"n",len(punts))
    print(cells); print(by_conf); print(contrasts); print(interaction)
    print(roof_cells); print(seasons); print("->",dest)
if __name__=="__main__": main()
