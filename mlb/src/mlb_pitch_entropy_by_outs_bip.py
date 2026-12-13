#!/usr/bin/env python3
"""
Entropía de la mezcla por OUTS, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía lanzador (191) global, bateador (195), por
conteo (199/203), por entrada (207), por bases (211); run expectancy por
bases x outs fue valor, no mezcla. Campo verificado en caché (119
columnas): outs_when_up presente. Aquí entropía por 0/1/2 outs, cruce con
bases (vacías vs corredores) y Δ por lanzador 2 outs vs 0 outs.
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB);
con 2 outs el BIP ya sobrevivió al turno (selección).
Límites: composición (conteo/entrada/bases mezclados); una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_by_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_outs.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
OUTS=[(0,"0 outs"),(1,"1 out"),(2,"2 outs")]
def num(v):
    try: return float(v)
    except (TypeError,ValueError): return None
def entropy(counter):
    n=sum(counter.values())
    if not n: return None
    return -sum((c/n)*math.log2(c/n) for c in counter.values() if c>0)
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def row(label,key,counter,xws):
    n=sum(counter.values()); h=entropy(counter); top=counter.most_common(1)[0]
    return {"group":label,"bucket":key,"bip":n,"entropy_bits":round(h,3),
      "effective_types":round(2**h,2),"top_type":top[0],
      "top_share":round(top[1]/n,4),
      "xwoba":round(statistics.mean(xws),3) if xws else None}
def main():
    names={}
    with open(CACHE/"pitch_arsenal_2026.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            last,first=(r["last_name, first_name"].split(", ",1)+[""])[:2]
            names[r["player_id"]]=f"{first} {last}".strip()
    per=defaultdict(lambda:{"outs":{k:Counter() for k,_ in OUTS},
                            "xw":{k:[] for k,_ in OUTS},"total":Counter()})
    league_outs={k:Counter() for k,_ in OUTS}
    league_outs_xw={k:[] for k,_ in OUTS}
    cross=defaultdict(Counter); cross_xw=defaultdict(list)
    total=0; excluded=Counter(); columns=None; outs_field=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                outs_field=[c for c in columns if c=="outs_when_up"]
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("pitcher"):
                    excluded["sin_tipo_o_pitcher"]+=1; continue
                outs=num(r.get("outs_when_up"))
                if outs is None or int(outs) not in (0,1,2):
                    excluded["sin_outs"]+=1; continue
                outs=int(outs)
                runners=bool(r.get("on_1b") or r.get("on_2b") or r.get("on_3b"))
                league_outs[outs][r["pitch_type"]]+=1
                cross[(outs,runners)][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    league_outs_xw[outs].append(xw)
                    cross_xw[(outs,runners)].append(xw)
                a=per[r["pitcher"]]
                a["outs"][outs][r["pitch_type"]]+=1; a["total"][r["pitch_type"]]+=1
                if xw is not None: a["xw"][outs].append(xw)
    league=[row(label,k,league_outs[k],league_outs_xw[k]) for k,label in OUTS]
    by_cross=[]
    for k,label in OUTS:
        for runners,rlabel in ((False,"bases vacías"),(True,"con corredores")):
            by_cross.append(row(f"{label} · {rlabel}",f"{k}_{int(runners)}",
                                cross[(k,runners)],cross_xw[(k,runners)]))
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        rec={"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
             "entropy_all":round(entropy(a["total"]),3)}
        for k,_ in OUTS:
            c=a["outs"][k]; bn=sum(c.values())
            rec[f"bip_outs{k}"]=bn
            rec[f"entropy_outs{k}"]=round(entropy(c),3) if bn>=50 else None
            rec[f"xwoba_outs{k}"]=round(statistics.mean(a["xw"][k]),3) \
                if len(a["xw"][k])>=50 else None
        rec["delta_2_minus_0"]=(round(rec["entropy_outs2"]-rec["entropy_outs0"],3)
            if rec["entropy_outs2"] is not None and rec["entropy_outs0"] is not None
            else None)
        pitchers.append(rec)
    pitchers.sort(key=lambda r:-(r["delta_2_minus_0"]
                                if r["delta_2_minus_0"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_2_minus_0"] is not None]
    corrs=[]
    for key,label,xwkey in (
            ("entropy_outs0","Entropía 0 outs vs xwOBA permitido (0 outs)","xwoba_outs0"),
            ("entropy_outs2","Entropía 2 outs vs xwOBA permitido (2 outs)","xwoba_outs2")):
        r,n=corr([(p[key],p[xwkey]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["entropy_outs0"],p["entropy_outs2"]) for p in pitchers])
    corrs.append({"group":"Entropía 0 outs vs 2 outs (persistencia)",
                  "key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[x for x in qualified if lo<=x["delta_2_minus_0"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(x["delta_2_minus_0"] for x in sel),3),
              "entropy_outs0":round(statistics.mean(x["entropy_outs0"] for x in sel),3),
              "entropy_outs2":round(statistics.mean(x["entropy_outs2"] for x in sel),3)})
    bip_total=sum(sum(c.values()) for c in league_outs.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "outs_field":outs_field,
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "limit_label":"Entropía por outs al contacto (BIP-condicional: sin whiffs/K/BB; con 2 outs el BIP ya sobrevivió al turno), distinta de 191/195 (global), 199/203 (conteo), 207 (entrada) y 211 (bases). Campo outs_when_up verificado. Composición de conteo/entrada/bases; mín. 300 BIP y 50 por grupo; una temporada.",
      "method":"Liga por 0/1/2 outs y cruce con bases; por lanzador Δ entropía 2 outs − 0 outs y persistencia."},
      "league":league,"by_cross":by_cross,"by_delta":by_delta,
      "correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitch_entropy_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),outs_field,
          "pitchers",len(pitchers),"delta",len(qualified),excluded)
    print(league); print(by_cross); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:])
    print("->",dest)
if __name__=="__main__": main()
