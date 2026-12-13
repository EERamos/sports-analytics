#!/usr/bin/env python3
"""
Rebote / segunda ocasión dentro de la posesión — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
(tanda) y penales excluidos.

Verificación de campos: cada evento trae possession (id dentro del
partido) y possession_team; Shot trae outcome, statsbomb_xg, location,
under_pressure, first_time, technique, timestamp/minute/second e index.
Verificado: 1,430 tiros sin penal en 1,276 posesiones con tiro; 134
posesiones con 2+ tiros y 154 tiros de orden 2+; el primer tiro de una
posesión múltiple nunca es gol (Blocked 74, Saved 34, Wayward 17,
Post 8, Saved to Post 1 en la primera de cada posesión múltiple).
«Rebote» aquí = tiro de orden 2+ dentro de la misma possession
StatsBomb: incluye rechace del portero, bloqueo que queda vivo y
segunda jugada tras poste; NO es solo rebote del portero (no hay campo
que lo aísle sin ambigüedad) y se rotula «segunda ocasión».

Método (propio, declarado)
--------------------------
- Orden del tiro en la posesión (1º / 2º / 3º+), resultado del tiro
  previo y segundos entre tiros (minute/second de la fuente).
- Posesión: 1 tiro vs 2+; goles por posesión contra suma de xG
  (la suma doble-cuenta: dos tiros de 0.3 no valen 0.6 si el primero
  ya pudo ser gol; se contrasta con el xG máximo de la posesión).
- Bandas de xG para 2º+ contra 1º; selecciones/selecciones con 5+ y jugadores con 3+
  segundas ocasiones.
Límites: possession es definición StatsBomb; un torneo; asociación.
Uso: python3 football/src/wc2022_rebound_shots.py
Salida: docs/data/wc2022_rebound.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
CACHE = REPO / "football" / "cache"
BANDS = [(0,.05,"xG 0–.05"),(.05,.10,"xG .05–.10"),(.10,.20,"xG .10–.20"),
         (.20,.35,"xG .20–.35"),(.35,9,"xG .35+")]
def summarise(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    goals=sum(s["goal"] for s in sel); xg=sum(s["xg"] for s in sel)
    return {"n":n,"share":round(n/total,4),"xg_per_shot":round(xg/n,3),
      "xg_total":round(xg,2),"goals":goals,"conv_pct":round(goals/n,4),
      "gmxg_per100":round(100*(goals-xg)/n,2),
      "on_target_pct":round(sum(s["on_target"] for s in sel)/n,4),
      "under_pressure_pct":round(sum(s["pressure"] for s in sel)/n,4),
      "first_time_pct":round(sum(s["ft"] for s in sel)/n,4),
      "shot_x_mean":round(statistics.mean(s["x"] for s in sel),1)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    poss=defaultdict(list); outcomes=Counter()
    for m in matches:
        events=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        for e in events:
            if e.get("period",5)>=5 or e["type"]["name"]!="Shot": continue
            sh=e.get("shot") or {}
            if (sh.get("type") or {}).get("name")=="Penalty": continue
            outcome=(sh.get("outcome") or {}).get("name"); outcomes[outcome]+=1
            loc=e.get("location") or [0,40]
            poss[(m["match_id"],e.get("possession"))].append({
              "player":e["player"]["name"],"team":e["team"]["name"],
              "index":e["index"],"t":e["minute"]*60+e["second"],
              "xg":sh.get("statsbomb_xg") or 0.0,"goal":outcome=="Goal",
              "outcome":outcome,"on_target":outcome in ("Goal","Saved","Saved to Post"),
              "pressure":bool(e.get("under_pressure")),"ft":bool(sh.get("first_time")),
              "x":loc[0],"y":loc[1]})
    shots=[]
    for key,sel in poss.items():
        sel.sort(key=lambda s:s["index"])
        for i,s in enumerate(sel):
            s["order"]=i+1
            s["prev_outcome"]=sel[i-1]["outcome"] if i else None
            s["gap"]=s["t"]-sel[i-1]["t"] if i else None
            s["poss_shots"]=len(sel); shots.append(s)
    total=len(shots)
    by_order=[]
    for label,pred in (("1er tiro de la posesión",lambda s:s["order"]==1),
                       ("2º tiro (segunda ocasión)",lambda s:s["order"]==2),
                       ("3er tiro o más",lambda s:s["order"]>=3),
                       ("2º o más (rebote)",lambda s:s["order"]>=2)):
        by_order.append({"group":label,**summarise([s for s in shots if pred(s)],total)})
    prev_map={"Blocked":"Tras bloqueo","Saved":"Tras atajada","Post":"Tras poste",
              "Saved to Post":"Tras atajada al poste","Wayward":"Tras tiro desviado vivo",
              "Off T":"Tras tiro fuera vivo","Saved Off Target":"Tras atajada fuera"}
    by_prev=[]
    for raw,label in prev_map.items():
        sel=[s for s in shots if s["order"]>=2 and s["prev_outcome"]==raw]
        if len(sel)>=3:
            by_prev.append({"group":label,"prev_outcome":raw,
              "gap_median_s":statistics.median(s["gap"] for s in sel),
              **summarise(sel,total)})
    by_prev.sort(key=lambda r:-r["n"])
    by_gap=[]
    for lo,hi,label in ((0,3,"≤3 s tras el tiro previo"),(4,5,"4–5 s"),
                        (6,10,"6–10 s"),(11,10**9,"11+ s")):
        sel=[s for s in shots if s["order"]>=2 and lo<=s["gap"]<=hi]
        if sel: by_gap.append({"group":label,**summarise(sel,total)})
    # nivel posesión: doble conteo del xG
    poss_rows=[]
    for sel in poss.values():
        poss_rows.append({"n_shots":len(sel),"goals":sum(s["goal"] for s in sel),
          "xg_sum":sum(s["xg"] for s in sel),"xg_max":max(s["xg"] for s in sel),
          "team":sel[0]["team"]})
    by_poss=[]
    for label,pred in (("Posesión de 1 tiro",lambda r:r["n_shots"]==1),
                       ("Posesión de 2 tiros",lambda r:r["n_shots"]==2),
                       ("Posesión de 3+ tiros",lambda r:r["n_shots"]>=3)):
        sel=[r for r in poss_rows if pred(r)]; n=len(sel)
        by_poss.append({"group":label,"possessions":n,
          "share":round(n/len(poss_rows),4),
          "goals":sum(r["goals"] for r in sel),
          "goal_pct":round(sum(r["goals"]>0 for r in sel)/n,4),
          "xg_sum_per_poss":round(statistics.mean(r["xg_sum"] for r in sel),3),
          "xg_max_per_poss":round(statistics.mean(r["xg_max"] for r in sel),3),
          "goals_minus_xgsum_per100":round(100*(sum(r["goals"] for r in sel)-sum(r["xg_sum"] for r in sel))/n,2),
          "goals_minus_xgmax_per100":round(100*(sum(r["goals"] for r in sel)-sum(r["xg_max"] for r in sel))/n,2)})
    by_band=[]
    for lo,hi,label in BANDS:
        for glabel,pred in (("1er tiro",lambda s:s["order"]==1),("2º+",lambda s:s["order"]>=2)):
            sel=[s for s in shots if pred(s) and lo<=s["xg"]<hi]
            if len(sel)>=5:
                by_band.append({"group":f"{label} · {glabel}","band":label,
                                "order_group":glabel,**summarise(sel,total)})
    # qué primer tiro deja segunda ocasión
    firsts=[s for s in shots if s["order"]==1]
    first_outcome=[]
    for raw in outcomes:
        sel=[s for s in firsts if s["outcome"]==raw]
        if len(sel)>=10:
            first_outcome.append({"group":raw,"n":len(sel),
              "second_chance_pct":round(statistics.mean(s["poss_shots"]>1 for s in sel),4),
              "xg_per_shot":round(statistics.mean(s["xg"] for s in sel),3)})
    first_outcome.sort(key=lambda r:-r["second_chance_pct"])
    def entities(key,min_second):
        groups=defaultdict(list)
        for s in shots: groups[s[key]].append(s)
        out=[]
        for name,sel in groups.items():
            sec=[s for s in sel if s["order"]>=2]
            if len(sec)<min_second: continue
            out.append({key:name,"team":sel[0]["team"],"shots":len(sel),
              "second_shots":len(sec),"second_share":round(len(sec)/len(sel),4),
              "second_goals":sum(s["goal"] for s in sec),
              "second_xg":round(sum(s["xg"] for s in sec),2),
              "second_xg_per_shot":round(statistics.mean(s["xg"] for s in sec),3)})
        out.sort(key=lambda r:-r["second_shots"])
        return out
    gaps=[s["gap"] for s in shots if s["order"]>=2]
    out={"meta":{"source":"StatsBomb open data, FIFA World Cup 2022 (43/106)",
      "license":"Uso no comercial con atribución. Data: StatsBomb open data.",
      "matches":len(matches),"shots_non_penalty":total,
      "possessions_with_shot":len(poss_rows),
      "multi_shot_possessions":sum(r["n_shots"]>1 for r in poss_rows),
      "second_plus_shots":sum(s["order"]>=2 for s in shots),
      "gap_median_s":statistics.median(gaps),
      "gap_le5_pct":round(statistics.mean(g<=5 for g in gaps),4),
      "outcomes_raw":dict(outcomes),
      "limit_label":"Segunda ocasión = tiro de orden 2+ en la misma possession StatsBomb (rechace, bloqueo vivo o poste; no solo rebote del portero). Penales y periodo 5 excluidos. La suma de xG de una posesión doble-cuenta; se contrasta con xG máximo. Un torneo; asociación, no causalidad.",
      "method":"Orden en posesión, resultado previo, segundos entre tiros, nivel posesión (goles vs xG suma/máx), bandas de xG."},
      "by_order":by_order,"by_prev":by_prev,"by_gap":by_gap,
      "by_possession":by_poss,"by_band":by_band,
      "first_outcome":first_outcome,
      "players":entities("player",3),"teams":entities("team",5)}
    dest=REPO/"docs/data/wc2022_rebound.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("shots",total,"poss",len(poss_rows),"multi",out["meta"]["multi_shot_possessions"])
    print(by_order);print(by_prev);print(by_gap);print(by_poss)
    print(by_band);print(first_outcome);print(out["players"][:6]);print(out["teams"][:6])
    print("->",dest)
if __name__=="__main__": main()
