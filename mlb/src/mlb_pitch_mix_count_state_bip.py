#!/usr/bin/env python3
"""
Mezcla de lanzamientos por estado exacto del conteo, al contacto — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 (124,611 filas, 119 cols).
Verificación/pivote: tipo x conteo agrupado ya midió DAÑO (xwOBA) por grupo de
conteo, y profundidad x tipo (183) el cambio de mezcla con pitch_number. Aquí
la COMPOSICIÓN por los 12 estados exactos balls-strikes del BIP: cuota de cada
tipo/familia dentro del estado, entropía de Shannon de la mezcla y tipos
efectivos 2^H, y brechas contra 0-0. Es mezcla del CONTACTO, no de los
pitcheos lanzados: BIP-only, sin whiffs/K/BB (selección declarada).
Límites: BIP-condicional; el conteo del BIP ya sobrevivió pitcheos previos;
una temporada; xwOBA de Savant solo como contexto.
Uso: python3 mlb/src/mlb_pitch_mix_count_state_bip.py
Salida: docs/data/mlb_pitch_mix_count.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
LABELS={"FF":"Recta 4 costuras (FF)","SI":"Sinker (SI)","FC":"Cutter (FC)",
        "SL":"Slider (SL)","ST":"Sweeper (ST)","CU":"Curva (CU)","KC":"Knuckle-curve (KC)",
        "CH":"Cambio (CH)","FS":"Splitter (FS)","SV":"Slurve (SV)"}
FAMILY={"FF":"Rectas","SI":"Rectas","FC":"Rectas","SL":"Rompientes","ST":"Rompientes",
        "CU":"Rompientes","KC":"Rompientes","SV":"Rompientes","CH":"Cambios","FS":"Cambios"}
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def main():
    rows=[]; excluded=Counter(); total=0; columns=None; type_counts=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                b,s=num(r.get("balls")),num(r.get("strikes"))
                if b is None or s is None or not (0<=b<=3 and 0<=s<=2):
                    excluded["sin_conteo"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_pitch_type"]+=1; continue
                type_counts[r["pitch_type"]]+=1
                rows.append({"count":f"{int(b)}-{int(s)}","balls":int(b),"strikes":int(s),
                  "type":r["pitch_type"],
                  "xwoba":num(r.get("estimated_woba_using_speedangle"))})
    types=[t for t,c in type_counts.most_common() if c>=1000]
    by_count=[]
    for b in range(4):
        for s in range(3):
            sel=[r for r in rows if r["balls"]==b and r["strikes"]==s]
            tc=Counter(r["type"] for r in sel); n=len(sel)
            shares={t:tc.get(t,0)/n for t in tc}
            entropy=-sum(p*math.log2(p) for p in shares.values() if p>0)
            fam=Counter(FAMILY.get(r["type"],"Otros") for r in sel)
            xw=[r["xwoba"] for r in sel if r["xwoba"] is not None]
            top=max(tc.items(),key=lambda kv:kv[1])
            by_count.append({"group":f"Conteo {b}-{s}","count":f"{b}-{s}",
              "balls":b,"strikes":s,"n":n,"share_of_bip":round(n/len(rows),4),
              "fastball_share":round(fam.get("Rectas",0)/n,4),
              "breaking_share":round(fam.get("Rompientes",0)/n,4),
              "offspeed_share":round(fam.get("Cambios",0)/n,4),
              "top_type":top[0],"top_type_share":round(top[1]/n,4),
              "entropy_bits":round(entropy,3),
              "effective_types":round(2**entropy,2),
              "xwoba":round(statistics.mean(xw),3) if xw else None,
              **{f"share_{t}":round(tc.get(t,0)/n,4) for t in types}})
    base={r["count"]:r for r in by_count}["0-0"]
    mix=[]
    for t in types:
        row={"type":t,"label":LABELS.get(t,t),"n":type_counts[t],
             "share_0_0":base[f"share_{t}"]}
        for c in ("3-0","0-2","3-2","2-0","1-2"):
            row[f"share_{c.replace('-','_')}"]={r["count"]:r for r in by_count}[c][f"share_{t}"]
            row[f"gap_{c.replace('-','_')}_pp"]=round(
                100*(row[f"share_{c.replace('-','_')}"]-base[f"share_{t}"]),2)
        mix.append(row)
    mix.sort(key=lambda r:-abs(r["gap_3_0_pp"]))
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":len(rows),"columns":len(columns),
      "type_counts":dict(type_counts),"excluded":dict(excluded),
      "limit_label":"Mezcla del CONTACTO por conteo exacto del BIP, no de pitcheos lanzados: BIP-only sin whiffs/K/BB, y el conteo ya sobrevivió pitcheos previos (selección). Distinto de tipo x conteo agrupado (daño) y de 183 (mezcla por profundidad). Una temporada 2026.",
      "method":"12 estados balls-strikes: cuota por tipo (1,000+ BIP) y familia, entropía Shannon y tipos efectivos 2^H, brechas de cuota contra 0-0."},
      "by_count":by_count,"mix":mix}
    dest=REPO/"docs/data/mlb_pitch_mix_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",len(rows),"cols",len(columns),dict(type_counts),excluded)
    print(by_count); print(mix)
    print("->",dest)
if __name__=="__main__": main()
