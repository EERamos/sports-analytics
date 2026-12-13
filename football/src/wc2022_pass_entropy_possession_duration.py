#!/usr/bin/env python3
"""
Entropía del pase por DURACIÓN TOTAL DE LA POSESIÓN (bandas) — WC2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: 240 ordinal/longitud en pases, 244 nacimiento, 248
desenlace; aquí la banda es el tiempo total de la posesión (primer a último
evento, timestamp) heredado por cada pase. SELECCIÓN DECLARADA: la duración
total se conoce solo al final (look-ahead, como 248); describe pases de
posesiones cortas/largas, no predice al momento del pase. El timestamp se
reinicia cada periodo: 74 posesiones cruzan periodo en el id (eventos
administrativos); su duración se trunca al periodo inicial y se declara.
Sensibilidades: solo primer pase y cruce con tercio de nacimiento.
Límites: duración mezcla longitud, territorio, estado y ritmo rival; un
torneo; abierto no es bueno; asociación ex post.
Uso: python3 football/src/wc2022_pass_entropy_possession_duration.py
Salida: docs/data/wc2022_pass_entropy_possession_duration.json · Solo stdlib.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=["Defensivo","Medio","Ataque"]; CHANNELS=["Canal A","Central","Canal B"]
BANDS=[("lt5","<5 s"),("5_10","5–10 s"),("10_20","10–20 s"),
       ("20_40","20–40 s"),("40p","40+ s")]
def band(d):
    return "lt5" if d<5 else "5_10" if d<10 else "10_20" if d<20 else "20_40" if d<40 else "40p"
def third(x): return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y): return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def secs(e):
    h,m,s=e["timestamp"].split(":"); return int(h)*3600+int(m)*60+float(s)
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
      "duration_median_s":round(statistics.median(p["duration"] for p in poss),1) if poss else None,
      "duration_mean_s":round(statistics.mean(p["duration"] for p in poss),1) if poss else None,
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
            first_period=es[0]["period"]
            same=[e for e in es if e["period"]==first_period]
            if len({e["period"] for e in es})>1: counts["posesiones_cruzan_periodo"]+=1
            duration=max(0.0,secs(same[-1])-secs(same[0]))
            possessions[pid]={"shot":0,"xg":0.0,"has_pass":0,"duration":duration,
                              "band":band(duration)}
            for e in es:
                if pid not in origin and e.get("location"):
                    loc=e["location"]; origin[pid]=(third(loc[0]),channel(loc[1]))
                if e["type"]["name"]=="Shot":
                    possessions[pid]["shot"]=1
                    possessions[pid]["xg"]+=(e.get("shot") or {}).get("statsbomb_xg") or 0.0
        ordinal=Counter()
        for e in ev:
            if e["type"]["name"]!="Pass": continue
            pid=(m["match_id"],e["possession"]); possessions[pid]["has_pass"]=1
            ordinal[pid]+=1
            if pid not in origin: counts["sin_origen"]+=1; continue
            ot,oc=origin[pid]; p=e.get("pass") or {}; loc=e.get("location") or [0,40]; end=p.get("end_location") or loc
            completed="outcome" not in p; counts["passes"]+=1
            rows.append({"team":e["team"]["name"],"pid":pid,
              "band":possessions[pid]["band"],"othird":ot,"ochannel":oc,
              "ordinal":ordinal[pid],
              "oz":f"{third(loc[0])} · {channel(loc[1])}",
              "dz":f"{third(end[0])} · {channel(end[1])}",
              "completed":1 if completed else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0})
    assert counts["passes"]==TOTAL and len(rows)==TOTAL, counts
    poss_with_pass={r["pid"] for r in rows}
    def poss_sel(sel):
        return [possessions[i] for i in {r["pid"] for r in sel}]
    league={"group":"Liga (todos)",**profile(rows,[possessions[i] for i in poss_with_pass])}
    by_band=[]
    for key,lab in BANDS:
        sel=[r for r in rows if r["band"]==key]
        by_band.append({"group":f"Posesión {lab}","band":key,"band_label":lab,
                        **profile(sel,poss_sel(sel))})
    first=[]
    for key,lab in BANDS:
        sel=[r for r in rows if r["band"]==key and r["ordinal"]==1]
        first.append({"group":f"Posesión {lab} · solo 1º pase","band":key,
                      "band_label":lab,**profile(sel,poss_sel(sel))})
    cells_origin=[]
    for key,lab in BANDS:
        for t in THIRDS:
            sel=[r for r in rows if r["band"]==key and r["othird"]==t]
            cells_origin.append({"group":f"Posesión {lab} · nace en {t.lower()}",
                                 "band":key,"band_label":lab,"origin_third":t,
                                 **profile(sel,poss_sel(sel))})
    B={x["band"]:x for x in by_band}; F={x["band"]:x for x in first}
    CO={(x["band"],x["origin_third"]):x for x in cells_origin}
    contrasts=[]
    for key,lab,scale in (("joint_entropy_bits","Entropía conjunta (bits)",1),
                          ("cond_entropy_bits","Entropía condicional (bits)",1),
                          ("complete_pct","Acierto (pp)",100),("xt_per_pass","xT/pase",1),
                          ("shot_possession_pct","Posesión con tiro (pp)",100)):
        contrasts.append({"group":lab,"key":key,
          "larga40p_menos_corta_lt5":round(scale*(B["40p"][key]-B["lt5"][key]),3),
          "banda20_40_menos_corta_lt5":round(scale*(B["20_40"][key]-B["lt5"][key]),3),
          "primer_pase_40p_menos_lt5":round(scale*(F["40p"][key]-F["lt5"][key]),3),
          "nace_defensivo_40p_menos_lt5":round(scale*(CO[("40p","Defensivo")][key]-CO[("lt5","Defensivo")][key]),3),
          "nace_ataque_40p_menos_lt5":round(scale*(CO[("40p","Ataque")][key]-CO[("lt5","Ataque")][key]),3)})
    corrs=[]
    for lab,pairs in (("Duración mediana vs entropía (bandas)",
                       [(c["duration_median_s"],c["joint_entropy_bits"]) for c in by_band]),
                      ("Entropía vs acierto (celdas banda×nacimiento)",
                       [(c["joint_entropy_bits"],c["complete_pct"]) for c in cells_origin]),
                      ("Entropía vs xT/pase (celdas banda×nacimiento)",
                       [(c["joint_entropy_bits"],c["xt_per_pass"]) for c in cells_origin])):
        r,n=corr(pairs); corrs.append({"group":lab,"key":lab,"r":r,"groups":n})
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "possessions_with_pass":len(poss_with_pass),
      "possessions_spanning_period":counts["posesiones_cruzan_periodo"],
      "limit_label":"SELECCIÓN DECLARADA: cada pase hereda la duración TOTAL de su posesión (<5/5-10/10-20/20-40/40+ s), conocida solo al final (look-ahead): descripción ex post, no predicción ni efecto causal. Distinta de 240 (ordinal/longitud en pases), 244 (nacimiento) y 248 (desenlace). Timestamp reinicia por periodo: las posesiones que cruzan periodo se truncan al periodo inicial (conteo en possessions_spanning_period). Periodo 5 excluido.",
      "method":"Duración = último menos primer evento de la posesión dentro de su periodo inicial; H(origen,destino) 3x3 por banda; sensibilidad solo primer pase y cruce con tercio de nacimiento; contraste 40+ menos <5 s."},
      "league":league,"by_band":by_band,"first_pass_only":first,
      "cells_origin":cells_origin,"contrasts":contrasts,"correlations":corrs}
    dest=REPO/"docs/data/wc2022_pass_entropy_possession_duration.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"poss",len(poss_with_pass)); print(league)
    print(by_band); print(first); print(cells_origin)
    print(contrasts); print(corrs); print("->",dest)
if __name__=="__main__": main()
