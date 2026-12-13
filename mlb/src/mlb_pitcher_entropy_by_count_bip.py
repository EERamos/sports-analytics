#!/usr/bin/env python3
"""
Entropía por lanzador según el conteo, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía lanzador (191) global, bateador por conteo
(199) espejo, mezcla por conteo (187) liga por estado exacto. Aquí entropía
POR LANZADOR dentro de cubetas excluyentes (0-0 / lanzador adelante s>b /
bateador adelante b>s / parejo 1-1 y 2-2): ¿quién estrecha más su mezcla
puesta en juego cuando va adelante, y acompaña el daño permitido?
BIP-condicional declarado: no es todo lo que lanza (sin whiffs/K/BB).
Límites: BIP-only; una temporada; cubetas con menos BIP = entropía ruidosa.
Uso: python3 mlb/src/mlb_pitcher_entropy_by_count_bip.py
Salida: docs/data/mlb_pitcher_entropy_count.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
BUCKETS=[("0-0","Conteo 0-0"),("pitcher_ahead","Lanzador adelante (s>b)"),
         ("batter_ahead","Bateador adelante (b>s)"),("even","Parejo (1-1, 2-2)")]
def bucket(b,s):
    if b==0 and s==0: return "0-0"
    if s>b: return "pitcher_ahead"
    if b>s: return "batter_ahead"
    return "even"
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
def main():
    names={}
    with open(CACHE/"pitch_arsenal_2026.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            last,first=(r["last_name, first_name"].split(", ",1)+[""])[:2]
            names[r["player_id"]]=f"{first} {last}".strip()
    per=defaultdict(lambda:{"buckets":{k:Counter() for k,_ in BUCKETS},
                           "xw":{k:[] for k,_ in BUCKETS},"total":Counter()})
    league={k:Counter() for k,_ in BUCKETS}; league_xw={k:[] for k,_ in BUCKETS}
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                b,s=num(r.get("balls")),num(r.get("strikes"))
                if not r.get("pitch_type") or not r.get("pitcher") or b is None or s is None \
                        or not (0<=b<=3 and 0<=s<=2):
                    excluded["sin_tipo_pitcher_o_conteo"]+=1; continue
                k=bucket(int(b),int(s)); a=per[r["pitcher"]]
                a["buckets"][k][r["pitch_type"]]+=1; a["total"][r["pitch_type"]]+=1
                league[k][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    a["xw"][k].append(xw); league_xw[k].append(xw)
    league_rows=[]
    for k,label in BUCKETS:
        n=sum(league[k].values()); h=entropy(league[k]); top=league[k].most_common(1)[0]
        league_rows.append({"group":label,"bucket":k,"bip":n,
          "entropy_bits":round(h,3),"effective_types":round(2**h,2),
          "top_type":top[0],"top_share":round(top[1]/n,4),
          "xwoba":round(statistics.mean(league_xw[k]),3) if league_xw[k] else None})
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        row={"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
             "entropy_all":round(entropy(a["total"]),3)}
        for k,_ in BUCKETS:
            c=a["buckets"][k]; bn=sum(c.values())
            row[f"bip_{k}"]=bn
            row[f"entropy_{k}"]=round(entropy(c),3) if bn>=50 else None
            row[f"xwoba_{k}"]=round(statistics.mean(a["xw"][k]),3) if len(a["xw"][k])>=50 else None
        row["delta_pitcher_batter_ahead"]=(
            round(row["entropy_pitcher_ahead"]-row["entropy_batter_ahead"],3)
            if row["entropy_pitcher_ahead"] is not None and row["entropy_batter_ahead"] is not None else None)
        row["xwoba_delta_pitcher_batter_ahead"]=(
            round(row["xwoba_pitcher_ahead"]-row["xwoba_batter_ahead"],3)
            if row["xwoba_pitcher_ahead"] is not None and row["xwoba_batter_ahead"] is not None else None)
        pitchers.append(row)
    pitchers.sort(key=lambda r:-(r["delta_pitcher_batter_ahead"]
                                 if r["delta_pitcher_batter_ahead"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_pitcher_batter_ahead"] is not None]
    corrs=[]
    for key,label in (("entropy_pitcher_ahead","Entropía lanzador adelante vs xwOBA permitido"),
                      ("entropy_batter_ahead","Entropía bateador adelante vs xwOBA permitido"),
                      ("entropy_0-0","Entropía 0-0 vs xwOBA permitido")):
        xwkey="xwoba_"+key.split("_",1)[1]
        r,n=corr([(p[key],p[xwkey]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["delta_pitcher_batter_ahead"],p["xwoba_delta_pitcher_batter_ahead"]) for p in pitchers])
    corrs.append({"group":"Δ entropía (lanz.−bat. adelante) vs Δ xwOBA","key":"delta","r":r,"pitchers":n})
    r,n=corr([(p["entropy_pitcher_ahead"],p["entropy_batter_ahead"]) for p in pitchers])
    corrs.append({"group":"Entropía lanzador adelante vs bateador adelante (persistencia)","key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[r for r in qualified if lo<=r["delta_pitcher_batter_ahead"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(r["delta_pitcher_batter_ahead"] for r in sel),3),
              "entropy_pitcher_ahead":round(statistics.mean(r["entropy_pitcher_ahead"] for r in sel),3),
              "entropy_batter_ahead":round(statistics.mean(r["entropy_batter_ahead"] for r in sel),3),
              "xwoba_delta":round(statistics.mean(r["xwoba_delta_pitcher_batter_ahead"]
                                  for r in sel if r["xwoba_delta_pitcher_batter_ahead"] is not None),3)})
    bip_total=sum(sum(c.values()) for c in league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "limit_label":"Entropía por lanzador dentro de cubetas de conteo al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 191 (global), 199 (bateador) y 187 (liga). Mín. 300 BIP y 50 por cubeta; una temporada.",
      "method":"Cubetas 0-0/lanzador adelante/bateador adelante/parejo: entropía de liga y por lanzador, Δ adelante vs Δ xwOBA permitido y persistencia."},
      "league":league_rows,"by_delta":by_delta,"correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitcher_entropy_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"pitchers",len(pitchers),"delta",len(qualified),excluded)
    print(league_rows); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:])
    print("->",dest)
if __name__=="__main__": main()
