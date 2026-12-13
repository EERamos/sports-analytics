#!/usr/bin/env python3
"""
Entropía de la mezcla: FASE DE ENTRADA x DIFERENCIA DE MARCADOR, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: inning y bat_score_diff en las 119 columnas (inning
1-13, extras 10+ con 1,464 BIP); 213 entrada marginal, 219 marcador
marginal, 251 marcador x outs. Aquí la interacción fase (1-3/4-6/7-9/10+)
x 7 bandas de marcador, contraste pre-declarado: paliza con signo menos
cerrado (|dif|<=1) por fase e interacción tarde (7-9) menos temprana
(1-3); extras aparte por celda chica. Signo = perspectiva del bateo
(ganando por 5+ = lanza el equipo que pierde por 5+).
Límites: BIP-condicional (sin tomas/whiffs/K/BB: tarde y en paliza el BIP
ya seleccionó bullpen/turno); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_score_diff_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_score_diff.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
PHASES=[("1_3","Entradas 1–3"),("4_6","Entradas 4–6"),
        ("7_9","Entradas 7–9"),("10p","Extras 10+")]
BUCKETS=[("le_-5","Perdiendo por 5+ (≤−5)"),("-4_-2","Perdiendo 2–4"),
         ("-1","Perdiendo por 1"),("0","Empate"),("1","Ganando por 1"),
         ("2_4","Ganando 2–4"),("ge_5","Ganando por 5+ (≥+5)")]
def phase(i):
    return "1_3" if i<=3 else "4_6" if i<=6 else "7_9" if i<=9 else "10p"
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
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def row(label,counter,xws,hrs):
    n=sum(counter.values()); h=entropy(counter); top=counter.most_common(1)[0]
    return {"group":label,"bip":n,"entropy_bits":round(h,3),"effective_types":round(2**h,2),
      "top_type":top[0],"top_share":round(top[1]/n,4),
      "mix":{k:round(v/n,4) for k,v in counter.most_common()},
      "xwoba":round(statistics.mean(xws),3) if xws else None,
      "hr_share":round(statistics.mean(hrs),4) if hrs else None}
def main():
    cell=defaultdict(Counter); cx=defaultdict(list); ch=defaultdict(list)
    by_phase=defaultdict(Counter); by_bucket=defaultdict(Counter)
    by_inning=defaultdict(Counter); league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None; inning_counts=Counter()
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"inning","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                diff=num(r.get("bat_score_diff")); inn=num(r.get("inning"))
                if diff is None: excluded["sin_diferencia"]+=1; continue
                if inn is None or inn<1: excluded["sin_entrada_valida"]+=1; continue
                inn=int(inn); inning_counts[inn]+=1
                ph,b,pt=phase(inn),bucket(diff),r["pitch_type"]
                cell[(ph,b)][pt]+=1; by_phase[ph][pt]+=1; by_bucket[b][pt]+=1
                by_inning[inn][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(ph,b)].append(hr); lh.append(hr)
                if xw is not None: cx[(ph,b)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    plab,blab=dict(PHASES),dict(BUCKETS); cells=[]
    for ph,_ in PHASES:
        for b,_ in BUCKETS:
            rec=row(f"{plab[ph]} · {blab[b]}",cell[(ph,b)],cx[(ph,b)],ch[(ph,b)])
            rec.update({"phase":ph,"phase_label":plab[ph],"score_bucket":b,
                        "score_label":blab[b],"small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    phase_rows=[]
    for ph,_ in PHASES:
        xs=[x for b,_ in BUCKETS for x in cx[(ph,b)]]; hs=[x for b,_ in BUCKETS for x in ch[(ph,b)]]
        rec=row(plab[ph],by_phase[ph],xs,hs)
        rec.update({"phase":ph,"phase_label":plab[ph]}); phase_rows.append(rec)
    bucket_rows=[]
    for b,_ in BUCKETS:
        xs=[x for ph,_ in PHASES for x in cx[(ph,b)]]; hs=[x for ph,_ in PHASES for x in ch[(ph,b)]]
        rec=row(blab[b],by_bucket[b],xs,hs)
        rec.update({"score_bucket":b,"score_label":blab[b]}); bucket_rows.append(rec)
    inning_rows=[]
    for inn in sorted(by_inning):
        rec=row(f"Entrada {inn}",by_inning[inn],[],[])
        rec.update({"inning":inn,"small_cell":bool(rec["bip"]<500)})
        inning_rows.append(rec)
    def pooled(ph,buckets):
        c=Counter(); xs=[]; hs=[]
        for b in buckets: c.update(cell[(ph,b)]); xs+=cx[(ph,b)]; hs+=ch[(ph,b)]
        return row("pool",c,xs,hs)
    phases=[]; gaps={}
    for ph,_ in PHASES:
        recs={}
        for name,buckets in (("Cerrado |dif|≤1",["-1","0","1"]),
                             ("Paliza bateo ≥+5",["ge_5"]),
                             ("Paliza en contra ≤−5",["le_-5"]),
                             ("Paliza |dif|≥5",["le_-5","ge_5"])):
            rec=pooled(ph,buckets); recs[name]=rec
            phases.append({"group":f"{plab[ph]} · {name}","phase":ph,
                           "phase_label":plab[ph],"pool":name,
                           **{k:v for k,v in rec.items() if k!="group"}})
        gaps[ph]={name:round(recs[name]["entropy_bits"]-recs["Cerrado |dif|≤1"]["entropy_bits"],3)
                  for name in recs if name!="Cerrado |dif|≤1"}
    contrasts=[{"group":f"Entropía {name} − cerrado (bits)","key":"entropy_bits",
                "entradas_1_3":gaps["1_3"][name],"entradas_4_6":gaps["4_6"][name],
                "entradas_7_9":gaps["7_9"][name],"extras_10p":gaps["10p"][name],
                "interaction_tarde_menos_temprana":round(gaps["7_9"][name]-gaps["1_3"][name],3)}
               for name in ("Paliza |dif|≥5","Paliza bateo ≥+5","Paliza en contra ≤−5")]
    mid={"le_-5":-6,"-4_-2":-3,"-1":-1,"0":0,"1":1,"2_4":3,"ge_5":6}
    phmid={"1_3":2,"4_6":5,"7_9":8,"10p":10}
    corrs=[]
    for name,pairs in (("Diferencia con signo vs entropía (celdas)",
                        [(mid[c["score_bucket"]],c["entropy_bits"]) for c in cells]),
                       ("Fase vs entropía (celdas sin extras)",
                        [(phmid[c["phase"]],c["entropy_bits"]) for c in cells if c["phase"]!="10p"]),
                       ("Entropía vs xwOBA (celdas)",
                        [(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "inning_counts":{str(k):v for k,v in sorted(inning_counts.items())},
      "limit_label":"Interacción fase de entrada (1-3/4-6/7-9/extras 10+) x 7 bandas de diferencia (perspectiva del bateo; signo invertido para el lanzador), BIP-condicional (sin tomas/whiffs/K/BB), distinta de 213 (entrada marginal), 219 (marcador marginal) y 251 (marcador x outs). Tarde y en paliza el BIP ya seleccionó bullpen/turno; extras celda chica; una temporada.",
      "method":"H(tipo) en fase x banda con composición/xwOBA/HR; contraste paliza (con y sin signo) menos cerrado |dif|<=1 por fase e interacción 7-9 menos 1-3; detalle por entrada exacta; celdas <500 BIP marcadas chicas."},
      "league":league_row,"cells":cells,"by_phase":phase_rows,
      "by_bucket":bucket_rows,"by_inning":inning_rows,"pools":phases,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_score_diff.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),dict(sorted(inning_counts.items())))
    print(league_row); print(cells); print(phase_rows); print(bucket_rows)
    print(phases); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
