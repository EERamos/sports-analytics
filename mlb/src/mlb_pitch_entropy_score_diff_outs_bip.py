#!/usr/bin/env python3
"""
Entropía de la mezcla: DIFERENCIA DE MARCADOR x OUTS, BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: bat_score_diff/outs_when_up en las 119 columnas;
219 marcador marginal (bandas <=-5..>=+5, perspectiva del bateo),
215/243/247 outs/conteo/bases x outs. Aquí la interacción completa
7 bandas de marcador x 0/1/2 outs al contacto, contraste pre-declarado:
paliza (|dif|>=5, con signo) y cerrado (|dif|<=1) por outs, e interacción
2 outs menos 0. Ojo: bat_score_diff es del bateo; para el lanzador el
signo se invierte (ganando por 5+ = lanzador perdiendo por 5+).
Límites: BIP-condicional (sin tomas/whiffs/K/BB: en paliza el BIP ya
seleccionó turno/conteo/entrada); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_score_diff_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_score_diff_outs.json · Solo stdlib.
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
    by_bucket=defaultdict(Counter); by_outs=defaultdict(Counter); league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None; diff_checked=0; diff_mismatch=0
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"bat_score","fld_score","bat_score_diff","outs_when_up","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                bat,fld,diff=num(r.get("bat_score")),num(r.get("fld_score")),num(r.get("bat_score_diff"))
                o=num(r.get("outs_when_up"))
                if diff is None: excluded["sin_diferencia"]+=1; continue
                if o is None or not (0<=o<=2): excluded["sin_outs_validos"]+=1; continue
                if bat is not None and fld is not None:
                    diff_checked+=1
                    if abs((bat-fld)-diff)>0.01: diff_mismatch+=1
                b=bucket(diff); o=int(o); pt=r["pitch_type"]
                cell[(b,o)][pt]+=1; by_bucket[b][pt]+=1; by_outs[o][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(b,o)].append(hr); lh.append(hr)
                if xw is not None: cx[(b,o)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    lab=dict(BUCKETS); cells=[]
    for b,_ in BUCKETS:
        for o in range(3):
            rec=row(f"{lab[b]} · {o} out{'s' if o!=1 else ''}",cell[(b,o)],cx[(b,o)],ch[(b,o)])
            rec.update({"score_bucket":b,"score_label":lab[b],"outs":o,
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    bucket_rows=[]
    for b,_ in BUCKETS:
        xs=[x for o in range(3) for x in cx[(b,o)]]; hs=[x for o in range(3) for x in ch[(b,o)]]
        rec=row(lab[b],by_bucket[b],xs,hs); rec.update({"score_bucket":b,"score_label":lab[b]})
        bucket_rows.append(rec)
    outs_rows=[]
    for o in range(3):
        xs=[x for b,_ in BUCKETS for x in cx[(b,o)]]; hs=[x for b,_ in BUCKETS for x in ch[(b,o)]]
        rec=row(f"{o} out{'s' if o!=1 else ''}",by_outs[o],xs,hs); rec["outs"]=o; outs_rows.append(rec)
    def pooled(buckets,o):
        c=Counter(); xs=[]; hs=[]
        for b in buckets: c.update(cell[(b,o)]); xs+=cx[(b,o)]; hs+=ch[(b,o)]
        return row("pool",c,xs,hs)
    phases=[]; gaps={}
    for o in range(3):
        recs={}
        for name,buckets in (("Cerrado |dif|≤1",["-1","0","1"]),
                             ("Paliza bateo ≥+5",["ge_5"]),
                             ("Paliza en contra ≤−5",["le_-5"]),
                             ("Paliza |dif|≥5",["le_-5","ge_5"])):
            rec=pooled(buckets,o); recs[name]=rec
            phases.append({"group":f"{o} out{'s' if o!=1 else ''} · {name}","outs":o,"phase":name,
                           **{k:v for k,v in rec.items() if k!="group"}})
        gaps[o]={name:round(recs[name]["entropy_bits"]-recs["Cerrado |dif|≤1"]["entropy_bits"],3)
                 for name in recs if name!="Cerrado |dif|≤1"}
    contrasts=[{"group":f"Entropía {name} − cerrado (bits)","key":"entropy_bits",
                "outs_0":gaps[0][name],"outs_1":gaps[1][name],"outs_2":gaps[2][name],
                "interaction_2outs_menos_0outs":round(gaps[2][name]-gaps[0][name],3)}
               for name in ("Paliza |dif|≥5","Paliza bateo ≥+5","Paliza en contra ≤−5")]
    mid={"le_-5":-6,"-4_-2":-3,"-1":-1,"0":0,"1":1,"2_4":3,"ge_5":6}
    corrs=[]
    for name,pairs in (("|Diferencia| vs entropía (celdas)",
                        [(abs(mid[c["score_bucket"]]),c["entropy_bits"]) for c in cells]),
                       ("Diferencia con signo vs entropía (celdas)",
                        [(mid[c["score_bucket"]],c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",
                        [(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "bat_score_diff_checked":diff_checked,"bat_score_diff_mismatch":diff_mismatch,
      "limit_label":"Interacción 7 bandas de diferencia (perspectiva del bateo; signo invertido para el lanzador) x outs al contacto (BIP-condicional: sin tomas/whiffs/K/BB), distinta de 219 (marcador marginal), 243 (conteo x outs) y 247 (bases x outs). En paliza el BIP ya seleccionó turno/entrada; una temporada.",
      "method":"H(tipo) en 7 bandas x 0/1/2 outs con composición/xwOBA/HR; contraste paliza (con y sin signo) menos cerrado |dif|<=1 por outs e interacción 2 outs menos 0; celdas <500 BIP marcadas chicas."},
      "league":league_row,"cells":cells,"by_bucket":bucket_rows,"by_outs":outs_rows,
      "phases":phases,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_score_diff_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"diff_checked",diff_checked,"mismatch",diff_mismatch)
    print(league_row); print(cells); print(bucket_rows); print(outs_rows)
    print(phases); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
