#!/usr/bin/env python3
"""
Tempo entre pitcheos: verificación de campos, no disponible; pivote a
profundidad del turno (pitch_number) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (124,611 filas, 119 cols).
Verificación: sin timestamp por pitcheo (tfs_deprecated/tfs_zulu_deprecated/
sv_id vacíos en las 124,611 filas; solo game_date): el tiempo entre pitcheos
NO es observable y no se fabrica. Además BIP-only: la secuencia completa del
turno no está (solo el pitcheo de contacto).
Pivote: pitch_number del BIP (1º, 2º, ... 7+ del turno) y daño al contacto.
Distinto de spray-conteo (139: bolas-strikes) y primera entrada (103: solo
1er lanzamiento x entrada). pitch_number presente en 124,611/124,611.
Límites: BIP-condicional (turnos largos que terminan en K/BB no aparecen:
supervivencia declarada); una temporada 2026.
Uso: python3 mlb/src/mlb_pitch_tempo_unavailable_pa_depth.py
Salida: docs/data/mlb_pa_depth.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
FAMILY={"FF":"Recta","SI":"Recta","FC":"Recta","SL":"Rompiente","CU":"Rompiente",
        "KC":"Rompiente","ST":"Rompiente","SV":"Rompiente","CH":"Cambio","FS":"Cambio"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def damage(sel):
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":len(sel),
      "pitch_number_mean":round(fmean(r["pn"] for r in sel),2),
      "ev_mean":round(fmean(ev),1) if ev else None,
      "barrel_pct":round(fmean(r["barrel"] for r in sel),4),
      "hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "xwoba":round(fmean(xw),3) if xw else None,
      "velo_mean":round(fmean(r["velo"] for r in sel if r["velo"]),1)}
def main():
    names={}
    arsenal=CACHE/"pitch_arsenal_2026.csv"
    if arsenal.exists():
        with open(arsenal,encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last,_,first=r["last_name, first_name"].partition(", ")
                names[r["player_id"]]=f"{first} {last}".strip()
    rows=[]; excluded=Counter(); total=0; columns=None
    field_present=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                for k in ("tfs_deprecated","tfs_zulu_deprecated","sv_id",
                          "pitch_number","at_bat_number","game_date"):
                    if r.get(k): field_present[k]+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                pn=num(r.get("pitch_number"))
                if pn is None or pn<1: excluded["sin_pitch_number"]+=1; continue
                rows.append({"pitcher_id":r["pitcher"],
                  "name":names.get(r["pitcher"],f'id {r["pitcher"]}'),
                  "pn":int(pn),"family":FAMILY.get(r["pitch_type"],"Otro"),
                  "type":r["pitch_type"],"stand":r.get("stand"),
                  "ev":num(r.get("launch_speed")),
                  "xwoba":num(r.get("estimated_woba_using_speedangle")),
                  "velo":num(r.get("release_speed")),
                  "barrel":1 if r.get("launch_speed_angle")=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0})
    tempo_like=[c for c in columns if any(k in c.lower() for k in
                ("tempo","timestamp","_time","seconds","interval"))]
    def bands(specs,src=rows):
        out=[]
        for label,pred in specs:
            sel=[r for r in src if pred(r)]
            if sel: out.append({"group":label,**damage(sel)})
        return out
    by_depth=bands([(f"Pitcheo {i} del turno",lambda r,i=i:r["pn"]==i) for i in range(1,7)]
                   +[("Pitcheo 7+ del turno",lambda r:r["pn"]>=7)])
    by_family_depth=[]
    for fam in ("Recta","Rompiente","Cambio"):
        for label,pred in (("1º",lambda r:r["pn"]==1),("2º–3º",lambda r:2<=r["pn"]<=3),
                           ("4º–6º",lambda r:4<=r["pn"]<=6),("7+",lambda r:r["pn"]>=7)):
            sel=[r for r in rows if r["family"]==fam and pred(r)]
            if sel: by_family_depth.append({"group":f"{fam} · pitcheo {label}",
                                            "family":fam,**damage(sel)})
    by_stand_depth=[]
    for stand,label in (("R","Bateador diestro"),("L","Bateador zurdo")):
        for lab,pred in (("1º",lambda r:r["pn"]==1),("4º+",lambda r:r["pn"]>=4)):
            sel=[r for r in rows if r["stand"]==stand and pred(r)]
            if sel: by_stand_depth.append({"group":f"{label} · pitcheo {lab}",**damage(sel)})
    pg=defaultdict(list)
    for r in rows: pg[r["name"]].append(r)
    pitchers=[]
    for name,sel in pg.items():
        if len(sel)<400: continue
        first=[r for r in sel if r["pn"]==1]; deep=[r for r in sel if r["pn"]>=4]
        if len(first)<80 or len(deep)<80: continue
        pitchers.append({"name":name,"n":len(sel),
          "share_first_pct":round(len(first)/len(sel),4),
          "xwoba_first":damage(first)["xwoba"],"xwoba_deep":damage(deep)["xwoba"],
          "xwoba_gap":round(damage(deep)["xwoba"]-damage(first)["xwoba"],3),
          "pn_mean":round(fmean(r["pn"] for r in sel),2)})
    pitchers.sort(key=lambda r:-r["xwoba_gap"])
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":len(rows),"columns":len(columns),
      "tempo_like_columns":tempo_like,"field_present":dict(field_present),
      "excluded":dict(excluded),
      "limit_label":"Tempo NO disponible: sin timestamp por pitcheo (tfs_deprecated/tfs_zulu_deprecated/sv_id vacíos en 124,611/124,611; solo game_date) y BIP-only sin secuencia completa. Pivote declarado: profundidad del turno (pitch_number del BIP). BIP-condicional: turnos que terminan en K/BB no aparecen. Una temporada 2026.",
      "method":"Daño al contacto por pitch_number (1-6, 7+), familia x profundidad, mano x profundidad, pitchers 400+ BIP."},
      "by_depth":by_depth,"by_family_depth":by_family_depth,
      "by_stand_depth":by_stand_depth,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pa_depth.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",len(rows),"cols",len(columns),tempo_like,dict(field_present),excluded)
    for k in ("by_depth","by_family_depth","by_stand_depth","pitchers"):
        print(k,out[k][:12])
    print("->",dest)
if __name__=="__main__": main()
