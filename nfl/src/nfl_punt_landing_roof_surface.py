#!/usr/bin/env python3
"""
Caída del despeje: TECHO/ESTADIO x SUPERFICIE — NFL 2021-2026.
Datos: nflverse (CC-BY 4.0) play_by_play, REG.
Verificación de campo: `stadium`, `stadium_id`, `game_stadium`, `roof` y
`surface` existen en las 372 columnas del pbp (45 estadios con despejes).
222 fue techo/clima marginal, 254 superficie x origen con control de
techo; aquí la interacción techo (outdoors/open/closed/dome) x superficie
(grass/artificial/sin dato), residual contra esperado de liga por origen
de 5 yd, detalle por estadio y estrato de origen como sensibilidad.
Límites: sin hang time; techo y superficie casi colineales (dome/closed
casi todo artificial; grass bajo techo = bandeja, celda seleccionada);
superficie sin dato concentrada en 2026; kick_distance no es tracking;
bloqueados excluidos; asociación.
Uso: python3 nfl/src/nfl_punt_landing_roof_surface.py
Salida: docs/data/nfl_punt_landing_roof_surface.json · Solo stdlib.
"""
from __future__ import annotations
import csv, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"nfl"/"cache"
ROOFS=[("outdoors","Aire libre (outdoors)"),("open","Retráctil abierto (open)"),
       ("closed","Retráctil cerrado (closed)"),("dome","Domo (dome)")]
SURFACES=[("grass","Grass (natural)"),("artificial","Artificial (turf)"),
          ("sin_dato","Sin dato de superficie")]
ORIGINS=[("Pin · origen ≤50",0,50),("Medio · 51–70",51,70),("Bombazo · 71+",71,200)]
def group(surface):
    s=(surface or "").strip().lower()
    if not s: return "sin_dato"
    return "grass" if s=="grass" else "artificial"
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
      "stadiums":len({r["stadium"] for r in sel})}
def main():
    counts=Counter(); punts=[]; columns=set()
    roof_counts=Counter(); surface_counts=Counter(); stadium_counts=Counter()
    for year in range(2021,2027):
        with gzip.open(CACHE/f"play_by_play_{year}.csv.gz","rt",encoding="utf-8") as f:
            reader=csv.DictReader(f); columns.update(reader.fieldnames)
            assert {"stadium","stadium_id","roof","surface","yardline_100"} <= set(reader.fieldnames)
            for r in reader:
                if r["season_type"]!="REG" or r["punt_attempt"]!="1": continue
                counts["punts"]+=1
                gross=fnum(r["kick_distance"]); yard=fnum(r["yardline_100"])
                if gross is None or yard is None:
                    counts["sin_distancia_o_yardline"]+=1; continue
                if r["punt_blocked"]=="1":
                    counts["bloqueados_excluidos"]+=1; continue
                tb=1 if r["touchback"]=="1" else 0; ret=fnum(r["return_yards"]) or 0.0
                landing=yard-gross; roof=(r["roof"] or "").strip() or "sin_dato"
                stadium=(r["stadium"] or "").strip() or "(sin estadio)"
                roof_counts[roof]+=1; surface_counts[group(r["surface"])]+=1
                stadium_counts[stadium]+=1
                punts.append({"year":year,"gross":gross,"yardline":yard,"landing":landing,
                  "final":80.0 if tb else landing+ret,"touchback":tb,"ret":ret,
                  "roof":roof,"wind":fnum(r["wind"]),"stadium":stadium,
                  "surface_group":group(r["surface"])})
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
    for roof,rlab in ROOFS:
        for surf,slab in SURFACES:
            sel=[r for r in punts if r["roof"]==roof and r["surface_group"]==surf]
            if not sel:
                absent.append({"group":f"{rlab} · {slab}","roof":roof,
                               "surface_group":surf,"absent":True,"n":0}); continue
            cells.append({"group":f"{rlab} · {slab}","roof":roof,"roof_label":rlab,
                          "surface_group":surf,"surface_label":slab,**metrics(sel)})
    by_roof=[{"group":rlab,"roof":roof,"roof_label":rlab,
              **metrics([r for r in punts if r["roof"]==roof])} for roof,rlab in ROOFS]
    by_surface=[{"group":slab,"surface_group":surf,"surface_label":slab,
                 **metrics([r for r in punts if r["surface_group"]==surf])} for surf,slab in SURFACES]
    C={(c["roof"],c["surface_group"]):c for c in cells}
    contrasts=[]
    for roof,rlab in ROOFS:
        art,gr=C.get((roof,"artificial")),C.get((roof,"grass"))
        contrasts.append({"group":rlab,"roof":roof,
          "n_grass":gr["n"] if gr else 0,"n_artificial":art["n"] if art else 0,
          "final_resid_artificial_menos_grass":round(art["final_resid"]-gr["final_resid"],2) if art and gr else None,
          "landing_resid_artificial_menos_grass":round(art["landing_resid"]-gr["landing_resid"],2) if art and gr else None,
          "touchback_resid_gap_pp":round(art["touchback_resid_pp"]-gr["touchback_resid_pp"],2) if art and gr else None})
    def pooled(roofs,surf):
        sel=[r for r in punts if r["roof"] in roofs and r["surface_group"]==surf]
        return metrics(sel) if sel else None
    pools=[]
    for lab,roofs in (("Fuera (outdoors+open)",("outdoors","open")),
                      ("Bajo techo (closed+dome)",("closed","dome"))):
        for surf,slab in SURFACES:
            rec=pooled(roofs,surf)
            if rec: pools.append({"group":f"{lab} · {slab}","pool":lab,
                                  "surface_group":surf,"surface_label":slab,**rec})
    P={(p["pool"],p["surface_group"]):p for p in pools}
    interaction={
      "group":"Interacción bajo techo menos fuera (artificial−grass)",
      "final_resid_interaction":round(
        (P[("Bajo techo (closed+dome)","artificial")]["final_resid"]-P[("Bajo techo (closed+dome)","grass")]["final_resid"])-
        (P[("Fuera (outdoors+open)","artificial")]["final_resid"]-P[("Fuera (outdoors+open)","grass")]["final_resid"]),2),
      "landing_resid_interaction":round(
        (P[("Bajo techo (closed+dome)","artificial")]["landing_resid"]-P[("Bajo techo (closed+dome)","grass")]["landing_resid"])-
        (P[("Fuera (outdoors+open)","artificial")]["landing_resid"]-P[("Fuera (outdoors+open)","grass")]["landing_resid"]),2),
      "n_grass_bajo_techo":P[("Bajo techo (closed+dome)","grass")]["n"],
      "n_grass_fuera":P[("Fuera (outdoors+open)","grass")]["n"]}
    origin_cells=[]
    for olab,lo,hi in ORIGINS:
        for lab,roofs in (("Fuera",("outdoors","open")),("Bajo techo",("closed","dome"))):
            for surf,slab in SURFACES[:2]:
                sel=[r for r in punts if lo<=r["yardline"]<=hi and r["roof"] in roofs
                     and r["surface_group"]==surf]
                if sel:
                    origin_cells.append({"group":f"{olab} · {lab} · {slab}","origin":olab,
                                         "pool":lab,"surface_group":surf,
                                         "surface_label":slab,**metrics(sel)})
    stadiums=[]
    for stadium,n in stadium_counts.most_common():
        sel=[r for r in punts if r["stadium"]==stadium]
        stadiums.append({"group":stadium,"stadium":stadium,
          "roof_mix":dict(Counter(r["roof"] for r in sel).most_common()),
          "surface_mix":dict(Counter(r["surface_group"] for r in sel).most_common()),
          **metrics(sel)})
    out={"meta":{"source":"nflverse play_by_play (CC-BY 4.0), REG 2021-2026",
      "license":"CC-BY 4.0 (nflverse).","pbp_columns":len(columns),
      "stadium_field_present":"stadium" in columns,
      "roof_counts":dict(roof_counts.most_common()),
      "surface_group_counts":dict(surface_counts.most_common()),
      "stadiums":len(stadium_counts),"counts":dict(counts),
      "punts_analyzed":len(punts),"absent_cells":absent,
      "limit_label":"Interacción techo (outdoors/open/closed/dome) x superficie (grass/artificial/sin dato), distinta de 222 (techo/clima marginal) y 254 (superficie x origen). Techo y superficie casi colineales: grass bajo techo es bandeja seleccionada y open es celda chica; sin dato concentrado en 2026. Campo stadium verificado (45 estadios). Sin hang time.",
      "method":"Caída proxy=yardline_100-kick_distance; esperado de liga por origen de 5 yd; contraste artificial menos grass por techo, pools fuera vs bajo techo e interacción; detalle por estadio y origen; celdas <100 marcadas chicas."},
      "cells":cells,"by_roof":by_roof,"by_surface":by_surface,"pools":pools,
      "contrasts":contrasts,"interaction":interaction,
      "origin_cells":origin_cells,"stadiums":stadiums}
    dest=REPO/"docs/data/nfl_punt_landing_roof_surface.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("cols",len(columns),dict(roof_counts),dict(surface_counts),
          "stadia",len(stadium_counts),dict(counts),"n",len(punts))
    print(cells); print(by_roof); print(pools); print(contrasts); print(interaction)
    print(origin_cells); print(stadiums[:5]); print("->",dest)
if __name__=="__main__": main()
