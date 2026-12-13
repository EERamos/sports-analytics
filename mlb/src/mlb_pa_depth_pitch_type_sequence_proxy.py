#!/usr/bin/env python3
"""
Profundidad del turno por tipo de lanzamiento (secuencia: proxy) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (124,611 filas, 119 cols).
Verificación/pivote: BIP-only = solo el pitcheo de CONTACTO; la secuencia
del turno (pitcheo anterior, tunneling) NO está y no se fabrica. Proxy
declarado: pitch_type del BIP x pitch_number. Distinto de la 179 (familia
recta/rompiente/cambio x profundidad): aquí tipo individual (FF/SI/FC,
SL/ST/CU, CH...) y el CAMBIO DE MEZCLA del contacto con la profundidad
(cuota de cada tipo al 1º vs 4º–6º vs 7+), que es selección del turno
que sobrevive hasta contacto, no secuencia observada.
Límites: BIP-condicional (K/BB no aparecen: supervivencia); una temporada.
Uso: python3 mlb/src/mlb_pa_depth_pitch_type_sequence_proxy.py
Salida: docs/data/mlb_pa_depth_pitch_type.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
LABELS={"FF":"Recta 4 costuras (FF)","SI":"Sinker (SI)","FC":"Cutter (FC)",
        "SL":"Slider (SL)","ST":"Sweeper (ST)","CU":"Curva (CU)","KC":"Knuckle-curve (KC)",
        "CH":"Cambio (CH)","FS":"Splitter (FS)","SV":"Slurve (SV)"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def fmean(v):
    v=list(v); return sum(v)/len(v) if v else 0.0
def damage(sel,depth_total=None):
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":len(sel),
      "share_of_depth":round(len(sel)/depth_total,4) if depth_total else None,
      "ev_mean":round(fmean(ev),1) if ev else None,
      "barrel_pct":round(fmean(r["barrel"] for r in sel),4),
      "hr_pct":round(fmean(r["hr"] for r in sel),4),
      "hit_pct":round(fmean(r["hit"] for r in sel),4),
      "xwoba":round(fmean(xw),3) if xw else None,
      "velo_mean":round(fmean(r["velo"] for r in sel if r["velo"]),1)}
DEPTHS=[("1º",lambda r:r["pn"]==1),("2º–3º",lambda r:2<=r["pn"]<=3),
        ("4º–6º",lambda r:4<=r["pn"]<=6),("7+",lambda r:r["pn"]>=7)]
def main():
    rows=[]; excluded=Counter(); total=0; columns=None; type_counts=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                pn=num(r.get("pitch_number"))
                if pn is None or pn<1: excluded["sin_pitch_number"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_pitch_type"]+=1; continue
                type_counts[r["pitch_type"]]+=1
                rows.append({"pn":int(pn),"type":r["pitch_type"],
                  "ev":num(r.get("launch_speed")),
                  "xwoba":num(r.get("estimated_woba_using_speedangle")),
                  "velo":num(r.get("release_speed")),
                  "barrel":1 if r.get("launch_speed_angle")=="6" else 0,
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0})
    types=[t for t,c in type_counts.most_common() if c>=1000]
    by_type_depth=[]; mix=[]
    for t in types:
        for label,pred in DEPTHS:
            depth_total=sum(1 for r in rows if pred(r))
            sel=[r for r in rows if r["type"]==t and pred(r)]
            if sel: by_type_depth.append({"group":f"{LABELS.get(t,t)} · pitcheo {label}",
                "type":t,"depth":label,**damage(sel,depth_total)})
    for t in types:
        sel=[r for r in rows if r["type"]==t]
        first=[r for r in sel if r["pn"]==1]; deep=[r for r in sel if r["pn"]>=4]
        d_first=sum(1 for r in rows if r["pn"]==1); d_deep=sum(1 for r in rows if r["pn"]>=4)
        mix.append({"type":t,"label":LABELS.get(t,t),"n":len(sel),
          "share_first":round(len(first)/d_first,4),"share_deep":round(len(deep)/d_deep,4),
          "share_gap_pp":round(100*(len(deep)/d_deep-len(first)/d_first),2),
          "xwoba_first":damage(first)["xwoba"],"xwoba_deep":damage(deep)["xwoba"],
          "xwoba_gap":round(damage(deep)["xwoba"]-damage(first)["xwoba"],3),
          "velo_mean":damage(sel)["velo_mean"]})
    mix.sort(key=lambda r:-r["share_gap_pp"])
    by_depth=[]
    for label,pred in DEPTHS:
        sel=[r for r in rows if pred(r)]
        by_depth.append({"group":f"Pitcheo {label} (todos)",**damage(sel,len(sel))})
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":len(rows),"columns":len(columns),
      "type_counts":dict(type_counts),"excluded":dict(excluded),
      "limit_label":"Secuencia NO observable: BIP-only, solo el pitcheo de contacto (sin pitcheo anterior ni tunneling). Proxy declarado: pitch_type del BIP x pitch_number y cambio de mezcla con la profundidad (selección del turno que llega a contacto). BIP-condicional: K/BB no aparecen. Una temporada 2026.",
      "method":"Tipo individual (1,000+ BIP) x profundidad 1º/2º–3º/4º–6º/7+: cuota de la mezcla, xwOBA/EV/barrel/HR al contacto."},
      "by_depth":by_depth,"by_type_depth":by_type_depth,"mix":mix}
    dest=REPO/"docs/data/mlb_pa_depth_pitch_type.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",len(rows),"cols",len(columns),dict(type_counts),excluded)
    print(by_depth); print(mix); print(by_type_depth[:12])
    print("->",dest)
if __name__=="__main__": main()
