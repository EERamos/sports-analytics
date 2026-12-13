#!/usr/bin/env python3
"""
Entropía de mezcla enfrentada por bateador al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: entropía por lanzador (191) fue la mezcla que le ponen
en juego; mezcla por conteo (187) liga. Aquí el espejo del bateador: entropía
de los tipos que pone en juego (BIP-condicional: no es todo lo que ve, sin
whiffs/K/BB, declarado), persistencia split-half por partidos alternos y
daño al contacto (xwOBA/EV/hard-hit) por bandas. Mín. 300 BIP.
Límites: BIP-only; una temporada; xwOBA de Savant; asociación.
Uso: python3 mlb/src/mlb_batter_pitch_entropy_faced_bip.py
Salida: docs/data/mlb_batter_entropy_bip.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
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
    per=defaultdict(lambda:{"types":Counter(),"xw":[],"ev":[],"hard":0,"games":{},
                            "pitchers":Counter(),"name":"?"})
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("batter"):
                    excluded["sin_tipo_o_batter"]+=1; continue
                a=per[r["batter"]]; a["types"][r["pitch_type"]]+=1
                if r.get("player_name"):
                    last,first=(r["player_name"].split(", ",1)+[""])[:2]
                    a["name"]=f"{first} {last}".strip()
                if r.get("pitcher"): a["pitchers"][r["pitcher"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); ev=num(r.get("launch_speed"))
                if xw is not None: a["xw"].append(xw)
                if ev is not None:
                    a["ev"].append(ev)
                    if ev>=95: a["hard"]+=1
                a["games"].setdefault(r["game_pk"],Counter())[r["pitch_type"]]+=1
    batters=[]
    for bid,a in per.items():
        n=sum(a["types"].values())
        if n<300: continue
        h=entropy(a["types"])
        half_a=Counter(); half_b=Counter()
        for i,c in enumerate(a["games"].values()):
            (half_a if i%2==0 else half_b).update(c)
        top=a["types"].most_common(1)[0]
        batters.append({"batter_id":bid,"name":a["name"],"bip":n,
          "entropy_bip":round(h,3),"effective_types":round(2**h,2),
          "top_type":top[0],"top_share":round(top[1]/n,4),
          "types_ge10":sum(1 for c in a["types"].values() if c/n>=0.10),
          "pitchers_faced":len(a["pitchers"]),
          "xwoba":round(statistics.mean(a["xw"]),3) if a["xw"] else None,
          "ev_mean":round(statistics.mean(a["ev"]),1) if a["ev"] else None,
          "hard_pct":round(a["hard"]/len(a["ev"]),4) if a["ev"] else None,
          "entropy_half_a":round(entropy(half_a),3) if sum(half_a.values())>=100 else None,
          "entropy_half_b":round(entropy(half_b),3) if sum(half_b.values())>=100 else None})
    batters.sort(key=lambda r:-r["entropy_bip"])
    bip_total=sum(sum(a["types"].values()) for a in per.values())
    def banded(specs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in batters if lo<=r["entropy_bip"]<hi]
            if not sel: continue
            w=sum(r["bip"] for r in sel)
            out.append({"group":label,"batters":len(sel),"bip":w,
              "entropy_mean":round(statistics.mean(r["entropy_bip"] for r in sel),3),
              "xwoba":round(sum(r["xwoba"]*r["bip"] for r in sel if r["xwoba"] is not None)/w,3),
              "ev_mean":round(sum(r["ev_mean"]*r["bip"] for r in sel if r["ev_mean"] is not None)/w,1),
              "hard_pct":round(sum(r["hard_pct"]*r["bip"] for r in sel if r["hard_pct"] is not None)/w,4),
              "top_share":round(statistics.mean(r["top_share"] for r in sel),4)})
        return out
    lo=min(r["entropy_bip"] for r in batters); hi=max(r["entropy_bip"] for r in batters)
    by_entropy=banded([("Entropía BIP <2.65 bits",0,2.65),("2.65–2.75",2.65,2.75),
                       ("2.75–2.85",2.75,2.85),("2.85+ bits",2.85,99)])
    corrs=[]
    for key,label in (("xwoba","xwOBA al contacto"),("ev_mean","EV media"),
                      ("hard_pct","Hard-hit %"),("top_share","Cuota tipo principal"),
                      ("pitchers_faced","Lanzadores enfrentados")):
        r,n=corr([(p["entropy_bip"],p[key]) for p in batters])
        corrs.append({"group":f"Entropía BIP vs {label}","key":key,"r":r,"batters":n})
    r_half,n_half=corr([(p["entropy_half_a"],p["entropy_half_b"]) for p in batters])
    corrs.append({"group":"Split-half partidos alternos","key":"split_half","r":r_half,"batters":n_half})
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "batters_qualified":len(batters),"excluded":dict(excluded),
      "entropy_min":lo,"entropy_max":hi,
      "limit_label":"Entropía por bateador de los tipos que pone en juego (BIP-condicional: no todo lo que ve; sin whiffs/K/BB), espejo de la 191 (lanzador) y distinta de la 187 (liga por conteo). Mín. 300 BIP; una temporada.",
      "method":"Entropía Shannon por bateador sobre tipos del BIP; bandas vs xwOBA/EV/hard-hit; split-half por partidos alternos."},
      "by_entropy":by_entropy,"correlations":corrs,"batters":batters}
    dest=REPO/"docs/data/mlb_batter_entropy_bip.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"batters",len(batters),excluded,"entropy",lo,hi)
    print(by_entropy); print(corrs); print(batters[:6]); print(batters[-4:])
    print("->",dest)
if __name__=="__main__": main()
