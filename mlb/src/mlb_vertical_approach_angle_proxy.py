#!/usr/bin/env python3
"""
Ángulo de aproximación vertical (VAA) proxy y daño — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (124,611 filas;
vx0/vy0/vz0 y ax/ay/az presentes en 124,551, verificado).
Verificación/pivote: movimiento pfx (167) fue desplazamiento, spin
(163) giro, extensión/ángulo del brazo (159) geometría de suelta;
ninguna usó vx0/vy0/vz0. VAA proxy: vx0/vy0/vz0 son la velocidad en
y=50 ft (convención Statcast); con aceleración constante ax/ay/az se
resuelve el tiempo hasta el frente del plato (y=17/12 ft) y
VAA = atan2(vz_plato, |vy_plato|) en grados (negativo = cayendo;
menos negativo = más plano). Es proxy declarado: aceleración constante
y sin reconstruir z0. Pregunta BIP-condicional: al contacto, ¿el
lanzamiento más plano (para su tipo) daña más? Sin whiffs, el canal
principal del VAA no se ve.
Método: BIP sin sac_bunt con vx0/vy0/vz0/ax/ay/az y pitch_type.
Cuartiles de VAA DENTRO de cada tipo (Q4 = más plano), familias en
cuartil relativo, FF por altura plate_z x VAA, pitchers 300+ BIP.
Límites: BIP-condicional (sin whiff ni called strike); VAA correlaciona
con altura y velocidad (medias en cada fila); una temporada 2026.
Uso: python3 mlb/src/mlb_vertical_approach_angle_proxy.py
Salida: docs/data/mlb_vaa_proxy.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
FAMILY={"FF":"Recta","SI":"Recta","FC":"Recta","SL":"Rompiente","CU":"Rompiente",
        "KC":"Rompiente","ST":"Rompiente","SV":"Rompiente","CH":"Cambio","FS":"Cambio"}
TYPES=["FF","SI","FC","SL","ST","CU","CH","FS"]
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def vaa_deg(vy0,vz0,ay,az):
    # y(t)=50+vy0*t+0.5*ay*t^2 = 17/12 (frente del plato)
    a,b,c=0.5*ay,vy0,50-17/12
    disc=b*b-4*a*c
    if disc<0 or a==0: return None
    t=(-b-math.sqrt(disc))/(2*a)
    if t<=0: return None
    return math.degrees(math.atan2(vz0+az*t,abs(vy0+ay*t)))
def damage(sel):
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":len(sel),
      "vaa_mean":round(fmean(r["vaa"] for r in sel),2),
      "velo_mean":round(fmean(r["velo"] for r in sel if r["velo"]),1),
      "plate_z_mean":round(fmean(r["plate_z"] for r in sel if r["plate_z"] is not None),2),
      "ev_mean":round(fmean(ev),1) if ev else None,
      "hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "xwoba":round(fmean(xw),3) if xw else None}
def main():
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal,encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last,_,first=r["last_name, first_name"].partition(", ")
                names[r["player_id"]]=f"{first} {last}".strip()
    rows=[]; excluded=Counter(); total=0; fields_present=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                vx,vy,vz=(num(r.get(k)) for k in ("vx0","vy0","vz0"))
                ax,ay,az=(num(r.get(k)) for k in ("ax","ay","az"))
                fields_present+= None not in (vx,vy,vz,ax,ay,az)
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if None in (vx,vy,vz,ax,ay,az) or not r["pitch_type"]:
                    excluded["sin_vx_vy_vz_o_tipo"]+=1; continue
                vaa=vaa_deg(vy,vz,ay,az)
                if vaa is None: excluded["vaa_no_resuelto"]+=1; continue
                rows.append({"pitcher_id":r["pitcher"],
                  "name":names.get(r["pitcher"],f'id {r["pitcher"]}'),
                  "type":r["pitch_type"],"family":FAMILY.get(r["pitch_type"],"Otro"),
                  "vaa":vaa,"velo":num(r.get("release_speed")),
                  "plate_z":num(r.get("plate_z")),
                  "ev":num(r.get("launch_speed")),
                  "xwoba":num(r.get("estimated_woba_using_speedangle")),
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0})
    by_type=[]; type_means=[]
    for t in TYPES:
        sel=sorted([r for r in rows if r["type"]==t],key=lambda r:r["vaa"])
        if len(sel)<3000: continue
        type_means.append({"group":t,"type":t,**damage(sel)})
        for i,r in enumerate(sel):
            r["quartile"]=min(3,int(4*i/len(sel)))
        for q in range(4):
            part=[r for r in sel if r["quartile"]==q]
            by_type.append({"group":f"{t} · Q{q+1} VAA","type":t,"quartile":q+1,
              "vaa_lo":round(part[0]["vaa"],2),"vaa_hi":round(part[-1]["vaa"],2),
              **damage(part)})
    fam=[]
    for family in ("Recta","Rompiente","Cambio"):
        for q in range(4):
            sel=[r for r in rows if r["family"]==family and r.get("quartile")==q]
            if len(sel)>=1000:
                fam.append({"group":f"{family} · Q{q+1} (relativo al tipo)",
                  "family":family,"quartile":q+1,**damage(sel)})
    ff=[r for r in rows if r["type"]=="FF" and r["plate_z"] is not None]
    ff_height=[]
    for label,lo,hi in (("FF baja (plate_z <2.2)",0,2.2),
                        ("FF media (2.2–3.0)",2.2,3.0),
                        ("FF alta (3.0+)",3.0,99)):
        base=sorted([r for r in ff if lo<=r["plate_z"]<hi],key=lambda r:r["vaa"])
        half=len(base)//2
        for sub,part in (("más empinada",base[:half]),("más plana",base[half:])):
            if part: ff_height.append({"group":f"{label} · {sub}",**damage(part)})
    pg=defaultdict(list)
    for r in rows: pg[r["pitcher_id"]].append(r)
    pitchers=[]
    for pid,sel in pg.items():
        ffs=[r for r in sel if r["type"]=="FF"]
        if len(sel)<300 or len(ffs)<100: continue
        pitchers.append({"name":sel[0]["name"],"bip":len(sel),
          "ff_vaa":round(fmean(r["vaa"] for r in ffs),2),
          "ff_velo":round(fmean(r["velo"] for r in ffs if r["velo"]),1),
          **{k:damage(sel)[k] for k in ("xwoba","hr_pct","hit_pct")}})
    pitchers.sort(key=lambda r:-r["ff_vaa"])
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "rows_total":total,"vx_vy_vz_present":fields_present,"bip_used":len(rows),
      "excluded":dict(excluded),
      "limit_label":"BIP-condicional: solo bolas en juego 2026, sin whiffs ni called strikes (el canal principal del VAA no se ve). VAA proxy: vx0/vy0/vz0 en y=50 ft, aceleración constante ax/ay/az hasta el frente del plato (y=17/12 ft), atan2(vz,|vy|) en grados; Q4 = más plano dentro del tipo. VAA correlaciona con altura y velocidad: medias en cada fila.",
      "method":"Cuartiles de VAA dentro de FF/SI/FC/SL/ST/CU/CH/FS; familias en cuartil relativo; FF altura x VAA; pitchers 300+ BIP."},
      "type_means":type_means,"by_type_quartile":by_type,
      "by_family_quartile":fam,"ff_height_x_vaa":ff_height,
      "pitchers_flattest_ff":pitchers[:15],
      "pitchers_steepest_ff":pitchers[-15:][::-1]}
    dest=REPO/"docs/data/mlb_vaa_proxy.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"fields",fields_present,"used",len(rows),dict(excluded))
    print(type_means)
    for r in by_type: print(r)
    print(fam); print(ff_height); print(pitchers[:3],pitchers[-3:])
    print("->",dest)
if __name__=="__main__": main()
