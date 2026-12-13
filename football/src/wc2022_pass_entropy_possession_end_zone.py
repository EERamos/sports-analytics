#!/usr/bin/env python3
"""
Entropía del pase por ZONA DEL CENTROIDE DE LA POSESIÓN — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 244 origen (nacimiento), 264 ancho, 268 profundidad,
272 área, 276 área/pase, 280 perímetro, 284 forma; aquí el CENTROIDE medio
(x,y) de todos los puntos de pase (origen+destino) de la posesión, clasificado
en zona 3x3 (tercio x canal) y heredado por cada pase. No es el nacimiento ni
el rectángulo: es dónde vivió en promedio la posesión.
SELECCIÓN DECLARADA: el final total solo se conoce al final (look-ahead) y
mezcla tamaño/duración; se reportan pases/perímetro medianos por zona y
sensibilidades solo primer pase, posesiones 3+ pases, pools por tercio/canal
y cruce zona-tercio x tercio de nacimiento. Final de puntos de pase, no
de jugadores ni ocupación real.
Límites: un torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_end_zone.py
Salida: docs/data/wc2022_pass_entropy_possession_end_zone.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
ZONES=[(t,c) for t in THIRDS for c in CHANNELS]
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def entropy(c):
    n=sum(c.values()); return -sum((v/n)*math.log2(v/n) for v in c.values() if v) if n else None
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None,len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx,my=statistics.mean(xs),statistics.mean(ys)
    den=(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))**.5
    return (round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None),len(pairs)
def profile(sel,poss):
    joint=Counter((r["oz"],r["dz"]) for r in sel); orig=Counter(r["oz"] for r in sel); dest=Counter(r["dz"] for r in sel)
    hj,ho,hd=entropy(joint),entropy(orig),entropy(dest); top=joint.most_common(1)[0]
    return {"passes":len(sel),"possessions":len(poss),
      "passes_per_possession":round(len(sel)/len(poss),2) if poss else None,
      "end_x_median":round(statistics.median(p["cx"] for p in poss),1) if poss else None,
      "end_y_median":round(statistics.median(p["cy"] for p in poss),1) if poss else None,
      "perimeter_median":round(statistics.median(p["perim"] for p in poss)) if poss else None,
      "npass_median":round(statistics.median(p["npass"] for p in poss),1) if poss else None,
      "shot_possession_pct":round(statistics.mean(p["shot"] for p in poss),4) if poss else None,
      "xg_per_100_possessions":round(100*statistics.mean(p["xg"] for p in poss),2) if poss else None,
      "joint_entropy_bits":round(hj,3),"effective_cells":round(2**hj,1),
      "origin_entropy_bits":round(ho,3),"dest_entropy_bits":round(hd,3),
      "cond_entropy_bits":round(hj-ho,3),"mutual_info_bits":round(hd-(hj-ho),3),
      "cells_used":len(joint),"top_cell":f"{top[0][0]} → {top[0][1]}",
      "top_cell_share":round(top[1]/len(sel),4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "xt_per_pass":round(statistics.mean(r["xt"] for r in sel),4) or 0.0,
      "teams":len({r["team"] for r in sel})}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; possessions={}; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=sorted((e for e in ev if e.get("period",5)<5),key=lambda e:e["index"])
        by_poss=defaultdict(list)
        for e in ev: by_poss[(m["match_id"],e["possession"])].append(e)
        origin={}
        for pid,es in by_poss.items():
            passes=[e for e in es if e["type"]["name"]=="Pass"]
            xs=[]; ys=[]
            for e in passes:
                for pt in (e.get("location"),(e.get("pass") or {}).get("end_location")):
                    if pt: xs.append(pt[0]); ys.append(pt[1])
            pteam=es[0]["possession_team"]["name"] if es else None
            located=[e for e in es if e.get("location") and e["team"]["name"]==pteam]
            last=located[-1] if located else None
            if last: counts[f"end_event_{last['type']['name']}"]+=1
            cx=last["location"][0] if last else None; cy=last["location"][1] if last else None
            possessions[pid]={"shot":0,"xg":0.0,"cx":cx,"cy":cy,
              "perim":(2*((max(ys)-min(ys))+(max(xs)-min(xs)))) if xs else None,
              "npass":len(passes),
              "ethird":third(cx) if cx is not None else None,
              "echannel":channel(cy) if cy is not None else None}
            for e in es:
                if pid not in origin and e.get("location"):
                    loc=e["location"]; origin[pid]=(third(loc[0]),channel(loc[1]))
                if e["type"]["name"]=="Shot":
                    possessions[pid]["shot"]=1
                    possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); counts["passes"]+=1; ordinal[pid]+=1
            if pid not in origin: counts["sin_origen"]+=1; continue
            if possessions[pid]["ethird"] is None: counts["sin_zona_final"]+=1; continue
            ot,oc=origin[pid]; p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p
            rows.append({"team":e["team"]["name"],"pid":pid,
              "ethird":possessions[pid]["ethird"],"echannel":possessions[pid]["echannel"],
              "othird":ot,"ochannel":oc,"ordinal":ordinal[pid],"npass":possessions[pid]["npass"],
              "oz":f"{third(loc[0])} · {channel(loc[1])}","dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL, counts
    poss_with={r["pid"] for r in rows}
    def psel(sel): return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with])}
    by_zone=[]; first=[]; long_only=[]; by_third=[]; by_channel=[]; cells_origin=[]
    for t,c in ZONES:
        sel=[r for r in rows if r["ethird"]==t and r["echannel"]==c]
        if not sel: continue
        by_zone.append({"group":f"Final {t.lower()} · {c.lower()}","ethird":t,"echannel":c,**profile(sel,psel(sel))})
        s1=[r for r in sel if r["ordinal"]==1]
        first.append({"group":f"Final {t.lower()} · {c.lower()} · solo 1º pase","ethird":t,"echannel":c,**profile(s1,psel(s1))})
        s3=[r for r in sel if r["npass"]>=3]
        if s3: long_only.append({"group":f"Final {t.lower()} · {c.lower()} · posesión 3+ pases","ethird":t,"echannel":c,**profile(s3,psel(s3))})
    for t in THIRDS:
        sel=[r for r in rows if r["ethird"]==t]
        by_third.append({"group":f"Final tercio {t.lower()}","ethird":t,**profile(sel,psel(sel))})
        for ot in THIRDS:
            selt=[r for r in sel if r["othird"]==ot]
            if selt: cells_origin.append({"group":f"Final {t.lower()} · nace en {ot.lower()}","ethird":t,"origin_third":ot,**profile(selt,psel(selt))})
    for c in CHANNELS:
        sel=[r for r in rows if r["echannel"]==c]
        by_channel.append({"group":f"Final canal {c.lower()}","echannel":c,**profile(sel,psel(sel))})
    lateral=[r for r in rows if r["echannel"]!="Central"]
    by_channel.append({"group":"Final canal lateral (A+B)","echannel":"Lateral",**profile(lateral,psel(lateral))})
    T={x["ethird"]:x for x in by_third}; CH={x["echannel"]:x for x in by_channel}
    Z={(x["ethird"],x["echannel"]):x for x in by_zone}
    F={(x["ethird"],x["echannel"]):x for x in first}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        contrasts.append({"group":lab,"key":key,
          "ataque_menos_defensivo":round(scale*(T["Ataque"][key]-T["Defensivo"][key]),3),
          "medio_menos_defensivo":round(scale*(T["Medio"][key]-T["Defensivo"][key]),3),
          "central_menos_lateral":round(scale*(CH["Central"][key]-CH["Lateral"][key]),3),
          "ataque_central_menos_defensivo_central":round(scale*(Z[("Ataque","Central")][key]-Z[("Defensivo","Central")][key]),3) if ("Ataque","Central") in Z and ("Defensivo","Central") in Z else None,
          "primer_pase_ataque_central_menos_defensivo_central":round(scale*(F[("Ataque","Central")][key]-F[("Defensivo","Central")][key]),3) if ("Ataque","Central") in F and ("Defensivo","Central") in F else None})
    corrs=[]
    for lab,pairs in (("Final x mediano vs entropía (zonas)",[(c["end_x_median"],c["joint_entropy_bits"]) for c in by_zone]),
                      ("Perímetro mediano vs entropía (zonas)",[(c["perimeter_median"],c["joint_entropy_bits"]) for c in by_zone]),
                      ("Entropía vs acierto (zonas)",[(c["joint_entropy_bits"],c["complete_pct"]) for c in by_zone]),
                      ("Entropía vs xT/pase (zonas)",[(c["joint_entropy_bits"],c["xt_per_pass"]) for c in by_zone])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],"passes_analyzed":len(rows),
      "possessions_with_pass":len(poss_with),"zones_populated":len(by_zone),"end_event_types":{k[10:]:v for k,v in counts.items() if k.startswith("end_event_")},
      "limit_label":"SELECCIÓN DECLARADA: zona final = tercio x canal de la location del último evento localizado del equipo en posesión (possession_team; pivotado porque cualquier equipo mezcla coordenadas del rival), conocida solo al final (look-ahead), heredada por cada pase. Distinta de 244 (nacimiento), 248 (desenlace/tipo de cierre) y 288 (centroide medio). Selecciona tiro/pérdida/salida y mezcla tamaño (pases/perímetro medianos). Periodo 5 excluido.",
      "method":"Zona 3x3 final por posesión; H(origen,destino) 3x3 por zona, pools tercio/canal; sensibilidades solo primer pase, posesión 3+ pases y cruce tercio-final x tercio de nacimiento; contraste ataque menos defensivo y central menos lateral."},
      "league":league,"by_zone":by_zone,"by_third":by_third,"by_channel":by_channel,
      "first_pass_only":first,"long_only":long_only,"cells_origin":cells_origin,
      "contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_end_zone.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with),"zones",len(by_zone)); print(league)
    print(by_zone); print(by_third); print(by_channel); print(first); print(cells_origin)
    print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
