#!/usr/bin/env python3
"""
Portería a cero y sobre-rendimiento defensivo (xGA) — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: Starting XI con position Goalkeeper (portero titular),
Shot statsbomb_xg/outcome/type y Own Goal For verificados; solo 2 cambios
de portero en el torneo (declarados, el equipo-partido se atribuye al titular).
Porteros PSxG ya en pieza 5 y portero escoba en 96: esta mide al equipo-
partido y al binomio portero-equipo contra el xG concedido.
Método: 128 equipo-partidos. Portería a cero (GA=0 en juego), xGA total y
sin penales, sobre-rendimiento defensivo = xGA - GA, porterías a cero
esperadas Poisson exp(-xGA) contra reales, bandas de xGA, fase, tabla
portero-equipo (titular) y equipo, porterías a cero con más xGA en contra.
Límites: un torneo, 3-7 partidos por portero; el autogol suma GA sin xGA
de tiro rival y el penal vale 0.78 xG; xGA no separa defensa de portero
(para eso, PSxG pieza 5); descripción, no causalidad.
Uso: python3 football/src/wc2022_clean_sheets.py
Salida: docs/data/wc2022_clean_sheets.json · Solo biblioteca estándar.
"""
from __future__ import annotations
import gzip, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]; CACHE=REPO/"football"/"cache"
def corr(pairs):
    pairs=[p for p in pairs if None not in p]
    if len(pairs)<3: return None
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]
    mx,my=statistics.mean(xs),statistics.mean(ys)
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return round(sum((x-mx)*(y-my) for x,y in pairs)/den,3) if den else None
def agg(sel):
    n=len(sel)
    if not n: return {"n":0}
    return {"n":n,"clean_sheets":sum(r["clean_sheet"] for r in sel),
      "cs_pct":round(statistics.mean(r["clean_sheet"] for r in sel),4),
      "ga":sum(r["ga"] for r in sel),"ga_per":round(statistics.mean(r["ga"] for r in sel),3),
      "xga":round(sum(r["xga"] for r in sel),2),
      "xga_per":round(statistics.mean(r["xga"] for r in sel),3),
      "xga_nonpen_per":round(statistics.mean(r["xga_nonpen"] for r in sel),3),
      "overperf":round(sum(r["xga"]-r["ga"] for r in sel),2),
      "overperf_per":round(statistics.mean(r["xga"]-r["ga"] for r in sel),3),
      "exp_cs":round(sum(r["exp_cs"] for r in sel),2),
      "cs_minus_exp":round(sum(r["clean_sheet"] for r in sel)-sum(r["exp_cs"] for r in sel),2),
      "shots_faced_per":round(statistics.mean(r["shots_faced"] for r in sel),2),
      "sot_faced_per":round(statistics.mean(r["sot_faced"] for r in sel),2),
      "pens_faced":sum(r["pens_faced"] for r in sel)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    rows=[]; gk_subs=[]
    for m in matches:
        home=m["home_team"]["home_team_name"]; away=m["away_team"]["away_team_name"]
        stage=m["competition_stage"]["name"]
        ev=json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
        ev=[e for e in ev if e.get("period",5)<5]; ev.sort(key=lambda e:e["index"])
        starter={}
        for e in ev:
            if e["type"]["name"]=="Starting XI":
                for p in e["tactics"]["lineup"]:
                    if p["position"]["name"]=="Goalkeeper":
                        starter[e["team"]["name"]]=p["player"]["name"]
            elif e["type"]["name"]=="Substitution" and e.get("position",{}).get("name")=="Goalkeeper":
                gk_subs.append({"match_id":m["match_id"],"team":e["team"]["name"],
                  "out":e["player"]["name"],"in":e["substitution"]["replacement"]["name"],
                  "minute":e["minute"]})
        assert set(starter)=={home,away},(m["match_id"],starter)
        for team,opp,gf,ga in ((home,away,m["home_score"],m["away_score"]),
                               (away,home,m["away_score"],m["home_score"])):
            shots=[e for e in ev if e["type"]["name"]=="Shot" and e["team"]["name"]==opp]
            xga=sum(e["shot"]["statsbomb_xg"] for e in shots)
            xga_np=sum(e["shot"]["statsbomb_xg"] for e in shots
                       if e["shot"]["type"]["name"]!="Penalty")
            pens=[e for e in shots if e["shot"]["type"]["name"]=="Penalty"]
            rows.append({"match_id":m["match_id"],"team":team,"opp":opp,"stage":stage,
              "gk":starter[team],"gf":gf,"ga":ga,"clean_sheet":1 if ga==0 else 0,
              "xga":round(xga,3),"xga_nonpen":round(xga_np,3),
              "exp_cs":round(math.exp(-xga),4),
              "shots_faced":len(shots),
              "sot_faced":sum(e["shot"]["outcome"]["name"] in
                              ("Goal","Saved","Saved to Post") for e in shots),
              "pens_faced":len(pens),
              "pens_conceded":sum(e["shot"]["outcome"]["name"]=="Goal" for e in pens),
              "own_goals_conceded":sum(1 for e in ev
                  if e["type"]["name"]=="Own Goal For" and e["team"]["name"]==opp)})
    overall=agg(rows)
    bands=[]
    for label,lo,hi in (("xGA <0.5",0,0.5),("xGA 0.5–1.0",0.5,1.0),("xGA 1.0–1.5",1.0,1.5),
                        ("xGA 1.5–2.0",1.5,2.0),("xGA 2.0+",2.0,999)):
        sel=[r for r in rows if lo<=r["xga"]<hi]
        if sel: bands.append({"group":label,**agg(sel)})
    by_stage=[{"group":"Grupos",**agg([r for r in rows if r["stage"]=="Group Stage"])},
              {"group":"Eliminatoria",**agg([r for r in rows if r["stage"]!="Group Stage"])}]
    by_cs=[{"group":"Portería a cero",**agg([r for r in rows if r["clean_sheet"]])},
           {"group":"Encajó",**agg([r for r in rows if not r["clean_sheet"]])}]
    gk_map=defaultdict(list); team_map=defaultdict(list)
    for r in rows:
        gk_map[(r["gk"],r["team"])].append(r); team_map[r["team"]].append(r)
    gks=[{"gk":gk,"team":team,**agg(sel)} for (gk,team),sel in gk_map.items()]
    gks.sort(key=lambda r:(-r["overperf"],r["gk"]))
    teams=[{"team":t,**agg(sel)} for t,sel in team_map.items()]
    teams.sort(key=lambda r:(-r["overperf"],r["team"]))
    cs_rows=sorted((r for r in rows if r["clean_sheet"]),key=lambda r:-r["xga"])
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución). Data: StatsBomb open data.",
      "matches":len(matches),"team_matches":len(rows),"overall":overall,
      "gk_subs":gk_subs,"gk_team_units":len(gks),
      "corr_xga_ga":corr([(r["xga"],r["ga"]) for r in rows]),
      "corr_xga_cs":corr([(r["xga"],r["clean_sheet"]) for r in rows]),
      "own_goals_conceded":sum(r["own_goals_conceded"] for r in rows),
      "pens_faced":overall["pens_faced"],
      "limit_label":"Un torneo, 128 equipo-partidos pareados y 3-7 partidos por portero. Equipo-partido atribuido al portero titular (solo 2 cambios de portero, declarados). El autogol suma GA sin xGA rival; el penal vale 0.78 xG. xGA no separa defensa de portero: eso es PSxG (pieza 5). Poisson exp(-xGA) es referencia, no modelo ajustado.",
      "method":"128 equipo-partidos periodos 1-4; portería a cero GA=0 en juego; xGA total/sin penales de tiros rivales; sobre-rendimiento xGA-GA; esperadas Poisson exp(-xGA); bandas de xGA, fase, portero titular-equipo y equipo."},
      "bands":bands,"by_stage":by_stage,"by_cs":by_cs,"gks":gks,"teams":teams,
      "top_cs_xga":cs_rows[:10],"team_matches_detail":rows}
    dest=REPO/"docs/data/wc2022_clean_sheets.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print(len(matches),len(rows),overall,"gk_subs",gk_subs)
    print(bands); print(by_stage); print(by_cs)
    print("corr",out["meta"]["corr_xga_ga"],out["meta"]["corr_xga_cs"])
    print(gks[:8]); print(gks[-5:]); print(cs_rows[:5])
    print("->",dest)
if __name__=="__main__": main()
