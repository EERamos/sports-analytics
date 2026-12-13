#!/usr/bin/env python3
"""
Entropía de la mezcla: ESTADO DE BASES x OUTS, BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación/pivote: on_1b/on_2b/on_3b/outs_when_up en las 119 columnas;
bases marginal y outs (215, cruce grueso vacías/corredores) y conteo x outs
(243) distintos. Aquí la interacción completa 8 estados x 0/1/2 outs al
contacto, contraste pre-declarado: RISP (2ª o 3ª) menos vacías por outs y
su diferencia 2 outs menos 0, más llenas menos vacías.
Límites: BIP-condicional (sin tomas/whiffs/K/BB: con RISP el BIP ya
seleccionó turno y conteo); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_base_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_base_outs.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
STATES=[(0,0,0,"Vacías"),(1,0,0,"1ª"),(0,1,0,"2ª"),(0,0,1,"3ª"),
        (1,1,0,"1ª y 2ª"),(1,0,1,"1ª y 3ª"),(0,1,1,"2ª y 3ª"),(1,1,1,"Llenas")]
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
    by_state=defaultdict(Counter); by_outs=defaultdict(Counter); league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"on_1b","on_2b","on_3b","outs_when_up","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                o=num(r.get("outs_when_up"))
                if o is None or not (0<=o<=2):
                    excluded["sin_outs_validos"]+=1; continue
                st=(1 if r.get("on_1b") else 0,1 if r.get("on_2b") else 0,1 if r.get("on_3b") else 0)
                o=int(o); pt=r["pitch_type"]
                cell[(st,o)][pt]+=1; by_state[st][pt]+=1; by_outs[o][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(st,o)].append(hr); lh.append(hr)
                if xw is not None: cx[(st,o)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    lab={s[:3]:s[3] for s in STATES}
    cells=[]
    for st in [s[:3] for s in STATES]:
        for o in range(3):
            rec=row(f"{lab[st]} · {o} out{'s' if o!=1 else ''}",cell[(st,o)],cx[(st,o)],ch[(st,o)])
            rec.update({"base_state":lab[st],"runners":sum(st),"risp":bool(st[1] or st[2]),
                        "outs":o,"small_cell":bool(rec["bip"]<500),
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    state_rows=[]
    for st in [s[:3] for s in STATES]:
        xs=[x for o in range(3) for x in cx[(st,o)]]; hs=[x for o in range(3) for x in ch[(st,o)]]
        rec=row(lab[st],by_state[st],xs,hs); rec.update({"base_state":lab[st],"runners":sum(st),"risp":bool(st[1] or st[2])})
        state_rows.append(rec)
    outs_rows=[]
    for o in range(3):
        xs=[x for st in lab for x in cx[(st,o)]]; hs=[x for st in lab for x in ch[(st,o)]]
        rec=row(f"{o} out{'s' if o!=1 else ''}",by_outs[o],xs,hs); rec["outs"]=o; outs_rows.append(rec)
    def pooled(states,o):
        c=Counter(); xs=[]; hs=[]
        for st in states: c.update(cell[(st,o)]); xs+=cx[(st,o)]; hs+=ch[(st,o)]
        return row("pool",c,xs,hs)
    risp=[st for st in lab if st[1] or st[2]]; empty=[(0,0,0)]; loaded=[(1,1,1)]; first=[(1,0,0)]
    phases=[]; gaps={}; lgaps={}
    for o in range(3):
        recs={}
        for name,states in (("Vacías",empty),("Solo 1ª",first),("RISP",risp),("Llenas",loaded)):
            rec=pooled(states,o); recs[name]=rec
            phases.append({"group":f"{o} out{'s' if o!=1 else ''} · {name}","outs":o,"phase":name,
                           **{k:v for k,v in rec.items() if k!="group"}})
        gaps[o]=round(recs["RISP"]["entropy_bits"]-recs["Vacías"]["entropy_bits"],3)
        lgaps[o]=round(recs["Llenas"]["entropy_bits"]-recs["Vacías"]["entropy_bits"],3)
    contrasts=[{"group":"Entropía RISP - vacías (bits)","key":"entropy_bits",
                "outs_0":gaps[0],"outs_1":gaps[1],"outs_2":gaps[2],
                "interaction_2outs_menos_0outs":round(gaps[2]-gaps[0],3)},
               {"group":"Entropía llenas - vacías (bits)","key":"entropy_bits",
                "outs_0":lgaps[0],"outs_1":lgaps[1],"outs_2":lgaps[2],
                "interaction_2outs_menos_0outs":round(lgaps[2]-lgaps[0],3)}]
    corrs=[]
    for name,pairs in (("Corredores vs entropía (celdas)",[(c["runners"],c["entropy_bits"]) for c in cells]),
                      ("Outs vs entropía (celdas)",[(c["outs"],c["entropy_bits"]) for c in cells]),
                      ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":name,"key":name,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "limit_label":"Interacción 8 estados de bases x outs al contacto (BIP-condicional: sin tomas/whiffs/K/BB), distinta de bases marginal, 215 (outs, cruce grueso) y 243 (conteo x outs). Con RISP el BIP ya seleccionó turno/conteo; una temporada.",
      "method":"H(tipo) en 8 estados x 0/1/2 outs con composición/xwOBA/HR; contraste RISP y llenas menos vacías por outs e interacción 2 outs menos 0; celdas <500 BIP marcadas chicas."},
      "league":league_row,"cells":cells,"by_state":state_rows,"by_outs":outs_rows,
      "phases":phases,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_base_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded)); print(league_row); print(cells)
    print(state_rows); print(outs_rows); print(phases); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
