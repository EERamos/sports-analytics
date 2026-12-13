#!/usr/bin/env python3
"""
Entropía de la mezcla: FASE DE ENTRADA x ESTADO DE BASES, BIP — 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: 207 entrada marginal, 211 bases marginal, 247 bases x
outs, 255 entrada x marcador, 259 bases x marcador, 267 bases x conteo;
aquí fase (1-3/4-6/7-9/10+) x 8 estados de bases (on_1b/on_2b/on_3b),
cruce no publicado, pools por bases (vacías / solo 1ª / RISP) x fase y
contraste RISP menos vacías por fase con interacción 7-9 menos 1-3;
extras 10+ aparte por celda chica (ghost runner declarado).
Límites: BIP-condicional (sin tomas/whiffs/K/BB; tarde y con RISP el BIP
ya seleccionó bullpen/turno); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_inning_base_bip.py
Salida: docs/data/mlb_pitch_entropy_inning_base.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
PHASES=[("1_3","Entradas 1–3"),("4_6","Entradas 4–6"),
        ("7_9","Entradas 7–9"),("10p","Extras 10+")]
STATES=[(0,0,0,"Vacías"),(1,0,0,"1ª"),(0,1,0,"2ª"),(0,0,1,"3ª"),
        (1,1,0,"1ª y 2ª"),(1,0,1,"1ª y 3ª"),(0,1,1,"2ª y 3ª"),(1,1,1,"Llenas")]
POOLS=[("vacias","Vacías",[(0,0,0)]),
       ("solo_1a","Solo 1ª",[(1,0,0)]),
       ("risp","RISP (2ª o 3ª)",[(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)])]
def phase(i):
    return "1_3" if i<=3 else "4_6" if i<=6 else "7_9" if i<=9 else "10p"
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
    by_phase=defaultdict(Counter); by_state=defaultdict(Counter)
    league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"inning","on_1b","on_2b","on_3b","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                inn=num(r.get("inning"))
                if inn is None or inn<1:
                    excluded["sin_entrada"]+=1; continue
                ph=phase(int(inn))
                st=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                pt=r["pitch_type"]
                cell[(ph,st)][pt]+=1; by_phase[ph][pt]+=1; by_state[st][pt]+=1
                league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(ph,st)].append(hr); lh.append(hr)
                if xw is not None: cx[(ph,st)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]; absent=[]
    for ph,plab in PHASES:
        for a,b,c,lab in STATES:
            st=(a,b,c)
            if sum(cell[(ph,st)].values())==0:
                absent.append({"group":f"{plab} · {lab}","phase":ph,"state":lab,
                               "absent":True,"bip":0}); continue
            rec=row(f"{plab} · {lab}",cell[(ph,st)],cx[(ph,st)],ch[(ph,st)])
            rec.update({"phase":ph,"phase_label":plab,"state":lab,"state_code":f"{a}{b}{c}",
                        "runners":a+b+c,"risp":bool(b or c),
                        "small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    phase_rows=[]
    for ph,plab in PHASES:
        xs=[x for a,b,c,_ in STATES for x in cx[(ph,(a,b,c))]]
        hs=[x for a,b,c,_ in STATES for x in ch[(ph,(a,b,c))]]
        rec=row(plab,by_phase[ph],xs,hs)
        rec.update({"phase":ph,"phase_label":plab})
        phase_rows.append(rec)
    state_rows=[]
    for a,b,c,lab in STATES:
        st=(a,b,c)
        xs=[x for ph,_ in PHASES for x in cx[(ph,st)]]; hs=[x for ph,_ in PHASES for x in ch[(ph,st)]]
        rec=row(lab,by_state[st],xs,hs)
        rec.update({"state":lab,"state_code":f"{a}{b}{c}","runners":a+b+c,"risp":bool(b or c)})
        state_rows.append(rec)
    def pooled(states,ph):
        c=Counter(); xs=[]; hs=[]
        for st in states:
            c.update(cell[(ph,st)]); xs+=cx[(ph,st)]; hs+=ch[(ph,st)]
        return row("pool",c,xs,hs)
    pools=[]; recs_by_pool={}
    for pool_key,pool_lab,states in POOLS:
        recs={}
        for ph,plab in PHASES:
            rec=pooled(states,ph); recs[ph]=rec
            pools.append({"group":f"{pool_lab} · {plab}","pool":pool_key,
                          "pool_label":pool_lab,"phase":ph,"phase_label":plab,
                          **{k:v for k,v in rec.items() if k!="group"}})
        recs_by_pool[pool_key]=recs
    gaps={}
    for ph,plab in PHASES:
        gaps[ph]={
          "risp_menos_vacias":round(recs_by_pool["risp"][ph]["entropy_bits"]-recs_by_pool["vacias"][ph]["entropy_bits"],3),
          "solo1a_menos_vacias":round(recs_by_pool["solo_1a"][ph]["entropy_bits"]-recs_by_pool["vacias"][ph]["entropy_bits"],3)}
    contrasts=[
      {"group":"Entropía RISP − vacías (bits)","key":"entropy_bits",
       "p1_3":gaps["1_3"]["risp_menos_vacias"],"p4_6":gaps["4_6"]["risp_menos_vacias"],
       "p7_9":gaps["7_9"]["risp_menos_vacias"],"p10p":gaps["10p"]["risp_menos_vacias"],
       "interaction_7_9_menos_1_3":round(gaps["7_9"]["risp_menos_vacias"]-gaps["1_3"]["risp_menos_vacias"],3)},
      {"group":"Entropía solo 1ª − vacías (bits)","key":"entropy_bits",
       "p1_3":gaps["1_3"]["solo1a_menos_vacias"],"p4_6":gaps["4_6"]["solo1a_menos_vacias"],
       "p7_9":gaps["7_9"]["solo1a_menos_vacias"],"p10p":gaps["10p"]["solo1a_menos_vacias"],
       "interaction_7_9_menos_1_3":round(gaps["7_9"]["solo1a_menos_vacias"]-gaps["1_3"]["solo1a_menos_vacias"],3)},
      {"group":"Entropía 7–9 − 1–3 por pool (bits)","key":"entropy_bits",
       "vacias":round(recs_by_pool["vacias"]["7_9"]["entropy_bits"]-recs_by_pool["vacias"]["1_3"]["entropy_bits"],3),
       "solo_1a":round(recs_by_pool["solo_1a"]["7_9"]["entropy_bits"]-recs_by_pool["solo_1a"]["1_3"]["entropy_bits"],3),
       "risp":round(recs_by_pool["risp"]["7_9"]["entropy_bits"]-recs_by_pool["risp"]["1_3"]["entropy_bits"],3)}]
    corrs=[]
    phase_idx={"1_3":1,"4_6":2,"7_9":3,"10p":4}
    for name,pairs in (("Fase vs entropía (celdas)",[(phase_idx[c["phase"]],c["entropy_bits"]) for c in cells]),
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
      "limit_label":"Cruce fase de entrada (1-3/4-6/7-9/10+) x bases (8 estados), distinto de 207/211 (marginales), 247 (bases x outs), 255 (entrada x marcador), 259 (bases x marcador) y 267 (bases x conteo). BIP-condicional (sin tomas/whiffs/K/BB): tarde y con RISP el BIP ya seleccionó bullpen/turno; extras 10+ con ghost runner y celdas chicas; una temporada.",
      "method":"H(tipo) en fase de entrada x estado de bases con composición/xwOBA/HR; pools vacías/solo 1ª/RISP x fase; contraste RISP menos vacías por fase e interacción 7-9 menos 1-3; celdas <500 BIP marcadas chicas y ausentes declaradas."},
      "league":league_row,"cells":cells,"by_phase":phase_rows,
      "by_state":state_rows,"pools":pools,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_inning_base.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded),"absent",len(absent),
          "small",sum(1 for c in cells if c["small_cell"]))
    print(league_row); print(cells); print(phase_rows); print(state_rows)
    print(pools); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
