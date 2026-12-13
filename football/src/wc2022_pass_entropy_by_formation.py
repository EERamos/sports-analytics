#!/usr/bin/env python3
"""
Entropía del pase POR FORMACIÓN activa StatsBomb — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 28 fue formaciones (minutos/xG), 212 entropía por equipo,
216 jugador, 220 posición exacta. Aquí cada pase se atribuye a la formación
activa de su equipo (Starting XI + Tactical Shift, como en 28) y se mide
H(origen,destino) 3x3 y H(destino|origen) por dibujo y por línea defensiva.
Límites: dibujo nominal registrado, no posiciones medias (un 4-3-3 que defiende
4-5-1 cuenta 4-3-3); n muy desigual (entropía crece con n) y selección de
equipos/estado del marcador confunde; canales sin izquierda/derecha del campo;
un torneo; abierto no es bueno; asociación.
Uso: python3 football/src/wc2022_pass_entropy_by_formation.py
Salida: docs/data/wc2022_pass_entropy_formation.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def label(f): return "-".join(str(f))
def entropy(counter):
    n=sum(counter.values())
    return -sum((c/n)*math.log2(c/n) for c in counter.values() if c>0) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel):
    joint=Counter((r["oz"],r["dz"]) for r in sel)
    orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); cond=hj-ho
    top=joint.most_common(1)[0]
    return {"passes":len(sel),"joint_entropy_bits":round(hj,3),
      "effective_cells":round(2**hj,1),"origin_entropy_bits":round(ho,3),
      "dest_entropy_bits":round(hd,3),"cond_entropy_bits":round(cond,3),
      "mutual_info_bits":round(hd-cond,3),"cells_used":len(joint),
      "top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter(); starts=Counter(); shifts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]
        ev.sort(key=lambda e:e["index"])
        active={}; seg_idx=Counter()
        for e in ev:
            tn=e["type"]["name"]; team=e["team"]["name"]
            if tn=="Starting XI":
                active[team]=e["tactics"]["formation"]; starts[active[team]]+=1; continue
            if tn=="Tactical Shift":
                nf=e["tactics"]["formation"]; shifts["total"]+=1
                if nf!=active.get(team): shifts["cambia"]+=1
                active[team]=nf; seg_idx[team]+=1; continue
            if tn!="Pass": continue
            counts["passes"]+=1
            form=active.get(team)
            if form is None: counts["sin_formacion"]+=1; continue
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            if completed: counts["completed"]+=1
            rows.append({"team":team,"formation":label(form),"back":str(form)[0],
              "shifted":1 if seg_idx[team]>0 else 0,
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    league={"group":"Liga (todos)",**profile(rows)}
    fg=defaultdict(list)
    for r in rows: fg[r["formation"]].append(r)
    formations=[]
    for form,sel in fg.items():
        prof=profile(sel)
        formations.append({"formation":form,"group":form,"back_line":form[0],
          "starts":starts[int(form.replace("-",""))],
          "teams":len({r["team"] for r in sel}),
          "shifted_share":round(statistics.mean(r["shifted"] for r in sel),4),**prof,
          "excess_vs_league_bits":round(prof["joint_entropy_bits"]-league["joint_entropy_bits"],3)})
    formations.sort(key=lambda r:-r["joint_entropy_bits"])
    bg=defaultdict(list)
    for r in rows: bg[r["back"]].append(r)
    by_back=[{"group":f"Línea de {b}","back_line":b,**profile(bg[b])}
             for b in sorted(bg)]
    sg=defaultdict(list)
    for r in rows: sg["Tras cambio táctico" if r["shifted"] else "Dibujo inicial"].append(r)
    by_segment=[{"group":k,**profile(v)} for k,v in sg.items()]
    qualified=[f for f in formations if f["passes"]>=1000]
    corrs=[]
    for key,lab,ykey in (
        ("passes","Pases vs entropía conjunta (formaciones 1,000+)","joint_entropy_bits"),
        ("joint_entropy_bits","Entropía conjunta vs acierto","complete_pct"),
        ("cond_entropy_bits","Entropía condicional vs xT/pase","xt_per_pass"),
        ("excess_vs_league_bits","Exceso vs liga vs xT/pase","xt_per_pass")):
        r,n=corr([(p[key],p[ykey]) for p in qualified])
        corrs.append({"group":lab,"key":key,"r":r,"formations":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"formations":len(formations),
      "formations_qualified":len(qualified),"starts":sum(starts.values()),
      "tactical_shifts":dict(shifts),
      "limit_label":"Entropía por formación activa nominal (Starting XI + Tactical Shift), distinta de 28 (minutos/xG por formación), 212 (equipo), 216 (jugador) y 220 (posición). Dibujo registrado, no posiciones medias; n desigual y selección de equipos/estado confunden; periodo 5 excluido; abierto no es bueno.",
      "method":"Cada pase a la formación activa de su equipo; H(origen,destino) y H(destino|origen) 3x3 por formación, línea defensiva y segmento inicial/tras cambio; correlaciones entre formaciones 1,000+."},
      "league":league,"by_back_line":by_back,"by_segment":by_segment,
      "formations":formations,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_formation.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"league",league); print(by_back); print(by_segment)
    print(formations[:10]); print(formations[-5:]); print(corrs); print("->",dest)
if __name__=="__main__": main()
