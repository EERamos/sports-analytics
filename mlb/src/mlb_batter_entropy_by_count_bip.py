#!/usr/bin/env python3
"""
Entropía enfrentada por bateador según el conteo, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entropía por bateador (195) fue global por bateador;
mezcla por conteo (187) entropía de liga por estado exacto. Aquí la entropía
POR BATEADOR dentro de cubetas de conteo excluyentes (0-0 / bateador adelante
b>s / lanzador adelante s>b / parejo 1-1 y 2-2): ¿a quién le cambia más la
mezcla que pone en juego según el conteo, y ese cambio acompaña el daño?
BIP-condicional declarado: no es todo lo que ve (sin whiffs/K/BB).
Límites: BIP-only; una temporada; cubetas con menos BIP = entropía más
ruidosa (mínimos declarados); asociación.
Uso: python3 mlb/src/mlb_batter_entropy_by_count_bip.py
Salida: docs/data/mlb_batter_entropy_count.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
BUCKETS=[("0-0","Conteo 0-0"),("ahead","Bateador adelante (b>s)"),
         ("behind","Lanzador adelante (s>b)"),("even","Parejo (1-1, 2-2)")]
def bucket(b,s):
    if b==0 and s==0: return "0-0"
    if b>s: return "ahead"
    if s>b: return "behind"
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
    per=defaultdict(lambda:{"name":"?","buckets":{k:Counter() for k,_ in BUCKETS},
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
                if not r.get("pitch_type") or not r.get("batter") or b is None or s is None \
                        or not (0<=b<=3 and 0<=s<=2):
                    excluded["sin_tipo_batter_o_conteo"]+=1; continue
                k=bucket(int(b),int(s))
                a=per[r["batter"]]
                if r.get("player_name"):
                    last,first=(r["player_name"].split(", ",1)+[""])[:2]
                    a["name"]=f"{first} {last}".strip()
                a["buckets"][k][r["pitch_type"]]+=1; a["total"][r["pitch_type"]]+=1
                league[k][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    a["xw"][k].append(xw); league_xw[k].append(xw)
    league_rows=[]
    for k,label in BUCKETS:
        n=sum(league[k].values()); h=entropy(league[k])
        top=league[k].most_common(1)[0]
        league_rows.append({"group":label,"bucket":k,"bip":n,
          "entropy_bits":round(h,3),"effective_types":round(2**h,2),
          "top_type":top[0],"top_share":round(top[1]/n,4),
          "xwoba":round(statistics.mean(league_xw[k]),3) if league_xw[k] else None})
    batters=[]
    for bid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        row={"batter_id":bid,"name":a["name"],"bip":n,
             "entropy_all":round(entropy(a["total"]),3)}
        for k,_ in BUCKETS:
            c=a["buckets"][k]; bn=sum(c.values())
            row[f"bip_{k}"]=bn
            row[f"entropy_{k}"]=round(entropy(c),3) if bn>=50 else None
            row[f"xwoba_{k}"]=round(statistics.mean(a["xw"][k]),3) if len(a["xw"][k])>=50 else None
        if row["entropy_ahead"] is not None and row["entropy_behind"] is not None:
            row["delta_ahead_behind"]=round(row["entropy_ahead"]-row["entropy_behind"],3)
        else:
            row["delta_ahead_behind"]=None
        if row["xwoba_ahead"] is not None and row["xwoba_behind"] is not None:
            row["xwoba_delta_ahead_behind"]=round(row["xwoba_ahead"]-row["xwoba_behind"],3)
        else:
            row["xwoba_delta_ahead_behind"]=None
        batters.append(row)
    batters.sort(key=lambda r:-(r["delta_ahead_behind"] if r["delta_ahead_behind"] is not None else -9))
    qualified_delta=[r for r in batters if r["delta_ahead_behind"] is not None]
    corrs=[]
    for key,label in (("entropy_ahead","Entropía adelante vs xwOBA adelante"),
                      ("entropy_behind","Entropía atrás vs xwOBA atrás"),
                      ("entropy_0-0","Entropía 0-0 vs xwOBA 0-0")):
        xwkey="xwoba_"+key.split("_",1)[1]
        r,n=corr([(p[key],p[xwkey]) for p in batters])
        corrs.append({"group":label,"key":key,"r":r,"batters":n})
    r,n=corr([(p["delta_ahead_behind"],p["xwoba_delta_ahead_behind"]) for p in batters])
    corrs.append({"group":"Δ entropía (adelante−atrás) vs Δ xwOBA","key":"delta","r":r,"batters":n})
    r,n=corr([(p["entropy_ahead"],p["entropy_behind"]) for p in batters])
    corrs.append({"group":"Entropía adelante vs atrás (persistencia)","key":"persist","r":r,"batters":n})
    def banded(specs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in qualified_delta if lo<=r["delta_ahead_behind"]<hi]
            if not sel: continue
            out.append({"group":label,"batters":len(sel),
              "delta_mean":round(statistics.mean(r["delta_ahead_behind"] for r in sel),3),
              "entropy_ahead":round(statistics.mean(r["entropy_ahead"] for r in sel),3),
              "entropy_behind":round(statistics.mean(r["entropy_behind"] for r in sel),3),
              "xwoba_delta":round(statistics.mean(
                  r["xwoba_delta_ahead_behind"] for r in sel
                  if r["xwoba_delta_ahead_behind"] is not None),3)})
        return out
    by_delta=banded([("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                     ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)])
    bip_total=sum(sum(c.values()) for c in league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "batters_qualified":len(batters),"batters_delta":len(qualified_delta),
      "excluded":dict(excluded),
      "limit_label":"Entropía por bateador dentro de cubetas de conteo excluyentes al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 195 (global) y 187 (liga por estado exacto). Mín. 300 BIP total y 50 por cubeta; una temporada.",
      "method":"Cubetas 0-0/adelante/atrás/parejo: entropía de liga, entropía por bateador, Δ adelante−atrás vs Δ xwOBA y persistencia entre cubetas."},
      "league":league_rows,"by_delta":by_delta,"correlations":corrs,"batters":batters}
    dest=REPO/"docs/data/mlb_batter_entropy_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"batters",len(batters),"delta",len(qualified_delta),excluded)
    print(league_rows); print(by_delta); print(corrs)
    print(batters[:5]); print(batters[-5:])
    print("->",dest)
if __name__=="__main__": main()
