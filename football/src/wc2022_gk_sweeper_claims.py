#!/usr/bin/env python3
"""
Portero escoba y salidas por alto (proxy de valor) — Mundial 2022.

Datos: StatsBomb open data (no comercial, con atribución). Periodo 5
excluido.

Verificación de campos: evento «Goal Keeper» trae goalkeeper.type y
outcome. Verificado en caché (periodos 1-4): Keeper Sweeper 102
(Claim 67 / Clear 35), Collected 106, Punch 79, Smother 3, además de
Shot Faced/Saved/Goal Conceded (pieza 13/92). Location es la posición
del portero (x desde su portería: área x<=18 en escala 120x80).
Centros rivales: Pass con pass.cross y end_location x>=102 (entra al
área atacada) como denominador de salidas por alto. NO hay tracking
de posición media del portero ni de la línea defensiva: «escoba» aquí
es solo la acción registrada, no cuánto vive fuera del área.

Método (propio, declarado)
--------------------------
- Valor proxy = peligro inmediato tras la acción: tiro rival y xG
  rival en los 15 s siguientes (mismo periodo), y tiro propio en 60 s.
  Asegurar (Claim + Collected) contra despejar de puños (Punch) y
  Clear de escoba. Es asociación: el puño llega donde no se puede
  agarrar, así que el contraste no es el efecto de elegir puño.
- Altura de la acción (x media), bandas de x en escoba, patrón de
  juego, centros al área enfrentados por selección y salidas
  (claim+collected+punch) por 100 centros; porteros por acciones.
Límites: un torneo, 102 escobas; sin posición media ni línea; proxy.
Uso: python3 football/src/wc2022_gk_sweeper_claims.py
Salida: docs/data/wc2022_gk_sweeper.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
ACTIONS={"Keeper Sweeper","Collected","Punch","Smother"}
def secs(e):
    h,m,s=e["timestamp"].split(":"); return int(h)*3600+int(m)*60+float(s)
def summ(sel,total):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"share":round(n/total,4),
      "x_mean":round(statistics.mean(r["x"] for r in sel),1),
      "outside_box_pct":round(statistics.mean(r["x"]>18 for r in sel),4),
      "opp_shot_15_pct":round(statistics.mean(r["opp15"]>0 for r in sel),4),
      "opp_xg_15":round(statistics.mean(r["oppxg"] for r in sel),3),
      "own_shot_60_pct":round(statistics.mean(r["own60"]>0 for r in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; crosses_faced=Counter(); crosses_all=Counter(); team_matches=Counter()
    gk_types=Counter()
    for m in matches:
        home,away=m["home_team"]["home_team_name"],m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        for i,e in enumerate(ev):
            if e["type"]["name"]=="Pass" and (e.get("pass") or {}).get("cross"):
                crosses_all[e["team"]["name"]]+=1
                end=(e["pass"].get("end_location") or [0,0])
                if end[0]>=102:
                    crosses_faced[away if e["team"]["name"]==home else home]+=1
            if e["type"]["name"]!="Goal Keeper": continue
            g=e["goalkeeper"]; t=g["type"]["name"]; gk_types[t]+=1
            if t not in ACTIONS: continue
            opp15=oppxg=own60=0
            for f in ev[i+1:]:
                dt=secs(f)-secs(e)
                if f["period"]!=e["period"] or dt>60: break
                if f["type"]["name"]!="Shot": continue
                xg=(f.get("shot") or {}).get("statsbomb_xg") or 0.0
                if f["team"]["name"]!=e["team"]["name"] and dt<=15:
                    opp15+=1; oppxg+=xg
                elif f["team"]["name"]==e["team"]["name"]:
                    own60+=1
            rows.append({"team":e["team"]["name"],"gk":e["player"]["name"],
              "type":t,"outcome":(g.get("outcome") or {}).get("name") or "Sin outcome",
              "x":e["location"][0],"y":e["location"][1],
              "pattern":e["play_pattern"]["name"],
              "opp15":opp15,"oppxg":oppxg,"own60":own60})
    total=len(rows)
    def group(label,pred):
        sel=[r for r in rows if pred(r)]
        return {"group":label,**summ(sel,total)} if sel else None
    by_action=[x for x in (
      group("Escoba · Claim",lambda r:r["type"]=="Keeper Sweeper" and r["outcome"]=="Claim"),
      group("Escoba · Clear",lambda r:r["type"]=="Keeper Sweeper" and r["outcome"]=="Clear"),
      group("Collected (asegura)",lambda r:r["type"]=="Collected"),
      group("Punch · In Play Safe",lambda r:r["type"]=="Punch" and r["outcome"]=="In Play Safe"),
      group("Punch · In Play Danger",lambda r:r["type"]=="Punch" and r["outcome"]=="In Play Danger"),
      group("Punch · Punched out",lambda r:r["type"]=="Punch" and r["outcome"]=="Punched out"),
      group("Smother",lambda r:r["type"]=="Smother")) if x]
    secure=[r for r in rows if r["outcome"]=="Claim" or r["type"]=="Collected"]
    punch=[r for r in rows if r["type"]=="Punch"]
    clear=[r for r in rows if r["type"]=="Keeper Sweeper" and r["outcome"]=="Clear"]
    value=[{"group":"Asegura (Claim+Collected)",**summ(secure,total)},
           {"group":"Despeja de puños (Punch)",**summ(punch,total)},
           {"group":"Escoba · Clear (fuera)",**summ(clear,total)}]
    sweeper=[r for r in rows if r["type"]=="Keeper Sweeper"]
    x_bands=[]
    for lo,hi,label in ((0,6,"x <6 (bajo palos)"),(6,12,"x 6-12"),(12,18,"x 12-18 (borde área)"),(18,99,"x 18+ (fuera del área)")):
        sel=[r for r in sweeper if lo<=r["x"]<hi]
        if sel: x_bands.append({"group":label,**summ(sel,len(sweeper)),
          "claim_pct":round(statistics.mean(r["outcome"]=="Claim" for r in sel),4)})
    patterns=[]
    for pat in ("From Corner","From Free Kick","Regular Play","From Throw In","From Keeper","From Counter"):
        sel=[r for r in rows if r["pattern"]==pat]
        if len(sel)>=5: patterns.append({"group":pat,**summ(sel,total)})
    teams=[]
    for team,nm in team_matches.items():
        sel=[r for r in rows if r["team"]==team]
        sw=[r for r in sel if r["type"]=="Keeper Sweeper"]
        aerial=[r for r in sel if r["outcome"]=="Claim" or r["type"] in ("Collected","Punch")]
        pu=[r for r in sel if r["type"]=="Punch"]
        cf=crosses_faced[team]
        teams.append({"team":team,"matches":nm,"sweeper":len(sw),
          "sweeper_per_match":round(len(sw)/nm,2),
          "claim":sum(r["outcome"]=="Claim" for r in sel),
          "collected":sum(r["type"]=="Collected" for r in sel),
          "punch":len(pu),"crosses_faced_box":cf,
          "aerial_per100_crosses":round(100*len(aerial)/cf,1) if cf else None,
          "punch_share_aerial":round(len(pu)/len(aerial),4) if aerial else None,
          "opp_xg_15_after_punch":round(statistics.mean(r["oppxg"] for r in pu),3) if pu else None})
    teams.sort(key=lambda x:-x["sweeper_per_match"])
    by_gk=defaultdict(list)
    for r in rows: by_gk[r["gk"]].append(r)
    keepers=[]
    for gk,sel in by_gk.items():
        if len(sel)<4: continue
        keepers.append({"gk":gk,"team":sel[0]["team"],"n":len(sel),
          "sweeper":sum(r["type"]=="Keeper Sweeper" for r in sel),
          "claim":sum(r["outcome"]=="Claim" for r in sel),
          "collected":sum(r["type"]=="Collected" for r in sel),
          "punch":sum(r["type"]=="Punch" for r in sel),
          "x_mean_sweeper":round(statistics.mean(r["x"] for r in sel if r["type"]=="Keeper Sweeper"),1)
            if any(r["type"]=="Keeper Sweeper" for r in sel) else None,
          "opp_xg_15":round(statistics.mean(r["oppxg"] for r in sel),3)})
    keepers.sort(key=lambda x:-x["n"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución), Mundial 2022",
      "gk_event_types":dict(gk_types),"actions":total,
      "sweeper":len(sweeper),"claim":sum(r["outcome"]=="Claim" for r in rows),
      "clear":len(clear),"collected":sum(r["type"]=="Collected" for r in rows),
      "punch":len(punch),"crosses_into_box":sum(crosses_faced.values()),
      "crosses_all":sum(crosses_all.values()),
      "limit_label":"«Escoba» = acción Keeper Sweeper registrada (Claim/Clear), no posición media: no hay tracking de línea ni de altura habitual. Valor proxy = tiro/xG rival en 15 s tras la acción; el puño llega donde no se puede agarrar (selección declarada). Periodo 5 excluido; un torneo.",
      "method":"Acciones Goal Keeper (Sweeper/Collected/Punch/Smother), peligro rival 15 s, x de la acción, centros rivales al área (pass.cross, end x>=102) como denominador."},
      "by_action":by_action,"value_proxy":value,"sweeper_x_bands":x_bands,
      "patterns":patterns,"teams":teams,"keepers":keepers[:30]}
    dest=REPO/"docs/data/wc2022_gk_sweeper.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(gk_types,"actions",total,"crosses box",sum(crosses_faced.values()))
    print(by_action);print(value);print(x_bands);print(patterns)
    print(teams[:8]);print(keepers[:10]);print("->",dest)
if __name__=="__main__": main()
