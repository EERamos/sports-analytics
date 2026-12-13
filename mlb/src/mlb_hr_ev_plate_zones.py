#!/usr/bin/env python3
"""
Jonrón y exit velocity por zona del plato (plate_x/plate_z) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en juego).
Verificación: plate_x/plate_z SÍ están en la caché (124,551/124,611 filas;
corrección de la nota de wave 35, ya registrada en la pieza 143), con
sz_top/sz_bot, zone, stand, pitch_type, launch_speed/angle y
estimated_woba_using_speedangle. Framing proxy (pieza 27) usó corazón/borde;
esto es la rejilla completa: dónde el contacto se vuelve jonrón.
Método: BIP sin sac_bunt con plate_x/z y sz_top>sz_bot. z_norm =
(plate_z-sz_bot)/(sz_top-sz_bot). Rejilla 3x3 dentro de la zona editorial
(|plate_x|<=0.83 ft, 0<=z_norm<=1) más fuera por dirección (arriba/abajo/
adentro/afuera con x espejado por mano del bateador: x_bat = plate_x si
diestro, -plate_x si zurdo; negativo = adentro). HR%, EV media, hard-hit
95+, xwOBA al contacto y ángulo por celda; cortes por mano, familia de
lanzamiento y conteo (dos strikes vs resto) en corazón contra fuera.
Límites: BIP-condicional declarado (sin whiff/K/BB/tomados: HR por bola en
juego, NO por lanzamiento ni por swing; fuera de zona solo se ve el contacto
que el bateador decidió hacer). Una temporada 2026. Zona editorial, no la
oficial de cada umpire.
Uso: python3 mlb/src/mlb_hr_ev_plate_zones.py
Salida: docs/data/mlb_hr_ev_plate_zones.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
FAMILY={"FF":"Recta","SI":"Recta","FC":"Recta","SL":"Rompiente","CU":"Rompiente",
        "KC":"Rompiente","ST":"Rompiente","SV":"Rompiente","CH":"Cambio",
        "FS":"Cambio","FO":"Cambio","KN":"Otro","EP":"Otro","SC":"Otro"}
def fmean(vals):
    vals=list(vals); return sum(vals)/len(vals) if vals else 0.0
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "ev_mean":round(fmean(ev),1) if ev else None,
      "hard_hit_pct":round(fmean(v>=95 for v in ev),4) if ev else None,
      "xwoba":round(fmean(xw),3) if xw else None,
      "la_mean":round(fmean(r["la"] for r in sel if r["la"] is not None),1)
        if any(r["la"] is not None for r in sel) else None,
      "dist_mean":round(fmean(r["dist"] for r in sel if r["dist"] is not None),1)
        if any(r["dist"] is not None for r in sel) else None}
def cell(r):
    x,z=r["x_bat"],r["z_norm"]
    col="Adentro" if x<-0.28 else "Centro" if x<=0.28 else "Afuera"
    row="Arriba" if z>2/3 else "Medio" if z>=1/3 else "Abajo"
    return f"{row} · {col}"
def main():
    rows=[]; excluded=Counter(); total=0; plate_present=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                px,pz=num(r.get("plate_x")),num(r.get("plate_z"))
                if px is not None and pz is not None: plate_present+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                top,bot=num(r.get("sz_top")),num(r.get("sz_bot"))
                if px is None or pz is None or not top or not bot or top<=bot:
                    excluded["sin_plate_o_sz"]+=1; continue
                stand=r["stand"]
                rows.append({"date":r["game_date"],"stand":stand,
                  "x_bat":px if stand=="R" else -px,"plate_x":px,
                  "z_norm":(pz-bot)/(top-bot),
                  "family":FAMILY.get(r["pitch_type"],"Otro"),
                  "pitch_type":r["pitch_type"],
                  "two_strikes":1 if r["strikes"]=="2" else 0,
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in
                    ("single","double","triple","home_run") else 0,
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "dist":num(r["hit_distance_sc"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"]),
                  "batter":r["batter"],"batter_name":r["player_name"]})
    for r in rows:
        r["inside"]=1 if abs(r["plate_x"])<=0.83 and 0<=r["z_norm"]<=1 else 0
        r["cell"]=cell(r) if r["inside"] else None
    inside=[r for r in rows if r["inside"]]
    grid=[]
    for row in ("Arriba","Medio","Abajo"):
        for col in ("Adentro","Centro","Afuera"):
            sel=[r for r in inside if r["cell"]==f"{row} · {col}"]
            grid.append({"group":f"{row} · {col}",**agg(sel)})
    def outside_label(r):
        if r["z_norm"]>1: return "Fuera · arriba"
        if r["z_norm"]<0: return "Fuera · abajo"
        return "Fuera · adentro" if r["x_bat"]<-0.83 else "Fuera · afuera"
    by_zone=[{"group":"Dentro de la zona",**agg(inside)}]
    for label in ("Fuera · arriba","Fuera · abajo","Fuera · adentro",
                  "Fuera · afuera"):
        sel=[r for r in rows if not r["inside"] and outside_label(r)==label]
        if sel: by_zone.append({"group":label,**agg(sel)})
    heart=[r for r in inside if abs(r["x_bat"])<=0.28
           and 1/3<=r["z_norm"]<=2/3]
    edge=[r for r in inside if not (abs(r["x_bat"])<=0.28
           and 1/3<=r["z_norm"]<=2/3)]
    by_heart=[{"group":"Corazón (centro-medio)",**agg(heart)},
              {"group":"Resto de la zona",**agg(edge)},
              {"group":"Fuera de la zona",**agg([r for r in rows
                                                 if not r["inside"]])}]
    by_stand=[]
    for s,label in (("R","Diestro"),("L","Zurdo")):
        for zlabel,sel0 in (("dentro",inside),
                            ("fuera",[r for r in rows if not r["inside"]])):
            sel=[r for r in sel0 if r["stand"]==s]
            by_stand.append({"group":f"{label} · {zlabel}",**agg(sel)})
    by_family=[]
    for fam in ("Recta","Rompiente","Cambio"):
        for zlabel,sel0 in (("dentro",inside),
                            ("fuera",[r for r in rows if not r["inside"]])):
            sel=[r for r in sel0 if r["family"]==fam]
            if sel: by_family.append({"group":f"{fam} · {zlabel}",**agg(sel)})
    by_count=[]
    for c,label in ((0,"0-1 strikes"),(1,"2 strikes")):
        for zlabel,sel0 in (("dentro",inside),
                            ("fuera",[r for r in rows if not r["inside"]])):
            sel=[r for r in sel0 if r["two_strikes"]==c]
            by_count.append({"group":f"{label} · {zlabel}",**agg(sel)})
    # bateadores: HR% dentro contra fuera (mín. 150 dentro, 50 fuera)
    bmap=defaultdict(list)
    for r in rows: bmap[r["batter"]].append(r)
    batters=[]
    for b,sel in bmap.items():
        ins=[r for r in sel if r["inside"]]; outs=[r for r in sel if not r["inside"]]
        if len(ins)>=150 and len(outs)>=50:
            batters.append({"batter":b,"name":sel[0]["batter_name"],
              "n_in":len(ins),"n_out":len(outs),
              "hr_in":agg(ins)["hr_pct"],"hr_out":agg(outs)["hr_pct"],
              "ev_in":agg(ins)["ev_mean"],"ev_out":agg(outs)["ev_mean"]})
    batters.sort(key=lambda r:-r["hr_in"])
    dates=sorted(r["date"] for r in rows)
    out={"meta":{"source":"Baseball Savant / Statcast (MLB), caché BIP-only 2026",
      "rows_cache":total,"bip":len(rows),"plate_xz_present":plate_present,
      "excluded":dict(excluded),"date_min":dates[0],"date_max":dates[-1],
      "overall":agg(rows),"inside":agg(inside),
      "outside":agg([r for r in rows if not r["inside"]]),
      "limit_label":"Condicional a contacto (BIP-only, solo 2026): HR por bola en juego, no por lanzamiento ni por swing; sin whiff/K/BB/tomados, fuera de zona solo se ve el contacto elegido. plate_x/plate_z sí están en caché (124,551 filas; corrección wave 35/37). Zona editorial |x|<=0.83 ft y z_norm 0-1 con sz_top/sz_bot del bateador; x espejado por mano.",
      "method":"BIP sin sac_bunt con plate_x/z: rejilla 3x3 dentro de la zona (adentro/centro/afuera x arriba/medio/abajo), fuera por dirección, corazón contra resto, mano/familia/conteo y bateadores mín. 150 dentro/50 fuera."},
      "grid":grid,"by_zone":by_zone,"by_heart":by_heart,"by_stand":by_stand,
      "by_family":by_family,"by_count":by_count,"batters":batters[:25]}
    dest=REPO/"docs/data/mlb_hr_ev_plate_zones.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,len(rows),plate_present,dict(excluded),agg(rows))
    print(grid); print(by_zone); print(by_heart); print(by_stand)
    print(by_family); print(by_count); print(batters[:5]); print("->",dest)
if __name__=="__main__": main()
