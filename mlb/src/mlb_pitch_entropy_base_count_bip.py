#!/usr/bin/env python3
"""
Entropía de la mezcla: ESTADO DE BASES x CONTEO, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: bases x outs ya existe (247; 243 conteo x outs,
251 marcador x outs, 259 bases x marcador, 263 conteo x marcador); aquí
8 estados de bases (on_1b/on_2b/on_3b) x 12 conteos (bolas 0-3 x strikes
0-2), cruce no publicado, pools por bases (vacías / solo 1ª / RISP con 2ª
o 3ª) x pool de strikes (0/1/2) y contraste RISP menos vacías por strikes
con interacción 2 menos 0 strikes.
Límites: BIP-condicional (sin tomas/whiffs/K/BB; el conteo del BIP ya
seleccionó contacto y con RISP también el turno); una temporada.
Uso: python3 mlb/src/mlb_pitch_entropy_base_count_bip.py
Salida: docs/data/mlb_pitch_entropy_base_count.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
STATES=[(0,0,0,"Vacías"),(1,0,0,"1ª"),(0,1,0,"2ª"),(0,0,1,"3ª"),
        (1,1,0,"1ª y 2ª"),(1,0,1,"1ª y 3ª"),(0,1,1,"2ª y 3ª"),(1,1,1,"Llenas")]
COUNTS=[(b,s) for b in range(4) for s in range(3)]
POOLS=[("vacias","Vacías",[(0,0,0)]),
       ("solo_1a","Solo 1ª",[(1,0,0)]),
       ("risp","RISP (2ª o 3ª)",[(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)])]
GROUPS=[("s0","0 strikes",[0]),("s1","1 strike",[1]),("s2","2 strikes",[2])]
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
    by_state=defaultdict(Counter); by_count=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"on_1b","on_2b","on_3b","balls","strikes","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                balls=num(r.get("balls")); strikes=num(r.get("strikes"))
                if balls is None or strikes is None or not (0<=balls<=3 and 0<=strikes<=2):
                    excluded["sin_conteo"]+=1; continue
                st=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                ct=(int(balls),int(strikes)); pt=r["pitch_type"]
                cell[(st,ct)][pt]+=1; by_state[st][pt]+=1; by_count[ct][pt]+=1
                league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(st,ct)].append(hr); lh.append(hr)
                if xw is not None: cx[(st,ct)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    slab={(a,b,c):lab for a,b,c,lab in STATES}; cells=[]; absent=[]
    for a,b,c,lab in STATES:
        st=(a,b,c)
        for ct in COUNTS:
            if sum(cell[(st,ct)].values())==0:
                absent.append({"group":f"{lab} · {ct[0]}-{ct[1]}","state":lab,
                               "count":f"{ct[0]}-{ct[1]}","absent":True,"bip":0}); continue
            rec=row(f"{lab} · {ct[0]}-{ct[1]}",cell[(st,ct)],cx[(st,ct)],ch[(st,ct)])
            rec.update({"state":lab,"state_code":f"{a}{b}{c}",
                        "runners":a+b+c,"risp":bool(b or c),
                        "count":f"{ct[0]}-{ct[1]}","balls":ct[0],"strikes":ct[1],
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_rows=[]
    for a,b,c,lab in STATES:
        st=(a,b,c)
        xs=[x for ct in COUNTS for x in cx[(st,ct)]]; hs=[x for ct in COUNTS for x in ch[(st,ct)]]
        rec=row(lab,by_state[st],xs,hs)
        rec.update({"state":lab,"state_code":f"{a}{b}{c}","runners":a+b+c,"risp":bool(b or c)})
        state_rows.append(rec)
    count_rows=[]
    for ct in COUNTS:
        xs=[x for a,b,c,_ in STATES for x in cx[((a,b,c),ct)]]
        hs=[x for a,b,c,_ in STATES for x in ch[((a,b,c),ct)]]
        rec=row(f"{ct[0]}-{ct[1]}",by_count[ct],xs,hs)
        rec.update({"count":f"{ct[0]}-{ct[1]}","balls":ct[0],"strikes":ct[1]})
        count_rows.append(rec)
    def pooled(states,strikes_list):
        c=Counter(); xs=[]; hs=[]
        for st in states:
            for ct in COUNTS:
                if ct[1] not in strikes_list: continue
                c.update(cell[(st,ct)]); xs+=cx[(st,ct)]; hs+=ch[(st,ct)]
        return row("pool",c,xs,hs)
    pools=[]; gaps={}
    recs_by_pool={}
    for pool_key,pool_lab,states in POOLS:
        recs={}
        for gkey,glab,strikes_list in GROUPS:
            rec=pooled(states,strikes_list); recs[gkey]=rec
            pools.append({"group":f"{pool_lab} · {glab}","pool":pool_key,
                          "pool_label":pool_lab,"strike_group":gkey,
                          "strike_group_label":glab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_pool[pool_key]=recs
    for gkey,glab,_ in GROUPS:
        gaps[gkey]={
          "risp_menos_vacias":round(recs_by_pool["risp"][gkey]["entropy_bits"]-recs_by_pool["vacias"][gkey]["entropy_bits"],3),
          "solo1a_menos_vacias":round(recs_by_pool["solo_1a"][gkey]["entropy_bits"]-recs_by_pool["vacias"][gkey]["entropy_bits"],3)}
    contrasts=[
      {"group":"Entropía RISP − vacías (bits)","key":"entropy_bits",
       "s0":gaps["s0"]["risp_menos_vacias"],"s1":gaps["s1"]["risp_menos_vacias"],
       "s2":gaps["s2"]["risp_menos_vacias"],
       "interaction_s2_menos_s0":round(gaps["s2"]["risp_menos_vacias"]-gaps["s0"]["risp_menos_vacias"],3)},
      {"group":"Entropía solo 1ª − vacías (bits)","key":"entropy_bits",
       "s0":gaps["s0"]["solo1a_menos_vacias"],"s1":gaps["s1"]["solo1a_menos_vacias"],
       "s2":gaps["s2"]["solo1a_menos_vacias"],
       "interaction_s2_menos_s0":round(gaps["s2"]["solo1a_menos_vacias"]-gaps["s0"]["solo1a_menos_vacias"],3)},
      {"group":"Entropía 2 strikes − 0 strikes por pool (bits)","key":"entropy_bits",
       "vacias":round(recs_by_pool["vacias"]["s2"]["entropy_bits"]-recs_by_pool["vacias"]["s0"]["entropy_bits"],3),
       "solo_1a":round(recs_by_pool["solo_1a"]["s2"]["entropy_bits"]-recs_by_pool["solo_1a"]["s0"]["entropy_bits"],3),
       "risp":round(recs_by_pool["risp"]["s2"]["entropy_bits"]-recs_by_pool["risp"]["s0"]["entropy_bits"],3)}]
    corrs=[]
    for name,pairs in (("Strikes vs entropía (celdas)",[(c["strikes"],c["entropy_bits"]) for c in cells]),
                       ("Corredores vs entropía (celdas)",[(c["runners"],c["entropy_bits"]) for c in cells]),
                       ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "absent_cells":absent,
      "small_cells":sum(1 for c in cells if c["small_cell"]),
      "limit_label":"Cruce bases (8 estados) x conteo (12), distinto de 243 (conteo x outs), 247 (bases x outs), 259 (bases x marcador) y 263 (conteo x marcador). BIP-condicional (sin tomas/whiffs/K/BB): el conteo observado ya seleccionó contacto y con RISP también el turno; una temporada.",
      "method":"H(tipo) en estado de bases x conteo con composición/xwOBA/HR; pools vacías/solo 1ª/RISP x 0/1/2 strikes; contraste RISP menos vacías por strikes e interacción 2 menos 0; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"by_state":state_rows,
      "by_count":count_rows,"pools":pools,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_base_count.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]))
    print(league_row); print(cells); print(state_rows); print(count_rows)
    print(pools); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
