#!/usr/bin/env python3
"""
Valor por zona del receptor del pase — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación/pivote: entradas al área (148) destino área, último tercio
entradas, xT (7) rejilla, red de pases conexiones. Aquí el denominador
completo de 68,515 pases por zona de destino del receptor (tercio x canal,
3x3; canales A/central/B sin afirmar izquierda/derecha por orientación),
con receptor nombrado, acierto, xT/intento, tiro/xG posterior en la posesión,
transiciones tercio->tercio y receptores calificados por valor recibido.
Límites: zona de end_location (destino registrado, no recepción con tracking);
receptor nombrado también en algunos incompletos; un torneo; asociación.
Uso: python3 football/src/wc2022_pass_recipient_zone_value.py
Salida: docs/data/wc2022_pass_recipient_zone.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"; TOTAL=68515
THIRDS=[("Defensivo",0,40),("Medio",40,80),("Ataque",80,121)]
CHANNELS=[("Canal A",0,80/3),("Central",80/3,160/3),("Canal B",160/3,81)]
def third(x):
    return "Defensivo" if x<40 else "Medio" if x<80 else "Ataque"
def channel(y):
    return "Canal A" if y<80/3 else "Central" if y<160/3 else "Canal B"
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    comp=[r for r in sel if r["completed"]]
    return {"n":n,"share":round(n/TOTAL,4),
      "complete_pct":round(statistics.mean(r["completed"] for r in sel),4),
      "recipient_named_pct":round(statistics.mean(r["recipient_named"] for r in sel),4),
      "xt_per_attempt":round(statistics.mean(r["xt"] for r in sel),4),
      "xt_dest_mean_completed":round(statistics.mean(r["xt_dest"] for r in comp),4) if comp else None,
      "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
      "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2),
      "length_mean":round(statistics.mean(r["length"] for r in sel),1),
      "forward_pct":round(statistics.mean(r["dx"]>0 for r in sel),4)}
def main():
    grid=json.loads((REPO/"docs/data/wc2022_xt.json").read_text(encoding="utf-8"))["grid_xt"]
    def xt_at(x,y): return grid[min(11,max(0,int(y//(80/12))))][min(15,max(0,int(x//7.5)))]
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; counts=Counter()
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        poss_shots=defaultdict(list)
        for i,e in enumerate(ev):
            if e.get("period",5)>=5: continue
            if e["type"]["name"]=="Shot" and (e.get("shot") or {}).get("type",{}).get("name")!="Penalty":
                poss_shots[e.get("possession")].append((i,(e.get("shot") or {}).get("statsbomb_xg") or 0.0))
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Pass": continue
            counts["passes"]+=1
            p=e.get("pass") or {}; loc=e.get("location") or [0,40]
            end=p.get("end_location") or loc; completed="outcome" not in p
            rec=(p.get("recipient") or {}).get("name")
            if rec: counts["recipient_named"]+=1
            if completed: counts["completed"]+=1
            shots=[v for j,v in poss_shots.get(e.get("possession"),[]) if j>i]
            rows.append({"team":e["team"]["name"],"recipient":rec,
              "origin_third":third(loc[0]),"dest_third":third(end[0]),
              "dest_channel":channel(end[1]),"dx":end[0]-loc[0],
              "length":p.get("length") or ((end[0]-loc[0])**2+(end[1]-loc[1])**2)**.5,
              "completed":1 if completed else 0,"recipient_named":1 if rec else 0,
              "xt":(xt_at(end[0],end[1])-xt_at(loc[0],loc[1])) if completed else 0.0,
              "xt_dest":xt_at(end[0],end[1]),
              "shot_after":1 if shots else 0,"xg_after":sum(shots)})
    assert counts["passes"]==TOTAL, counts
    by_zone=[]
    for t,_,_ in THIRDS:
        for c,_,_ in CHANNELS:
            sel=[r for r in rows if r["dest_third"]==t and r["dest_channel"]==c]
            by_zone.append({"group":f"{t} · {c}","third":t,"channel":c,**agg(sel)})
    by_third=[{"group":f"Destino {t}","third":t,
               **agg([r for r in rows if r["dest_third"]==t])} for t,_,_ in THIRDS]
    transitions=[]
    for o,_,_ in THIRDS:
        for d,_,_ in THIRDS:
            sel=[r for r in rows if r["origin_third"]==o and r["dest_third"]==d]
            transitions.append({"group":f"{o} → {d}","origin":o,"dest":d,**agg(sel)})
    # Receptores: solo recepciones completadas con nombre
    rec_groups=defaultdict(list)
    for r in rows:
        if r["completed"] and r["recipient"]: rec_groups[r["recipient"]].append(r)
    recipients=[]
    for name,sel in rec_groups.items():
        if len(sel)>=150:
            recipients.append({"recipient":name,"receptions":len(sel),
              "att_third_share":round(statistics.mean(r["dest_third"]=="Ataque" for r in sel),4),
              "central_share":round(statistics.mean(r["dest_channel"]=="Central" for r in sel),4),
              "xt_received_per_rec":round(statistics.mean(r["xt"] for r in sel),4),
              "xt_dest_mean":round(statistics.mean(r["xt_dest"] for r in sel),4),
              "shot_after_pct":round(statistics.mean(r["shot_after"] for r in sel),4),
              "xg_after_per_100":round(100*statistics.mean(r["xg_after"] for r in sel),2)})
    recipients.sort(key=lambda r:-r["xt_received_per_rec"])
    team_groups=defaultdict(list)
    for r in rows: team_groups[r["team"]].append(r)
    teams=[]
    for name,sel in team_groups.items():
        att=[r for r in sel if r["dest_third"]=="Ataque"]
        teams.append({"team":name,**agg(sel),
          "att_dest_share":round(len(att)/len(sel),4),
          "att_xt_per_attempt":round(statistics.mean(r["xt"] for r in att),4) if att else None,
          "att_central_share":round(statistics.mean(r["dest_channel"]=="Central" for r in att),4) if att else None})
    teams.sort(key=lambda r:-r["att_dest_share"])
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"total_passes":counts["passes"],
      "completed":counts["completed"],"recipient_named":counts["recipient_named"],
      "recipients_qualified":len(recipients),
      "limit_label":"Zona del destino registrado (end_location) del pase, tercio x canal 3x3 sin afirmar izquierda/derecha; receptor nombrado también en incompletos; periodo 5 excluido. Distinto de 148 (área), último tercio, xT 7 y red de pases. xT no completado suma 0; un torneo.",
      "method":"Denominador completo por zona destino; transiciones tercio a tercio; receptores con 150+ recepciones completadas por xT recibido; equipos por cuota destino ataque."},
      "by_zone":by_zone,"by_third":by_third,"transitions":transitions,
      "recipients":recipients,"teams":teams}
    dest=REPO/"docs/data/wc2022_pass_recipient_zone.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(dict(counts),"recipients",len(recipients))
    for k in ("by_zone","by_third","transitions","recipients","teams"):
        print(k,out[k][:10])
    print("->",dest)
if __name__=="__main__": main()
