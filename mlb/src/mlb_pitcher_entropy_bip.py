#!/usr/bin/env python3
"""
Entropía de mezcla por lanzador al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: arsenal (pieza 6) midió entropía de USO sobre todos los
pitcheos del leaderboard vs run value; mezcla por conteo (187) entropía de
liga por estado. Aquí entropía por LANZADOR de la mezcla que le ponen en
juego (BIP-condicional, sesgada a tipos contactables, declarado), brecha
contra su entropía de uso, persistencia split-half por partidos alternos y
daño al contacto (xwOBA/EV/hard-hit) por bandas. Mín. 300 BIP.
Límites: BIP-only sin whiffs/K/BB; una temporada; xwOBA de Savant.
Uso: python3 mlb/src/mlb_pitcher_entropy_bip.py
Salida: docs/data/mlb_pitcher_entropy_bip.json · Solo biblioteca estándar.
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
    # Arsenal leaderboard: nombre + entropía de uso (todos los pitcheos)
    names={}; usage=defaultdict(Counter); pitches_tot=Counter()
    with open(CACHE/"pitch_arsenal_2026.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pid=r["player_id"]; last,first=(r["last_name, first_name"].split(", ",1)+[""])[:2]
            names[pid]=f"{first} {last}".strip()
            p=int(float(r["pitches"])); usage[pid][r["pitch_type"]]+=p; pitches_tot[pid]+=p
    per=defaultdict(lambda:{"types":Counter(),"xw":[],"ev":[],"hard":0,"games":{}})
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("pitcher"):
                    excluded["sin_tipo_o_pitcher"]+=1; continue
                a=per[r["pitcher"]]; a["types"][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); ev=num(r.get("launch_speed"))
                if xw is not None: a["xw"].append(xw)
                if ev is not None:
                    a["ev"].append(ev)
                    if ev>=95: a["hard"]+=1
                a["games"].setdefault(r["game_pk"],Counter())[r["pitch_type"]]+=1
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["types"].values())
        if n<300: continue
        h=entropy(a["types"]); hu=entropy(usage.get(pid,Counter()))
        games=sorted(a["games"].values(),key=lambda c:-sum(c.values()))
        half_a=Counter(); half_b=Counter()
        # split-half por partidos en orden de aparición del dict (cronológico aprox.)
        for i,c in enumerate(a["games"].values()):
            (half_a if i%2==0 else half_b).update(c)
        top=a["types"].most_common(1)[0]
        pitchers.append({"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
          "entropy_bip":round(h,3),"effective_types":round(2**h,2),
          "entropy_usage":round(hu,3) if hu is not None else None,
          "entropy_gap":round(h-hu,3) if hu is not None else None,
          "pitches_total":pitches_tot.get(pid,0),
          "top_type":top[0],"top_share":round(top[1]/n,4),
          "types_ge10":sum(1 for c in a["types"].values() if c/n>=0.10),
          "xwoba":round(statistics.mean(a["xw"]),3) if a["xw"] else None,
          "ev_mean":round(statistics.mean(a["ev"]),1) if a["ev"] else None,
          "hard_pct":round(a["hard"]/len(a["ev"]),4) if a["ev"] else None,
          "entropy_half_a":round(entropy(half_a),3) if sum(half_a.values())>=100 else None,
          "entropy_half_b":round(entropy(half_b),3) if sum(half_b.values())>=100 else None})
    pitchers.sort(key=lambda r:-r["entropy_bip"])
    bip_total=sum(sum(a["types"].values()) for a in per.values())
    def banded(specs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in pitchers if lo<=r["entropy_bip"]<hi]
            if not sel: continue
            w=sum(r["bip"] for r in sel)
            out.append({"group":label,"pitchers":len(sel),"bip":w,
              "entropy_mean":round(statistics.mean(r["entropy_bip"] for r in sel),3),
              "xwoba":round(sum(r["xwoba"]*r["bip"] for r in sel if r["xwoba"] is not None)/w,3),
              "ev_mean":round(sum(r["ev_mean"]*r["bip"] for r in sel if r["ev_mean"] is not None)/w,1),
              "hard_pct":round(sum(r["hard_pct"]*r["bip"] for r in sel if r["hard_pct"] is not None)/w,4),
              "top_share":round(statistics.mean(r["top_share"] for r in sel),4)})
        return out
    by_entropy=banded([("Entropía BIP <1.6 bits",0,1.6),("1.6–2.0",1.6,2.0),
                       ("2.0–2.3",2.0,2.3),("2.3+ bits",2.3,99)])
    corrs=[]
    for key,label in (("xwoba","xwOBA al contacto"),("ev_mean","EV media"),
                      ("hard_pct","Hard-hit %"),("top_share","Cuota tipo principal")):
        r,n=corr([(p["entropy_bip"],p[key]) for p in pitchers])
        corrs.append({"group":f"Entropía BIP vs {label}","key":key,"r":r,"pitchers":n})
    r_gap,n_gap=corr([(p["entropy_usage"],p["entropy_bip"]) for p in pitchers
                      if p["pitches_total"]>=1000])
    r_half,n_half=corr([(p["entropy_half_a"],p["entropy_half_b"]) for p in pitchers])
    corrs.append({"group":"Entropía uso (arsenal) vs entropía BIP","key":"usage_vs_bip","r":r_gap,"pitchers":n_gap})
    corrs.append({"group":"Split-half partidos alternos","key":"split_half","r":r_half,"pitchers":n_half})
    qualified_usage=[p for p in pitchers if p["pitches_total"]>=1000 and p["entropy_gap"] is not None]
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "pitchers_qualified":len(pitchers),"excluded":dict(excluded),
      "mean_gap_usage":round(statistics.mean(p["entropy_gap"] for p in qualified_usage),3) if qualified_usage else None,
      "limit_label":"Entropía por lanzador de la mezcla puesta en juego (BIP-condicional: sesgada a tipos contactables), distinta del arsenal de uso (pieza 6, todos los pitcheos) y de la 187 (liga por conteo). Mín. 300 BIP; brecha de uso con 1,000+ pitcheos. Sin whiffs/K/BB; una temporada.",
      "method":"Entropía Shannon por lanzador sobre tipos del BIP; bandas vs xwOBA/EV/hard-hit; brecha contra entropía de uso del leaderboard; split-half por partidos alternos."},
      "by_entropy":by_entropy,"correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitcher_entropy_bip.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"pitchers",len(pitchers),excluded)
    print(by_entropy); print(corrs); print(pitchers[:6]); print(pitchers[-4:])
    print("->",dest)
if __name__=="__main__": main()
