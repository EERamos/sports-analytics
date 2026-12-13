#!/usr/bin/env python3
"""
EV/daño por velocidad del lanzamiento x ubicación (middle-middle) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en juego).
Verificación/pivote: velocidad y EV (pieza 75) y zonas del plato (147)
fueron marginales; plate_x/plate_z/release_speed existen en la caché BIP.
Esta cruza: ¿la velocidad protege el corazón del plato o el middle-middle
daña igual a 99 que a 92? Dentro de rectas para controlar composición.
Método: BIP sin sac_bunt con plate_x/z, sz_top>sz_bot y release_speed.
Ubicación: corazón middle-middle (|x_bat|<=0.28 ft, z_norm 1/3-2/3), resto
en zona (|x|<=0.83, 0<=z_norm<=1), fuera. Bandas de velocidad por familia:
recta 90-93/93-95/95-97/97+; rompiente y cambio <85/85-90/90+. EV, hard-hit,
HR%, xwOBA al contacto por celda velocidad x ubicación.
Límites: BIP-condicional declarado (sin whiff/tomados: a 99 en el corazón
solo se ve el contacto logrado); una temporada 2026; zona editorial.
Uso: python3 mlb/src/mlb_speed_location_damage.py
Salida: docs/data/mlb_speed_location.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
FAMILY={"FF":"Recta","SI":"Recta","FC":"Recta","SL":"Rompiente","CU":"Rompiente",
        "KC":"Rompiente","ST":"Rompiente","SV":"Rompiente","CH":"Cambio",
        "FS":"Cambio","FO":"Cambio"}
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":n,"ev_mean":round(fmean(ev),1) if ev else None,
      "hard_hit_pct":round(fmean(v>=95 for v in ev),4) if ev else None,
      "hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "xwoba":round(fmean(xw),3) if xw else None,
      "la_mean":round(fmean(r["la"] for r in sel if r["la"] is not None),1)
        if any(r["la"] is not None for r in sel) else None}
def speed_band(fam,v):
    if fam=="Recta":
        return "<90" if v<90 else "90–93" if v<93 else "93–95" if v<95 else "95–97" if v<97 else "97+"
    return "<85" if v<85 else "85–90" if v<90 else "90+"
def main():
    rows=[]; excluded=Counter(); total=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                px,pz=num(r.get("plate_x")),num(r.get("plate_z"))
                top,bot=num(r.get("sz_top")),num(r.get("sz_bot"))
                spd=num(r.get("release_speed"))
                fam=FAMILY.get(r["pitch_type"])
                if px is None or pz is None or not top or not bot or top<=bot or spd is None or fam is None:
                    excluded["sin_plate_speed_o_familia"]+=1; continue
                x_bat=px if r["stand"]=="R" else -px
                z=(pz-bot)/(top-bot)
                heart=abs(x_bat)<=0.28 and 1/3<=z<=2/3
                inzone=abs(px)<=0.83 and 0<=z<=1
                loc="Corazón middle-middle" if heart else "Zona (no corazón)" if inzone else "Fuera de zona"
                rows.append({"family":fam,"band":speed_band(fam,spd),"loc":loc,"speed":spd,
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0,
                  "ev":num(r["launch_speed"]),"la":num(r["launch_angle"]),
                  "xwoba":num(r["estimated_woba_using_speedangle"])})
    cells=[]
    for fam,bands in (("Recta",["<90","90–93","93–95","95–97","97+"]),
                      ("Rompiente",["<85","85–90","90+"]),("Cambio",["<85","85–90","90+"])):
        for band in bands:
            for loc in ("Corazón middle-middle","Zona (no corazón)","Fuera de zona"):
                sel=[r for r in rows if r["family"]==fam and r["band"]==band and r["loc"]==loc]
                if len(sel)>=50:
                    cells.append({"group":f"{fam} {band} · {loc}","family":fam,"band":band,"loc":loc,**agg(sel)})
    heart=[r for r in rows if r["loc"]=="Corazón middle-middle"]
    by_loc=[{"group":loc,**agg([r for r in rows if r["loc"]==loc])}
            for loc in ("Corazón middle-middle","Zona (no corazón)","Fuera de zona")]
    # bateadores: daño en corazón (150+ BIP en zona, 40+ corazón)
    batters=[]
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
        "rows_seen":total,"bip":len(rows),"excluded":dict(excluded),
        "heart":agg(heart),
        "limit_label":"BIP-condicional (sin whiff/tomados); zona editorial; solo 2026."},
      "by_loc":by_loc,"cells":cells}
    dest=REPO/"docs/data/mlb_speed_location.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False)); print(by_loc)
    for c in cells: print(c)
if __name__=="__main__": main()
