#!/usr/bin/env python3
"""
Entropía del pase por POSICIÓN EN LA POSESIÓN y longitud — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: possession/possession_team en cada evento; 228 estado, 232
minuto, 236 interacción: ninguno usa la secuencia dentro de la posesión.
Aquí cada pase lleva su ordinal entre los pases de su posesión (1º,2º,...)
y la longitud total en pases de esa posesión. Contraste pre-declarado:
temprano (pases 1-2) vs tarde (6+) dentro de posesiones largas (8+ pases),
para no confundir posición con supervivencia de la posesión.
Límites: la longitud total es información futura (selección: las posesiones
largas sobreviven porque no se perdió el balón); posición mezcla zona y
estado; un torneo; abierto no es bueno.
Uso: python3 football/src/wc2022_pass_entropy_possession_sequence.py
Salida: docs/data/wc2022_pass_entropy_possession.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
POS=[("1º pase",1,1),("2º",2,2),("3º",3,3),("4º–5º",4,5),("6º–9º",6,9),("10º+",10,999)]
LEN=[("1 pase",1,1),("2",2,2),("3–4",3,4),("5–7",5,7),("8–11",8,11),("12+",12,999)]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def band(v,bands):
    for lab,lo,hi in bands:
        if lo<=v<=hi: return lab
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"joint_entropy_bits":round(hj,3),"effective_cells":round(2**hj,1),
      "origin_entropy_bits":round(ho,3),"dest_entropy_bits":round(hd,3),
      "cond_entropy_bits":round(hj-ho,3),"mutual_info_bits":round(hd-(hj-ho),3),
      "cells_used":len(joint),"top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0,
      "mean_position":round(statistics.mean(r["pos"] for r in sel),2),
      "mean_possession_passes":round(statistics.mean(r["plen"] for r in sel),2),
      "teams":len({r["team"] for r in sel})}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter(); possessions=set()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        assert all("possession" in e for e in ev)
        passes=[e for e in ev if e["type"]["name"]=="Pass"]
        plen=Counter(e["possession"] for e in passes); seen=Counter()
        for e in passes:
            pid=e["possession"]; seen[pid]+=1; possessions.add((m["match_id"],pid))
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p; counts["passes"]+=1
            rows.append({"team":e["team"]["name"],"pos":seen[pid],"plen":plen[pid],
              "pos_band":band(seen[pid],POS),"len_band":band(plen[pid],LEN),
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    league={"group":"Liga (todos)",**profile(rows)}
    by_pos=[{"group":lab,"pos_band":lab,**profile([r for r in rows if r["pos_band"]==lab])} for lab,_,_ in POS]
    by_len=[{"group":f"Posesión de {lab}","len_band":lab,**profile([r for r in rows if r["len_band"]==lab])} for lab,_,_ in LEN]
    cells=[]
    for llab,_,_ in LEN:
        for plab,_,_ in POS:
            sel=[r for r in rows if r["len_band"]==llab and r["pos_band"]==plab]
            if len(sel)>=200: cells.append({"group":f"{llab} · {plab}","len_band":llab,"pos_band":plab,**profile(sel)})
    # Contraste pre-declarado dentro de posesiones largas (8+): temprano 1-2 vs medio 3-5 vs tarde 6+
    phases=[]
    for lab,pred in (("Larga 8+ · temprano (1º–2º)",lambda r:r["plen"]>=8 and r["pos"]<=2),
                     ("Larga 8+ · medio (3º–5º)",lambda r:r["plen"]>=8 and 3<=r["pos"]<=5),
                     ("Larga 8+ · tarde (6º+)",lambda r:r["plen"]>=8 and r["pos"]>=6),
                     ("Corta 1–4 · todos",lambda r:r["plen"]<=4),
                     ("Media 5–7 · temprano (1º–2º)",lambda r:5<=r["plen"]<=7 and r["pos"]<=2),
                     ("Media 5–7 · tarde (4º+)",lambda r:5<=r["plen"]<=7 and r["pos"]>=4)):
        sel=[r for r in rows if pred(r)]; phases.append({"group":lab,**profile(sel)})
    P={x["group"]:x for x in phases}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1)):
        contrasts.append({"group":lab,"key":key,
          "larga_tarde_menos_temprano":round(scale*(P["Larga 8+ · tarde (6º+)"][key]-P["Larga 8+ · temprano (1º–2º)"][key]),3),
          "media_tarde_menos_temprano":round(scale*(P["Media 5–7 · tarde (4º+)"][key]-P["Media 5–7 · temprano (1º–2º)"][key]),3),
          "pos10_mas_menos_pos1":round(scale*(by_pos[-1][key]-by_pos[0][key]),3)})
    corrs=[]
    for lab,pairs in (("Posición media vs entropía (bandas de posición)",[(c["mean_position"],c["joint_entropy_bits"]) for c in by_pos]),
                      ("Longitud media vs entropía (bandas de longitud)",[(c["mean_possession_passes"],c["joint_entropy_bits"]) for c in by_len]),
                      ("Entropía vs acierto (celdas 200+)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in cells])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"possessions_with_pass":len(possessions),
      "limit_label":"Entropía por ordinal del pase dentro de su posesión y longitud total de la posesión, distinta de 228 (estado), 232 (minuto) y 236 (interacción). La longitud total es información futura: las posesiones largas sobreviven porque no se perdió el balón (selección). Periodo 5 excluido; abierto no es bueno.",
      "method":"Ordinal entre pases de la posesión StatsBomb (1º/2º/3º/4º–5º/6º–9º/10º+) y longitud en pases (1/2/3–4/5–7/8–11/12+); H(origen,destino) 3x3; contraste temprano vs tarde dentro de posesiones de 8+ y de 5–7 pases."},
      "league":league,"by_position":by_pos,"by_length":by_len,"cells":cells,
      "phases":phases,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(possessions),league); print(by_pos); print(by_len); print(phases); print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
