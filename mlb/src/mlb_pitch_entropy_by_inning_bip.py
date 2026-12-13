#!/usr/bin/env python3
"""
Entropía de la mezcla por ENTRADA, al contacto (BIP) — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal.
Verificación/pivote: entropía lanzador (191) global, bateador (195),
por conteo bateador (199) y lanzador (203), mezcla por conteo (187).
Aquí entropía por entrada de liga (1-9 y 10+) y por lanzador en fases
(temprana 1-3 / media 4-6 / tardía 7-9): ¿se estrecha la mezcla puesta
en juego conforme avanza el partido, y acompaña el daño permitido?
BIP-condicional declarado: no es todo lo que se lanza (sin whiffs/K/BB).
Límites: composición (abridores temprano, relevistas tarde: la fase mezcla
quién lanza con cuándo); una temporada; extras con pocos BIP.
Uso: python3 mlb/src/mlb_pitch_entropy_by_inning_bip.py
Salida: docs/data/mlb_pitch_entropy_inning.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
PHASES=[("early","Temprana (1–3)"),("mid","Media (4–6)"),("late","Tardía (7–9)")]
def phase(inn):
    return "early" if inn<=3 else "mid" if inn<=6 else "late" if inn<=9 else None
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
    per=defaultdict(lambda:{"phases":{k:Counter() for k,_ in PHASES},
                            "xw":{k:[] for k,_ in PHASES},"total":Counter()})
    league_inn=defaultdict(Counter); league_inn_xw=defaultdict(list)
    league_phase={k:Counter() for k,_ in PHASES}
    league_phase_xw={k:[] for k,_ in PHASES}
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None: columns=reader.fieldnames
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                inn=num(r.get("inning"))
                if not r.get("pitch_type") or not r.get("pitcher") \
                        or inn is None or inn<1:
                    excluded["sin_tipo_pitcher_o_entrada"]+=1; continue
                inn=int(inn); key=str(inn) if inn<=9 else "10+"
                league_inn[key][r["pitch_type"]]+=1
                xw=num(r.get("estimated_woba_using_speedangle"))
                if xw is not None: league_inn_xw[key].append(xw)
                ph=phase(inn)
                if ph is None: continue
                a=per[r["pitcher"]]
                a["phases"][ph][r["pitch_type"]]+=1; a["total"][r["pitch_type"]]+=1
                league_phase[ph][r["pitch_type"]]+=1
                if xw is not None:
                    a["xw"][ph].append(xw); league_phase_xw[ph].append(xw)
    by_inning=[row(f"Entrada {k}",k,league_inn[k],league_inn_xw[k])
               for k in [str(i) for i in range(1,10)]+["10+"] if league_inn[k]]
    league=[row(label,k,league_phase[k],league_phase_xw[k]) for k,label in PHASES]
    pitchers=[]
    for pid,a in per.items():
        n=sum(a["total"].values())
        if n<300: continue
        rec={"pitcher_id":pid,"name":names.get(pid,pid),"bip_1_9":n,
             "entropy_all":round(entropy(a["total"]),3)}
        for k,_ in PHASES:
            c=a["phases"][k]; bn=sum(c.values())
            rec[f"bip_{k}"]=bn
            rec[f"entropy_{k}"]=round(entropy(c),3) if bn>=50 else None
            rec[f"xwoba_{k}"]=round(statistics.mean(a["xw"][k]),3) \
                if len(a["xw"][k])>=50 else None
        rec["delta_late_early"]=(round(rec["entropy_late"]-rec["entropy_early"],3)
            if rec["entropy_late"] is not None and rec["entropy_early"] is not None
            else None)
        rec["xwoba_delta_late_early"]=(
            round(rec["xwoba_late"]-rec["xwoba_early"],3)
            if rec["xwoba_late"] is not None and rec["xwoba_early"] is not None
            else None)
        pitchers.append(rec)
    pitchers.sort(key=lambda r:-(r["delta_late_early"]
                                if r["delta_late_early"] is not None else -9))
    qualified=[r for r in pitchers if r["delta_late_early"] is not None]
    corrs=[]
    for key,label in (("entropy_early","Entropía temprana vs xwOBA permitido"),
                      ("entropy_mid","Entropía media vs xwOBA permitido"),
                      ("entropy_late","Entropía tardía vs xwOBA permitido")):
        r,n=corr([(p[key],p["xwoba_"+key.split("_",1)[1]]) for p in pitchers])
        corrs.append({"group":label,"key":key,"r":r,"pitchers":n})
    r,n=corr([(p["delta_late_early"],p["xwoba_delta_late_early"]) for p in pitchers])
    corrs.append({"group":"Δ entropía (tardía−temprana) vs Δ xwOBA","key":"delta",
                  "r":r,"pitchers":n})
    r,n=corr([(p["entropy_early"],p["entropy_late"]) for p in pitchers])
    corrs.append({"group":"Entropía temprana vs tardía (persistencia)",
                  "key":"persist","r":r,"pitchers":n})
    by_delta=[]
    for label,lo,hi in (("Δ < −0.10 bits",-9,-0.10),("Δ −0.10 a 0",-0.10,0),
                        ("Δ 0 a 0.10",0,0.10),("Δ 0.10+ bits",0.10,9)):
        sel=[x for x in qualified if lo<=x["delta_late_early"]<hi]
        if sel:
            by_delta.append({"group":label,"pitchers":len(sel),
              "delta_mean":round(statistics.mean(x["delta_late_early"] for x in sel),3),
              "entropy_early":round(statistics.mean(x["entropy_early"] for x in sel),3),
              "entropy_late":round(statistics.mean(x["entropy_late"] for x in sel),3),
              "xwoba_delta":round(statistics.mean(x["xwoba_delta_late_early"]
                                  for x in sel
                                  if x["xwoba_delta_late_early"] is not None),3)})
    bip_total=sum(sum(c.values()) for c in league_inn.values())
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026 + leaderboard arsenal (nombres)",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip_total,"columns":len(columns),
      "pitchers_qualified":len(pitchers),"pitchers_delta":len(qualified),
      "excluded":dict(excluded),
      "limit_label":"Entropía por entrada al contacto (BIP-condicional: sin whiffs/K/BB), distinta de 191/195 (global), 199/203 (conteo) y 187 (mezcla por conteo). Composición: abridores temprano, relevistas tarde. Mín. 300 BIP (1–9) y 50 por fase; una temporada.",
      "method":"Liga por entrada 1–9 y 10+; fases temprana/media/tardía por lanzador, Δ tardía−temprana vs Δ xwOBA permitido y persistencia."},
      "by_inning":by_inning,"league":league,"by_delta":by_delta,
      "correlations":corrs,"pitchers":pitchers}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("total",total,"bip",bip_total,"pitchers",len(pitchers),
          "delta",len(qualified),excluded)
    print(by_inning); print(league); print(by_delta); print(corrs)
    print(pitchers[:5]); print(pitchers[-5:])
    print("->",dest)
if __name__=="__main__": main()
