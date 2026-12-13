#!/usr/bin/env python3
"""
Entropía de la mezcla: CONTEO x DIFERENCIA DE MARCADOR, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: conteo x outs ya existe (243; 247 bases x outs,
251 marcador x outs, 255 entrada x marcador, 259 bases x marcador); aquí
conteo (12: bolas 0-3 x strikes 0-2) x 7 bandas de bat_score_diff, cruce
no publicado, pools por strikes (0/1/2) x pool de marcador (cerrado
|dif|<=1, paliza a favor >=+5, paliza en contra <=-5, intermedia) y
contraste 2 strikes menos 0 strikes por pool con interacción.
Signo = perspectiva del bateo. Límites: BIP-condicional (sin tomas/whiffs/
K/BB; el conteo del BIP ya seleccionó contacto); una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_count_score_diff_bip.py
Salida: docs/data/mlb_pitch_entropy_count_score_diff.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
COUNTS=[(b,s) for b in range(4) for s in range(3)]
BUCKETS=[("le_-5","Perdiendo por 5+ (≤−5)"),("-4_-2","Perdiendo 2–4"),
         ("-1","Perdiendo por 1"),("0","Empate"),("1","Ganando por 1"),
         ("2_4","Ganando 2–4"),("ge_5","Ganando por 5+ (≥+5)")]
POOLS=[("cerrado","Cerrado |dif|≤1",["-1","0","1"]),
       ("paliza_favor","Paliza a favor ≥+5",["ge_5"]),
       ("paliza_contra","Paliza en contra ≤−5",["le_-5"]),
       ("intermedia","Intermedia 2–4",["-4_-2","2_4"])]
GROUPS=[("s0","0 strikes",[0]),("s1","1 strike",[1]),("s2","2 strikes",[2])]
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
    by_count=defaultdict(Counter); by_bucket=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"balls","strikes","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                diff=num(r.get("bat_score_diff")); balls=num(r.get("balls")); strikes=num(r.get("strikes"))
                if diff is None: excluded["sin_diferencia"]+=1; continue
                if balls is None or strikes is None or not (0<=balls<=3 and 0<=strikes<=2):
                    excluded["sin_conteo"]+=1; continue
                ct=(int(balls),int(strikes)); b,pt=bucket(diff),r["pitch_type"]
                cell[(ct,b)][pt]+=1; by_count[ct][pt]+=1; by_bucket[b][pt]+=1
                league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(ct,b)].append(hr); lh.append(hr)
                if xw is not None: cx[(ct,b)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    blab=dict(BUCKETS); cells=[]
    for ct in COUNTS:
        for b,_ in BUCKETS:
            rec=row(f"{ct[0]}-{ct[1]} · {blab[b]}",cell[(ct,b)],cx[(ct,b)],ch[(ct,b)])
            rec.update({"count":f"{ct[0]}-{ct[1]}","balls":ct[0],"strikes":ct[1],
                        "score_bucket":b,"score_label":blab[b],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    count_rows=[]
    for ct in COUNTS:
        xs=[x for b,_ in BUCKETS for x in cx[(ct,b)]]; hs=[x for b,_ in BUCKETS for x in ch[(ct,b)]]
        rec=row(f"{ct[0]}-{ct[1]}",by_count[ct],xs,hs)
        rec.update({"count":f"{ct[0]}-{ct[1]}","balls":ct[0],"strikes":ct[1]})
        count_rows.append(rec)
    bucket_rows=[]
    for b,_ in BUCKETS:
        xs=[x for ct in COUNTS for x in cx[(ct,b)]]; hs=[x for ct in COUNTS for x in ch[(ct,b)]]
        rec=row(blab[b],by_bucket[b],xs,hs)
        rec.update({"score_bucket":b,"score_label":blab[b]}); bucket_rows.append(rec)
    def pooled(strikes_list,buckets):
        c=Counter(); xs=[]; hs=[]
        for ct in COUNTS:
            if ct[1] not in strikes_list: continue
            for b in buckets:
                c.update(cell[(ct,b)]); xs+=cx[(ct,b)]; hs+=ch[(ct,b)]
        return row("pool",c,xs,hs)
    pools=[]; gaps={}
    for pool_key,pool_lab,buckets in POOLS:
        recs={}
        for gkey,glab,strikes_list in GROUPS:
            rec=pooled(strikes_list,buckets); recs[gkey]=rec
            pools.append({"group":f"{pool_lab} · {glab}","pool":pool_key,
                          "pool_label":pool_lab,"strike_group":gkey,
                          "strike_group_label":glab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        gaps[pool_key]={
          "s2_menos_s0":round(recs["s2"]["entropy_bits"]-recs["s0"]["entropy_bits"],3),
          "s1_menos_s0":round(recs["s1"]["entropy_bits"]-recs["s0"]["entropy_bits"],3)}
    contrasts=[
      {"group":"Entropía 2 strikes − 0 strikes (bits)","key":"entropy_bits",
       "cerrado":gaps["cerrado"]["s2_menos_s0"],
       "paliza_favor":gaps["paliza_favor"]["s2_menos_s0"],
       "paliza_contra":gaps["paliza_contra"]["s2_menos_s0"],
       "intermedia":gaps["intermedia"]["s2_menos_s0"],
       "interaction_favor_menos_cerrado":round(gaps["paliza_favor"]["s2_menos_s0"]-gaps["cerrado"]["s2_menos_s0"],3),
       "interaction_contra_menos_cerrado":round(gaps["paliza_contra"]["s2_menos_s0"]-gaps["cerrado"]["s2_menos_s0"],3)},
      {"group":"Entropía 1 strike − 0 strikes (bits)","key":"entropy_bits",
       "cerrado":gaps["cerrado"]["s1_menos_s0"],
       "paliza_favor":gaps["paliza_favor"]["s1_menos_s0"],
       "paliza_contra":gaps["paliza_contra"]["s1_menos_s0"],
       "intermedia":gaps["intermedia"]["s1_menos_s0"],
       "interaction_favor_menos_cerrado":round(gaps["paliza_favor"]["s1_menos_s0"]-gaps["cerrado"]["s1_menos_s0"],3),
       "interaction_contra_menos_cerrado":round(gaps["paliza_contra"]["s1_menos_s0"]-gaps["cerrado"]["s1_menos_s0"],3)}]
    mid={"le_-5":-6,"-4_-2":-3,"-1":-1,"0":0,"1":1,"2_4":3,"ge_5":6}
    corrs=[]
    for name,pairs in (("Strikes vs entropía (celdas)",[(c["strikes"],c["entropy_bits"]) for c in cells]),
                       ("Diferencia con signo vs entropía (celdas)",[(mid[c["score_bucket"]],c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "limit_label":"Cruce conteo (12) x marcador (7 bandas, perspectiva del bateo), distinto de 243 (conteo x outs), 251 (marcador x outs), 255 (entrada x marcador) y 259 (bases x marcador). BIP-condicional (sin tomas/whiffs/K/BB): el conteo observado ya seleccionó contacto; una temporada.",
      "method":"H(tipo) en conteo x banda con composición/xwOBA/HR; pools 0/1/2 strikes x cerrado/paliza con signo/intermedia; contraste 2 strikes menos 0 e interacción paliza menos cerrado; celdas <500 BIP marcadas chicas."},
      "league":league_row,"cells":cells,"by_count":count_rows,
      "by_bucket":bucket_rows,"pools":pools,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_count_score_diff.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded))
    print(league_row); print(cells); print(count_rows); print(bucket_rows)
    print(pools); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
