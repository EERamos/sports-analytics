#!/usr/bin/env python3
"""
Extensión y ángulo del brazo contra daño al contacto — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en juego).
Verificación/pivote: punto de suelta (155) midió DISPERSIÓN del release
y declaró tunneling no observable; velocidad x ubicación (151) y ángulo
de lanzamiento (135) no usaron release_extension ni arm_angle como
nivel. Aquí: ¿soltar más cerca (extensión) o desde otro ángulo daña
menos CUANDO hay contacto? Condicional a BIP, declarado: los swings
fallados (donde la extensión debería brillar) no están en la caché.
Método: BIP sin sac_bunt con release_extension y arm_angle. Bandas de
extensión (pies) y de ángulo del brazo (grados, 0=sidearm aprox.,
90=overhand aprox. según Statcast), cruce extensión x tipo (recta
FF/SI contra rompiente SL/CU/KC/ST contra cambio CH/FS), ángulo x
tipo; daño: EV, HR%, hit%, xwOBA. Pitchers 300+ BIP: extensión y
ángulo medios contra xwOBA (nombres desde pitch_arsenal_2026.csv;
player_name en la caché es el bateador).
Límites: BIP-condicional (sin whiff ni called strike); extensión
correlaciona con altura/velocidad del pitcher (selección); una
temporada 2026; ángulo es estimación Statcast en el release.
Uso: python3 mlb/src/mlb_extension_arm_angle_damage.py
Salida: docs/data/mlb_extension_arm_angle.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json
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
      "xwoba":round(fmean(xw),3) if xw else None,
      "mean_ext_ft":round(fmean(r["ext"] for r in sel),2),
      "mean_arm_deg":round(fmean(r["arm"] for r in sel),1),
      "mean_velo":round(fmean(r["velo"] for r in sel if r["velo"]),1)}
def ext_band(e):
    return "Extensión <5.5 ft" if e<5.5 else "5.5–6.0 ft" if e<6.0 else "6.0–6.5 ft" if e<6.5 else "6.5+ ft"
def arm_band(a):
    return "Ángulo <20° (bajo)" if a<20 else "20–35°" if a<35 else "35–50°" if a<50 else "50°+ (alto)"
EB=["Extensión <5.5 ft","5.5–6.0 ft","6.0–6.5 ft","6.5+ ft"]
AB=["Ángulo <20° (bajo)","20–35°","35–50°","50°+ (alto)"]
FAMILY={"FF":"Recta","SI":"Recta","SL":"Rompiente","CU":"Rompiente","KC":"Rompiente",
        "ST":"Rompiente","CH":"Cambio","FS":"Cambio"}
def main():
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal,encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last,_,first=r["last_name, first_name"].partition(", ")
                names[r["player_id"]]=f"{first} {last}".strip()
    rows=[]; excluded=Counter(); total=0; ext_present=0; arm_present=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                ext,arm=num(r.get("release_extension")),num(r.get("arm_angle"))
                ext_present+= ext is not None; arm_present+= arm is not None
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if ext is None or arm is None or not r["pitch_type"]:
                    excluded["sin_extension_angulo_o_tipo"]+=1; continue
                rows.append({"pitcher_id":r["pitcher"],
                  "name":names.get(r["pitcher"],f'id {r["pitcher"]}'),
                  "type":r["pitch_type"],"family":FAMILY.get(r["pitch_type"],"Otro"),
                  "ext":ext,"arm":arm,"eband":ext_band(ext),"aband":arm_band(arm),
                  "velo":num(r.get("release_speed")),
                  "ev":num(r.get("launch_speed")),
                  "xwoba":num(r.get("estimated_woba_using_speedangle")),
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0})
    def groups(sel,key,order,min_n=1):
        mp=defaultdict(list)
        for r in sel: mp[r[key]].append(r)
        return [{"group":k,**damage(mp[k])} for k in order if len(mp.get(k,[]))>=min_n]
    def cross(key,bands):
        out=[]
        for fam in ("Recta","Rompiente","Cambio"):
            for b in bands:
                sel=[r for r in rows if r["family"]==fam and r[key]==b]
                if len(sel)>=300:
                    out.append({"group":f"{fam} · {b}","family":fam,"band":b,**damage(sel)})
        return out
    pitchers=[]; pp=defaultdict(list)
    for r in rows: pp[r["pitcher_id"]].append(r)
    for pid,sel in pp.items():
        if len(sel)>=300:
            pitchers.append({"name":sel[0]["name"],**damage(sel)})
    pitchers.sort(key=lambda x:-x["mean_ext_ft"])
    out={"meta":{"source":"Statcast BIP-only 2026 (condicional a contacto, declarado)",
        "total_rows":total,"bip_used":len(rows),"excluded":dict(excluded),
        "extension_present":ext_present,"arm_angle_present":arm_present,
        "overall":damage(rows),
        "limit_label":"Nivel de extensión/ángulo (155 fue dispersión); BIP-condicional: sin whiffs donde la extensión debería pagar; selección altura/velocidad; solo 2026."},
      "by_extension":groups(rows,"eband",EB),
      "by_arm_angle":groups(rows,"aband",AB),
      "extension_x_family":cross("eband",EB),
      "arm_x_family":cross("aband",AB),
      "pitchers":pitchers}
    dest=REPO/"docs/data/mlb_extension_arm_angle.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps(out["meta"],ensure_ascii=False))
    for k in ("by_extension","by_arm_angle","extension_x_family","arm_x_family"):
        print(k,out[k])
    print("pitchers ext top",pitchers[:5]); print("pitchers ext bottom",pitchers[-5:])
if __name__=="__main__": main()
