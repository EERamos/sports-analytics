#!/usr/bin/env python3
"""
Salida desde el tercio propio y resistencia a la presión — Mundial 2022.
Datos: StatsBomb open data (no comercial, con atribución). Periodo 5 excluido.
Verificación: Pass location/end_location 120x80, outcome ausente=completo,
under_pressure presente en Pass/Carry/Miscontrol/Dispossessed; Error es
rarísimo (no se usa como métrica). Sin tracking: presión = flag del evento.
Método: pases de juego abierto que nacen en x<40 (control x 40-60);
completado con/sin under_pressure; errores = pase no completado en x<40 +
Miscontrol + Dispossessed en x<40; peligro rival = xG de tiros rivales en
los 15 s siguientes al error (mismo periodo); escape = posesión que toca
x<40 y alcanza x>=60. Equipos y jugadores (80+ pases en tercio propio).
Límites: under_pressure es juicio del codificador, no distancia al rival;
error no implica culpa individual; un torneo; sin minutos (por partido).
Uso: python3 football/src/wc2022_defensive_third_buildup.py
Salida: docs/data/wc2022_defensive_third.json · Solo biblioteca estándar.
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
def secs(e):
    t=e.get("timestamp","00:00:00.000").split(":")
    return int(t[0])*3600+int(t[1])*60+float(t[2])
def summ(sel):
    n=len(sel)
    if not n: return {"n":0}
    up=[r for r in sel if r["up"]]; no=[r for r in sel if not r["up"]]
    return {"n":n,"complete_pct":round(statistics.mean(r["complete"] for r in sel),4),
      "up_share":round(len(up)/n,4),
      "complete_up":round(statistics.mean(r["complete"] for r in up),4) if up else None,
      "complete_no_up":round(statistics.mean(r["complete"] for r in no),4) if no else None,
      "forward_pct":round(statistics.mean(r["dx"]>0 for r in sel),4)}
def main():
    matches=json.loads(gzip.open(CACHE/"matches_43_106.json.gz","rt",encoding="utf-8").read())
    passes=[]; errors=[]; poss=[]; team_matches=Counter(); excluded=Counter()
    player=defaultdict(lambda:{"team":"","matches":set(),"n":0,"comp":0,"up":0,"comp_up":0,"err":0})
    for m in matches:
        home,away=m["home_team"]["home_team_name"],m["away_team"]["away_team_name"]
        team_matches[home]+=1; team_matches[away]+=1
        ev=[e for e in json.loads(gzip.open(CACHE/f"events_{m['match_id']}.json.gz","rt",encoding="utf-8").read())
            if e.get("period",5)<5]
        shots=[e for e in ev if e["type"]["name"]=="Shot"]
        def danger(e):
            t0=secs(e); xg=goals=0
            for s in shots:
                if s["team"]["name"]==e["team"]["name"] or s.get("period")!=e.get("period"): continue
                if 0<secs(s)-t0<=15:
                    xg+=(s.get("shot") or {}).get("statsbomb_xg") or 0.0
                    goals+=((s.get("shot") or {}).get("outcome") or {}).get("name")=="Goal"
            return xg,goals
        by_poss=defaultdict(list)
        for e in ev: by_poss[(e.get("possession"),e["possession_team"]["name"])].append(e)
        for (pid,team),es in by_poss.items():
            xs=[]
            for e in es:
                if e["team"]["name"]!=team: continue
                if e.get("location"): xs.append(e["location"][0])
                end=(e.get("pass") or {}).get("end_location") or (e.get("carry") or {}).get("end_location")
                if end: xs.append(end[0])
            if xs and min(xs)<40:
                poss.append({"team":team,"escape60":max(xs)>=60,"escape80":max(xs)>=80,
                             "xg":sum((s.get("shot") or {}).get("statsbomb_xg") or 0.0
                                      for s in es if s["type"]["name"]=="Shot" and s["team"]["name"]==team)})
        for e in ev:
            typ=e["type"]["name"]; loc=e.get("location")
            if typ=="Pass":
                p=e.get("pass") or {}
                if p.get("type"): excluded["tipo_"+p["type"]["name"]]+=1; continue
                if not loc or not p.get("end_location"): excluded["sin_ubicacion"]+=1; continue
                if loc[0]>=60: continue
                complete=not p.get("outcome")
                row={"team":e["team"]["name"],"player":e["player"]["name"],"x":loc[0],
                     "dx":p["end_location"][0]-loc[0],"complete":complete,
                     "up":bool(e.get("under_pressure")),
                     "outcome":(p.get("outcome") or {}).get("name","Completo")}
                passes.append(row)
                if loc[0]<40:
                    pl=player[row["player"]]; pl["team"]=row["team"]; pl["matches"].add(m["match_id"])
                    pl["n"]+=1; pl["comp"]+=complete; pl["up"]+=row["up"]
                    pl["comp_up"]+=complete and row["up"]; pl["err"]+=not complete
                    if not complete:
                        xg,g=danger(e); errors.append({"team":row["team"],"kind":"Pase no completado (x<40)",
                            "up":row["up"],"xg15":xg,"goal15":g})
            elif typ in ("Miscontrol","Dispossessed") and loc and loc[0]<40:
                xg,g=danger(e); errors.append({"team":e["team"]["name"],"kind":typ+" (x<40)",
                    "up":bool(e.get("under_pressure")),"xg15":xg,"goal15":g})
                pl=player[e["player"]["name"]]; pl["team"]=e["team"]["name"]; pl["err"]+=1
    defn=[r for r in passes if r["x"]<40]
    groups=[]
    for label,sel in (("Tercio propio x<20",[r for r in defn if r["x"]<20]),
                      ("Tercio propio x 20-40",[r for r in defn if 20<=r["x"]<40]),
                      ("Tercio propio total x<40",defn),
                      ("Control: medio x 40-60",[r for r in passes if 40<=r["x"]<60]),
                      ("Tercio propio bajo presión",[r for r in defn if r["up"]]),
                      ("Tercio propio sin presión",[r for r in defn if not r["up"]])):
        groups.append({"group":label,**summ(sel)})
    err_groups=[]
    for kind in sorted({e["kind"] for e in errors}):
        sel=[e for e in errors if e["kind"]==kind]
        err_groups.append({"group":kind,"n":len(sel),
          "up_share":round(statistics.mean(e["up"] for e in sel),4),
          "xg15_per_error":round(statistics.mean(e["xg15"] for e in sel),4),
          "shot15_pct":round(statistics.mean(e["xg15"]>0 for e in sel),4),
          "goals15":sum(e["goal15"] for e in sel)})
    err_groups.sort(key=lambda x:-x["n"])
    teams=[]
    for team,nm in team_matches.items():
        sel=[r for r in defn if r["team"]==team]; s=summ(sel)
        es=[e for e in errors if e["team"]==team]
        ps=[p for p in poss if p["team"]==team]
        teams.append({"team":team,"matches":nm,"def_passes_per_match":round(len(sel)/nm,1),
          "complete_pct":s["complete_pct"],"up_share":s["up_share"],
          "complete_up":s["complete_up"],"complete_no_up":s["complete_no_up"],
          "drop_pp":round(100*(s["complete_no_up"]-s["complete_up"]),1) if s["complete_up"] is not None else None,
          "errors_per_100":round(100*len(es)/len(sel),2) if sel else None,
          "xg15_per_error":round(statistics.mean(e["xg15"] for e in es),4) if es else None,
          "escape60_pct":round(statistics.mean(p["escape60"] for p in ps),4) if ps else None,
          "escape80_pct":round(statistics.mean(p["escape80"] for p in ps),4) if ps else None,
          "possessions":len(ps)})
    teams.sort(key=lambda x:-(x["complete_up"] or 0))
    players=[]
    for name,v in player.items():
        if v["n"]<80: continue
        players.append({"player":name,"team":v["team"],"matches":len(v["matches"]),
          "def_passes":v["n"],"complete_pct":round(v["comp"]/v["n"],4),
          "up_share":round(v["up"]/v["n"],4),
          "complete_up":round(v["comp_up"]/v["up"],4) if v["up"]>=20 else None,
          "up_n":v["up"],"errors":v["err"]})
    players.sort(key=lambda x:-(x["complete_up"] or 0))
    out={"meta":{"source":"StatsBomb open data (uso no comercial, con atribución), Mundial 2022",
      "def_passes":len(defn),"control_passes":len(passes)-len(defn),
      "errors":len(errors),"possessions_touching_def":len(poss),
      "escape60_pct":round(statistics.mean(p["escape60"] for p in poss),4),
      "escape80_pct":round(statistics.mean(p["escape80"] for p in poss),4),
      "xg15_total":round(sum(e["xg15"] for e in errors),3),
      "goals15":sum(e["goal15"] for e in errors),
      "excluded":dict(excluded),
      "corr_team_completeup_escape":corr([(t["complete_up"],t["escape60_pct"]) for t in teams]),
      "corr_team_errors_escape":corr([(t["errors_per_100"],t["escape60_pct"]) for t in teams]),
      "limit_label":"under_pressure es el flag del codificador StatsBomb, no distancia medida al rival ni intensidad de la presión. Error = pase no completado, Miscontrol o Dispossessed en x<40 (no implica culpa: puede ser mérito del rival o pase arriesgado buscado). El xG rival en 15 s es asociación temporal, no causalidad. Solo juego abierto; saques de meta excluidos. Periodo 5 excluido; un torneo; sin minutos.",
      "method":"Pases de juego abierto desde x<40 con control 40-60; completado con/sin under_pressure; errores en tercio propio y xG rival en 15 s; escape de posesión x<40 a x>=60/80; equipos y jugadores 80+."},
      "groups":groups,"error_groups":err_groups,"teams":teams,"players":players[:30]}
    dest=REPO/"docs/data/wc2022_defensive_third.json"
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("def",len(defn),"errors",len(errors),"poss",len(poss))
    print(groups);print(err_groups);print(teams[:8]);print(teams[-5:]);print(players[:10])
    print("corr",out["meta"]["corr_team_completeup_escape"],out["meta"]["corr_team_errors_escape"])
    print("->",dest)
if __name__=="__main__": main()
