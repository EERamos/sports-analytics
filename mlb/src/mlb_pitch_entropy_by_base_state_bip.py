#!/usr/bin/env python3
"""
Entropía de la mezcla por ESTADO DE BASES, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía lanzador (191) global, bateador (195), por
conteo (199/203), por entrada (207), mezcla por conteo (187); run expectancy
por bases fue valor, no mezcla. Campos verificados en caché (119 columnas):
on_1b/on_2b/on_3b presentes. Aquí entropía por los 8 estados de bases y
grupos (vacías / solo 1ª / posición anotadora / llenas), Δ por lanzador
vacías vs corredores.
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB).
Límites: composición (quién batea/lanza con corredores, conteo y entrada
mezclados); una temporada; estados raros con pocos BIP.
Uso: python3 mlb/src/mlb_pitch_entropy_by_base_state_bip.py
Salida: docs/data/mlb_pitch_entropy_base_state.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
STATES=[("---","Bases vacías"),("1--","Corredor en 1ª"),("-2-","Corredor en 2ª"),
        ("--3","Corredor en 3ª"),("12-","1ª y 2ª"),("1-3","1ª y 3ª"),
        ("-23","2ª y 3ª"),("123","Bases llenas")]
GROUPS=[("empty","Bases vacías"),("first_only","Solo 1ª"),
        ("risp","Posición anotadora (sin llenas)"),("loaded","Bases llenas")]
def group_of(state):
    return ("empty" if state=="---" else "first_only" if state=="1--"
            else "loaded" if state=="123" else "risp")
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
    per=defaultdict(lambda:{"groups":{k:Counter() for k,_ in GROUPS},
                            "xw":{k:[] for k,_ in GROUPS},"total":Counter()})
    league_state=defaultdict(Counter); league_state_xw=defaultdict(list)
    league_group={k:Counter() for k,_ in GROUPS}
    league_group_xw={k:[] for k,_ in GROUPS}
    total=0; excluded=Counter(); columns=None; base_fields=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                base_fields=[c for c in columns if c in ("on_1b","on_2b","on_3b")]
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("pitcher"):
                    excluded["sin_tipo_o_pitcher"]+=1; continue
                state=("1" if r.get("on_1b") else "-")+("2" if r.get("on_2b") else "-") \
                      +("3" if r.get("on_3b") else "-")
                g=group_of(state)
                league_state[state][r["pitch_type"]]+=1
                league_group[g][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    league_state_xw[state].append(xw); league_group_xw[g].append(xw)
                a=per[r["pitcher"]]
                a["groups"][g][r["pitch_type"]]+=1; a["total"][r["pitch_type"]]+=1
                if xw is not None: a["xw"][g].append(xw)
    by_state=[row(f"{label} ({key})",key,league_state[key],league_state_xw[key])
              for key,label in STATES if league_state[key]]
    league=[row(label,k,league_group[k],league_group_xw[k]) for k,label in GROUPS]
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        rec={"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
             "entropy_all":round(entropy(a["total"]),3)}
        for k,_ in GROUPS:
            c=a["groups"][k]; bn=sum(c.values())
            rec[f"bip_{k}"]=bn
            rec[f"entropy_{k}"]=round(entropy(c),3) if bn>=50 else None
            rec[f"xwoba_{k}"]=round(statistics.mean(a["xw"][k]),3) \
                if len(a["xw"][k])>=50 else None
        runners=Counter()
        for k in ("first_only","risp","loaded"): runners.update(a["groups"][k])
        rec["bip_runners"]=sum(runners.values())
        rec["entropy_runners"]=round(entropy(runners),3) if rec["bip_runners"]>=50 else None
        rec["delta_runners_empty"]=(round(rec["entropy_runners"]-rec["entropy_empty"],3)
            if rec["entropy_runners"] is not None and rec["entropy_empty"] is not None
            else None)
        pitchers.append(rec)
    pitchers.sort(key=lambda r:-(r["delta_runners_empty"]
                                if r["delta_runners_empty"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_runners_empty"] is not None]
    corrs=[]
    for key,label in (("entropy_empty","Entropía vacías vs xwOBA permitido (vacías)"),
                      ("entropy_runners","Entropía corredores vs xwOBA permitido (RISP)")):
        xwkey="xwoba_empty" if key=="entropy_empty" else "xwoba_risp"
        r,n=corr([(p[key],p[xwkey]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["entropy_empty"],p["entropy_runners"]) for p in pitchers])
    corrs.append({"group":"Entropía vacías vs corredores (persistencia)",
                  "key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[x for x in qualified if lo<=x["delta_runners_empty"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(x["delta_runners_empty"] for x in sel),3),
              "entropy_empty":round(statistics.mean(x["entropy_empty"] for x in sel),3),
              "entropy_runners":round(statistics.mean(x["entropy_runners"] for x in sel),3)})
    bip_total=sum(sum(c.values()) for c in league_state.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "base_fields":base_fields,
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "limit_label":"Entropía por estado de bases al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 191/195 (global), 199/203 (conteo) y 207 (entrada). Campos on_1b/on_2b/on_3b verificados. Composición de conteo/entrada/bateador; mín. 300 BIP y 50 por grupo; una temporada.",
      "method":"Liga por 8 estados y 4 grupos; por lanzador Δ entropía corredores−vacías y persistencia."},
      "by_state":by_state,"league":league,"by_delta":by_delta,
      "correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitch_entropy_base_state.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),base_fields,
          "pitchers",len(pitchers),"delta",len(qualified),excluded)
    print(by_state); print(league); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:])
    print("->",dest)
if __name__=="__main__": main()
