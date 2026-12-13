#!/usr/bin/env python3
"""
Segunda bola tras atajada — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) y penales excluidos.
Verificación/pivote: rebote (88) midió el tiro de orden 2+ dentro de la
misma possession, viniera de bloqueo, poste o atajada. Esta pieza aísla
solo tiros Saved / Saved to Post (334 de 1,430 sin penal; Saved Off
Target, n=2, fuera) y sigue la SECUENCIA de eventos 15 s: quién se
queda la segunda bola. end_location presente en 334/334 (centralidad
|y-40| y altura z del punto de atajada).
Método: primer evento significativo tras el tiro (se saltan Goal Keeper
Shot Saved, Block, Pressure y Ball Receipt*) en <=15 s, clasificado
ataque recupera / defensa despeja-recupera / defensa sale jugando / sin
segunda bola viva en 15 s (balón muerto, córner o portero que retiene).
Segundo tiro y gol del ataque en <=15 s. Cruces: centralidad y altura
del end_location, xG del tiro atajado; porteros con 8+ atajadas y
equipos atacantes con 10+.
Límites: ventana de 15 s propia y declarada; StatsBomb no marca la
dirección del rechace (end_location es dónde se detiene el tiro, no
dónde cae el rebote); un torneo; asociación.
Uso: python3 football/src/wc2022_second_ball_after_save.py
Salida: docs/data/wc2022_second_ball.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
SKIP={"Pressure","Ball Receipt*","Block","Starting XI","Half Start","Half End"}
def agg(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/total,4),
      "atk_ball_pct":round(statistics.mean(r["cat"]=="Ataque se queda la segunda bola" for r in sel),4),
      "def_clear_pct":round(statistics.mean(r["cat"]=="Defensa despeja o recupera" for r in sel),4),
      "def_play_pct":round(statistics.mean(r["cat"]=="Defensa sale jugando" for r in sel),4),
      "dead_pct":round(statistics.mean(r["cat"]=="Sin segunda bola viva en 15 s" for r in sel),4),
      "second_shot_pct":round(statistics.mean(r["second_shot"] for r in sel),4),
      "goal15_pct":round(statistics.mean(r["goal15"] for r in sel),4),
      "goals15":sum(r["goal15"] for r in sel),
      "xg_mean":round(statistics.mean(r["xg"] for r in sel),3)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; outcomes=Counter(); shots_total=0
    for m in matches:
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for i,e in enumerate(ev):
            if e.get("period",5)>=5 or e["type"]["name"]!="Shot": continue
            sh=e.get("shot") or {}
            if (sh.get("type") or {}).get("name")=="Penalty": continue
            shots_total+=1; outcome=(sh.get("outcome") or {}).get("name"); outcomes[outcome]+=1
            if outcome not in ("Saved","Saved to Post"): continue
            atk=e["team"]["name"]; t0=e["minute"]*60+e["second"]
            end=sh.get("end_location") or [120,40,0]
            gk=None; cat=None; second_shot=False; goal15=False; second_xg=0.0
            for f in ev[i+1:]:
                if f.get("period")!=e.get("period"): break
                dt=(f["minute"]*60+f["second"])-t0
                if dt>15: break
                tn=f["type"]["name"]
                if tn=="Goal Keeper":
                    gt=((f.get("goalkeeper") or {}).get("type") or {}).get("name")
                    if gt in ("Shot Saved","Shot Saved to Post","Shot Faced"):
                        if gk is None: gk=(f.get("player") or {}).get("name")
                        continue
                    if cat is None: cat="Defensa sale jugando"
                    continue
                if tn in SKIP: continue
                if tn=="Shot" and f["team"]["name"]==atk:
                    second_shot=True; second_xg+=(f.get("shot") or {}).get("statsbomb_xg") or 0.0
                    if ((f.get("shot") or {}).get("outcome") or {}).get("name")=="Goal": goal15=True
                    if cat is None: cat="Ataque se queda la segunda bola"
                    break
                if cat is None:
                    if f["team"]["name"]==atk: cat="Ataque se queda la segunda bola"
                    elif tn in ("Clearance","Ball Recovery","Duel","50/50"): cat="Defensa despeja o recupera"
                    else: cat="Defensa sale jugando"
            if cat is None: cat="Sin segunda bola viva en 15 s"
            rows.append({"team":atk,"gk":gk or "?","xg":sh.get("statsbomb_xg") or 0.0,
              "centrality":abs(end[1]-40),"z":end[2] if len(end)>2 else 0.0,
              "cat":cat,"second_shot":second_shot,"goal15":goal15,"second_xg":second_xg})
    total=len(rows)
    cats=[]
    for c in ("Ataque se queda la segunda bola","Defensa despeja o recupera",
              "Defensa sale jugando","Sin segunda bola viva en 15 s"):
        sel=[r for r in rows if r["cat"]==c]
        cats.append({"group":c,**agg(sel,total)})
    def bands(key,specs):
        out=[]
        for label,lo,hi in specs:
            sel=[r for r in rows if lo<=r[key]<hi]
            if sel: out.append({"group":label,**agg(sel,total)})
        return out
    centrality=bands("centrality",[("Atajada central (|y−40| ≤2)",0,2.0001),
        ("Intermedia (2–4)",2.0001,4.0001),("Atajada abierta (>4)",4.0001,99)])
    height=bands("z",[("Atajada baja (z <0.8 m)",0,0.8),("Media (0.8–1.6 m)",0.8,1.6),
        ("Alta (z 1.6+ m)",1.6,99)])
    xgb=bands("xg",[("Tiro atajado xG <0.10",0,0.10),("xG 0.10–0.25",0.10,0.25),
        ("xG 0.25+",0.25,9)])
    def entities(key,min_n):
        groups=defaultdict(list)
        for r in rows: groups[r[key]].append(r)
        out=[]
        for name,sel in groups.items():
            if len(sel)<min_n: continue
            out.append({key:name,**agg(sel,total)})
        out.sort(key=lambda r:-r["second_shot_pct"])
        return out
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"shots_non_penalty":shots_total,"saved_shots":total,
      "outcomes_raw":dict(outcomes),
      "second_shots_15s":sum(r["second_shot"] for r in rows),
      "goals_15s":sum(r["goal15"] for r in rows),
      "limit_label":"Solo tiros Saved/Saved to Post sin penal; periodo 5 excluido. Ventana propia de 15 s tras el tiro. end_location es dónde se detiene el tiro, no dónde cae el rechace: centralidad/altura son proxy del tipo de atajada. Un torneo; asociación.",
      "method":"Primer evento significativo en 15 s (ataque/defensa/sin bola viva), segundo tiro y gol en 15 s, cruces por centralidad, altura y xG."},
      "by_category":cats,"by_centrality":centrality,"by_height":height,"by_xg":xgb,
      "goalkeepers":entities("gk",8),"attacking_teams":entities("team",10)}
    dest=REPO/"docs/data/wc2022_second_ball.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("saved",total,"second",out["meta"]["second_shots_15s"],"goals",out["meta"]["goals_15s"])
    for k in ("by_category","by_centrality","by_height","by_xg","goalkeepers","attacking_teams"):
        print(k,out[k][:8])
    print("->",dest)
if __name__=="__main__": main()
