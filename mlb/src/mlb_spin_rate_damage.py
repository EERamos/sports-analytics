#!/usr/bin/env python3
"""
Spin rate y daño al contacto por tipo de lanzamiento — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (solo bolas en
juego; 124,611 filas, release_spin_rate presente en 124,356).
Verificación/pivote: velocidad (75/151), extensión/ángulo (159) y punto
de suelta (155) no usaron spin. Arsenal (9) midió whiff por tipo, pero
esa caché no es esta: aquí NO hay swings fallados, así que el canal
principal del spin (whiff) es inobservable y se declara. Pregunta
honesta: cuando hay contacto, ¿el spin alto dentro del mismo tipo de
lanzamiento ablanda el daño?
Método: BIP sin sac_bunt con release_spin_rate y pitch_type. Cuartiles
de spin DENTRO de cada tipo (FF/SI/SL/ST/CU/CH/FC/FS, 3,000+ BIP):
xwOBA, EV, HR%, hit% y velocidad media (confusor declarado: spin y
velocidad viajan juntos). Familias recta/rompiente/cambio en cuartil
relativo. Pitchers 300+ BIP: spin medio de recta contra xwOBA.
Límites: BIP-condicional (sin whiff ni called strike); spin_axis no es
eficiencia de spin (sin dirección de movimiento completo no se calcula
spin útil); una temporada 2026; selección de conteo/ubicación.
Uso: python3 mlb/src/mlb_spin_rate_damage.py
Salida: docs/data/mlb_spin_damage.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, statistics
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
def damage(sel):
    ev=[r["ev"] for r in sel if r["ev"] is not None]
    xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
    return {"n":len(sel),
      "spin_mean":round(fmean(r["spin"] for r in sel)),
      "velo_mean":round(fmean(r["velo"] for r in sel if r["velo"]),1),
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
    rows=[]; excluded=Counter(); total=0; spin_present=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                total+=1
                spin=num(r.get("release_spin_rate"))
                spin_present+= spin is not None
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if spin is None or not r["pitch_type"]:
                    excluded["sin_spin_o_tipo"]+=1; continue
                rows.append({"pitcher_id":r["pitcher"],
                  "name":names.get(r["pitcher"],f'id {r["pitcher"]}'),
                  "type":r["pitch_type"],"family":FAMILY.get(r["pitch_type"],"Otro"),
                  "spin":spin,"velo":num(r.get("release_speed")),
                  "ev":num(r.get("launch_speed")),
                  "xwoba":num(r.get("estimated_woba_using_speedangle")),
                  "hr":1 if r["events"]=="home_run" else 0,
                  "hit":1 if r["events"] in ("single","double","triple","home_run") else 0})
    # cuartiles dentro de tipo
    by_type=[]
    for t in TYPES:
        sel=sorted([r for r in rows if r["type"]==t],key=lambda r:r["spin"])
        if len(sel)<3000: continue
        qs=statistics.quantiles([r["spin"] for r in sel],n=4)
        for i,r in enumerate(sel):
            r["quartile"]=min(3,int(4*i/len(sel)))
        for q in range(4):
            part=[r for r in sel if r["quartile"]==q]
            by_type.append({"group":f"{t} · Q{q+1} spin","type":t,"quartile":q+1,
              "spin_lo":round(part[0]["spin"]),"spin_hi":round(part[-1]["spin"]),
              **damage(part)})
    fam=[]
    for family in ("Recta","Rompiente","Cambio"):
        for q in range(4):
            sel=[r for r in rows if r["family"]==family and r.get("quartile")==q]
            if len(sel)>=1000:
                fam.append({"group":f"{family} · Q{q+1} (relativo al tipo)",
                  "family":family,"quartile":q+1,**damage(sel)})
    # pitchers: spin de recta vs xwOBA total
    pg=defaultdict(list)
    for r in rows: pg[r["pitcher_id"]].append(r)
    pitchers=[]
    for pid,sel in pg.items():
        ff=[r for r in sel if r["type"] in ("FF","SI")]
        if len(sel)<300 or len(ff)<100: continue
        pitchers.append({"name":sel[0]["name"],"bip":len(sel),
          "ff_spin":round(fmean(r["spin"] for r in ff)),
          "ff_velo":round(fmean(r["velo"] for r in ff if r["velo"]),1),
          **{k:damage(sel)[k] for k in ("xwoba","hr_pct","hit_pct")}})
    pitchers.sort(key=lambda r:-r["ff_spin"])
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "rows_total":total,"spin_present":spin_present,"bip_used":len(rows),
      "excluded":dict(excluded),
      "limit_label":"BIP-condicional: solo bolas en juego 2026, sin whiffs ni called strikes (el canal principal del spin no se ve). Cuartiles dentro de cada tipo; spin y velocidad viajan juntos (velocidad media en cada fila). spin_axis no equivale a eficiencia de spin.",
      "method":"Cuartiles de release_spin_rate dentro de FF/SI/FC/SL/ST/CU/CH/FS; familias en cuartil relativo; pitchers 300+ BIP."},
      "by_type_quartile":by_type,"by_family_quartile":fam,
      "pitchers_top_spin":pitchers[:15],"pitchers_low_spin":pitchers[-15:][::-1]}
    dest=REPO/"docs/data/mlb_spin_damage.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"spin",spin_present,"used",len(rows))
    for r in by_type: print(r)
    print(fam); print(pitchers[:3],pitchers[-3:]); print("->",dest)
if __name__=="__main__": main()
