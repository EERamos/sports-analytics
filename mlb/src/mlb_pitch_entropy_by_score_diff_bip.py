#!/usr/bin/env python3
"""
Entropía de la mezcla por DIFERENCIA DE MARCADOR, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía 191/195 global, 199/203 conteo, 207 entrada,
211 bases, 215 outs. Campos verificados en caché (119 columnas):
bat_score/fld_score/bat_score_diff (= bat − fld, perspectiva del bateo;
para el lanzador el signo se invierte). Aquí entropía por diferencia
(≤−5, −4..−2, −1, 0, +1, +2..+4, ≥+5), cruce cerrado/paliza × entrada
temprana/tardía y Δ por lanzador paliza (|dif|≥5) − cerrado (|dif|≤1).
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB);
en paliza el BIP sobrevive a turnos de menor leverage (selección).
Límites: composición (entrada/conteo/bases/outs mezclados; la paliza tardía
es otro béisbol); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_by_score_diff_bip.py
Salida: docs/data/mlb_pitch_entropy_score_diff.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
BUCKETS=[("le_-5","Perdiendo por 5+ (≤−5)"),("-4_-2","Perdiendo 2–4"),
         ("-1","Perdiendo por 1"),("0","Empate"),("1","Ganando por 1"),
         ("2_4","Ganando 2–4"),("ge_5","Ganando por 5+ (≥+5)")]
def bucket(d):
    if d<=-5: return "le_-5"
    if d<=-2: return "-4_-2"
    if d==-1: return "-1"
    if d==0: return "0"
    if d==1: return "1"
    if d<=4: return "2_4"
    return "ge_5"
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
    per=defaultdict(lambda:{"close":Counter(),"blow":Counter(),
                            "xw_close":[],"xw_blow":[],"total":Counter()})
    league={k:Counter() for k,_ in BUCKETS}; league_xw={k:[] for k,_ in BUCKETS}
    cross=defaultdict(Counter); cross_xw=defaultdict(list)
    total=0; excluded=Counter(); columns=None; score_fields=None; diff_checked=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                score_fields=[c for c in columns if c in
                  ("bat_score","fld_score","bat_score_diff","home_score_diff")]
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type") or not r.get("pitcher"):
                    excluded["sin_tipo_o_pitcher"]+=1; continue
                bat,fld,diff=num(r.get("bat_score")),num(r.get("fld_score")),num(r.get("bat_score_diff"))
                if diff is None:
                    excluded["sin_diferencia"]+=1; continue
                if bat is not None and fld is not None:
                    diff_checked+=1
                    assert int(diff)==int(bat-fld), (bat,fld,diff)
                diff=int(diff); b=bucket(diff)
                league[b][r["pitch_type"]]+=1
                inning=num(r.get("inning")) or 0
                phase="tardia" if inning>=7 else "temprana"
                state="cerrado" if abs(diff)<=1 else "paliza" if abs(diff)>=5 else "medio"
                cross[(state,phase)][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None:
                    league_xw[b].append(xw); cross_xw[(state,phase)].append(xw)
                a=per[r["pitcher"]]; a["total"][r["pitch_type"]]+=1
                if state=="cerrado":
                    a["close"][r["pitch_type"]]+=1
                    if xw is not None: a["xw_close"].append(xw)
                elif state=="paliza":
                    a["blow"][r["pitch_type"]]+=1
                    if xw is not None: a["xw_blow"].append(xw)
    league_rows=[row(label,k,league[k],league_xw[k]) for k,label in BUCKETS]
    by_cross=[]
    for state,slabel in (("cerrado","Cerrado |dif|≤1"),("medio","Medio 2–4"),("paliza","Paliza |dif|≥5")):
        for phase,plabel in (("temprana","entrada 1–6"),("tardia","entrada 7+")):
            by_cross.append(row(f"{slabel} · {plabel}",f"{state}_{phase}",
                                cross[(state,phase)],cross_xw[(state,phase)]))
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        rec={"pitcher_id":pid,"name":names.get(pid,pid),"bip":n,
             "entropy_all":round(entropy(a["total"]),3),
             "bip_close":sum(a["close"].values()),"bip_blow":sum(a["blow"].values())}
        rec["entropy_close"]=round(entropy(a["close"]),3) if rec["bip_close"]>=50 else None
        rec["entropy_blow"]=round(entropy(a["blow"]),3) if rec["bip_blow"]>=50 else None
        rec["xwoba_close"]=round(statistics.mean(a["xw_close"]),3) if len(a["xw_close"])>=50 else None
        rec["xwoba_blow"]=round(statistics.mean(a["xw_blow"]),3) if len(a["xw_blow"])>=50 else None
        rec["delta_blow_minus_close"]=(round(rec["entropy_blow"]-rec["entropy_close"],3)
            if rec["entropy_blow"] is not None and rec["entropy_close"] is not None else None)
        pitchers.append(rec)
    pitchers.sort(key=lambda r:-(r["delta_blow_minus_close"]
                                if r["delta_blow_minus_close"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_blow_minus_close"] is not None]
    corrs=[]
    for key,label,xwkey in (
            ("entropy_close","Entropía cerrado vs xwOBA permitido (cerrado)","xwoba_close"),
            ("entropy_blow","Entropía paliza vs xwOBA permitido (paliza)","xwoba_blow")):
        r,n=corr([(p[key],p[xwkey]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["entropy_close"],p["entropy_blow"]) for p in pitchers])
    corrs.append({"group":"Entropía cerrado vs paliza (persistencia)",
                  "key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[x for x in qualified if lo<=x["delta_blow_minus_close"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(x["delta_blow_minus_close"] for x in sel),3),
              "entropy_close":round(statistics.mean(x["entropy_close"] for x in sel),3),
              "entropy_blow":round(statistics.mean(x["entropy_blow"] for x in sel),3)})
    bip_total=sum(sum(c.values()) for c in league.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "score_fields":score_fields,"diff_rows_checked":diff_checked,
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "limit_label":"Entropía por diferencia de marcador al contacto (BIP-condicional: sin whiffs/K/BB; bat_score_diff = bat − fld verificado fila a fila, perspectiva del bateo), distinta de 207 (entrada), 211 (bases) y 215 (outs). Composición de entrada/conteo; mín. 300 BIP y 50 por grupo; una temporada.",
      "method":"Liga por diferencia del bateo (≤−5 a ≥+5) y cruce cerrado/medio/paliza × entrada; por lanzador Δ paliza − cerrado y persistencia."},
      "league":league_rows,"by_cross":by_cross,"by_delta":by_delta,
      "correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitch_entropy_score_diff.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"cols",len(columns),score_fields,
          "checked",diff_checked,"pitchers",len(pitchers),"delta",len(qualified),excluded)
    print(league_rows); print(by_cross); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:]); print("->",dest)
if __name__=="__main__": main()
