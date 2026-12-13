#!/usr/bin/env python3
"""
Entropía de la mezcla: BASES x DIFERENCIA DE MARCADOR, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: la pieza pedida outs x marcador YA existe (251;
243 conteo x outs, 247 bases x outs, 255 entrada x marcador), así que se
pivota a bases x marcador, cruce no publicado: 8 estados de bases
(on_1b/on_2b/on_3b) x 7 bandas de bat_score_diff, pools vacías / solo 1ª /
RISP y contraste RISP menos vacías por pool de marcador (cerrado |dif|<=1,
paliza a favor >=+5, paliza en contra <=-5) con interacción.
Signo = perspectiva del bateo (ganando por 5+ = lanza el equipo que
pierde por 5+). Límites: BIP-condicional (sin tomas/whiffs/K/BB); con
RISP y en paliza el BIP ya seleccionó bullpen/turno; una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_base_score_diff_bip.py
Salida: docs/data/mlb_pitch_entropy_base_score_diff.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
STATES=[((0,0,0),"Vacías"),((1,0,0),"Solo 1ª"),((0,1,0),"Solo 2ª"),
        ((0,0,1),"Solo 3ª"),((1,1,0),"1ª y 2ª"),((1,0,1),"1ª y 3ª"),
        ((0,1,1),"2ª y 3ª"),((1,1,1),"Bases llenas")]
BUCKETS=[("le_-5","Perdiendo por 5+ (≤−5)"),("-4_-2","Perdiendo 2–4"),
         ("-1","Perdiendo por 1"),("0","Empate"),("1","Ganando por 1"),
         ("2_4","Ganando 2–4"),("ge_5","Ganando por 5+ (≥+5)")]
POOLS=[("cerrado","Cerrado |dif|≤1",["-1","0","1"]),
       ("paliza_favor","Paliza a favor ≥+5",["ge_5"]),
       ("paliza_contra","Paliza en contra ≤−5",["le_-5"]),
       ("intermedia","Intermedia 2–4",["-4_-2","2_4"])]
GROUPS=[("vacias","Vacías",[(0,0,0)]),("solo_1b","Solo 1ª (sin RISP)",[(1,0,0)]),
        ("risp","RISP (2ª o 3ª)",[s for s,_ in STATES if s[1] or s[2]])]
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
    by_state=defaultdict(Counter); by_bucket=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"on_1b","on_2b","on_3b","bat_score_diff","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                diff=num(r.get("bat_score_diff"))
                if diff is None: excluded["sin_diferencia"]+=1; continue
                st=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,
                    1 if r.get("on_3b") else 0)
                b,pt=bucket(diff),r["pitch_type"]
                cell[(st,b)][pt]+=1; by_state[st][pt]+=1; by_bucket[b][pt]+=1
                league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(st,b)].append(hr); lh.append(hr)
                if xw is not None: cx[(st,b)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    slab,blab=dict(STATES),dict(BUCKETS); cells=[]
    for st,_ in STATES:
        for b,_ in BUCKETS:
            rec=row(f"{slab[st]} · {blab[b]}",cell[(st,b)],cx[(st,b)],ch[(st,b)])
            rec.update({"base_state":slab[st],"runners":sum(st),
                        "risp":bool(st[1] or st[2]),"score_bucket":b,
                        "score_label":blab[b],"small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_rows=[]
    for st,_ in STATES:
        xs=[x for b,_ in BUCKETS for x in cx[(st,b)]]; hs=[x for b,_ in BUCKETS for x in ch[(st,b)]]
        rec=row(slab[st],by_state[st],xs,hs)
        rec.update({"base_state":slab[st],"runners":sum(st),"risp":bool(st[1] or st[2])})
        state_rows.append(rec)
    bucket_rows=[]
    for b,_ in BUCKETS:
        xs=[x for st,_ in STATES for x in cx[(st,b)]]; hs=[x for st,_ in STATES for x in ch[(st,b)]]
        rec=row(blab[b],by_bucket[b],xs,hs)
        rec.update({"score_bucket":b,"score_label":blab[b]}); bucket_rows.append(rec)
    def pooled(states,buckets):
        c=Counter(); xs=[]; hs=[]
        for st in states:
            for b in buckets:
                c.update(cell[(st,b)]); xs+=cx[(st,b)]; hs+=ch[(st,b)]
        return row("pool",c,xs,hs)
    pools=[]; gaps={}
    for pool_key,pool_lab,buckets in POOLS:
        recs={}
        for gkey,glab,states in GROUPS:
            rec=pooled(states,buckets); recs[gkey]=rec
            pools.append({"group":f"{pool_lab} · {glab}","pool":pool_key,
                          "pool_label":pool_lab,"base_group":gkey,
                          "base_group_label":glab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        gaps[pool_key]={
          "risp_menos_vacias":round(recs["risp"]["entropy_bits"]-recs["vacias"]["entropy_bits"],3),
          "solo_1b_menos_vacias":round(recs["solo_1b"]["entropy_bits"]-recs["vacias"]["entropy_bits"],3)}
    contrasts=[
      {"group":"Entropía RISP − vacías (bits)","key":"entropy_bits",
       "cerrado":gaps["cerrado"]["risp_menos_vacias"],
       "paliza_favor":gaps["paliza_favor"]["risp_menos_vacias"],
       "paliza_contra":gaps["paliza_contra"]["risp_menos_vacias"],
       "intermedia":gaps["intermedia"]["risp_menos_vacias"],
       "interaction_favor_menos_cerrado":round(gaps["paliza_favor"]["risp_menos_vacias"]-gaps["cerrado"]["risp_menos_vacias"],3),
       "interaction_contra_menos_cerrado":round(gaps["paliza_contra"]["risp_menos_vacias"]-gaps["cerrado"]["risp_menos_vacias"],3)},
      {"group":"Entropía solo 1ª − vacías (bits)","key":"entropy_bits",
       "cerrado":gaps["cerrado"]["solo_1b_menos_vacias"],
       "paliza_favor":gaps["paliza_favor"]["solo_1b_menos_vacias"],
       "paliza_contra":gaps["paliza_contra"]["solo_1b_menos_vacias"],
       "intermedia":gaps["intermedia"]["solo_1b_menos_vacias"],
       "interaction_favor_menos_cerrado":round(gaps["paliza_favor"]["solo_1b_menos_vacias"]-gaps["cerrado"]["solo_1b_menos_vacias"],3),
       "interaction_contra_menos_cerrado":round(gaps["paliza_contra"]["solo_1b_menos_vacias"]-gaps["cerrado"]["solo_1b_menos_vacias"],3)}]
    mid={"le_-5":-6,"-4_-2":-3,"-1":-1,"0":0,"1":1,"2_4":3,"ge_5":6}
    corrs=[]
    for name,pairs in (("Corredores vs entropía (celdas)",
                        [(c["runners"],c["entropy_bits"]) for c in cells]),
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
      "pivot_note":"Outs x marcador ya publicado como pieza 251; pivote a bases x marcador.",
      "limit_label":"PIVOTE DECLARADO: outs x marcador ya existe (251; 243 conteo x outs, 247 bases x outs, 255 entrada x marcador). Aquí 8 estados de bases x 7 bandas de diferencia (perspectiva del bateo), BIP-condicional (sin tomas/whiffs/K/BB). Con RISP y en paliza el BIP ya seleccionó bullpen/turno; una temporada.",
      "method":"H(tipo) en bases x banda con composición/xwOBA/HR; pools vacías/solo 1ª/RISP x cerrado/paliza con signo/intermedia; contraste RISP menos vacías e interacción paliza menos cerrado; celdas <500 BIP marcadas chicas."},
      "league":league_row,"cells":cells,"by_state":state_rows,
      "by_bucket":bucket_rows,"pools":pools,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_base_score_diff.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded))
    print(league_row); print(cells); print(state_rows); print(bucket_rows)
    print(pools); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
