#!/usr/bin/env python3
"""
Entropía de la mezcla por LEVERAGE PROXY (marcador×entrada×outs), BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía 207 entrada, 211 bases, 215 outs, 219 marcador
(marginales); bullpen/leverage (23) fue rol del relevista, no entropía. Aquí un
proxy transparente y pre-declarado que combina los tres marginales:
score = entrada (7+ =2, 5-6 =1) + cercanía (|dif|≤1 =2, ≤3 =1) + outs
(0 outs =1); rango 0-5. Cubetas: baja 0-1, media 2, media-alta 3, alta 4-5.
NO es el Leverage Index de FanGraphs (sin bases ni probabilidad de victoria).
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB).
Límites: proxy propio con pesos arbitrarios declarados; composición de conteo/
bases mezclada; una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_leverage_proxy_bip.py
Salida: docs/data/mlb_pitch_entropy_leverage.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
BUCKETS=[("baja","Leverage baja (score 0–1)"),("media","Leverage media (2)"),
         ("media_alta","Leverage media-alta (3)"),("alta","Leverage alta (4–5)")]
def lev_score(inning,diff,outs):
    s=2 if inning>=7 else 1 if inning>=5 else 0
    s+=2 if abs(diff)<=1 else 1 if abs(diff)<=3 else 0
    s+=1 if outs==0 else 0
    return s
def bucket(score):
    return "baja" if score<=1 else "media" if score==2 else "media_alta" if score==3 else "alta"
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
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None}
def main():
    names={}
    with open(CACHE/"pitch_arsenal_2026.csv",encoding="utf-8") as f:
        for r in csv.DictReader(f):
            last,first=(r["last_name, first_name"].split(", ",1)+[""])[:2]
            names[r["player_id"]]=f"{first} {last}".strip()
    per=defaultdict(lambda:{"alta":Counter(),"baja":Counter(),
                            "xw_alta":[],"xw_baja":[],"total":Counter()})
    league={k:Counter() for k,_ in BUCKETS}; league_xw={k:[] for k,_ in BUCKETS}
    by_score={s:Counter() for s in range(6)}; by_score_xw={s:[] for s in range(6)}
    total=0; excluded=Counter(); columns=None; fields=None; checked=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                fields=[c for c in columns if c in
                        ("inning","bat_score_diff","outs_when_up")]
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("pitcher"):
                    excluded["sin_tipo_o_pitcher"]+=1; continue
                inning,diff,outs=(num(r.get("inning")),num(r.get("bat_score_diff")),
                                  num(r.get("outs_when_up")))
                if inning is None or diff is None or outs is None:
                    excluded["sin_inning_dif_outs"]+=1; continue
                checked+=1
                score=lev_score(int(inning),int(diff),int(outs)); b=bucket(score)
                league[b][r["pitch_type"]]+=1; by_score[score][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    league_xw[b].append(xw); by_score_xw[score].append(xw)
                a=per[r["pitcher"]]; a["total"][r["pitch_type"]]+=1
                if b in ("alta","baja"):
                    a[b][r["pitch_type"]]+=1
                    if xw is not None: a[f"xw_{b}"].append(xw)
    league_rows=[row(label,k,league[k],league_xw[k]) for k,label in BUCKETS]
    score_rows=[row(f"Score {s}",str(s),by_score[s],by_score_xw[s])
                for s in range(6) if sum(by_score[s].values())>0]
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        rec={"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
             "entropy_all":round(entropy(a["total"]),3),
             "bip_alta":sum(a["alta"].values()),"bip_baja":sum(a["baja"].values())}
        rec["entropy_alta"]=round(entropy(a["alta"]),3) if rec["bip_alta"]>=50 else None
        rec["entropy_baja"]=round(entropy(a["baja"]),3) if rec["bip_baja"]>=50 else None
        rec["xwoba_alta"]=round(statistics.mean(a["xw_alta"]),3) if len(a["xw_alta"])>=50 else None
        rec["xwoba_baja"]=round(statistics.mean(a["xw_baja"]),3) if len(a["xw_baja"])>=50 else None
        rec["delta_alta_minus_baja"]=(round(rec["entropy_alta"]-rec["entropy_baja"],3)
            if rec["entropy_alta"] is not None and rec["entropy_baja"] is not None else None)
        pitchers.append(rec)
    pitchers.sort(key=lambda r:-(r["delta_alta_minus_baja"]
                                if r["delta_alta_minus_baja"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_alta_minus_baja"] is not None]
    corrs=[]
    for key,label,xwkey in (
            ("entropy_alta","Entropía leverage alta vs xwOBA permitido (alta)","xwoba_alta"),
            ("entropy_baja","Entropía leverage baja vs xwOBA permitido (baja)","xwoba_baja")):
        r,n=corr([(p[key],p[xwkey]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["entropy_baja"],p["entropy_alta"]) for p in pitchers])
    corrs.append({"group":"Entropía baja vs alta (persistencia)",
                  "key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[x for x in qualified if lo<=x["delta_alta_minus_baja"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(x["delta_alta_minus_baja"] for x in sel),3),
              "entropy_alta":round(statistics.mean(x["entropy_alta"] for x in sel),3),
              "entropy_baja":round(statistics.mean(x["entropy_baja"] for x in sel),3)})
    bip_total=sum(sum(c.values()) for c in league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "leverage_fields":fields,"rows_checked":checked,
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "leverage_proxy":"score = entrada (7+=2, 5-6=1) + cercanía (|dif|≤1=2, ≤3=1) + outs (0=1); baja 0-1, media 2, media-alta 3, alta 4-5. NO es Leverage Index.",
      "limit_label":"Entropía por leverage proxy propio (marcador×entrada×outs, pesos declarados; NO Leverage Index, sin bases ni WP) al contacto (BIP-condicional: sin whiffs/K/BB), distinta de los marginales 207/211/215/219 y de 23 (rol bullpen). Mín. 300 BIP y 50 por grupo; una temporada.",
      "method":"Liga por cubeta y por score 0-5; por lanzador Δ alta − baja y persistencia."},
      "league":league_rows,"by_score":score_rows,"by_delta":by_delta,
      "correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitch_entropy_leverage.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),fields,
          "checked",checked,"pitchers",len(pitchers),"delta",len(qualified),excluded)
    print(league_rows); print(score_rows); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:]); print("->",dest)
if __name__=="__main__": main()
