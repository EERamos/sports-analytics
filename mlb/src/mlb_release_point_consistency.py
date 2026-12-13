#!/usr/bin/env python3
"""
Consistencia del punto de suelta (tunneling no observable) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en juego).
Verificación de campos: release_pos_x/y/z presentes en 124,551/124,611
filas, release_extension 124,464, arm_angle 124,193, vx0/vy0/vz0 y
pfx_x/z en 124,551. PERO description=hit_into_play en las 124,611: la
caché trae solo el lanzamiento de contacto, sin la secuencia previa del
turno. El tunneling real (distancia entre trayectorias consecutivas al
punto de decisión) NO es observable y no se afirma. Pivote declarado:
consistencia del punto de suelta entre lanzamientos contactados.
Método: BIP sin sac_bunt con release_pos_x/z (player_name en la caché es
el bateador; nombres de pitcher desde pitch_arsenal_2026.csv por id). Por pitcher x tipo (100+
BIP): dispersión radial = sqrt(sd_x^2+sd_z^2) en pies, sd_x, sd_z,
centroide; cuartiles de dispersión contra daño al contacto (EV, HR%,
xwOBA). Por pitcher (300+ BIP): dispersión total y distancia entre
centroides recta principal (FF/SI) y rompiente principal (SL/CU/KC/ST)
con 50+ BIP cada uno: ¿suelta todo desde el mismo sitio?
Límites: BIP-condicional declarado y doble: la dispersión se mide solo
en lanzamientos contactados (los que engañan y se fallan no están);
una temporada 2026; dispersión mezcla intención (cambiar ángulos) y ruido.
Uso: python3 mlb/src/mlb_release_point_consistency.py
Salida: docs/data/mlb_release_consistency.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def damage(sel):
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":len(sel),"ev_mean":round(fmean(ev),1) if ev else None,
      "hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "xwoba":round(fmean(xw),3) if xw else None}
def dispersion(sel):
    xs=[r["rx"] for r in sel]; zs=[r["rz"] for r in sel]
    sd_x=statistics.pstdev(xs); sd_z=statistics.pstdev(zs)
    return {"sd_x_ft":round(sd_x,3),"sd_z_ft":round(sd_z,3),
      "radial_ft":round(math.hypot(sd_x,sd_z),3),
      "centroid_x":round(fmean(xs),2),"centroid_z":round(fmean(zs),2)}
def main():
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal,encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last,_,first=r["last_name, first_name"].partition(", ")
                names[r["player_id"]]=f"{first} {last}".strip()
    rows=[]; excluded=Counter(); total=0; release_present=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                if r["release_pos_x"] not in ("",None): release_present+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                rx,rz=num(r.get("release_pos_x")),num(r.get("release_pos_z"))
                if rx is None or rz is None or not r["pitch_type"]:
                    excluded["sin_release_o_tipo"]+=1; continue
                rows.append({"pitcher_id":r["pitcher"],"name":names.get(r["pitcher"],f'id {r["pitcher"]}'),
                  "type":r["pitch_type"],"rx":rx,"rz":rz,
                  "ext":num(r.get("release_extension")),
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0,
                  "ev":num(r["launch_speed"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"])})
    # pitcher x tipo, 100+ BIP
    cells_map=defaultdict(list)
    for r in rows: cells_map[(r["pitcher_id"],r["name"],r["type"])].append(r)
    cells=[]
    for (pid,name,typ),sel in cells_map.items():
        if len(sel)>=100:
            cells.append({"name":name,"type":typ,**dispersion(sel),**damage(sel)})
    cells.sort(key=lambda x:x["radial_ft"])
    # cuartiles de dispersión (celdas pitcher-tipo): daño agregado de sus BIP
    quartiles=[]
    if cells:
        cuts=[cells[int(q*len(cells))]["radial_ft"] for q in (0.25,0.5,0.75)]
        bounds=[(0,cuts[0],"Q1 más consistente"),(cuts[0],cuts[1],"Q2"),
                (cuts[1],cuts[2],"Q3"),(cuts[2],99,"Q4 menos consistente")]
        cell_sel={}
        for (pid,name,typ),sel in cells_map.items():
            if len(sel)>=100: cell_sel[(name,typ)]=sel
        for lo,hi,label in bounds:
            sel=[]
            for c in cells:
                if lo<=c["radial_ft"]<hi or (label.startswith("Q4") and c["radial_ft"]>=lo):
                    sel+=cell_sel[(c["name"],c["type"])]
            quartiles.append({"group":label,"radial_range_ft":[lo,None if hi==99 else hi],
                              **damage(sel)})
    # pitcher total + distancia de centroides recta vs rompiente
    by_pitcher=defaultdict(list)
    for r in rows: by_pitcher[(r["pitcher_id"],r["name"])].append(r)
    pitchers=[]
    for (pid,name),sel in by_pitcher.items():
        if len(sel)<300: continue
        fast=[r for r in sel if r["type"] in ("FF","SI")]
        brk=[r for r in sel if r["type"] in ("SL","CU","KC","ST","SV")]
        entry={"name":name,**dispersion(sel),**damage(sel),
          "ext_mean":round(fmean(r["ext"] for r in sel if r["ext"] is not None),2)}
        if len(fast)>=50 and len(brk)>=50:
            entry["centroid_gap_ft"]=round(math.hypot(
                fmean(r["rx"] for r in fast)-fmean(r["rx"] for r in brk),
                fmean(r["rz"] for r in fast)-fmean(r["rz"] for r in brk)),3)
            entry["n_fast"]=len(fast); entry["n_breaking"]=len(brk)
        pitchers.append(entry)
    pitchers.sort(key=lambda x:x["radial_ft"])
    gaps=[p for p in pitchers if "centroid_gap_ft" in p]
    gap_quartiles=[]
    if gaps:
        gs=sorted(gaps,key=lambda x:x["centroid_gap_ft"])
        half=len(gs)//2
        for label,part in (("Centroides cercanos (mitad baja)",gs[:half]),
                           ("Centroides lejanos (mitad alta)",gs[half:])):
            sel=[]
            names={p["name"] for p in part}
            for (pid,name),s in by_pitcher.items():
                if name in names and len(s)>=300: sel+=s
            gap_quartiles.append({"group":label,"pitchers":len(part),
              "median_gap_ft":round(statistics.median(p["centroid_gap_ft"] for p in part),3),
              **damage(sel)})
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
        "rows_seen":total,"release_pos_present":release_present,"bip":len(rows),
        "excluded":dict(excluded),"pitcher_type_cells_100plus":len(cells),
        "pitchers_300plus":len(pitchers),
        "tunneling_fields":"release_pos_x/y/z, extension, arm_angle, vx0/vy0/vz0, pfx presentes; pero description=hit_into_play en 124,611/124,611: sin secuencia previa, tunneling NO observable",
        "limit_label":"BIP-condicional doble: dispersión solo en lanzamientos contactados; tunneling real no observable sin secuencia; solo 2026."},
      "dispersion_quartiles":quartiles,"centroid_gap_groups":gap_quartiles,
      "cells_most_consistent":cells[:15],"cells_least_consistent":cells[-15:],
      "pitchers":pitchers}
    dest=REPO/"docs/data/mlb_release_consistency.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    print("quartiles",quartiles); print("gap groups",gap_quartiles)
    print("cells consistent",cells[:5]); print("cells inconsistent",cells[-5:])
    print("pitchers consistent",pitchers[:5]); print("pitchers inconsistent",pitchers[-5:])
if __name__=="__main__": main()
