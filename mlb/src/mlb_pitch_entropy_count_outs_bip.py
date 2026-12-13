#!/usr/bin/env python3
"""
Entropía de la mezcla: CONTEO × OUTS, BIP — MLB 2026.
Datos: Baseball Savant / Statcast, caché BIP-only 2026.
Verificación: balls/strikes/outs_when_up en las 119 columnas; la entropía
por conteo (lanzador/bateador) y por outs (215) fueron marginales. Aquí la
interacción completa 12 conteos × 0/1/2 outs al contacto, con contraste
pre-declarado: (2 strikes − conteo de bateador 2-0/3-0/3-1) por outs y su
diferencia entre 2 outs y 0 outs.
Límites: BIP-condicional (sin tomas/whiffs/K/BB: el conteo observado al
contacto ya seleccionó swing); una temporada; asociación.
Uso: python3 mlb/src/mlb_pitch_entropy_count_outs_bip.py
Salida: docs/data/mlb_pitch_entropy_count_outs.json · Solo stdlib.
"""
from __future__ import annotations
import csv, glob, gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"mlb"/"cache"
COUNTS=[(b,s) for b in range(4) for s in range(3)]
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
    by_count=defaultdict(Counter); by_outs=defaultdict(Counter); league=Counter(); lx=[]; lh=[]
    total=0; excluded=Counter(); columns=None
    for path in sorted(glob.glob(str(CACHE/"statcast_*.csv.gz"))):
        with gzip.open(path,"rt",encoding="utf-8") as f:
            reader=csv.DictReader(f)
            if columns is None:
                columns=reader.fieldnames
                assert {"balls","strikes","outs_when_up","pitch_type"} <= set(columns)
            for r in reader:
                total+=1
                if r["events"]=="sac_bunt": excluded["sac_bunt"]+=1; continue
                if not r.get("pitch_type"): excluded["sin_tipo"]+=1; continue
                b,s,o=num(r.get("balls")),num(r.get("strikes")),num(r.get("outs_when_up"))
                if b is None or s is None or o is None or not (0<=b<=3 and 0<=s<=2 and 0<=o<=2):
                    excluded["sin_conteo_u_outs_validos"]+=1; continue
                b,s,o=int(b),int(s),int(o); pt=r["pitch_type"]
                cell[(b,s,o)][pt]+=1; by_count[(b,s)][pt]+=1; by_outs[o][pt]+=1; league[pt]+=1
                xw=num(r.get("estimated_woba_using_speedangle")); hr=1 if r["events"]=="home_run" else 0
                ch[(b,s,o)].append(hr); lh.append(hr)
                if xw is not None: cx[(b,s,o)].append(xw); lx.append(xw)
    league_row=row("Liga (todos)",league,lx,lh)
    cells=[]
    for b,s in COUNTS:
        for o in range(3):
            rec=row(f"{b}-{s} · {o} out{'s' if o!=1 else ''}",cell[(b,s,o)],cx[(b,s,o)],ch[(b,s,o)])
            rec.update({"balls":b,"strikes":s,"outs":o,"count":f"{b}-{s}",
                        "excess_vs_league_bits":round(rec["entropy_bits"]-league_row["entropy_bits"],3)})
            cells.append(rec)
    count_rows=[]
    for b,s in COUNTS:
        xs=[x for o in range(3) for x in cx[(b,s,o)]]; hs=[x for o in range(3) for x in ch[(b,s,o)]]
        rec=row(f"Conteo {b}-{s}",by_count[(b,s)],xs,hs); rec.update({"balls":b,"strikes":s,"count":f"{b}-{s}"})
        count_rows.append(rec)
    outs_rows=[]
    for o in range(3):
        xs=[x for b,s in COUNTS for x in cx[(b,s,o)]]; hs=[x for b,s in COUNTS for x in ch[(b,s,o)]]
        rec=row(f"{o} out{'s' if o!=1 else ''}",by_outs[o],xs,hs); rec["outs"]=o; outs_rows.append(rec)
    # Contraste pre-declarado por outs: 2 strikes (0-2/1-2/2-2/3-2) vs bateador (2-0/3-0/3-1)
    def pooled(counts,o):
        c=Counter(); xs=[]; hs=[]
        for b,s in counts: c.update(cell[(b,s,o)]); xs+=cx[(b,s,o)]; hs+=ch[(b,s,o)]
        return row("pool",c,xs,hs)
    phases=[]; gaps={}
    for o in range(3):
        two=pooled([(0,2),(1,2),(2,2),(3,2)],o); hit=pooled([(2,0),(3,0),(3,1)],o); early=pooled([(0,0),(0,1),(1,0),(1,1)],o)
        for lab,rec in (("2 strikes",two),("Conteo de bateador",hit),("Temprano/neutro",early)):
            phases.append({"group":f"{o} out{'s' if o!=1 else ''} · {lab}","outs":o,"phase":lab,**{k:v for k,v in rec.items() if k!="group"}})
        gaps[o]=round(two["entropy_bits"]-hit["entropy_bits"],3)
    contrasts=[{"group":"Entropía 2 strikes − conteo de bateador (bits)","key":"entropy_bits",
                "outs_0":gaps[0],"outs_1":gaps[1],"outs_2":gaps[2],
                "interaction_2outs_menos_0outs":round(gaps[2]-gaps[0],3)}]
    corrs=[]
    for lab,pairs in (("Bolas vs entropía (celdas)",[(c["balls"],c["entropy_bits"]) for c in cells]),
                      ("Strikes vs entropía (celdas)",[(c["strikes"],c["entropy_bits"]) for c in cells]),
                      ("Outs vs entropía (celdas)",[(c["outs"],c["entropy_bits"]) for c in cells]),
                      ("Entropía vs xwOBA (celdas)",[(c["entropy_bits"],c["xwoba"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    bip=sum(league.values())
    assert sum(c["bip"] for c in cells)==bip
    out={"meta":{"source":"Baseball Savant / Statcast, caché BIP-only 2026",
      "license":"Statcast vía Baseball Savant; uso analítico con atribución.",
      "total_rows":total,"bip":bip,"columns":len(columns),"excluded":dict(excluded),
      "limit_label":"Interacción conteo×outs al contacto (BIP-condicional: sin tomas/whiffs/K/BB), distinta de las marginales por conteo y por outs (215). El conteo al contacto ya seleccionó swing; una temporada.",
      "method":"H(tipo) en 12 conteos × 0/1/2 outs con composición/xwOBA/HR; contraste 2 strikes vs conteo de bateador (2-0/3-0/3-1) por outs e interacción 2 outs menos 0 outs."},
      "league":league_row,"cells":cells,"by_count":count_rows,"by_outs":outs_rows,
      "phases":phases,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/mlb_pitch_entropy_count_outs.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(total,bip,len(columns),dict(excluded)); print(league_row); print(cells)
    print(count_rows); print(outs_rows); print(phases); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
